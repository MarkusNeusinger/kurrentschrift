# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

A companion guide `.github/copilot-instructions.md` carries the same domain
rules targeted at GitHub Copilot (and any other agent that reads that
standard path). Both files MUST stay in sync — if you change one, check
the other.

## Repository state

In-progress MVP. Monorepo per `docs/concepts/naming-und-setup.md` §3; the map
below says what lives where and which invariants bind — details live in the
named docs, and any change to a `/write/*` route, a metric or a migration
updates its owning doc in the same PR.

- **`/core`** — pure-Python compute + DB layer (no HTTP, no I/O beyond the DB
  repositories). `pipeline.py` (chart → canonical), `template.py` (sampling/
  outline/slant), `shaping.py` (text → glyph keys; Python twin of the SPA's
  `shaping.ts` — keep in sync, pinned by `tests/fixtures/shaping_cases.json`),
  `compose.py` (THE single composition source of truth, pinned by the golden
  parity fixture `tests/fixtures/compose_golden.json.gz` — letter-only output
  with `pen=None` stays byte-identical; declared re-baselines only),
  `widths.py` (pen models per `docs/concepts/federmodelle.md`), `fit.py` (M4),
  `word_metric.py` (the FROZEN wordbench ruler — never edited during an
  optimization run), `aggregate.py` (hand statistics H1/H2), `quality*.py`
  (per-script metrics — two scripts, two metrics, never combined),
  `eigenhand/` (the PURE half of the own-hand capture chain — frozen strip
  plan, page geometry, PDF writer, coverage, Bestand; it lives here because
  the API serves it, `docs/proposals/eigenhand-erfassung.md` §7.1),
  `database/` (SQLAlchemy models + repositories). Architecture: `docs/concepts/
  architektur.md` §3–§6; the pipeline walk-through incl. per-module roles:
  `docs/concepts/vom-scan-zum-schreiben.md`; metric rules: `docs/reference/
  qualitaetsmetrik.md`; every Fachbegriff with its module anchor:
  `docs/reference/glossar.md`.
- **`/api`** — FastAPI. Public reads are cached + gzip; admin WRITES and every
  read that carries the reserved dataset are gated by `require_admin`
  (Cloudflare Access in prod, `ADMIN_TOKEN`/`X-Admin-Token` locally — the
  open-core moat, `docs/reference/quellen-und-rechte.md` §5). The split is
  PUBLIC/RESERVED in `tests/test_api_public_surface.py`; a new GET route is
  entered there. Renderers: `/write/glyphs` + `/write/word` (contract in
  `docs/reference/write-api.md` — anyone changing a `/write/*` route updates
  it). Occurrence/hand-aggregate/work-item routers and their doctrine:
  `docs/proposals/optimierungs-werkbank.md`; the `/stats/*` router:
  `docs/proposals/statistik-seite.md`. `/eigenhand/*` is the own-hand
  Bestand + Bogen printer + the stored STRIPS (bookkeeping and strip images —
  never a whole scan; the strips are admin-gated, `private, no-store`, never in
  the repo, and the private archive stays their master;
  `docs/proposals/eigenhand-erfassung.md` §7.1–§7.2, §8.1). All data lives in
  the SHARED Cloud SQL DB — local dev writes prod data.
- **`/app`** — React 19 + Vite + MUI SPA. Public: three areas (Schriftkunde ·
  Lesen · Schreiben) + landing; admin: three entries — Wörter (`/admin`, the
  author's own written words) and Bögen (`/admin/eigenhand`), both hand-scoped
  and independent of any Vorlage, and Vorlage (`/admin/vorlage`): the workbench
  in three views (`/admin/buchstaben` · `/uebergaenge` · `/woerter`, labelled
  „Tafelwörter“) over one chosen Vorlage.
  Build spec: `docs/concepts/design-system.md` (BINDING for public styling);
  stack/deploy/routes: `docs/reference/frontend-stack.md`; workbench doctrine:
  `docs/proposals/optimierungs-werkbank.md`. UI terminology is German per
  DIN/Süß lineature. Wire types in `app/src/lib/api/` are hand-synced with
  `api/schemas.py`.
- **`/alembic`** — migrations; every schema change ships as a new revision and
  passes `/verify-migrations` locally before the shared DB sees it. What each
  revision did: the revision files themselves + `CHANGELOG.md`.
- **`/data`** — sources/corpora/derived under per-source licenses; commit
  classes and rules in `docs/reference/datenablage.md` +
  `docs/reference/quellen-und-rechte.md` (see "Data & licensing" below).
- **`/infra`** — the Cloudflare configuration that would otherwise live only in
  the dashboard: `infra/cloudflare/kurrentschrift-api-proxy.js` is the Worker
  behind the admin route `kurrentschrift.ink/api/*`, and it stamps the origin
  secret itself because a Worker subrequest skips its own zone's Transform
  Rules. **The `.js` mirrors the deployed bytes** — change it and deploy it,
  change the dashboard and pull it back — so a `diff` stays meaningful; when
  the two differ, read the redeploy note at the top of the README before
  pulling anything back. Settings, deploy path and the `off`/`off-seen`/`ok`
  measurement: `infra/cloudflare/README.md`, which also records the zone's
  other rules and the switches that must stay off, and carries the SITE's own
  gate (`app/origin-gate.conf.template`, the nginx twin of `api/origin_gate.py`,
  shipped `ORIGIN_GATE=off`, armed in production) with its hostname table, arm
  and rollback blocks. Beside it `infra/cloudbuild/wait_turn.py`, the queue both
  Cloud Build deploys stand in: per service one at a time, oldest first. And
  `infra/monitoring/`, the outage mails (uptime checks and alerts in Google
  Cloud): thresholds change in its `setup.sh`, never in the console, and the
  owner runs it.
- **Measurement tools** (`tools/`) — the bench/lab family (wordbench,
  glyphbench, tracebench, glyphlab/wordlab/pairlab, humanbench, inksight,
  routeg, inkpilot) plus the LOCAL half of the own-hand capture chain
  `tools/eigenhand` (word pool → printed Bogen sheets → scan Siebung → local
  strip store → `sync` pushes the counts up, and the strips on
  `--mit-streifen`; `sync --from <archive snapshot>` is the restore path;
  the pure compute is
  `core/eigenhand`, doctrine in `docs/proposals/eigenhand-erfassung.md`; its
  `data/samples/own-hand/` bytes stay gitignored — reserved dataset,
  backed up to the private archive): inventory + operation in
  `docs/reference/werkzeuge.md`,
  method + numbers in `docs/reference/messjournal.md` (esp. §14) and
  `docs/reference/menschliche-bewertung.md`, vocabulary in
  `docs/reference/glossar.md`. Invariants: labs and benches never write the
  DB; the tools that do — named in the `werkzeuge.md` Stand block, not all of
  them behind an `--apply` — write the SHARED one through the admin API and
  are prod-touching; no `core/` edits from tools; **and never the reverse
  import — `core/`, `api/` and `alembic/` must not import `tools`, because the
  API image does not ship it** (pinned by `tests/test_imports.py`; a deferred
  import inside a function is the same bug, just later); frozen rulers and
  fixture roots stay frozen during optimization runs; solver comparisons pin
  BLAS threads.

**Local dev** (two steps): `uv run uvicorn
api.main:app --reload --port 8000` · `cd app && npm install --no-audit --no-fund && npm run dev`
(`/api` proxy on :3000; `.claude/commands/start.md`). **Never `alembic upgrade
head` as a setup step** — there is no local DB, so that runs DDL against the
shared Cloud SQL instance (`alembic/env.py` loads the checkout's `.env`); schema
changes ride the `kurrentschrift-migrate` job, verified first via
`/verify-migrations`. **`.env` is read only from the checkout root** — every
reader names `<root>/.env` and none walks up the tree (pinned by
`tests/test_dotenv_path.py`, as in anyplot #12105) — so a git worktree without
its own `.env` has no database; working against the shared DB from there is a
deliberate `export DATABASE_URL=…`, never a default. Admin writes locally need
`ADMIN_TOKEN` + matching `VITE_ADMIN_TOKEN` in `app/.env` (Vite reads that
file, not the root one). Against the DEPLOYED API the header works ONLY via
`https://api.kurrentschrift.ink` (the apex 302s at the Access edge); never
create a secret version with `echo` (trailing newline). Cloud sessions have no
`.env` and no Cloud SQL egress — the deployed API is the only admin path
there; fixture roots rebuild over HTTPS via
`uv run python -m tools.wordbench.fetch_fixtures --set all --verify` — run
`uv sync --all-extras` FIRST: the verify path imports matplotlib from the
`viz` extra and fails on a fresh cloud venv without it (2026-08-21)
(details: `docs/reference/werkzeuge.md`).

**Pre-commit hooks exist** (`.pre-commit-config.yaml`, since #204): a local
ruff `check` + `format` gate running THROUGH uv, so the version is always the
one `uv.lock` pins. Install once with `uvx pre-commit install`;
`uvx pre-commit run --all-files` is the same gate on demand. ESLint and Vitest
stay deliberately CI-only. Never bypass with `--no-verify`.

## Read these before substantive work

The design is already settled in the docs; do not re-litigate decisions that have an explicit "verworfen" (rejected) section. Start at `docs/index.md`.

- `docs/concepts/vision.md` — the end-user vision (seven goals in three clusters — Writing · Reading · Research — plus Leitprinzipien and non-goals); every architecture section maps back to a vision pillar via architektur.md §1
- `docs/concepts/architektur.md` — architecture. §1 (problem split, indexes all sections), §2 (analysis-by-synthesis), §3 (library schema), §4 (ligature exception), §5 (Schwellzug vs ink + width-profile resolver), §6 (3-stage quality pipeline), §7 (the one real research risk), §8 (MVP — four gates), §9 (test words), §10 (build order, post-MVP phases P1–P5). Post-MVP sections: §11 (animation render path), §12 (style analysis pipeline), §13 (HTR integration), §14 (Lese-Lupe), §15 (print pipeline), §16 (frontend architecture), §17 (open-data export).
- `docs/concepts/mvp-roadmap.md` — actionable breakdown of §8 into Schritt 0 + M0–M7 milestones (M7 = abgespeckte animation, MVP gate 4)
- `docs/concepts/naming-und-setup.md` — repo/name/license/layout/frontend-stack/hosting decisions
- `docs/reference/kurzglossar.md` — the short entries for the terms that actually occur in code identifiers, this file, the skills and recent PR bodies (Duktus-Prior, Laufform, Schwellzug, `gen_chamfer`/`doff`/`dconn`, Bézier-Handle-Floor, Cusp-Connector, the Stage-A metrics M1–M4, AIoU/LDTW …), one or two sentences each. Look a term up here instead of reverse-engineering it. The FULL vocabulary with module and constant anchors stays `docs/reference/glossar.md` — read it per term, not per session; **a PR that coins a new term or metric adds its entry there in the same PR**, and adds the short entry here once the term reaches code or an agent file
- `docs/reference/sprachregelung.md` — language rules (see below)
- `docs/reference/quellen-und-rechte.md` + `docs/reference/datenablage.md` — data/licensing rules (see below)

**Reading paths per track** (on top of the mandatory list above — take the path your diff belongs to, not the whole doc). `uv run --no-project python -m tools.docs_budget report` prints what each path costs today:

| Track | Read |
|---|---|
| Mess-Runde (`/verify-trace`) | `messjournal.md` head — Stand block + register + headline ledger, **not** the entries — · `qualitaetsmetrik.md` Stand block + §2 (frozen references) · `tintenfolger.md` Stand block + §7.11 (open arms) · `verfahren.md` · the route's own `verfahren-*.md` · the one entry you cite |
| Glyph-Optimierung (`/optimize-glyphs`) | `qualitaetsmetrik.md` Stand block + §1 (score) + §2 (frozen references) + §3 (baseline history) + §5 (Sütterlin metric) |
| Komposition / Rendering (`core/`) | `architektur.md` Stand block + §3 (schema) + §4 (ligature exception) + §5 (Schwellzug vs ink) + §6 (quality pipeline) · `write-api.md` |
| Frontend (`app/`) | `design-system.md` (binding, whole) · `frontend-stack.md` Stand block + §2 (routes); + §5 (auth) when the diff touches a gate |
| Werkbank / Auftragskorb (`/work-basket`) | `optimierungs-werkbank.md` §3 (Stufen-Doktrin) + §5 (triage duty, `resolution`) · `frontend-stack.md` §2 for the admin routes |
| Werkzeug bauen oder ändern | `werkzeuge.md` Stand block + the one section of that tool |
| Doku- und Repo-Pflege (`/write-docs`) | `docs/index.md` (the map) · `docs/dokument-status.md` (lifecycle + Nachzieh-Pflichten) |

**Read situatively** (only when working on the respective section):
- `docs/proposals/optimierungs-werkbank.md` — the Werkbank direction (ONE admin page: word spine + context lenses + Auftragskorb) and the BINDING stage/role doctrine: manual input only where it creates ground truth (chart ductus in the wizard, word re-tracing where the auto-fit fails, pair overrides as last resort); everything GENERATED (Laufform, join grammar, placement) gets flagged, never hand-patched. MUST-read before working off any `work_items` Auftrag — §5 defines the AI's triage duty (chart → Laufform/fit → class rule → placement → only then override), rule-fix-before-override, the `resolution` format and the "Rückgabe an Autor" path. Since W4 that protocol is enforced by the API (restate the task and say whether it reproduced BEFORE working; diagnosed stage + resolution to close), and `/work-basket` is the skill that runs it.
- `docs/proposals/tintenfolger.md` — the word-tracing campaign: the frozen reference set, routes (Tintenpfad · Kette · Lotse · InkSight · Nullprobe, display names in the glossary's „Duell-Namen"; the **Tintenpfad is the standard follower** since the author's decision A45 of 2026-09-12, the Kette stays a measurable building block), the per-method optimization plan (§7) and the standing rescue-path register (§7.9); numbers and pre-registrations live in `messjournal.md` §14
- `docs/reference/htr-integration.md` — Transkribus API + TrOCR fallback details, PAGE-XML, free-tier logic
- `docs/reference/animation-rendering.md` — stroke-dashoffset (MVP) and Canvas-2D-stroker (post-MVP) algorithms
- `docs/reference/styleanalyse.md` — per-instance/per-hand/Hinge-feature layers, heatmap layouts
- `docs/reference/qualitaetsmetrik.md` — score/bench_loss definition, frozen-reference rule, baseline history, experiment learnings incl. verworfen items (read BEFORE any bench run or metric question). Rules only: since 2026-09-04 the campaign journal §14 lives in `docs/reference/messjournal.md`. **Two metrics, one per script** (different writing instruments): §1–§4 = Kurrent/Schwellzug (`core/quality.py`, pixel/width); §5 = Sütterlin/Gleichzug naturalness (`core/quality_suetterlin.py` on `core/geometry.py` — smoothness/verticality/corner/collinearity/retrace, gated by a tolerant coverage). The bench runs ONE script per run (`--style suetterlin` default · `--style kurrent`), no combined `bench_loss`.
- `docs/reference/messjournal.md` — the campaign journal (§14, until 2026-09-04 a section of `qualitaetsmetrik.md`): dated entries with the pre-registration, measurement and verdict of the Tintenfolger/Laufform rounds. Enter through the **register table** at the head — one row per entry with date, route, type · verdict and the finding in one line — and jump to the one entry you need instead of reading the file
- `docs/reference/menschliche-bewertung.md` — the method of the blind human judgement pass over the fits (`tools/humanbench`): the six-category defect taxonomy, the instrument's construction rules each next to the failure it was added for, the pre-registered analysis plan, what is kept and what is not; read it before building or evaluating a round — the findings of a round live in `messjournal.md`, not here
- `docs/reference/write-api.md` — the public render endpoints `/write/glyphs`, `/write/glyphs/{glyph_key}` + `/write/word` (shaping → composition → payload, cache behaviour, `missing` semantics); anyone changing a `/write/*` route must update it
- `docs/reference/frontend-stack.md` — React+Vite+MUI build, deploy, auth, route map
- `docs/reference/quiz-wortbank.md` — the reading-quiz word bank: sources, the pin+runtime distractor model, Fugen-marker rules, extension workflow
- `docs/reference/crawler-richtlinie.md` — who may read the site: every crawler, Bytespider included since 2026-12-10 — search, AI retrieval/citation AND training (`ai-train=yes`, decision 2026-08-28); the open-core reservation is enforced by the API's auth gate, never by robots (`tests/test_api_public_surface.py` pins the public/reserved split of every GET route; the API host's own `robots.txt` keeps the `/write` renders out of training), `app/public/robots.txt` carries the full policy (single source of truth, same shape as anyplot's), Cloudflare AI Crawl Control is the enforcement layer; crawlers get PRERENDERED pages (the nginx `$is_bot` map is anyplot's verbatim — change both files in the same breath; `app/src/lib/seo/prerender.ts` → committed `app/prerender/`, served by the API's `/seo-proxy`, guarded daily by `bot-serving-check.yml`); read before touching `robots.txt`/`llms.txt`/`nginx.conf` or answering a crawler question
- `docs/proposals/statistik-seite.md` — the public page `/statistik`, the `/stats/*` reads and the machine-read log lines behind them. The `AI_AGENTS` table (`api/analytics.py`) is anyplot's and is repeated as `$machine_who` in `app/nginx.conf` — change all three in the same breath, no test sees the anyplot side; the BigQuery views in `api/telemetry/views/` are applied by the owner by hand, never by a deploy. Read before touching any of these
- `docs/concepts/design-system.md` — the binding build spec for the public UI: colour tokens, the 19px type ladder (variants + Playfair-600 heading rule), the PageContainer width system (760/1152/1280) + Prose ~66-char reading measure, the surface rule (identity = paper, work surfaces white), navigation/IA (three areas + hubs), component inventory. Read before any public-page styling; pairs with `style-guide.md` (rationale/history).
- `docs/schriftkunde/` — source-backed script facts (lineature, Schräglage convention 90°=upright, nib types, per-script data incl. the measured Loth-1866 slant ~50° vs. 60–70° for Kurrent um 1900)

## Self-verification (feedback loops)

Every layer has a verified skill under `.claude/skills/` — the skill file is
the manual and loads when invoked; route by what the diff touches:

| Diff touches | Skill |
|---|---|
| `app/` | `/verify-frontend` |
| `api/` | `/verify-api` (read sweep + 401 probe; never authorized writes) |
| `core/`, `tests/` | `/verify-core` |
| `alembic/` | `/verify-migrations` (BEFORE the shared DB sees a revision) |
| `docs/`, `CLAUDE.md` | `/write-docs` |
| `/data`, binaries, licenses | `/audit-licenses` |
| commit/push/PR requests | `/open-pr` (mandatory routing, never hand-rolled) |
| glyph-pipeline experiments | `/optimize-glyphs` (frozen bench discipline) |
| Tintenfolger measurement rounds | `/verify-trace` (BLAS pinned, same stack but one knob; afterwards the §14 entry appended to `docs/reference/messjournal.md` — §14 is a closed section and the only one in that file — plus its register row and the ledger line) |
| Auftragskorb work | `/work-basket` (protocol enforced by the API) |
| anything that can overwrite geometry | `/dbsnapshot` (create freely, never destroy) |
| cutting a release | `/release` (fold fragments, tag the merge commit, condensed notes) |
| the weekly dependency batch | `/dependabot` (never update-branch a bot PR) |
| session retros | `/optimize-skills` |

Known gaps without a loop: admin write flows against the LIVE DB (HTTP suites
cover them on SQLite; a browser run of one goes to the throwaway stack,
`/verify-frontend` §1b). Dev tools (glyphlab/wordlab/pairlab/…) are not
skills — `docs/reference/werkzeuge.md`.

## Working guardrails (from session retros)

Each rule below is binding as written. The incident behind it, the recipe it
implies and the numbers that make it credible live in `.claude/guardrails.md`
— read that when you actually hit the situation, not on every turn.

- **Never commit on `main`** — branch first, even for a quick "commit and push" outside `/open-pr`.
- **A PR that finishes an issue closes it** — `Fixes #N` (or `Closes #N`) on its own line in the PR body; a bare mention closes nothing (author directive, 2026-08-16).
- **Carry a good solution straight to the sibling repo** — kurrentschrift and anyplot share stack and deploy pattern, so an asymmetry rots in the weaker one; transfer in the same round, one PR per repo (author directive, 2026-09-01).
- **Use an asymmetric finding, don't discard it** — a lopsided better:worse ratio means the losers are a decomposition task, not a rejection reason; verify base and arm are the same stack first, and get a second opinion before booking a negative (author directive, 2026-08-26).
- **The author authors in the PROD admin, so admin-UI reports are against `origin/main`** — which can be AHEAD of your branch; check for a stale tab too, cut the fix branch from `origin/main`, and never touch his authored glyphs (2026-07-25).
- **Every PR adds a changelog fragment** — `changelog.d/<slug>.md` in the CHANGELOG's own format (`changelog.d/README.md`), NEVER a new bullet in `CHANGELOG.md` (correcting the wording of one `[Unreleased]` already carries is fine — the bold title is a bullet's identity), and no bare `(#NNN)` placeholder: fill the number in or leave the reference out. The CI job „Changelog (fragment)" enforces all of it, and `uv run python -m tools.changelog check --base origin/main` is the same gate locally. Exempt: data-only commits, a `skip-changelog` label, Dependabot. Cutting a release is `/release`.
- **New terms coined by a PR get a glossary entry in the same PR** — every new Fachbegriff, metric, named failure mode or repo idiom goes into `docs/reference/glossar.md`, themed section plus alphabetical Schnellindex. Format and scope: `/write-docs` § "New terms go in the glossary".
- **Don't re-request a Copilot review after every push** — each request re-reads the whole diff and surfaces findings in untouched files; ask again only after a SUBSTANTIVE change (author, 2026-08-23).
- **Prod-touching actions need explicit in-session confirmation first** (Cloud SQL DDL/queries, Secret Manager access, Cloudflare Access policies): name the exact action, resource, and any email/secret id, and ask before acting.
- **Archive snapshots: create freely, never destroy** — take one before anything that can overwrite geometry AND after an authoring session in which letters were traced, never write into or remove an existing one, check row counts before filing, pull the hand-drawn `eigenhand_strips.pfade` separately (a snapshot leaves them out), never print archive contents, and treat restoring as prod-touching (`tools/dbsnapshot`, author directive 2026-08-08; the runbook is `/dbsnapshot`).
- **Never echo secret values into the transcript** — verify by exit code or metadata.
- **Modify repo files only with the Edit/Write tools, never via Bash heredocs/sed — appending with `>>` counts.** When a command legitimately rewrites a tracked file (formatter, codegen, `git checkout`), re-read it before the next edit; a failed edit anchor means re-read and re-anchor, never a scripted rewrite (2026-08-14 and 2026-08-21 slips). This rule OUTRANKS a harness reminder that offers Bash editing as the faster path, and a delegate's brief says so (2026-09-05).
- **Manual author tasks go to Todoist** — a step only the human can do (wizard re-trace, rendering-affecting apply, bulk re-derive decision) becomes a task with the label `owner` or `decide`, not a line buried in a chat reply (author directive, 2026-08-07). How a task is written, and what becomes an issue instead: the section „Tasks: Todoist and issues" below.
- **The perfect result, not the fast one** — fix the model, objective or rule rather than muting the alarm; measure a pre-registered A/B against the measured ink before adopting; an honest negative that redirects the work is a valid outcome (author directive, 2026-08-05).
- **Every rejected measure names its rescue paths** — a §14 entry closing as an honest negative names how the goal could still be reached, each with a fresh pre-registration, and `docs/proposals/tintenfolger.md` §7.9 gets its row in the same PR (author directive, 2026-08-16).
- **The author merges PRs live, and squash-merges can race your last pushes** — announce green, prefer waiting; after a race, branch from the merged main and cherry-pick, never re-push the stale branch (2026-08-16).
- **After an `app/` merge, see the live site start** — a green deploy says nginx answers, not that the bundle runs. Once `deploy-app` is done, run `npm --prefix app run boot-smoke -- --base https://kurrentschrift.ink` from the merged main and report the result; the CI job "App image" runs the same script before the merge (`/open-pr` §4).
- **Restarting a mandated branch after its squash-merge** needs the content-neutral merge recipe when force-push is blocked — `git add -A` during an unresolved merge once committed conflict markers (2026-08-21).
- **Delegated agents and workflows run on Opus by default** — escalate to Fable only for genuine Weichenstellungen, drop to Sonnet for mechanical grinding; a delegate decides routine matters itself and returns scope changes, contradictions and frozen-ruler questions as findings (author directive, 2026-08-11, refined 2026-08-16). A worktree agent's `git` stays in its own worktree — the shared checkout is left on the branch it was found on.
- **Solver measurement runs must pin BLAS threads** (`OPENBLAS_NUM_THREADS`/`OMP_NUM_THREADS`) — the chain solve is not bit-reproducible across thread environments, so comparisons hold only within one pinned setting (2026-08-16; executable form in `/verify-trace`).
- **No AI-development disclosure on the public site** (author directive): legal/about pages carry no „KI-gestützt entwickelt" notices; strip AI credits inherited from anyplot templates.
- **Legibility over period authenticity in UI** (author Leitsatz): no broken type in navigation, headlines or body copy; historic letterforms appear only as clearly marked specimens.

## Tasks: Todoist and issues

Author directive, 2026-12-24. Interactive sessions with Todoist access only; without it, name the step at the top of the summary instead.

- **The Todoist project Kurrentschrift.ink is the author's private task list.** Issues, PRs, commits and docs describe the change; they never quote or link a task.
- **One task is one result.** English title of at most 60 characters that is clear without its parent; the description says what the problem is, when it is done, and links the PR, issue or file. Domain terms stay German.
- **Exactly one label says whose turn it is**, and it changes when the turn changes: `claude` (start without asking), `decide` (one question to the author, options and recommendation first), `owner` (needs the author's hands), `waiting` (the description's first line says for what). The only extra label is `issue`. Invent no labels, sections or parents.
- **Search before adding, read before changing.** A new task goes under the existing parent that fits; if none clearly does, leave parent and section out. An update replaces the whole label list, so send all of it; never send an unchanged project, section or parent ID, which counts as a move. A date means „not before".
- **PR open:** comment its link, make „Waiting for: merge of #N" the first line of the description and switch to `waiting`; the merge gets no second task. **Merged, and what the description calls done is true:** complete that one task. If a second PR or a live check is still owed, say so in the first line and set the label of whoever acts next. A session that finds a `waiting` task whose PR has merged does the same.
- **Never** complete a parent (it takes its subtasks along), delete a task, or change the author's dates or priorities.
- **An issue is the exception:** only for work that may be public, that a PR here closes, and that spans several PRs, waits for upstream, or serves an automation or outsiders. Security, accounts, costs and author decisions stay in Todoist.
- **Every open issue has a pointer task**, an outsider's too; whoever opens it, or first meets one without, creates it: the linked issue number in the title, the label `issue` beside the turn label, no copied text. Issue closed: complete the pointer. Issues that a workflow opens and closes itself get none.
- **Work for the sibling repo anyplot ships in the same round** (guardrail above). What cannot becomes its own self-contained task in the Todoist project Anyplot.ai, with `Template: <PR link>` as the first line of the description. The two tasks are not kept in sync.

## Code standards

Mirrored with `.github/copilot-instructions.md` § "Code Standards", which carries the long form.

- **Python:** type hints on every function; imports stdlib → third-party → local; comments explain WHY, never WHAT (identifiers carry that); ruff is the formatter and CI-gates both `check` and `format --check`.
- **TypeScript/React:** types over interfaces; shared constants live in `app/src/domain/glyphs.ts` (there is no `app/src/constants.ts`); **no state-management framework** — Context + local state are sufficient, so don't introduce Redux or Zustand.
- **Tests:** flat `tests/test_<module>.py`, named after the module. Prefer a pure core extracted from DB/async wrappers — those are the cheap, high-value tests; DB/HTTP-only lines are covered by the API sweep instead. **No test opens a connection:** `tests/production_guard.py` blanks what names the shared database or the live API and refuses every connection the test process opens — use the `api` fixture or a fake client.
- **Codecov is a reviewer, not a hard gate:** uncovered NEW logic a unit test can reach cheaply gets a test in the same PR; lines only a live DB/HTTP flow exercises don't.
- **A `core/` PR that changes extraction, composition or rendering quotes before/after bench numbers** in its body. Standing invariants: benches never touch the DB, rulers and fixture roots stay frozen during a run, unauthored templates are reported not averaged in, an override run is its own number and never the headline, and the cross-hand Abb.-22 set (`--set abb22`) is NEVER part of a same-hand headline.
- **Never merge a PR yourself.** Open it, get it green and review-clean; merging is the author's call (he merges live). Merge only on an explicit request in the same session.
- **Never silently diverge from a settled doc.** A decision that contradicts one is written down — a `docs/proposals/` entry or an explicit `docs/concepts/` update — in the same PR.

## Language conventions (strict)

From `docs/reference/sprachregelung.md`:

- **Code — docstrings and comments: English, no exceptions.** Including commit messages and PR descriptions. **Identifiers are English too, with ONE carve-out: a German Fachbegriff that has no established English term MAY be the identifier** (`sprachregelung.md` §5, author decision 2026-09-20) — `class Befund`, `class Tintentreue`, `core/laufform.py`.
- **README + GitHub description: English** (audience includes English-speaking genealogy).
- **Internal docs under `docs/`: German.** This is deliberate — the domain is German. Two documented exceptions (`sprachregelung.md` §1): `docs/contributing.md` is English, and notes under `docs/research/` may be.
- **Website v1: German;** English follows (Vision Leitprinzip „Zweisprachig").
- **English artifacts follow the Google developer documentation style guide as a FALLBACK** (`sprachregelung.md` §4, owner decision 2026-08-18): it answers style questions the repo has no rule for; named house rules win (ISO dates, spaced dashes, narrative rationale style, untranslated German domain terms). Forward-only — never restyle-sweep existing text.

The test is one question (`sprachregelung.md` §5): *is there an established English term a reader of this domain would recognise?* If yes, the identifier is English and the German term goes in one explanatory comment — `width_profile  # Schwellzug: pressure-driven stroke-width modulation`, `slant_deg` for Schräglage. If no, the German word stays: `verdict` is a worse translation of „Befund" than the word itself. Today that is Befund, Tintentreue and Laufform, and nothing else; the exception is per TERM, never per module, so the other German names beside them (`deckung` = coverage, `kringel` = loop, `rang` = rank …) are legacy the forward-only rule simply never swept (§5.3), not precedent. The carve-out is for identifiers only — schema keys stay English, and it is forward-only, never a renaming sweep in either direction.

Characters themselves are *data, not code* — schema keys stay English, but values are the actual glyphs: `{"glyph": "ſt", "variant": 0}`.

## The core architectural commitment

**Analysis-by-synthesis with a ductus prior.** The image supplies geometry + ink width; the canonical ductus template supplies stroke order and crossing resolution. A canonical template's key is `(style, glyph, variant)` — `style` is the Grundvorlage/script family (Kurrent · Sütterlin · Offenbacher; `templates.style_id`), the rest is the library unit within a style, not just glyph. Since the R2 position removal (`docs/proposals/schreibsystem-redesign.md`, migration `0017`) glyph_keys are bare base keys (`a`, `longs`, `ch`) — ONE authored form per glyph, no initial/medial/final triplication; the word position is assigned per slot by `core/shaping.py` as RENDER context only (Anstrich/Auslauf, long-vs-round s choice). Allographs (e.g. long ſ = `longs` vs. round s = `s`) are *separate glyphs* with separate ductus, not one glyph with variants. Positionally-sanctioned form variants (the "A = A" on teaching charts) are separate templates (`variant`), not parameter deviations — the positional connection strokes are *generated* from `entry`/`exit` tangents.

The closed ligature set (`ch`, `ck`, `tz`, `ſt`, `qu`, `ß` — plus `St`, the one CASED cluster: the 1922 plate writes capital S into t without a lift) are first-class library entries, not exit→entry chains. Enumerate, don't generate. Arbitrary letter pairs *are* generated from `exit`/`entry` tangents + coupling height — that's the whole point of avoiding a bigram explosion.

When in doubt about what's a glyph vs. a variant vs. a deviation, re-read `docs/concepts/architektur.md` §3 and §4.

## Data & licensing (this repo is unusual here)

Code is MIT. **Data is not covered by the code license** — each source carries its own. The `/data` tree lives outside `/core`, `/api`, `/app` precisely to keep this boundary visible.

Three commit classes, kept strictly separate (see `docs/reference/datenablage.md` §1):

1. **Committable:** `/data/sources/` (public-domain only, e.g. Loth 1866 SVG) and `/data/samples/own-hand/` (author's own copyright). Each gets a `SOURCE.md` with permalink, license, attribution, retrieval date. Exception (owner decision 2026-08-22): the own-hand STRIP SCANS stay gitignored despite the owner's copyright — they are part of the reserved dataset, backed up to the private archive; only `SOURCE.md` + `README.md` are committed (`docs/proposals/eigenhand-erfassung.md` §8).
2. **Gitignored:** `/data/corpora/` — only `SOURCE.md` + `fetch_*.py` are committed, never the data files. Pin DOI versions.
3. **Mixed:** `/data/derived/from-cc-by/` is committable; `/data/derived/from-nc-sa/` is gitignored (NC-SA collides with MIT).

Hard rules:

- **Süß' Lehrbuch and similar copyrighted works never enter the repo** — not as scans, not as redrawn glyphs, not as derived images. Bibliographic reference in prose is fine.
- A scan is not automatically free under German law (§72 UrhG). Prefer in order: own hand → explicit PD/CC0 → own photo of a PD original.
- "Script-downloaded" ≠ "license-free." The license of the bytes follows the bytes, not the fetch mechanism.
- **Copyleft word lists are server data, never repo content** (author's decision 2026-08-30): the GPL German dictionary (`data/corpora/igerman98`) lives only in the shared DB (`lesart_forms`, loaded by `tools.lesarten.sync`); `GET /lesarten?text=` answers a handful of words per request, never the list — no bytes in the repo, the image or the bundle (`docs/reference/quellen-und-rechte.md` §5).
- **The LEARNED dataset stays out of the repo (open-core moat).** The authored ductus templates, Laufformen and occurrence statistics — the DB contents — are reserved outside the MIT grant (README "License"). Technically enforced: bench fixtures stay gitignored, harvest artefacts are never committed, and every API read that carries that data is admin-gated; the public `/write` payloads are deliberate product surface under the README reservation + crawler policy. A public dataset only ever happens as a deliberate Ziel-7 release (architektur.md §17). See quellen-und-rechte.md §5 „Open-Core-Absicherung".
- Variant 0 (`v0-loth-1866`) is the canonical geometry baseline for first tests. The ductus prior is *the author's own contribution layered over* this PD geometry — Loth supplies shapes, not stroke order.

Before any data commit: *is this my expression or the expression of a protected source?* If unclear, link to the original rather than committing it.

## MVP gates

Four gates in `docs/concepts/architektur.md` §8 — stability, allograph separation, word rendering, slim animation. All four required for the kernel to count as validated; the wording and the thresholds live in §8, not here.

## Test words

`lesen` (medial ſ, repeated e, ascender, u/n confusable final n) + `das` (final s) is the §9 Pflicht-Anker pair for the MVP. See `docs/concepts/architektur.md` §9 for the full MVP word set (incl. `denen` as the generalisation target).

## Two channels, kept separate

- **Width = pressure (Schwellzug):** from `skeletonize` + `distance_transform_edt`, measured on the mask, independent of darkness. Robust to fading.
- **Darkness = ink quantity:** separate grayscale channel; carries the dip-pen refill trace. For authentic rendering, not for geometry.

Binarization is the trap: too aggressive and a faded thick downstroke disappears, the skeleton breaks, and it gets misread as a hairline. Adaptive binarization + keep the intensity channel alongside.
