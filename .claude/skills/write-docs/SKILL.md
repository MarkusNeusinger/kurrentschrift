---
name: write-docs
description: Conventions and checklist for writing or updating the internal design docs under docs/ — German language rules, where a new doc goes, keeping docs/index.md and the CLAUDE.md/copilot-instructions pair in sync, and what is settled (verworfen) and must not be re-litigated. Use when asked to write, add, update, or restructure documentation, concepts, or reference docs.
---

# Write or update the internal docs

`docs/` is the design source of truth — decisions live there, code
follows. There is no build step: plain Markdown, read in the repo/on
GitHub. Nothing to launch; this skill is the editing contract.

## Language (strict, from `docs/reference/sprachregelung.md`)

- Docs under `docs/`: **German** (deliberate — the domain is German).
- Code samples inside docs: identifiers as the rule below has them —
  English by default, German only for the few terms §5 admits.
- README + GitHub-facing text: English.
- German technical terms keep their German name in prose (Schwellzug,
  Lineatur, Ductus). In code, `sprachregelung.md` §5 (author decision
  2026-09-20) settles the identifier with one question: *is there an
  established English term a reader of this domain would recognise?*
  **Yes** → English identifier plus one explanatory comment
  (`width_profile  # Schwellzug: …`, `slant_deg`, `apiErrorText`).
  **No** → the German word may be the identifier; today that is Befund,
  Tintentreue and Laufform, and nothing else. Docstrings and comments
  stay English either way, without exception.
- That exception is **per term, never per module**, and the other German
  names in those same modules (`deckung` = coverage, `kringel` = loop,
  `rang` = rank …) are legacy that the forward-only rule simply never
  swept (§5.3) — do not cite them as precedent when documenting a new
  name.
- Glyphs are data, not code: schema keys English, values the actual
  characters (`ſt`, `a-medial`).

**English style: follow `docs/reference/sprachregelung.md` §4.** New
or touched ENGLISH text (READMEs, CHANGELOG entries, contributing,
skills, PR/commit prose) follows the Google developer documentation
style guide wherever the repo has no rule of its own — §4 carries the
adopted core, the house rules that WIN over the guide, and the
language-neutral mechanics that apply to new German docs too. Read §4
before writing; do not restate its rules here. Forward-only: never
sweep existing text just to restyle it.

## Where a new doc goes

```
docs/
├── concepts/     # Designkern: Entscheidungen + die Grundsatz-Docs, die daraus folgen
├── reference/    # Nachschlage-Dokumente (Stack, Regeln, Pipelines) — Status je Doc
├── schriftkunde/ # Quellengestützte Faktenblätter zu den Schriften
├── research/     # Externe Recherche/Literatur, die Ideen liefert und dem Code nicht folgt
├── notes/        # Operative, datierte Journale (z. B. stifte-fuer-unterwegs)
└── proposals/    # Umsetzungs-Vorschläge und ihre Protokolle (Umsetzungsstand im Kopf)
```

Checklist for adding or renaming a doc:

1. Pick the layer: settled decision → `concepts/`, look-up material →
   `reference/`, source-backed script facts → `schriftkunde/`,
   external research/literature feeding ideas → `research/`,
   operational state or dated journal → `notes/`, implementation
   proposal (open or worked off — status lives in its header) →
   `proposals/`.
2. **Add its row to the layer's table in `docs/index.md`** — since
   2026-09-04 the index is a MAP: one row per file, two or three columns
   (*Wofür* · *Wann aufmachen*), nothing that repeats what the doc itself
   says. All six layers have their table; keep them in sync with the file
   system. Prose descriptions, a tree and a separate quick-links table
   used to live there too and were removed — do not bring them back, the
   map is the point.
3. If it records a decision, include a „Verworfen“ section for the
   rejected alternatives — that is what makes the decision binding
   (see below).
4. Give it a status blockquote directly under its H1 (see „Status headers“
   below) — a new doc without one is incomplete. The only exception is a
   `schriftkunde/` factsheet, which stays header-free and carries its own
   „Stand:“ line instead. If the status is `lebend`, also add the file and
   its update trigger to the table in `docs/dokument-status.md`.
5. **Over ~10 000 tokens the status blockquote becomes a Stand block** —
   up to 40 lines, dated, saying what currently holds, what is open and
   where the detail lives, with every summary sentence carrying the anchor
   of its source section. `docs/proposals/tintenfolger.md` and
   `docs/reference/qualitaetsmetrik.md` are the pattern. It is what a
   session reads instead of the file.

## Status headers (the lifecycle duty)

Every doc under `docs/` opens with one status blockquote directly below its
H1 — always the same shape, always an absolute date:

```markdown
> **Status (2026-08-03): teil-umgesetzt.** <one or two sentences: what is
> built, with PR/migration evidence.> <what is still future, or what must be
> pulled along when the code changes.>
```

Vocabulary (small on purpose — do not invent new words):

| Status | Meaning |
|---|---|
| `bindend` | Settled decision; changes only via a new decision, Verworfen lists stay closed. |
| `lebend` | Describes the current code and carries a **named** update trigger. |
| `teil-umgesetzt` | Part is built, the rest is explicitly future — the header says which. |
| `umgesetzt-historisch` | Fully worked off or superseded — decision/measurement record, not a plan. |
| `offen` | Nothing of it is built. |
| `Befund-Journal` | Dated snapshot; never continued, only replaced by a new round. |
| `statisch` | Source-backed look-up material that does not follow the code. |

Rules:

1. **Implementing part of a proposal updates its header and its Status cell
   in `docs/index.md` — in the SAME PR as the code.** A shipped stage that
   still reads „offen“ is how a reader plans work that already exists.
2. **A new proposal starts at `offen`** and gets its row (with that status)
   in the index in the same commit.
3. **Absolute dates only** in the header — bump the date whenever you touch
   the status, never write „aktuell“ or „zuletzt“.
4. The `schriftkunde/` factsheets stay header-free:
   `docs/dokument-status.md` covers that layer as a whole (they carry their
   own „Stand:“ line). The one exception is `orthographie-regeln.md`, which
   documents rules that are not implemented yet.
5. `docs/contributing.md` keeps an **English** header — it is the
   `sprachregelung.md` §1 exception (linked from the README); all other
   headers are German like the docs they sit in.
6. When a status flips to `lebend`, add the file and its trigger to the table
   in `docs/dokument-status.md`; when it stops being `lebend`, remove it
   there.

## New terms go in the glossary (same PR)

`docs/reference/glossar.md` is the one place a reader looks up a term they
met in a doc, an issue, a PR or the admin UI. It only works if it does not
lag behind the prose that coins the words.

**Rule: any doc or PR that COINS a new Fachbegriff, metric, named
constant-with-a-story or repo idiom adds its glossary entry in the SAME
change.** Coining includes: naming a new measurement (`gen_chamfer`,
`doff`), naming a failure mode („degenerierte Solves“, „Cusp-Connector“),
naming a stage or gate („like-for-like Gate“, „Vereinfachungs-Gate“), and
renaming an existing concept.

Entry shape (German prose, English identifiers as-is):

```markdown
**Begriff** *(English twin, if one exists)* — one to three sentences that
assume no prior knowledge. *Technisch:* the formula name, the module or
constant it lives in (`core/fit.py::CONVERGED_GEO_RMSE_UNITS`), enough
anchor vocabulary that pasting the entry into any AI chat lets the reader
dig deeper. → owning-doc.md §n
```

Then: put the term into the alphabetical Schnellindex at the top of the
glossary, and file it under the right themed section (§1 Schrift · §2
Architektur · §3 Mess/Fit · §4 Metriken · §5 Werkbank · §6 Extern). Purely
internal identifiers with no story do **not** belong there — the glossary
is for terms a human meets in prose, not an API reference.

## Shortening a text that carries claims

Applies wherever the text lives — a `docs/` reference, the README, the site's
legal and about copy (`app/src/locales/…`) — whenever the edit makes an
existing text SHORTER: a legal section, a licensing paragraph, a factsheet,
any prose a reader may rely on.

**Diff claim by claim against the previous version, not paragraph by
paragraph.** Shortening drops qualifiers before it drops sentences, and a
qualifier is what makes a claim true: „nur", „sofern", „bis zu", a
condition on a right, the last item of a list. On 2026-09-03 the `/impressum`
privacy section (#507) lost exactly three that way — an overstated retention
period for the rate-limit counters, the condition on the objection right, and
a set of listed rights — inside an edit that was otherwise a genuine
improvement. The check that catches it is mechanical: list the claims of the
old text, then tick each one off against the new text as kept, deliberately
dropped, or narrowed.

Two rules on top:

- **The author's own sentences stay verbatim.** Where he supplied the
  wording (#507's „Wir tun das, weil …" is the pattern), it is quoted, not
  paraphrased and not tightened. Say in the PR body that it is his sentence.
- **Site copy: regenerate the prerender in the same push** — `cd app && npm
  run prerender` (it also runs as `prebuild`). The committed
  `app/prerender/` is what crawlers are served, so a shortened legal page
  that ships without a fresh render leaves the OLD claims publicly readable
  under the new page's URL.

A claim you cannot support is removed, never softened into a vaguer version
of itself: an unproven statement made fuzzy is still an unproven statement.

## What is settled

Sections titled **„Verworfen“** (and the recorded style rounds in
`docs/concepts/style-guide.md`) are closed decisions. Editing docs
never means weakening or deleting those; new arguments go to
`docs/proposals/` instead. When a change you're documenting
contradicts a Verworfen entry, stop and surface it to the user.

## Sync duties (the part everyone forgets)

- **`CLAUDE.md` ↔ `.github/copilot-instructions.md` MUST stay in
  sync** — both carry the same domain rules for different agents. If
  a docs change alters anything those files state (layout, milestones,
  rules), update both in the same commit. Quick drift check:

  ```bash
  git diff origin/main -- CLAUDE.md .github/copilot-instructions.md
  ```

  Since 2026-09-02 the pair is also pinned mechanically by
  `tests/test_agent_instructions.py`: every backticked repo path in either
  file must resolve, every `<doc>.md §N` reference must hit a real heading,
  and the rules listed in its `MIRRORED_RULES` table must be present in
  BOTH files. **Renumbering a `## N.` heading in a design doc breaks that
  test** — that is the point: it used to break both agent files silently.
  A genuinely one-sided rule is fine; a rule that belongs to both and
  reaches only one is what the table catches, so add new shared rules to
  it in the same PR.

- **New terms ↔ `docs/reference/glossar.md`** (see the section above) —
  after writing, sweep your own diff for words a stranger could not
  resolve and check each one is in the glossary:

  ```bash
  grep -o '\*\*[^*]*\*\*' DOC.md | sort -u          # your coined terms (DOC.md = the doc you changed)
  grep -n 'TERM' docs/reference/glossar.md          # is it there?
  ```

- `docs/index.md`'s per-layer tables ↔ the actual file tree, one row per
  file. List the tree to compare against the map:

  ```bash
  find docs -name '*.md' | sort
  ```

- **When a concept, § number, or term changes, sweep the whole doc
  surface for the old form** — don't rely on remembering which docs
  cite it (a targeted edit once left contributing.md, datenablage.md
  and orthographie-regeln.md stale until the user asked). Explicitly
  include `proposals/` and `notes/`:

  ```bash
  grep -rn '<old term or § number>' docs/ CLAUDE.md .github/copilot-instructions.md README.md
  ```

- Anything touching `/data` or licensing must agree with
  `docs/reference/quellen-und-rechte.md` + `docs/reference/datenablage.md`
  — and remember the hard rule: Süß' Lehrbuch and similar copyrighted
  works never enter the repo — not as scans, not as redrawn glyphs,
  not as derived images; bibliographic references in prose are fine.

## Run the docs gate before the PR

```bash
uv run python -m tools.docs_budget check     # the gate (CI job „Docs-Budget")
uv run python -m tools.docs_budget report    # what each reading path costs today
uv run python -m tools.docs_budget fresh     # Stand blocks due for a re-read — NOT part of the gate
```

It is the mechanical half of everything above: the mandatory list and every
reading path stay inside their budget (the list is read out of `CLAUDE.md`, so
a new bullet raises the measured sum), a `lebend` doc over ~10 000 tokens
carries a dated Stand block of 12 to 40 lines, `docs/index.md` has exactly one
row per file, and every relative link and `#anchor` resolves. A red budget is a
decision, not a nuisance: move the growth out of the read path, or raise the
number in `tools/docs_budget` and say why in the PR.

**How old a Stand block may be is no longer the gate's question** (owner
decision, 2026-12-10). The limit is still 30 days, but a date crosses it
because the calendar moved, not because a diff did: after the repository had
rested from 2026-09-25, the gate was red on every PR from 2026-10-05 on,
Dependabot's included, over docs none of them had touched. `fresh` asks the
question once a week instead, from `.github/workflows/docs-freshness.yml`,
and that run keeps ONE issue — `Stand blocks are due for a re-read` — which
lists the docs over the limit and closes when none is left. Working it off
means re-reading each doc against the code, correcting what no longer holds,
and only THEN dating its Stand block again. A date bumped without the
re-read is the one thing that makes the check worthless.
`fresh --as-of 2027-01-15` shows what falls due by a given day.

## Gotchas

- **Relative dates rot.** Docs under `notes/`
  are state journals — write absolute dates (2026-06-10), never
  „aktuell“ or „letzte Woche“.
- **The architecture doc is sectioned (§1–§17) and other docs cite
  those § numbers** (so do CLAUDE.md and commit messages). Don't
  renumber sections; append.
- **German doc, English identifiers** also applies to file paths and
  schema keys quoted in prose — don't translate `position: "medial"`
  into German inside a German sentence.
