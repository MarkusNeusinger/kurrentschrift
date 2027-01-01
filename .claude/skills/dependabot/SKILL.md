---
name: dependabot
description: Work through the open Dependabot PRs — check each one's state, judge a red or breaking bump, and avoid the two quirks that permanently break a bot branch (never update-branch a Dependabot PR; recover a poisoned head by approving its gated runs). Use when asked to handle, review, process or merge the Dependabot PRs, the dependency bumps, or the weekly dependency batch.
---

# Work through the Dependabot PRs

Three ecosystems open PRs weekly (`.github/dependabot.yml`): `uv` at the
repo root, `npm` in `/app`, and `github-actions`. Bumps are grouped
(`ruff`, `python-minor`, `npm-minor`, `react`, `mui`, `actions`), so a group
is ONE PR — treat it like any other PR, not like a batch. `ruff` is a group
of its own because the linter is also a gate: a release can change its
verdict on an unchanged tree, and the code edit then has to land in the same
commit as the bump. Ruff 0.17 did exactly that to four imports and, inside
`python-minor`, held fourteen unrelated updates red with it (#687).

**Dependabot PRs carry no changelog fragment and need none.** The CI job
„Changelog (fragment)" skips them by author (`ci.yml`: the check is
conditional on the PR author not being `dependabot[bot]`, #469) — a bot
writes neither fragment nor label, and routine bumps are exactly what the
release notes leave out anyway. They are summarised at release time instead.

**Copilot never reviews a Dependabot PR.** Don't wait for a review that will
not arrive.

## 1 · List the batch

```bash
git fetch origin
gh pr list --repo MarkusNeusinger/kurrentschrift --author "app/dependabot" \
  --json number,title,mergeStateStatus,statusCheckRollup
```

In a cloud session `gh pr …` is refused (`/open-pr` §0 has the check and the
REST form of every general step). The batch there:

```bash
R=repos/MarkusNeusinger/kurrentschrift
gh api "$R/pulls?state=open&per_page=100" \
  --jq '.[] | select(.user.login == "dependabot[bot]") | "\(.number) \(.head.sha) \(.title)"'
```

The list carries neither merge state nor checks: per PR, read
`gh api $R/pulls/<num> --jq .mergeable_state` and the check runs of its head
SHA (`/open-pr` §3e).

`mergeStateStatus` (REST: `mergeable_state`, lower case) is computed
asynchronously — a fresh `UNKNOWN` means "ask again in a few seconds", not
"blocked". Let it settle before judging.

**The open PRs are not the whole list.** Dependabot can pass over a Python
package without a word: its run is green and no PR appears. So ask the lock
itself, every time:

```bash
uv tree --frozen --outdated --depth 1 | grep latest
```

Sort every line it prints:

- **In an open PR.** Look in the PR list, not in the bot's log: the `uv` runs of
  2026-12-21 and 2026-12-28 logged three and two PRs as `created`, and each time
  only the first appeared on GitHub (cause unknown).
- **Newer than the bot's last run**, which is Monday's: leave it to the next
  one.
- **Held back on purpose:** SQLAlchemy 2.1. The cap in `pyproject.toml` and the
  `ignore` in `.github/dependabot.yml` belong together and go together. The line
  names 2.1.x even while a 2.0.x patch is missing, so ask for that one with
  `uv lock --dry-run --upgrade-package sqlalchemy`: it prints
  `Update sqlalchemy …` if there is one.
- **Missed:** first look for an extra. Dependabot names `pkg[extra]` a package
  of its own, finds no locked version for it and skips it. uvicorn, SQLAlchemy
  and the Cloud SQL connector stood still that way from August to December
  2026. Direct requirements therefore carry no extras;
  `tests/test_dependencies.py` pins that, and the comment in `pyproject.toml`
  names the upstream issue. A miss without an extra is a new finding: compare
  the log of the last run (Actions → „Dependabot Updates") with the PR list,
  then bump the package by hand with `uv lock --upgrade-package <name>`.

`--depth 1` lists direct requirements only, and the bot's weekly updates cover no
others. What those pull in moves when a parent asks for a newer version or a
security update names it; otherwise it stays where it is. Drop the flag to see it.

## 2 · Per PR, judge — never bulk-anything

- **Checks green** → report it as ready. Whether it merges, and whether
  auto-merge (`gh pr merge <num> --auto --squash`; the repo allows it) is
  used, is the **author's call** — CLAUDE.md's "never merge a PR yourself"
  covers bot PRs too. Ask in-session rather than assuming. In a cloud session the
  call is `gh api -X PUT $R/pulls/<num>/ccr/auto_merge -f merge_method=squash`,
  answered by the session's GitHub proxy (`/open-pr` §0). Not run yet, so read
  the PR back afterwards.
- **Checks pending on an up-to-date branch** → nothing to do; they will
  report.
- **Checks red** → this is the actual work. A bump that breaks a build or a
  test usually changed an export or a config shape; read the failing job log
  and the library's own changelog for the version in question, then fix it
  on the Dependabot branch or flag the PR for manual handling. Do not
  disable the failing check.
- **An `npm` PR that touches the bundle** (`react`, `mui`, Vite and its
  plugins, a runtime dependency) → "App image (build + origin-gate smoke)" must
  be green as well: its boot smoke is the only check that starts the built site
  in a browser. After the merge and the deploy, run it against the live site
  (`/open-pr` §4), before the next one is merged.
- **Several of them change `app/` or the same lock file** (`uv.lock`,
  `app/package-lock.json`) → recommend them one at a time: merge one, wait
  until its deploy is green, then the next. Each was tested without the other,
  and after two at once nothing says which bump broke the site. When the first
  merge puts the next one in conflict, Dependabot rebases it by itself.

## 3 · The two quirks that cost real time

- **A `BEHIND` branch is fine — leave it alone.** BEHIND does not block the
  merge here. **Never** run
  `gh api -X PUT repos/{owner}/{repo}/pulls/<num>/update-branch` on a
  Dependabot PR: the merge commit it creates is authored by
  `github-actions[bot]`, GitHub then gates that head's workflow runs behind
  manual approval (`action_required`, so the required checks never report),
  and Dependabot permanently stops rebasing a branch once a foreign commit
  lands on it. In the sibling repo one such update burned 174 workflow runs
  in 22 hours.
- **Already poisoned** (head commit authored by `github-actions[bot]`,
  checks stuck at `action_required`): approve the gated runs once —
  `gh api -X POST repos/{owner}/{repo}/actions/runs/<id>/approve`. Approved
  runs do report their contexts on a bot-authored head. `@dependabot
  recreate` also works and restores a clean `dependabot[bot]` head, but it
  re-resolves the versions. Whether a cloud session may approve a run is not
  known: if the call is refused, hand it to the author.

## 4 · Stop cleanly

When every PR has an end state, **stop — do not leave a background monitor
running.** An orphaned monitor fires notifications into later sessions.

Report per PR: number, title, state, action taken or recommended, and for
anything red the reason.
