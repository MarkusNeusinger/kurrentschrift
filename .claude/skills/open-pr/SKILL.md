---
name: open-pr
description: Take a finished change from diff to an open, green, review-clean PR — run the matching verify skills and the local CI gates first, then commit, push and open the PR, watch the pipeline AND the Copilot review, fix sensible findings and resolve the review threads. Never merges unless the user explicitly asks in this session. Use when asked to commit, push, open or create a PR, ship a change, or finish up a change.
---

# Open a PR (ship a change)

From working tree to an open PR that is green and review-clean. The
end state is **an open PR, not a merged one** — the user merges
themselves; merge only on an explicit request, and re-check the live
PR state first (it may already be merged).

## 0 · Pick the GitHub interface (local vs. cloud)

This skill runs in two environments and the GitHub tooling differs.
Detect once, up front — by a call, because a cloud container ships the
`gh` binary too:

```bash
gh pr list --repo MarkusNeusinger/kurrentschrift --limit 1 >/dev/null && echo "gh path (local)"
```

- **It answers (local machine):** use the `gh` column.
- **It fails with „GitHub GraphQL is not available from Claude Code
  sessions" (HTTP 403):** use the REST column. Everything `gh` runs over
  GraphQL is refused there — `gh pr …`, `gh issue …`, `gh release view`,
  `gh api graphql` — so an empty answer from one of these is never „no
  PRs" or „no threads". `gh api` with a REST path works, and so do
  `gh run list` and `gh run view`. Any other error is a login or network
  problem, not the cloud path.

`git` itself (commit / `push` / `fetch`) is identical in both, except
that the cloud clone is shallow and carries no tags: `git fetch
--unshallow --tags origin` when a merge base or a tag is missing. The
steps below name a row of this table; `$R` is
`repos/MarkusNeusinger/kurrentschrift` (set it in every call, the shell
keeps no variables), `<n>` the PR number:

| Step | `gh` (local) | REST (cloud; works locally too, except `/ccr/`) |
|---|---|---|
| List PRs | `gh pr list` | `gh api "$R/pulls?state=open&per_page=100"` |
| Create PR | `gh pr create --title … --body-file <file>` | `gh api -X POST $R/pulls -f title=… -f head=<branch> -f base=main -F draft=false -F body=@<file>` |
| Read PR state | `gh pr view <n> --json state,isDraft,headRefOid,mergeable,mergeStateStatus` | `gh api $R/pulls/<n>` → `state`, `merged`, `draft`, `head.sha`, `mergeable`, `mergeable_state` |
| Watch CI | `gh pr checks <n> --watch` | the subscription below; on demand `gh api "$R/commits/<sha>/check-runs?per_page=100"` |
| Read a red run | `gh run view <run_id> --log-failed` | the same; `gh run list --branch <branch>` gives the id |
| Re-run failed jobs | `gh run rerun <run_id> --failed` | `gh api -X POST $R/actions/runs/<run_id>/rerun-failed-jobs` (*) |
| Read reviews | `gh pr view <n> --json reviews` | `gh api "$R/pulls/<n>/reviews?per_page=100"` |
| Read PR comments | `gh pr view <n> --json comments` | `gh api "$R/issues/<n>/comments?per_page=100"` |
| List review threads | the query in §3c | `gh api $R/pulls/<n>/ccr/review_threads`; the texts: `gh api "$R/pulls/<n>/comments?per_page=100"` |
| Reply on a thread | `gh pr comment <n>`, naming the file | `gh api -X POST $R/pulls/<n>/comments/<comment_id>/replies -f body=…` |
| Comment on the PR | `gh pr comment <n>` | `gh api -X POST $R/issues/<n>/comments -f body=…` |
| Resolve a thread | the mutation in §3d | `gh api -X POST $R/pulls/<n>/ccr/comments/<comment_id>/resolve` |
| Request Copilot review | the REST form | `gh api -X POST $R/pulls/<n>/requested_reviewers -f "reviewers[]=copilot-pull-request-reviewer[bot]"` (*) |
| Draft → ready | `gh pr ready <n>` | `gh api -X POST $R/pulls/<n>/ccr/ready_for_review` (*) |
| Merge (only if asked) | `gh pr merge <n> --squash` | `gh api -X PUT $R/pulls/<n>/merge -f merge_method=squash -f sha=<full head sha>` |

(*) Documented, not yet run from a cloud session: read the state back
instead of trusting the exit code. `<comment_id>` is the first entry of a
thread's `comment_ids`. The `/ccr/` paths are not part of GitHub's API: the
GitHub proxy of a cloud session answers them, so GitHub's own reference does
not list them and they fail anywhere else.

In the cloud, prefer `mcp__claude-code-remote__subscribe_pr_activity`
(`owner`, `repo`, `pullNumber`) over any polling loop: CI results, reviews
and comments wake the session as `<wake reason="external-event">` turns
carrying an `<event source="github" …>` — never `sleep`-poll or
foreground-`Monitor` there. **If its answer says another agent already
watches the PR, no event reaches this session:** read the state on demand
instead of ending the turn to wait.

If a REST call is refused and the session has `mcp__github__*` tools
(`ToolSearch`, with fully-qualified names), use those; otherwise push the
branch and tell the user which step is blocked.

## 1 · Pre-PR gates (pick by what the diff touches)

```bash
git diff --name-only origin/main...
```

(`origin/main...`, not `main...`: the author merges PRs live, so the local
`main` is regularly behind and a stale base silently shrinks this list.)

| Diff touches | Run |
|---|---|
| `app/` | `/verify-frontend` (click through the changed flow, console, the three viewports; a flow that WRITES runs against the throwaway stack, §1b) |
| `api/` | `/verify-api` (endpoint sweep, admin gate; a write flow goes to the throwaway stack, `/verify-frontend` §1b) |
| `core/`, `tests/` | `/verify-core` (pytest + direct-invocation smoke) |
| `alembic/` | `/verify-migrations` (the shared DB must never meet an unverified revision — this runs BEFORE the push, not after) |
| `docs/`, `CLAUDE.md` | `/write-docs` checklist (index, sync duties) |
| `data/`, new binaries, license files | `/audit-licenses` |
| any code | `/simplify` (built-in Claude Code skill, not under `.claude/skills/`) for a quality pass when the change is non-trivial |

A `/verify-*` gate only counts if the **diff's own flow** was driven —
rendering a proxy or injecting state via the API is not verification
(see the changed-path rule in `/verify-frontend` §2). Name in the PR
body WHICH stack each flow ran on: a write flow driven against the
throwaway Postgres says so, and a surface that was only built and
type-checked is called that, never „verified in the browser".

**Glossary gate:** if the change COINS a new Fachbegriff, metric, named
failure mode or repo idiom — anything a reader will meet in the PR body,
a doc or the UI and could not resolve on their own — it adds the entry to
`docs/reference/glossar.md` (themed section + alphabetical Schnellindex)
in the same PR. Format and scope: `/write-docs` § „New terms go in the
glossary“.

**Changelog gate:** every PR adds ONE fragment, `changelog.d/<slug>.md`,
in the CHANGELOG's own format (`### Category` over bold-titled English
bullets matching the existing entries; `changelog.d/README.md`) — never
a bullet in `CHANGELOG.md` itself; the CI job „Changelog (fragment)"
refuses both a PR without a fragment and a bullet ADDED to `[Unreleased]`
(correcting the wording of one already there is fine — the bullet's bold
title is its identity). Run the same gate locally before the push:
`uv run python -m tools.changelog check --base origin/main`. Data-only
commits (chart sources, authored templates) are exempt; their provenance
lives in `SOURCE.md`.

**The PR number in the fragment is optional — do not go back for it.**
`tools.changelog` does not require a `(#NNN)`, and the number is not
knowable until the PR exists, so fetching it meant a second commit whose
whole content was one token. That step is retired: write the fragment
without a number and leave it. (Three agents in one day on 2026-09-02
reached for `sed -i` to make that one-token edit — the Edit/Write rule
has no "but it is only one word" clause, so the cheapest fix is not to
have the step.) What the gate DOES refuse is the placeholder left
standing: write no reference at all, never a bare `(#NNN)`. If a number
does go in — because a later push exists anyway and you want the
reference — it goes in with **Edit**, never `sed`, never a heredoc,
never `>>`.

Then the local CI equivalents — the same commands the pipeline runs,
without the round trip (backend and the two docs gates always, because CI
runs them on every PR whatever the diff touches; frontend only if `app/`
changed). **This is a hard gate, not a suggestion: do not open the PR
while any of these is red.** A pipeline that fails on pytest or ruff
after pushing means this step was skipped:

```bash
uv run --extra test pytest
uv run --extra dev ruff check . && uv run --extra dev ruff format --check .
uv run python -m tools.docs_budget check
uv run python -m tools.docs_register check
cd app && npm run lint && npm run test && npm run build
```

(All three frontend commands, not just `build`: the CI „Frontend (build)"
job runs `npm ci` → `npm run lint` → `npm run test -- --coverage` →
`npm run build`. A red ESLint or a red Vitest passes a `build`-only check
locally and fails in Actions.)

(`--extra test` matters on a fresh venv: pytest and its async deps
live in the `test` extra, not in the default deps. The suite takes several
minutes in a cloud container, longer than the Bash tool's default 120 s
timeout: run it in the background or with a `timeout` of 600000.)

After this gate, the Actions run should fail only for environment reasons
(cache, runner) or in what the block does not run: the migrations job
(`/verify-migrations` is its local form) and the two image builds.

## 2 · Open the PR

Never commit on `main` — branch first. Commit messages and PR
title/body are English (sprachregelung: GitHub-facing text; style per
sprachregelung.md §4 — Google developer documentation style guide as
the fallback, house rules win). Push is
the same in both environments:

```bash
git push -u origin <branch>
```

**A PR that finishes an issue closes it from the body** (author directive,
2026-08-16): put the closing keyword on its own line — `Fixes #N` (or
`Closes #N`) — so the merge closes the issue instead of leaving it for a
manual sweep. One line per issue; a PR that merely touches an issue
references it without the keyword.

Then open the PR with §0's „Create PR" row: ready for review, not a draft,
base `main`, an English title, a body that says what and why.

**A multi-paragraph message or body goes through a file — and that file is
named after the branch.** `git commit -F` and the body file of „Create PR" keep
the prose out of shell quoting, but the scratchpad is shared by every agent
of one session, so a generic `commitmsg.txt` / `prbody.md` is overwritten by
a parallel agent and a later re-read commits someone else's text (seen
2026-09-05). Derive the name, or take a private directory:

```bash
BRANCH=$(git branch --show-current)
MSG="$SCRATCH/commitmsg-$BRANCH.txt"    # or: D=$(mktemp -d) and write inside it
```

Write it with the Write tool, then `git commit -F "$MSG"` in the SAME step
that wrote it — never re-read one of these files a turn later to reuse it,
because between the two the file may belong to another agent. They are
scratch input to one command, not a record; the record is the commit.

## 3 · After opening: pipeline + Copilot loop (do not skip)

Repeat this loop until **both** hold: all checks pass *and* there are
zero unresolved review threads.

**a. Wait for the pipeline** — all jobs of `.github/workflows/ci.yml`, not
a remembered few; the check list also carries CodeQL and Copilot's own run:

- **Local:** the „Watch CI" row.
- **Cloud:** subscribe to the PR (§0) and end the turn; on demand, the
  deduped check-run read of §3e.

If a check fails: read the red run (§0), fix, push — the loop restarts.

**b. Wait for the Copilot review.** It arrives asynchronously a few
minutes after the PR is OPENED — not after each push; see „One review per
PR" below. The bot's login depends on where you read it, and a filter that
knows only one spelling silently misses it: `copilot-pull-request-reviewer`
in `gh pr view --json reviews`, `copilot-pull-request-reviewer[bot]` in the
REST reviews, `Copilot` on the REST inline comments.

- **Local:** don't foreground-sleep and don't hand-poll — load the
  `Monitor` tool via ToolSearch and run an until-loop sized to the
  wait (~10 min upper bound — past that, tell the user instead of
  spinning) on:
  `gh pr view <n> --json reviews --jq '.reviews[] | "\(.author.login): \(.state)"'`
- **Cloud:** the same subscription delivers the review — don't poll; the
  „Read reviews" row shows the current ones.

To force a fresh pass after a SUBSTANTIVE fix-push, use §0's „Request
Copilot review" row.

**Do not request a review after every push** (owner, 2026-08-23; PR #406
collected ~15 requests in a day). Each request re-reads the whole diff and
the bot then raises „previously missed" findings in files the push never
touched — a docstring fix draws a finding elsewhere, which draws a push,
which draws a request. Request only after a substantive change, and stop
once a round brings no new inline comments but only carried-over suppressed
items. Green plus no open threads = done; report that and let the owner merge.

**One review per PR is the normal case now.** The ruleset „Automated Copilot
Code Review" (kurrentschrift 18516317, anyplot 10370785) carries
`review_on_push: false` since 2026-09-03 — the owner asked for the churn to
stop, and the setting, not any skill, was what re-reviewed. Consequence for
this loop: a `copilot-*` check on the head SHA of a FIX push can be
legitimately ABSENT, and waiting for one that will never come is the failure
mode to avoid — see §3e for what to require instead. It can also be there: on
#728 (2026-12-22) a review was requested three seconds after the fix push,
with the setting still off and no session asking. So look once after a fix
push, and read a round that did start like any other.

**b2. Read the Codecov patch report.** Backend (pytest) and frontend
(Vitest) both upload, under the flags `backend` and `frontend`. The
`codecov` bot's PR comment, if it posts one:

```bash
R=repos/MarkusNeusinger/kurrentschrift
gh api "$R/issues/<n>/comments?per_page=100" --jq '.[] | select(.user.login | test("codecov"; "i")) | .body'
```

No comment is not a clean report: the upload step in the job log prints the
link to it.

Judge it like a reviewer, not a hard gate: uncovered NEW logic that a
unit test can reach cheaply (pure helpers, calibration maths, edge
branches) gets a test in the same PR — extracting a pure core from an
async/DB wrapper to make it testable is the preferred move. Lines only
a live DB/HTTP flow exercises (routers, pooled caches, threadpool glue)
are the `/verify-api` sweep's job, not a unit test's — leave those, and
say so in the PR if the patch percentage looks alarming.

**c. List unresolved threads** (id is needed for resolving):

- **Local:**
  ```bash
  gh api graphql -f query='query($owner:String!,$repo:String!,$pr:Int!){repository(owner:$owner,name:$repo){pullRequest(number:$pr){reviewThreads(first:50){nodes{id isResolved isOutdated path comments(first:3){nodes{author{login} body}}}}}}}' -F owner=MarkusNeusinger -F repo=kurrentschrift -F pr=<n> --jq '.data.repository.pullRequest.reviewThreads.nodes | map(select(.isResolved | not))'
  ```
- **Cloud:** the „List review threads" row with
  `--jq '.[] | select(.resolved | not)'`. A thread carries `path`, `line`,
  `outdated` and `comment_ids`, but no text: look the ids up in the
  comments call of the same row.

**d. Per unresolved thread, judge — then act:**

- **Sensible finding** → fix it, commit, push (CI + possibly a new
  Copilot round restart the loop).
- **Not sensible / false positive** → reply with one sentence of
  reasoning („Reply on a thread" row).
- Either way, **resolve the thread** so the PR ends review-clean:
  - **Local:**
    ```bash
    gh api graphql -f query='mutation($id:ID!){resolveReviewThread(input:{threadId:$id}){thread{isResolved}}}' -F id=<thread-id>
    ```
  - **Cloud:** the „Resolve a thread" row, with an id from step c.

**e. Stop condition.** Checks green, zero unresolved threads → report
the PR URL and the final state. **Do not merge.** If the user asks to
merge, first re-fetch the live state („Read PR state" row) — the user
merges live and the PR may already be gone.

**Merging on request: wait for the review, not just for green** (lesson
from #504, 2026-09-03). Four conditions, all read on the CURRENT head SHA —
re-read it after every push („Read PR state" row):

1. A draft is not reviewable — „Draft → ready" first. Copilot does
   not review a draft, so a draft merged "green" was never reviewed, and
   `gh pr merge` on a draft fails silently anyway. Check the draft field.
2. Every non-Copilot check on the head SHA is `completed` and green
   (`skipped` and `neutral` count as green).
   Dedupe the check runs **by name, newest wins**: a superseded run (a
   label re-trigger, a cancelled first attempt) stays beside the current
   one and reads as a red check that is not there any more. The same
   command serves both environments:
   ```bash
   R=repos/MarkusNeusinger/kurrentschrift
   gh api "$R/commits/$(gh api $R/pulls/<n> --jq .head.sha)/check-runs?per_page=100" \
     --jq '[.check_runs[]] | group_by(.name) | map(max_by(.started_at)) | .[] | "\(.name): \(.status) \(.conclusion // "")"'
   ```
   (`gh pr checks --json` does not exist in the local `gh`. Local: poll with
   `Monitor`, never a foreground `sleep`. Cloud: the subscription of §0, or
   one read on demand.)
3. **A Copilot review actually exists on the PR** — „Read reviews" row,
   login as in §3b.
   The head-SHA check run does not prove one: a run reaches `completed`
   with conclusion `cancelled` and delivers nothing (Gotchas: „Copilot runs
   can die silently").
   So read the check run only to learn whether a round is still RUNNING —
   `queued`/`in_progress` means wait — and read the review list to learn
   whether one was ever delivered. No run on the head of a fix push and the
   review from the first round standing (§3b) is reviewed, not unreviewed.
   If no review exists and the run was cancelled, one re-request is the
   whole budget; after that report green-and-unreviewed and let the author
   decide, never loop.
4. Zero unresolved review threads (step c), outdated ones included.

**Merge state is two different fields; read each by its own name.**
`mergeable` (`gh pr view --json mergeable`) is `MERGEABLE`, `CONFLICTING`
or `UNKNOWN` — `UNKNOWN` right after another merge is GitHub still
computing, so keep polling. `mergeStateStatus` is the richer enum, where
the conflicting case is `DIRTY`. REST says the same as `mergeable`
`true`/`false`/`null` and a lower-case `mergeable_state` (`clean`, `dirty`,
`unknown` …), present only on the single-PR read, not in the list. A
conflict is not transient and has a symptom worth knowing: GitHub starts no
CI at all, so the PR shows no red check, just none (#524 and anyplot #11212,
2026-09-04, both read as "checks pending" for a while). Report it and merge
`origin/main` into the branch instead of waiting.

Local: poll all of this from ONE script in the scratchpad rather than by
hand — and kill a stale wait loop with the bracket trick (`pkill -f
"x[.]y"`), or `pkill` matches its own calling shell. Cloud: no loop, the
subscription of §0 wakes the session.

## 4 · After the merge: watch the deploy

Green CI does not mean a green deploy. CI imports `api/` and `core/`
(pytest) and boots both images, but those without the real database or any
production secret, and it runs no Cloud Build step: **the
`kurrentschrift-migrate` run against the shared DB, the Secret Manager
bindings and the traffic switch happen for the first time in the deploy.**

Which trigger fires for which path: `api/**`, `core/**`, `alembic/**`,
`pyproject.toml` → the API build (`api/cloudbuild.yaml`); `app/**` → the
app build. Both build in `europe-west4`.

```bash
gcloud builds list --region=europe-west4 --limit 3 \
  --format='table(id,status,createTime,substitutions.TRIGGER_NAME,substitutions.SHORT_SHA)'
gcloud builds log --region=europe-west4 <id>      # only when one is red
```

**`--region` is load-bearing.** Without it the call lists the global
region, which here holds only months-old builds — it reads exactly like
"nothing was triggered" and has been misread that way before.

A build that stands in its step `wait-turn` is not hung: it waits for the older
deploy of the same service (`infra/cloudbuild/wait_turn.py`), and its log names
that build.

Whether an API merge is live needs no Google access:
`https://api.kurrentschrift.ink/health` names the running `revision`, and its
name ends in the id of the Cloud Build that deployed it. If that id is on the
`deploy-api` check of the merge commit or of a later one on `main`, the merge is
live. If it is on an earlier commit's, the merge is not: its build waits, runs
or has failed, or traffic was rolled back. A name without a build id is a
revision made by hand (the origin gate) and doesn't answer the question.

These are reads against the production project, which CLAUDE.md's
prod-touching rule covers: **name the command and ask in-session before
running it**, or simply hand the author the two lines to run. Never
`gcloud run deploy`, never a rollback, from this skill.

**After an `app/` merge, see the live site start.** A green deploy says that
nginx answers, not that the bundle runs. Once the deploy is done, from a
checkout of the merged `main` (the expected titles come from its
`app/prerender/`):

```bash
gh api repos/MarkusNeusinger/kurrentschrift/commits/<main-sha>/check-runs \
  --jq '.check_runs[] | select(.name | startswith("deploy-app")) | "\(.status) \(.conclusion)"'
npm --prefix app run boot-smoke -- --base https://kurrentschrift.ink
```

`success` is a finished deploy, `neutral` one that had nothing to build. The
smoke only opens public pages and blocks analytics, so it needs no go-ahead.
`answered HTTP 403` or `no answer` on every page means that the script did not
reach the site: try from another address before raising an alarm. A run that
ends with `fetch failed`, `the browser closed the connection` or a Chrome
message lost its own browser and says nothing about the site: run it again. Any
other red means visitors see a broken page now: tell the author at once, with
the failing lines and the last good commit.

## Gotchas

- **`isOutdated` ≠ `isResolved`.** A force-push or fix can outdate a
  Copilot thread while it stays unresolved (seen on PR 54: a thread
  with `isOutdated: true, isResolved: false`). Outdated threads still
  count against review-clean — resolve them explicitly.
- **The user merges PRs live.** Between loop rounds, re-fetch PR and
  branch state before pushing or resolving — the base may have moved
  or the PR may be merged mid-loop.
- **Stacked PRs die when their base merges.** A live squash-merge of
  the base PR auto-closes dependent PRs and reopening fails — open a
  fresh PR from the same head instead, retarget to `main`, and clear
  the duplicated base diff via `git merge origin/main` resolved with
  `--ours`.
- **A second review can raise new threads on the changed lines.** That is
  the loop working, not noise, but don't chase it more
  than a couple of rounds for cosmetic nits and surface stalemates to the
  user.
- **Copilot runs can die silently.** The
  `copilot-pull-request-reviewer` check can end `cancelled` without
  delivering a review, and a re-request may spawn no new run at all
  (PR #400, 2026-08-21: cancelled after 20 min, the re-request stayed
  silent). Re-request exactly ONCE; if that also delivers nothing,
  report the PR as green and review-clean by absence — never loop
  requests waiting for a review that is not coming.
- **Never pipe a gate command** — without `set -o pipefail` a pipeline
  reports the LAST command's exit status, so
  `ruff format --check | tail -1` let an unformatted file reach a
  pushed commit (2026-08-14; the fix cost a force-push). Run gates
  bare and trim their output only after the exit code is captured —
  or enable `pipefail` explicitly if a pipe is unavoidable.

## Troubleshooting

- Resolve mutation returns `NOT_FOUND: Could not resolve to a node` →
  the thread id is stale (e.g. PR state changed since the query) —
  re-run the thread query from step c and retry with the fresh id.
