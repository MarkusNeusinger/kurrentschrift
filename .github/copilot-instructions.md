# Copilot Instructions

This file provides guidance to GitHub Copilot (and any other AI agent that
reads `.github/copilot-instructions.md`) when working in this repository.

A companion guide `CLAUDE.md` at the repo root contains the same domain
information targeted at Claude Code. **Both files MUST stay in sync** — if
you change one, check the other; `tests/test_agent_instructions.py` pins
that the rules mirrored between them stay present on both sides, and that
every path and `§N` reference they cite actually resolves.

What is mirrored: the working guardrails, the repository map, the
read-these list, the data-and-licensing rules, and the core architectural
commitment. What stays one-sided: Claude-specific mechanics (delegation,
recovery recipes) on that side, and Copilot-specific context
(task suitability, the descriptive stack/deploy sections) on this one.

Both say where things live and which rules bind; what is *true* about a
subsystem lives in the German design docs under `docs/` (start at
`docs/index.md`). Prefer a pointer to a list — a list of file or table
names rots with every PR, a pointer does not.

---

## Important Rules

- **Language conventions (strict)** — from
  `docs/reference/sprachregelung.md`:
  - **Code — docstrings and comments: English, no exceptions.**
    Including commit messages and PR descriptions.
  - **Code — identifiers: English, with ONE carve-out.** A German
    Fachbegriff that has **no established English term** MAY be the
    identifier (`sprachregelung.md` §5, author decision 2026-09-20):
    `class Befund`, `class Tintentreue`, `core/laufform.py`. The long
    form, with the test and examples on both sides, is under "Code
    Standards → Naming and language" below. **Do not report a German
    identifier of that kind as a violation.**
  - **README + GitHub description: English** (audience includes English-
    speaking genealogy).
  - **Internal docs under `docs/`: German.** Deliberate — the domain is
    German. Two documented exceptions (`sprachregelung.md` §1):
    `docs/contributing.md` is English, and notes under `docs/research/`
    may be.
  - **Website v1: German;** English follows (Vision Leitprinzip
    „Zweisprachig").
  - **English artifacts follow the Google developer documentation style
    guide as a FALLBACK** (`sprachregelung.md` §4, owner decision
    2026-08-18): it answers style questions the repo has no rule for;
    named house rules win (ISO dates, spaced dashes, narrative
    rationale style, untranslated German domain terms). Forward-only —
    never restyle-sweep existing text.
  - German technical terms that DO have an established English term get
    an English identifier and one explanatory comment, e.g.
    `width_profile  # Schwellzug: pressure-driven stroke-width modulation`.
  - Characters themselves are **data, not code** — schema keys stay
    English, but values are the actual glyphs:
    `{"glyph": "ſt", "variant": 0}`.
- **Do not re-litigate settled decisions.** The design docs under
  `docs/concepts/` have explicit *verworfen* (rejected) sections; do not
  propose alternatives those sections already considered and ruled out
  (OpenType fonts, blind skeleton tracing, bigram databases, SVG stroke-
  animation libraries for Schwellzug, AGPL, etc.).
- **Data is not covered by the code license.** See "Data & licensing"
  below — this is the single most error-prone area for an AI agent.

---

## Working Guardrails

These operational rules mirror `CLAUDE.md`'s guardrails and apply to any
agent working in this repo. They are spelled out in full here on purpose:
Copilot Code Review reads this file and does not follow links, so everything
a reviewer needs stays physically in it. `CLAUDE.md` states the same rules as
one-liners and keeps the incident histories in `.claude/guardrails.md`; that
file is commentary, never a rule of its own.

- **Never commit on `main`.** Branch first, even for a quick
  "commit and push". `main` is protected; land changes via a PR.
- **A PR that finishes an issue closes it** — `Fixes #N` (or `Closes #N`)
  on its own line in the PR body (author directive, 2026-08-16). A bare
  mention closes nothing, and the author merges live: without the keyword
  the issue is left open behind the merge.
- **Carry a good solution straight to the sibling repo** (author
  directive, 2026-09-01): kurrentschrift and the sibling repo anyplot
  share stack, deploy pattern and cloud account, so any asymmetry is a
  defect that gets noticed once and then rots in the weaker repo.
  Transfer in the same round, one PR per repo, each following its own
  conventions (here a `changelog.d/` fragment, there a bullet under
  `[Unreleased]`). It holds in both directions.
- **Use an asymmetric finding, don't discard it** (author directive,
  2026-08-26): the more lopsided better:worse is (chain v5: 32 words
  better, 2 worse), the more the loser is a decomposition task rather
  than a rejection. Decompose the losers into classes first, pre-register
  a rescue path per class, and treat partial adoption as legitimate; the
  gates stay immovable — they say "not like this", not "not at all".
  Before the FIRST comparison, verify base and arm are the same stack but
  for the one registered knob, and get a second opinion before booking
  any asymmetric result as a negative.
- **The author authors in the PROD admin, so admin-UI reports are against
  `origin/main`** — which can be AHEAD of the working branch (2026-07-25).
  Before diagnosing one, compare `main..origin/main`, and check whether
  the report is simply a stale long-lived tab (the SPA keeps its old
  bundle until a reload). Cut the fix branch from `origin/main`, and
  never unlock or modify authored glyphs for testing.
- **Every PR adds a changelog fragment** — `changelog.d/<slug>.md` in the
  CHANGELOG's own format (`### Category` over bold-titled English bullets
  like the existing entries; `changelog.d/README.md`), NEVER a new bullet in
  `CHANGELOG.md` itself: that shared spot is where every sibling merge
  used to conflict, and since 2026-08-30 the CI job „Changelog (fragment)"
  refuses both a PR without a fragment and a bullet ADDED to
  `[Unreleased]` directly (a bullet is identified by its bold title, so
  correcting the wording of one already there passes) —
  `uv run python -m tools.changelog check --base origin/main` is the same
  gate locally. A fragment leaves the PR reference out or fills the number
  in; a bare `(#NNN)` placeholder is refused. Data-only commits (chart sources, authored templates) are
  exempt; their provenance lives in `SOURCE.md`; a PR with truly nothing
  to tell gets the `skip-changelog` label, and Dependabot's PRs skip the
  job by author. The release is one command,
  `uv run python -m tools.changelog release X.Y.Z --title "…"` (folds the
  fragments newest-first under the new heading, bumps
  `pyproject.toml`/`uv.lock`/`CITATION.cff`, deletes the fragments).
  A GitHub release is that section condensed, never copied (owner rule,
  2026-08-28): same headings, one bullet per NOTABLE entry (chores,
  dependency bumps and small fixes are left out; no fixed count), at most
  two lines each — bold title, one clause, PR reference — under an intro
  line (merge count, PR range, link to the file) and over a compare link;
  the full text stays in the CHANGELOG, whose header holds the cut
  procedure.
- **New terms coined by a PR get a glossary entry in the same PR.** Any
  new Fachbegriff, metric, named failure mode or repo idiom (`gen_chamfer`,
  „Cusp-Connector“, „like-for-like Gate“) is added to
  `docs/reference/glossar.md` — themed section plus the alphabetical
  Schnellindex — so the vocabulary never outruns the place people look it
  up. Purely internal identifiers with no story stay out; the glossary is
  for terms a human meets in prose, an issue or the UI.
- **Prod-touching actions need explicit confirmation first.** Cloud SQL
  DDL/queries, Secret Manager access, and Cloudflare Access policy changes
  are not routine — name the exact action, resource, and any secret id,
  and ask before acting.
- **Never echo secret values** into logs, comments, or commits — verify by
  exit code or metadata instead.
- **Archive snapshots: create freely, never destroy** (`tools/dbsnapshot`,
  owner directive 2026-08-08). The archive holds the only copy of what no
  recomputation brings back — `bboxes` and `templates.raw_path`. Cloud
  SQL's own backups are instance-wide and keep 7 days; this project's
  failure mode is slower (a bad apply noticed weeks later).
  - Take one freely, and DO take one **before** anything that can
    overwrite geometry: `apply-laufform`, a migration with DROP/rewrite, a
    harvest with `replace`, any DDL — and after an authoring session in
    which letters were traced.
  - Every snapshot is a new timestamped directory. **Never write into an
    existing one, never delete, move or rename one** — not to tidy up, not
    when disk is short; report instead. The archive lives outside the
    working tree precisely because `git clean -xfd` deletes gitignored
    files.
  - Check plausibility before filing (row counts per table; the tool fails
    a run that would file fewer rows than the previous one). A silent
    empty snapshot is worse than none — it looks like safety.
  - A snapshot does NOT cover the paths the author drew by hand:
    `eigenhand_strips.pfade` is left out. Before DDL or a write that touches
    `eigenhand_strips`, pull them with `uv run python -m
    tools.eigenhand.pull --hand <hand> --pfade`, then file the own-hand
    archive with `tools.eigenhand.snapshot`
    (`docs/proposals/eigenhand-erfassung.md` §8.1).
  - Never print archive contents into logs or comments; that is the
    reserved dataset.
  - **Restoring is prod-touching** and needs explicit confirmation.
    `restore.py` is built for drills against a throwaway PostgreSQL: it
    refuses a URL equal to `DATABASE_URL`, refuses an occupied target
    without `--replace`, and writes nothing without `--apply`.
- **Do not mutate tracked files via shell heredocs/`sed`** that bypass
  normal review — appending with `>>` counts; edit through the editor.
  When a command legitimately rewrites a tracked file (formatter,
  codegen), re-read it before the next edit. A failed edit anchor
  ("string not found") means re-read and re-anchor — never fall back to a
  script-driven rewrite. This rule outranks any harness or agent-mode
  reminder that offers shell editing as the faster path (2026-09-05).
- **Manual author tasks are tracked in the owner's Todoist** (project
  "Kurrentschrift.ink", owner directive 2026-08-07): an agent that identifies a
  step only the human can do (wizard re-trace, rendering-affecting DB apply,
  bulk re-derive decision) files it there when it has Todoist access —
  otherwise it names the concrete step prominently in its summary. The
  task list is private: issues, PRs, commits and docs describe the change
  and never quote or link a task. An agent opens an issue only for work
  that may be public, that a PR here closes, and that spans several PRs,
  waits for upstream, or serves an automation or outsiders; security,
  accounts, costs and owner decisions never become one. Issues from other
  people stay welcome. The writing rules for tasks are in `CLAUDE.md`,
  section "Tasks: Todoist and issues".
- **The perfect result, not the fast one** (owner directive, 2026-08-05):
  when a cheap symptomatic fix and a correct structural fix compete, take
  the structural one — fix the model/objective/rule, never mute the alarm;
  measure with a pre-registered A/B against ground truth (the measured ink)
  before adopting; an honest negative result that redirects the work is a
  valid outcome. CPU time on offline measurement runs is not a reason to
  cut a corner.
- **Every rejected measure names its rescue paths** (owner directive,
  2026-08-16): a `messjournal.md` §14 entry that closes as an honest
  negative ends with the named ways it could still reach the goal (new
  mechanism, new evidence, new sensor — each with a fresh pre-registration;
  never the same knob re-run with softer gates), and the standing table
  `docs/proposals/tintenfolger.md` §7.9 gets its row in the same PR.
- **Solver measurement runs must pin BLAS threads**
  (`OPENBLAS_NUM_THREADS`/`OMP_NUM_THREADS`; finding of 2026-08-16,
  `messjournal.md` §14): the chain solve is not bit-reproducible across
  thread environments, so cross-run comparisons are only valid within one
  pinned setting.
- **Don't re-request a Copilot review after every push** (owner,
  2026-08-23; PR #406 collected ~15 requests in a day). Each request is a
  full re-read of the whole diff, and the bot then surfaces „previously
  missed" findings in files the push never touched — a one-line docstring
  fix draws a finding elsewhere, which draws another push, which draws
  another request. Request a fresh review only after a SUBSTANTIVE change
  (new behaviour, a reworked mechanism), and stop once a round yields no
  new inline comments but only carried-over suppressed items. A PR that is
  green with no open threads needs no further round.
- **After an `app/` merge, see the live site start.** A bundle that throws
  on its first line is served like a working one: HTTP 200 and an empty
  `#root`, so a green deploy says that nginx answers, not that the site runs.
  `app/scripts/boot-smoke.mjs` opens every public page in a real Chrome. The CI
  job "App image" runs it against the built image; once `deploy-app` is done,
  whoever follows the merge runs
  `npm --prefix app run boot-smoke -- --base https://kurrentschrift.ink`
  from the merged main and reports the result.
- **No AI-development disclosure on the public site** (owner directive):
  legal/about pages carry no „KI-gestützt entwickelt" notices; strip AI
  credits inherited from anyplot templates.
- **Legibility over period authenticity in UI** (owner Leitsatz): no broken
  type in navigation, headlines or body copy; historic letterforms appear
  only as clearly marked specimens.
- **Verified skills under `.claude/skills/`** carry each gate step by step.
  Copilot cloud agent and Copilot code review can load project skills from
  that directory; where a skill is not loaded, the same gate applies
  manually (see "GitHub Workflow" → "Verification before a PR").

---

## Task Suitability

**Good tasks for Copilot in this repo:**

- Frontend feature work that follows the existing `/app/` patterns
  (drag-on-canvas, stylus capture, diagnostic panels).
- New FastAPI routes that mirror the shape of the existing routers —
  every module under `api/routers/` is one (list the directory rather
  than trusting a list written here).
- Adding numpy/scipy/scikit-image pipeline steps inside `core/`.
- Writing/improving unit tests under `tests/` (a pytest suite already
  exists — mirror the existing flat `tests/test_<module>.py` layout).
- Refactors within established patterns.
- Updating documentation under `docs/` (mind the German/English split).
- Fixing ruff / TypeScript / ESLint findings.

**Tasks requiring human review:**

- Schema migrations in `alembic/versions/` (touch the Postgres source of
  truth — author them and verify them against a throwaway Postgres; only
  the deploy's `kurrentschrift-migrate` job applies them to the shared DB).
- Changes to the ductus prior or analysis-by-synthesis core logic
  (`core/template.py`, `core/pipeline.py`) — that's the research kernel
  (§7).
- Anything touching `/data/` — licensing implications.
- Authentication and admin-route configuration.
- Pricing/quota logic for the HTR free-tier (§13).

**How to iterate:**

- Before acting on a `work_items` task (the admin's Auftragskorb): read
  `docs/proposals/optimierungs-werkbank.md` — its stage/role doctrine is
  binding (triage the pipeline stage first; rule-fix before override;
  manual input only where it creates ground truth). §5 is a protocol the
  API enforces: reproduce the complaint and PATCH `status: ack` with your
  own restatement (`understanding` + `reproduced`) before changing
  anything, then close with `stage` + `resolution` — an incomplete close
  returns 422. The queue is source-free: `GET /work-items?status=open`.
- Use `@copilot` in PR comments with specific, actionable feedback.
- Reference doc sections by number (e.g. „architektur.md §3") rather than
  copying prose — the docs are the source of truth.
- Link to relevant `docs/reference/*.md` files for technical specs.

---

## Project Overview

**kurrentschrift** is a modern toolkit for the German Kurrent script
(pre-1900 normed handwriting): one web app at
[kurrentschrift.ink](https://kurrentschrift.ink) pursuing seven goals in
three pillars —

- **Writing** — onboarding (history in two sentences, alphabet table,
  reading and writing rules) · content-aware practice sheets (configurable
  lineature ratios, arbitrary input text, printable PDFs) · animated letter
  tables with stroke order and pressure build-up (true Schwellzug).
- **Reading** — modern text rendered in a trained Kurrent hand · reading
  help for historical texts via HTR (Transkribus default, TrOCR fallback),
  extended by the **Lese-Lupe**: click a confusing letter, get a structured
  explanation referencing orthography rules.
- **Research** — style analysis (slant, swell, transition angles, per-glyph
  cluster spread) with three follow-on paths (optimise, new-style-as-basis,
  hand comparison) · open data as a citable Zenodo release.

Bilingual DE/EN is a cross-cutting guiding principle (German first; English
follows). The full vision is in `docs/concepts/vision.md` (seven goals,
three pillars), the settled architecture in
`docs/concepts/architektur.md` (§1–§17). **Read those two before
substantive work.**

### The core architectural commitment

**Analysis-by-synthesis with a ductus prior.** The image supplies geometry
+ ink width; the canonical ductus template supplies stroke order and
crossing resolution. A canonical template's key is `(style, glyph,
variant)` — `style` is the Grundvorlage/script family (Kurrent ·
Sütterlin · Offenbacher), the rest is the library unit within a style, not
just glyph. Since the R2 position removal
(`docs/proposals/schreibsystem-redesign.md`,
migration 0017) glyph_keys are bare base keys (`a`, `longs`, `ch`) — ONE
authored form per glyph, no initial/medial/final triplication; the word
position is per-slot RENDER context from `core/shaping.py` (Anstrich/
Auslauf, long-vs-round s). Allographs (long ſ = `longs` vs. round s = `s`)
are *separate glyphs* with separate ductus, not one glyph with variants.
Positionally-sanctioned form variants (the "A = A" on teaching charts) are
separate templates (`variant`), not parameter deviations; positional
connection strokes are *generated* from `entry`/`exit` tangents.

The closed ligature set (`ch`, `ck`, `tz`, `ſt`, `qu`, `ß` — plus `St`,
the one CASED cluster: the 1922 plate writes capital S into t without a
lift) are first-
class library entries, not exit→entry chains. Enumerate, don't generate.
Arbitrary letter pairs *are* generated from `exit`/`entry` tangents +
coupling height — that's the whole point of avoiding a bigram explosion.

When in doubt about what's a glyph vs. a variant vs. a deviation, re-read
`docs/concepts/architektur.md` §3 and §4.

---

## Repository Layout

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
  passes the migrations gate locally before the shared DB sees it. What each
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

Beside those: `tests/` (the flat CI pytest suite, see "Testing Standards"),
`docs/` (the German design docs — the layer taxonomy concepts · reference ·
schriftkunde · proposals · research · notes is explained at the top of
`docs/index.md`), and `.github/` (this file + the CI workflows).

---

## Development Setup

Two steps (see `.claude/commands/start.md` for the slash command):

```bash
# Backend on :8000
uv run uvicorn api.main:app --reload --port 8000

# Frontend on :3000 with /api proxy to :8000
# (--no-audit --no-fund: the audit step turns 13 s into ~8 min)
cd app && npm install --no-audit --no-fund && npm run dev
```

**Do not run `alembic upgrade head` as a setup step.** There is no local
DB — that URL is the shared Cloud SQL instance prod reads, and
`alembic/env.py` loads the checkout's `.env`, so the bare command runs DDL
against production. Schema changes ride the `kurrentschrift-migrate`
Cloud Run job of the deploy pipeline; a revision is verified locally
against a throwaway Postgres first (the migrations gate).

**`.env` is read only from the checkout root.** Every reader names
`<root>/.env` and none walks up the directory tree (pinned by
`tests/test_dotenv_path.py`, as in anyplot #12105): a bare `load_dotenv()`
used to carry a git worktree without its own `.env` into the main
checkout's, and so into the shared database. Such a worktree now has no
database; working against the shared DB from there is a deliberate
`export DATABASE_URL=…`, never a default.

Python package manager: **uv**. Frontend: **npm** (note: anyplot uses
yarn, kurrentschrift uses npm — `package-lock.json` is checked in).

Admin writes locally need `ADMIN_TOKEN` for the API + a matching
`VITE_ADMIN_TOKEN` in `app/.env` so the SPA sends `X-Admin-Token` (without
it, local saves return 401). Against the DEPLOYED API the header works
ONLY via `https://api.kurrentschrift.ink` (the apex `/api/*` 302s at the
Cloudflare Access edge before the header reaches Cloud Run); never create a
secret version with `echo` (the trailing newline no header can carry made
the gate reject every value for two months). Cloud sessions have no `.env`
and no Cloud SQL egress — the deployed API is the only admin path there;
the gitignored wordbench fixture roots rebuild over HTTPS via
`uv run python -m tools.wordbench.fetch_fixtures --set all --verify` —
run `uv sync --all-extras` first: the verify path imports matplotlib from
the `viz` extra and fails with `ModuleNotFoundError` on a fresh cloud venv
without it (details: `docs/reference/frontend-stack.md` and
`docs/reference/werkzeuge.md`).

`http://localhost:3000/admin` opens the author's own written words;
`/admin/vorlage` is the Vorlage picker with its three views. UI labels are German per DIN/Süß lineature
(Grundlinie · Mittellinie · Oberlinie · Unterlinie; zones Oberlänge ·
Mittellänge · Unterlänge).

---

## Code Standards

### Naming and language

**Author decision, 2026-09-20** (`docs/reference/sprachregelung.md` §5).
Docstrings and comments are English, always — no exception, in any module.
Identifiers are English too, with one carve-out: **a German Fachbegriff
that has no established English term may be the identifier** — class,
function, field, constant or module.

The test is one question: *is there an established English term a reader
of this domain would recognise?*

**Yes → the identifier is English**, and the German term goes into one
explanatory comment. This is unchanged:

| Fachbegriff | Identifier | Where |
|---|---|---|
| Schwellzug | `stroke_width`, `width_profile_tv` | `core/compose.py`, `core/quality.py` |
| Schräglage | `slant_deg` | `core/database/models.py` |
| Fehlerschicht | `apiErrorText` | `app/src/sections/admin/shell/apiErrorText.ts` |

**No → the German word stays.** A translation invented for the occasion is
worse than the word itself, and it would make the code and the docs name
the same thing differently. The list is **short, and meant to stay short**:
a term qualifies only when it is a headword in `docs/reference/glossar.md`,
carries no English gloss there, and a reader of this domain would not
recognise it under an English name.

| Fachbegriff | Identifier | Where |
|---|---|---|
| Befund | the module itself, `class Befund`, `def befund`, `befunde_of_strip`, `befund_index`, `BEFUND_FORMAT` | `core/eigenhand/befund.py` |
| Tintentreue | the module itself, `class Tintentreue`, `def tintentreue`, `TINTENTREUE_FORMAT` | `core/eigenhand/tintentreue.py` |
| Laufform | the module itself, `LAUFFORM_VARIANT`, `LAUFFORM_END_WINDOW`, `laufform_by_key` | `core/laufform.py`, `core/compose.py`, `core/aggregate.py` |

`verdict` is a worse translation of „Befund" than the word itself: a
Befund is the measured sheet plus the ONE reason and the suggestion, not a
verdict — the tick on the paper stays the status.

**The other German names in those same modules are legacy, not
precedent.** They DO have ordinary English equivalents, and the repo
mostly names them itself: `deckung` is coverage (the glossary's own
headword is **Deckung** *(coverage)*), `duktus` is ductus (which the rest
of `core/` writes that way), `kringel` is a loop (the same module has
`_loops`, `loop_expectation`, `LOOP_*`), `unstetigkeit` is discontinuity
(`core/continuity.py` is the English name for that very quantity), and
`vorschlag`/`grund`/`guete`/`lesbarkeit`/`rang`/`VORSCHLAEGE`/`GRUND_*`,
`class Schwellen`/`schwellen_of`, `class Kastenzaehler`/`def zaehler`,
`sensoren_of`, `STUFEN`, `SENSOR_*` are suggestion, reason, quality,
legibility, rank, thresholds, a box counter, sensors and levels. They stay
only because the language rule is **forward-only and never restyle-swept**
(`sprachregelung.md` §4, §5.3) — not because they are untranslatable.
Please do not report them; equally, do not read them as licence for the
next one. A NEW field, function, constant or module asks the question
again, and an established English term wins.

This **replaces** the older reading "English identifier + explanatory
comment" for the three terms above, which is why those modules look the way
they do. Do not report them, or a new term that passes the same test, as a
language violation. **The carve-out is for identifiers only** — schema
**keys** in stored payloads stay English (`KEY_SPRUENGE = "jumps"`); the
**values** of the `GRUND_*` constants are German display strings
(`GRUND_NICHTS = "nichts fällt auf"`), which is the data case, not an
identifier; the exception is **per term, never per module**, so a module
named after a §5.2 Fachbegriff inherits nothing for its other names; a
German identifier without a glossary entry is not covered — that term gets
its entry in the same PR; and the decision is forward-only, never a
renaming sweep in either direction.

### Python Style

- **Linter/Formatter**: Ruff — configured in `pyproject.toml` and CI-gated
  (`ruff check` + `ruff format --check` run on every PR).
- **Type hints**: required for all functions.
- **Docstrings**: explanatory line for non-obvious functions; identifiers
  carry most of the meaning.
- **Import order**: standard library → third-party → local.
- **No comments narrating WHAT**; well-named identifiers do that. Comments
  explain WHY when it's non-obvious (invariant, workaround, surprising
  behavior).

### TypeScript / React Style

- React 19 functional components with hooks.
- MUI 9 + Emotion for styling.
- Types over interfaces by default.
- `app/src/domain/glyphs.ts` is the canonical place for shared constants
  (the `Position` type, `POSITIONS`, the `LETTERS` registry and the
  `KNOWN_GLYPHS` list). There is no `app/src/constants.ts`.
- Do not introduce a state-management framework (Redux/Zustand) — Context
  + local state are sufficient for our use cases.

### Database Schema (Postgres + SQLAlchemy async)

The tables are the `__tablename__` declarations in
`core/database/models.py` — read them there rather than from a list here,
which rots with every migration. What each one holds and why:
`docs/concepts/architektur.md` §3 + §12 (canonical templates vs.
per-occurrence instances vs. per-hand aggregates),
`docs/proposals/handmodell-stufenplan.md` (the H1/H2 statistics layers),
`docs/proposals/optimierungs-werkbank.md` §5 (the `work_items` Auftragskorb
and its enforced `stage`/`resolution` protocol),
`docs/reference/quiz-wortbank.md` (the reading-quiz word bank) — and
`docs/reference/glossar.md` for a single term.

Binding when you touch the schema:

- `styles` is the Grundvorlage/script family (Kurrent · Sütterlin ·
  Offenbacher); it carries `width_resolver` (§5) + lineature defaults. The
  resolver is applied at RENDER time by
  `core/widths.py::resolve_half_widths` (`pressure` = measured Schwellzug,
  `constant` = Sütterlin Gleichzug, `broad_nib` = widths regenerated from
  the `BroadNib` model; see `docs/concepts/federmodelle.md`); stored
  `half_widths` always stay the measurement.
- `templates` carry **two** unique constraints since migration `0017`:
  `(style_id, glyph, variant)` (the library tuple, architektur.md §3)
  **and** `(style_id, glyph_key, variant)` — every read keys on
  `glyph_key`, so it is identifying too. The API's 409 backstops are UX on
  top of the DB constraints, not the only defense.
- JSONB columns hold the structured payloads (anchors, half widths, mask
  strokes, measurements); aggregate statistics are computed in SQL.
- Every schema change ships as a new Alembic revision and is verified
  against a throwaway Postgres before the shared Cloud SQL DB sees it.

### Testing Standards

- A pytest suite already exists under `tests/` (flat layout —
  `tests/test_<module>.py`, e.g. `tests/test_tri_script.py`,
  plus `conftest.py` and `tests/fixtures/`). It runs in CI on every PR.
- Add new tests in the same flat layout; name a module's tests after the
  module.
- Prefer pure, deterministic core logic (extract a pure core from
  DB/async wrappers where needed) — those are the cheap, high-value
  tests. DB/HTTP-only lines are covered by the API verification sweep.
- **No test opens a connection.** `tests/production_guard.py` blanks every
  variable that names the shared database or the live API, so a `.env` does
  not reach the suite, and refuses every connection the test process opens,
  loopback included. A child process has the blanked variables only. Use the
  `api` fixture (in-memory database) or a fake client; a new secret or a new
  API-base variable is added to the guard.
- Use pytest fixtures; the compose golden fixture
  (`tests/fixtures/compose_golden.json.gz`) pins `core/compose.py` output.
- Frontend unit tests run via **Vitest** (`npm run test` in `app/`,
  CI-gated since PR #198) and sit beside the code they test as `*.test.ts`
  or `*.test.tsx`. `app/src/domain/shaping.test.ts` pins the
  `shaping.ts` ↔ `core/shaping.py` twin against the shared fixture
  `tests/fixtures/shaping_cases.json` (the Python side asserts the same
  fixture in `tests/test_tri_script.py`).

---

## Read These Before Substantive Work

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
- `docs/proposals/optimierungs-werkbank.md` — the Werkbank direction (ONE admin page: word spine + context lenses + Auftragskorb) and the BINDING stage/role doctrine: manual input only where it creates ground truth (chart ductus in the wizard, word re-tracing where the auto-fit fails, pair overrides as last resort); everything GENERATED (Laufform, join grammar, placement) gets flagged, never hand-patched. MUST-read before working off any `work_items` Auftrag — §5 defines the AI's triage duty (chart → Laufform/fit → class rule → placement → only then override), rule-fix-before-override, the `resolution` format and the "Rückgabe an Autor" path. Since W4 that protocol is enforced by the API (restate the task and say whether it reproduced BEFORE working; diagnosed stage + resolution to close).
- `docs/proposals/tintenfolger.md` — the word-tracing campaign: the frozen reference set, routes (Tintenpfad · Kette · Lotse · InkSight · Nullprobe, display names in the glossary's „Duell-Namen"; the **Tintenpfad is the standard follower** since the author's decision A45 of 2026-09-12, the Kette stays a measurable building block), the per-method optimization plan (§7) and the standing rescue-path register (§7.9); numbers and pre-registrations live in `messjournal.md` §14
- `docs/reference/htr-integration.md` — Transkribus API + TrOCR fallback details, PAGE-XML, free-tier logic
- `docs/reference/animation-rendering.md` — stroke-dashoffset (MVP) and Canvas-2D-stroker (post-MVP) algorithms
- `docs/reference/styleanalyse.md` — per-instance/per-hand/Hinge-feature layers, heatmap layouts
- `docs/reference/qualitaetsmetrik.md` — score/bench_loss definition, frozen-reference rule, baseline history, experiment learnings incl. verworfen items (read BEFORE any bench run or metric question). Rules only: since 2026-09-04 the campaign journal §14 lives in `docs/reference/messjournal.md`. **Two metrics, one per script** (different writing instruments): §1–§4 = Kurrent/Schwellzug (`core/quality.py`, pixel/width); §5 = Sütterlin/Gleichzug naturalness (`core/quality_suetterlin.py` on `core/geometry.py` — smoothness/verticality/corner/collinearity/retrace, gated by a tolerant coverage). The bench runs ONE script per run (`--style suetterlin` default · `--style kurrent`), no combined `bench_loss`.
- `docs/reference/messjournal.md` — the campaign journal (§14, until 2026-09-04 a section of `qualitaetsmetrik.md`): dated entries with the pre-registration, measurement and verdict of the Tintenfolger/Laufform rounds. Enter through the **register table** at the head — one row per entry with date, route, type · verdict and the finding in one line — and jump to the one entry you need instead of reading the file
- `docs/reference/menschliche-bewertung.md` — the method of the blind human judgement pass over the fits (`tools/humanbench`): the six-category defect taxonomy, the instrument's construction rules each next to the failure it was added for, the pre-registered analysis plan, what is kept and what is not; read it before building or evaluating a round — the findings of a round live in `messjournal.md`, not here
- `docs/reference/write-api.md` — the public render endpoints `/write/glyphs`, `/write/glyphs/{glyph_key}` + `/write/word` (shaping → composition → payload, cache behaviour, `missing` semantics); anyone changing a `/write/*` route must update it
- `docs/reference/quiz-wortbank.md` — the reading-quiz word bank: sources, the pin+runtime distractor model, Fugen-marker rules, extension workflow
- `docs/reference/frontend-stack.md` — React+Vite+MUI build, deploy, auth, route map
- `docs/reference/crawler-richtlinie.md` — who may read the site: every crawler, Bytespider included since 2026-12-10 — search, AI retrieval/citation AND training (`ai-train=yes`, decision 2026-08-28); the open-core reservation is enforced by the API's auth gate, never by robots (`tests/test_api_public_surface.py` pins the public/reserved split of every GET route; the API host's own `robots.txt` keeps the `/write` renders out of training), `app/public/robots.txt` carries the full policy (single source of truth, same shape as anyplot's), Cloudflare AI Crawl Control is the enforcement layer; crawlers get PRERENDERED pages (the nginx `$is_bot` map is anyplot's verbatim — change both files in the same breath; `app/src/lib/seo/prerender.ts` → committed `app/prerender/`, served by the API's `/seo-proxy`, guarded daily by `bot-serving-check.yml`); read before touching `robots.txt`/`llms.txt`/`nginx.conf` or answering a crawler question
- `docs/proposals/statistik-seite.md` — the public page `/statistik`, the `/stats/*` reads and the machine-read log lines behind them. The `AI_AGENTS` table (`api/analytics.py`) is anyplot's and is repeated as `$machine_who` in `app/nginx.conf` — change all three in the same breath, no test sees the anyplot side; the BigQuery views in `api/telemetry/views/` are applied by the owner by hand, never by a deploy. Read before touching any of these
- `docs/concepts/design-system.md` — the binding build spec for the public UI: colour tokens, the 19px type ladder (variants + Playfair-600 heading rule), the PageContainer width system (760/1152/1280) + Prose ~66-char reading measure, the surface rule (identity = paper, work surfaces white), navigation/IA (three areas + hubs), component inventory. Read before any public-page styling; pairs with `style-guide.md` (rationale/history).
- `docs/schriftkunde/` — source-backed script facts (lineature, Schräglage convention 90°=upright, nib types, per-script data incl. the measured Loth-1866 slant ~50° vs. 60–70° for Kurrent um 1900)

---

## Test Words

`lesen` (medial ſ, repeated `e`, ascender, u/n confusable final `n`) +
`das` (final `s`) is the Pflicht-Anker pair for the MVP. The full MVP
word set:

```
lesen · das · den · lese · lasen · als · dann
```

Generalisation target (not written, rendered from aggregated stats):
`denen`. See `docs/concepts/architektur.md` §9.

---

## Two Channels, Kept Separate

- **Width = pressure (Schwellzug):** from `skeletonize` +
  `distance_transform_edt`, measured on the mask, independent of darkness.
  Robust to fading.
- **Darkness = ink quantity:** separate grayscale channel; carries the
  dip-pen refill trace. For authentic rendering, not for geometry.

Binarisation is the trap: too aggressive and a faded thick downstroke
disappears, the skeleton breaks, and it gets misread as a hairline.
Adaptive binarisation + keep the intensity channel alongside.

---

## Data & Licensing (this repo is unusual here)

Code is **MIT**. **Data is not covered by the code license** — each
source carries its own. The `/data` tree lives outside `/core`, `/api`,
`/app` precisely to keep this boundary visible.

Three commit classes, kept strictly separate (see
`docs/reference/datenablage.md` §1):

1. **Committable:** `/data/sources/` (public-domain only, e.g. Loth 1866
   SVG; `/data/sources/suetterlin-leitfaden-1926/` archives 22 PD-marked pages
   of the SUB-Hamburg Leitfaden full digitization — hands-gallery
   cross-hand material, never a same-hand bench reference) and
   `/data/samples/own-hand/` (author's own copyright). Each gets
   a `SOURCE.md` with permalink, license, attribution, retrieval date.
   Exception (owner decision 2026-08-22): the own-hand STRIP SCANS stay
   gitignored despite the owner's copyright — reserved dataset, backed up
   to the private archive; only `SOURCE.md` + `README.md` are committed
   (`docs/proposals/eigenhand-erfassung.md` §8).
2. **Gitignored:** `/data/corpora/` — only `SOURCE.md` + `fetch_*.py`
   are committed, never the data files. Pin DOI versions.
3. **Mixed:** `/data/derived/from-cc-by/` is committable;
   `/data/derived/from-nc-sa/` is gitignored (NC-SA collides with MIT).

Hard rules:

- **Süß' Lehrbuch and similar copyrighted works never enter the repo** —
  not as scans, not as redrawn glyphs, not as derived images. Bibliographic
  reference in prose is fine.
- A scan is not automatically free under German law (§72 UrhG). Prefer in
  order: own hand → explicit PD/CC0 → own photo of a PD original.
- "Script-downloaded" ≠ "license-free." The license of the bytes follows
  the bytes, not the fetch mechanism.
- **Copyleft word lists are server data, never repo content** (author's
  decision 2026-08-30): the GPL German dictionary
  (`data/corpora/igerman98`) lives only in the shared DB (`lesart_forms`,
  loaded by `tools.lesarten.sync`); `GET /lesarten?text=` answers a
  handful of words per request, never the list — no bytes in the repo,
  the image or the bundle (`docs/reference/quellen-und-rechte.md` §5).
- **The LEARNED dataset stays out of the repo (open-core moat).** The
  authored ductus templates, Laufformen and occurrence statistics — the DB
  contents — are reserved outside the MIT grant (README "License").
  Technically enforced: bench fixtures stay gitignored, harvest artefacts
  are never committed, every API read that carries that data is
  admin-gated; the public `/write` payloads are deliberate product surface
  under the README reservation + crawler policy. A public dataset only ever
  happens as a deliberate goal-7 release. See quellen-und-rechte.md §5.
- Variant 0 (`v0-loth-1866`) is the canonical geometry baseline for first
  tests. The ductus prior is *the author's own contribution layered over*
  this PD geometry — Loth supplies shapes, not stroke order.

Before any data commit: *is this my expression or the expression of a
protected source?* If unclear, link to the original rather than committing
it.

---

## Tech Stack (today + planned)

- **Backend:** Python 3.13+, FastAPI, SQLAlchemy async, asyncpg, Postgres,
  uv (package manager).
- **Pipeline:** numpy, scipy, scikit-image, Pillow.
- **Frontend:** React 19, TypeScript 6, Vite 8 (with SWC plugin), MUI 9,
  React Router 7, npm.
- **Planned additions (post-MVP):** `react-i18next` (DE/EN), WeasyPrint
  (PDF), a Transkribus client (on httpx, already a dependency), optionally
  TrOCR via HuggingFace Transformers for self-hosted HTR. The SEO meta tags
  need no package: `app/src/hooks/usePageMeta.ts` sets them.
- **Linting/Testing:** ruff (Python) is configured and CI-gated. The SPA
  has a flat ESLint config (`app/eslint.config.js`: JS + typescript-eslint
  recommended + react-hooks); `npm run lint`, `npm run test` (Vitest) and
  the type-check (`tsc` via `npm run build`) all run in CI.

---

## Deployment (live since May 2026)

The project runs on **Google Cloud Platform** (own GCP project, same
pattern as anyplot.ai), live since 2026-05 — authoritative spec:
`docs/reference/frontend-stack.md` §6. Two Cloud Run services in
europe-west4. Since 2026-08-30 the API runs with **min instances 1** (its
measured cold start is p50 9.4 s, not the ~3 s once assumed, and 60 % of
hours see no request at all); the app stays at 0 because it boots in
170 ms:

- `kurrentschrift-api` — FastAPI (`api/Dockerfile`); `api/cloudbuild.yaml`
  runs an Alembic migrate job (`kurrentschrift-migrate`) before rollout,
  deploys `--no-traffic`, smokes the candidate revision and only then
  promotes traffic. Serves api.kurrentschrift.ink.
- `kurrentschrift-app` — the static Vite build behind nginx-unprivileged
  (`app/Dockerfile` + `app/cloudbuild.yaml`). Serves kurrentschrift.ink.

Postgres is the `kurrentschrift` DB on anyplot's Cloud SQL instance — the
SAME DB local dev writes. Cloudflare Access gates `/admin/*` (Google
identity) and a Cloudflare Worker in front of the app routes `/api/*` to
api.kurrentschrift.ink (nginx in the app container knows no `/api`). One
Cloud Build trigger per service, deploying from `main`; per service one deploy
at a time, oldest first (step `wait-turn` in both `cloudbuild.yaml` files).

---

## GitHub Workflow

CI runs on every PR via `.github/workflows/ci.yml`: a backend job
(ruff lint + `ruff format --check` + pytest with Codecov upload), a
frontend job (`npm run lint`, `npm run test` with Codecov upload, then
`npm run build`, i.e. ESLint + Vitest + `tsc && vite build`), a
migrations job (`alembic upgrade head` + `alembic check` + a
downgrade/upgrade roundtrip against a throwaway Postgres 16 service, so a
broken or drifting revision never reaches the shared Cloud SQL instance),
the changelog gate, two docs gates (commands under "Verification before a
PR") and a build-and-smoke job for each container image. There are no
anyplot-style spec-create / impl-generate pipelines. Conventions:

- **Issues** are welcome for design discussion (pre-MVP this is the main
  contribution channel — see `docs/contributing.md`).
- **PRs** should reference the relevant `docs/concepts/architektur.md`
  section and any `docs/reference/*.md` they touch.
- **Branch policy:** main is protected; feature branches with PRs.
- **Commit messages:** English, focused on WHY, conventional-commit prefix
  optional (`docs:`, `feat:`, `fix:`, `refactor:`).
- **Changelog:** every PR adds a fragment `changelog.d/<slug>.md`
  (Keep-a-Changelog categories as `### Category` headings, English,
  bold-titled bullets like the existing entries, no bare `(#NNN)` —
  `changelog.d/README.md`) and adds nothing to `CHANGELOG.md`; correcting
  the wording of a bullet already under `[Unreleased]` is allowed, since a
  bullet is identified by its bold title. The CI job „Changelog (fragment)"
  enforces it. Data-only commits (chart sources, authored templates) are
  exempt — provenance lives in their `SOURCE.md`. The release cut is
  `uv run python -m tools.changelog release X.Y.Z --title "…"`. A GitHub
  release is the section condensed, never copied: same headings, one
  bullet per notable entry (chores and small fixes left out, no fixed
  count), at most two lines each (bold title, one clause, PR reference),
  intro line + compare link.
- **Codecov:** the bot comments the patch coverage on every PR (backend
  and frontend, one flag each). Treat it like a reviewer, not a hard
  gate: uncovered NEW logic that a unit test can reach cheaply gets a test
  in the same PR (prefer extracting a pure core from DB/async wrappers);
  lines only a live DB/HTTP flow exercises are covered by the API
  verification sweep instead.
- **Pre-commit hooks:** configured since PR #204
  (`.pre-commit-config.yaml`) — a local ruff `check` + `format` gate that
  runs THROUGH uv, so the version is always the one `uv.lock` pins.
  Install once with `uvx pre-commit install`;
  `uvx pre-commit run --all-files` is the same gate on demand. ESLint and
  Vitest stay deliberately CI-only. Never bypass with `--no-verify`.
- **Glyph- and word-pipeline changes are benchmarked:** a PR touching
  `core/` extraction, composition or rendering quotes before/after bench
  numbers. `tools/glyphbench` scores every authored glyph against frozen
  references, ONE script per run (`uv run python -m tools.glyphbench.run
  --style suetterlin|kurrent`, headline `bench_loss:` — lower is better).
  One level up, `tools/wordbench` scores COMPOSED words (placement +
  Übergänge from `core/shaping.py` + `core/compose.py`) against frozen
  same-hand word specimens, with the letter-pair joins as their own set
  and their own `pair_loss:` headline (`uv run python -m
  tools.wordbench.run --style suetterlin [--set words|pairs|all]`).
  Standing invariants: the benches never touch the DB (fixtures exported
  once, read-only), the rulers and fixture roots stay FROZEN during a run
  (edit the composer, never the ruler), unauthored templates are skipped
  and reported rather than averaged in, an override run is its own number
  and never the headline, and the CROSS-HAND Abb.-22 Schülerschrift set
  (`--set abb22`) tracks generalisation and is NEVER part of a same-hand
  headline. Inventory and operation of the whole bench/lab family:
  `docs/reference/werkzeuge.md`; method, pre-registrations and numbers:
  `docs/reference/qualitaetsmetrik.md` (esp. §11–§13),
  `docs/reference/messjournal.md` (§14, the campaign journal) and
  `docs/reference/menschliche-bewertung.md`.
- **Never merge a PR yourself** — open it, get it green and
  review-clean (address Copilot review comments, then resolve the
  threads); merging is the maintainer's call.

### Verification before a PR

Run the local CI equivalents first — `uv run --extra test pytest`,
`uv run --extra dev ruff check .`, `uv run --extra dev ruff format --check
.`, plus `npm run lint`, `npm run test` and `npm run build` in `app/` when
the frontend changed, plus `uv run --no-project python -m tools.docs_budget
check` and `uv run --no-project python -m tools.docs_register check` on every
PR: CI runs both whatever the diff touches, and a renamed or deleted file that
a doc links to fails the first without any Markdown change. The pipeline
should never fail on tests or lint.

The same gates exist as verified skills under `.claude/skills/`, routed by
what the diff touches. Where a skill is not loaded, the gate it stands for
still applies:

| Diff touches | Skill — the gate it stands for |
|---|---|
| `app/` | `/verify-frontend` — drive the touched flows, console/network clean, at 1440×900, 1024×768 (the author's tablet) and 390×844 |
| `api/` | `/verify-api` — read sweep + 401 probe; never authorized writes |
| `core/`, `tests/` | `/verify-core` — pytest + ruff + a direct pipeline smoke |
| `alembic/` | `/verify-migrations` — the full chain against a throwaway Postgres BEFORE the shared DB sees a revision |
| `docs/`, `CLAUDE.md`, this file | `/write-docs` — docs conventions + the CLAUDE.md ↔ copilot-instructions sync |
| `/data`, binaries, licenses | `/audit-licenses` — provenance battery |
| commit/push/PR requests | `/open-pr` — the local gates, then CI + review to green |
| glyph-pipeline experiments | `/optimize-glyphs` — frozen bench discipline |
| Tintenfolger measurement rounds | `/verify-trace` — BLAS pinned, base and arm the same stack but one knob; afterwards the §14 entry appended to `docs/reference/messjournal.md` (§14 is a closed section and the only one in that file), its register row and the ledger line |
| Auftragskorb work | `/work-basket` — the protocol the API enforces |
| anything that can overwrite geometry | `/dbsnapshot` — create freely, never destroy |
| cutting a release | `/release` — fold fragments, tag the merge commit, condensed notes |
| the weekly dependency batch | `/dependabot` — never `update-branch` a bot PR |
| session retros | `/optimize-skills` — recurring friction folded back into the skills |

Known gaps without a loop: admin write flows against the LIVE DB (the HTTP
suites cover them on SQLite; a browser run of one goes to the throwaway
stack, `/verify-frontend` §1b, because a live write would mutate shared
data).

---

## Acceptance Criteria

Before completing any task:

1. Code conforms to the language conventions above (docstrings and
   comments English, no exceptions; identifiers English except a German
   Fachbegriff with no established English term, `sprachregelung.md` §5).
2. Type hints / TS types are included for all new functions and
   components.
3. New decisions that contradict an existing doc are documented either as
   a `docs/proposals/` entry or via an explicit `docs/concepts/` update —
   **don't silently diverge** from settled docs.
4. Data changes follow the three-commit-classes rule. No copyrighted
   source bytes enter the repo.
5. If you add/change a public API route, update `api/schemas.py` and any
   `docs/reference/*.md` that describes it (a `/write/*` route always
   updates `docs/reference/write-api.md`).
6. If you change frontend routing or the auth shape, update
   `docs/reference/frontend-stack.md`.

---

## Getting Help

- **Documentation:** start at `docs/index.md`.
- **Code patterns:** the `app/src/sections/admin/setup-wizard/` tree
  (e.g. `WizardCanvas.tsx` + `useWizard.ts`) shows the canonical pattern
  for an interactive stylus/guide tool; `core/pipeline.py` shows the
  pipeline composition pattern.
- **Sibling AI guide:** `CLAUDE.md` (this file's twin for Claude Code).
- **Vision-to-architecture mapping:** `docs/concepts/architektur.md` §1
  is the index — every Vision pillar points to a specific architecture
  section.
