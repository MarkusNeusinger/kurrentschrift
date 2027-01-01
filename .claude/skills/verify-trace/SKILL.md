---
name: verify-trace
description: Run one round of the Tintenfolger word-tracing measurement — fixture acceptance, the follower run with BLAS threads pinned, dev-19 scoring against the base report, the reference-free k0 protocol, sensors — and file the results where the doctrine requires (a §14 entry, the Verfahren ledger line, and a §7.9 rescue-path row on a negative). Use when asked to run a Tintenfolger round, measure a follower arm, score a candidate against the base, run tracebench, the Tintenpfad or pairlab.follow, or pre-register a tracing experiment.
---

# Run a Tintenfolger round (the standing measurement liturgy)

The word-tracing duel (`docs/proposals/tintenfolger.md`; numbers and
pre-registrations in `docs/reference/messjournal.md` §14) has a five-step
liturgy that §14 entries have followed since `aug19`. **This file is its
only copy** — `werkzeuge.md` kept a second one until `sep05`, both had to
receive the same `--expect-root` change, and it now points here and stays
the tool INVENTORY (entry points, flags, file locations). It is the most
error-prone standing procedure in the repo — twice in two days (`aug25`
L-U, `aug26` v5) a round was measured against the WRONG follower — and
this skill exists so the steps come from a checklist instead of from
memory.

This is measurement only: no DB writes, no `core/` edits, no rendering
changes. Frozen rulers and fixture roots stay frozen for the whole round.

## 0 · Before the first number: pre-register

Read the HEAD of `docs/reference/messjournal.md` first — Stand block,
register, headline ledger, never the whole §14; from the register jump to
the one entry you need — and in `docs/proposals/tintenfolger.md` the Stand
block, §7.11 (open arms) and the §7.9 rows of your route. A mechanism
already rejected there is a repeat, not a hypothesis, and §7.9 lists which
rescue paths are still open for each closed arm.

Write down BEFORE running: the one knob being changed, the gates it must
pass, and what counts as a kill. Softening a gate after seeing the number is
the failure mode the pre-registration exists to prevent.

**Base and arm must be the SAME stack except for that one registered
knob.** This is the rule both misfires broke.

## 1 · Fixture acceptance

```bash
uv sync --all-extras
uv run python -m tools.wordbench.fetch_fixtures --set all --verify
```

`--verify` is a bit-exact acceptance of the fixture roots. Run
`uv sync --all-extras` FIRST: the verify path imports matplotlib from the
`viz` extra and dies with `ModuleNotFoundError` on a fresh venv without it
(so does `tools.pairlab.follow`; `uv run --extra viz …` works too).

A repaired plate is NOT a free refresh: a fixture re-export is a declared
re-baseline. In one PR it owes a dated §14 entry in
`docs/reference/messjournal.md` with its register row, its line in the
Headline-Ledger there (`exported_at` + digest), and a moved headline in the
Stand block of `docs/reference/qualitaetsmetrik.md`.

**Then read the round's base off the header and carry it through every
call below.** Any of these tools prints it:

```bash
uv run python -m tools.wordbench.run --set all --words unter   # root: … / digest=…
```

Take the 12-hex digest of each root you will measure on and pass the same
`--expect-root <prefix>[,<prefix>…]` to EVERY command of steps 2–5. It
aborts the run before it measures whenever the root on disk is not the one
the round is quoted against — the guard against the failure the fixture
roots make invisible, because they are gitignored and a re-export leaves no
diff. Note the digest down for the §14 entry in the same breath: an entry
that names a headline names `exported_at` + digest beside it.

## 2 · The follower run — BLAS pinned, always

Since the author's decision **A45** (`sep12`, §14 „Tintenpfad-Adoption
`sep12`") the **Tintenpfad is the campaign's standard follower**, and the
defaults of `TintenpfadWeights` — the eight measured switches — ARE the
declared configuration. A run without flags IS the standard arm:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run python -m tools.pairlab.tintenpfad \
  --all --set words --jobs 2 --expect-root <digest> \
  --candidate-out <cand.json> --json <report.json>
```

**Never run a follower unpinned** — neither the one above nor the Kette
below. The solves are not bit-reproducible across thread environments, so
cross-run comparisons are only valid within one pinned setting — and
pinning also collapses the runtime (a 63-word chain went 87 min →
2.7 min). That is a CLAUDE.md guardrail, and these command lines are where
it has to actually happen.

`--legacy-p6` is the stand BEFORE A45 — all eight switches off, the stack
every ledger row of `sep11`/`sep12` was measured against — and
`--legacy-p5` the prototype's ladder row. Both are whole configurations, so
a recorded row never loses its stack. Neither may answer to the adopted
stand's name: an unlabelled legacy run calls itself `tintenpfad+legacy-p6`,
and `--weight` overrides append the same way (`tintenpfad+turn_cost=30`).
Only an explicit `--label` overrides that, and only the adopted stand is
called `tintenpfad`.

**The Kette stays a measurable route and a building block** — since A45 it
is no longer the duel base, but it is otherwise UNCHANGED, and the
harvest's occurrences still come from it. Its own recipe:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --extra viz python -m tools.pairlab.follow \
  --all --set words --jobs 4 --expect-root <digest> \
  --json <report.json> --candidate-out <cand.json>
```

Since Kette v5 (`aug26`) **its duel stack is the DEFAULT** — composition
Soll, ratchet, zone 0.55 — so a run without flags IS the chain. The
archaeology flags reproduce older bases:
`--no-structure-guard-ratchet --structure-guard-zone 0 --soll-source init`
is the K0-Z Soll stack (the base of K0-S and L-U), and
`--no-structure-guard` is the guard-free follower — a DIAGNOSTIC arm only,
never a headline: it covers more ink by destroying structure. Per-arm flags
live in `--help` and in that arm's own §14 entry.

## 3 · dev-19 scoring

```bash
uv run python -m tools.tracebench --split dev --candidate file \
  --candidate-file <cand.json> --expect-root <digest> \
  --json <arm-report.json> --compare <base-report.json>
```

Paired deltas, counters, gates. The dev split is frozen and append-never.
The `--json` report carries the full root identity under `roots`, so a
stored report can re-check its own base.

## 4 · The 63-word k0 protocol

```bash
uv run python -m tools.tracebench.k0eval <base-cand.json> <arm-cand.json> \
  --expect-root <digest>
```

Reference-free across all words: Soll distance per word (composition Soll
via `ductus_soll`), `aiou` against the frozen mask, stroke-identity classes
(it compares the parsed strokes, not the file bytes).

**`k0eval` prints both stacks and warns when they differ. A warning here
aborts the round** — that warning is exactly what went unread on `aug25` and
`aug26`. Do not interpret numbers from a mismatched pair; fix the stack and
re-run.

A candidate solved on a PATCHED root (a Laufform candidate card, §14 LF3b-W)
is scored with `--fixtures <root>` against the Soll of THAT root — the
composition Soll travels with the card, and the frozen root's Soll would be
the wrong ruler there. One call per root, each with THAT root's own
`--expect-root`; lay the distances side by side by hand.

## 5 · Sensors and eyeballing (as needed)

```bash
# the standing K-D paper-excursion sensor
uv run python -m tools.tracebench.excursions <cand.json> --expect-root <digest>
# the duel / eyeball page
uv run python -m tools.tracebench.view --expect-root <digest>
```

## 6 · File the round (part of the round, not paperwork)

- A **§14 entry** in `docs/reference/messjournal.md` with the
  pre-registration, the measured numbers and the verdict. **Append it at
  the end of that file** — §14 is a closed section and, since the journal
  moved into its own file on 2026-09-04, the only one there, so appending
  is placing it right. It was not always: five `sep02` rounds landed
  behind a `## 15.` heading (repaired 2026-09-03), which is why the gate
  still reports a `###` heading that falls outside §14. Add its row to the
  register table at the head of §14 in the same PR. `uv run python -m
  tools.docs_register check` catches both slips, with a different message
  each: a section behind §14 is named as a misplaced journal entry, and a
  section inside §14 without its row as a missing register row.
- The **ledger line** on the affected `docs/reference/verfahren-*.md` page
  in the SAME PR; on adoption also its „Aktueller Stand" and the Stand
  column in `verfahren.md` (`docs/dokument-status.md`).
- On an honest negative, the **rescue paths**: named ways the goal could
  still be reached (new mechanism, new evidence, new sensor — each with a
  fresh pre-registration, never the same knob re-run with softer gates),
  plus the row in `docs/proposals/tintenfolger.md` §7.9, same PR.
- **An asymmetric result is to be USED, not discarded** (author directive,
  2026-08-26): the more lopsided better:worse is (v5 measured 32:2), the
  more the loser is worth decomposing into classes — partial adoption is
  legitimate, and a second opinion belongs before every declared negative.

## Gotchas

- **Paired comparisons only hold inside ONE pinned environment** (the
  `aug16` lesson). A number from an unpinned run cannot be compared with a
  pinned one, however close it looks.
- **…and inside ONE fixture root.** Every tool of this round prints
  `root:`/`digest=` and takes `--expect-root`; a round that skips the flag
  is trusting that nobody re-exported in between, which is exactly what the
  audit of 2026-09-02 found nobody could reconstruct afterwards. The stored
  side is checked too: `--compare` / `--rows` / `--base` refuse a report
  from another export, and warn when a file predates the sensor and cannot
  say which base it belongs to — that warning means the pairing is on your
  word, not on a check.
- **The rulers stay frozen during the round.** Edit the follower, never
  `word_metric.py`, `tracebench` or the fixture roots — that is the
  frozen-ruler rule, and breaking it silently rewrites history.
- **A Laufform round harvests TWICE before it recommends a write** — and
  since A38 (§14 „Laufform LF16", `sep07`) the second run must come out
  **byte-identical**, because the harvest seeds from the chart by default
  (`--chain-seed chart`) and no longer reads the rows it is about to
  replace. A difference is therefore a FINDING (something other than the
  rows moved), not the iteration it used to be: with the old `composed`
  seed the map drifted 0.005–0.063 xh per step and the accepted occurrence
  set moved with it (§14 „Laufform LF14"/„LF15"). What has not changed: a
  candidate card is compared against a CONTROL card from the same run —
  now `--chain-seed composed` — never against the stored rows alone. The
  recipe is in `werkzeuge.md` next to the tool.
- **The duel base is the `tintenpfad` provider since A45**, but
  `tracebench --candidate` still DEFAULTS to `chain` — name
  `--candidate tintenpfad` explicitly, or the round grades against the
  route it left behind. `--tintenpfad-stand` / `--tintenpfad-weight` build
  a variant and label it as one; `chain` stays fully measurable and is the
  base every row recorded before A45 was graded against, so a pre-A45
  number is comparable to a `chain` number and to nothing else.
- **The trace bench and the follower keep their own `composed` seed.** Only
  the HARVEST default flipped; `tracebench --chain-seed` and
  `pairlab.follow --chain-seed` still default to `composed`, because the
  `chain` candidate has to stay the frozen route those rows were measured
  on. A round that quotes a `chain` number has not changed that route.
- **`routeg` (Nullprobe) is never optimised** by doctrine
  (`tintenfolger.md` §7.6) — it is the control, so a "better" Nullprobe is
  a bug in the round, not a result.
- Display names of the routes (Tintenpfad · Kette · Lotse · InkSight ·
  Nullprobe) are in the glossary under „Duell-Namen"; use them in
  write-ups.
