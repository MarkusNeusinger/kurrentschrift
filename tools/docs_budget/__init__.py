"""The reading-cost gate: what a session has to load before it starts working.

Why. On 2026-09-04 the mandatory reading list of `CLAUDE.md` cost 110 997
tokens — the glossary alone 56 401 — before a session had read one line about
the actual task. #521 and #524 brought it to 53 865 by moving the campaign
journal out of the metric doc, cutting the index to a map and putting a short
glossary on the list. Nothing stops that from growing back: every doc grows by
one paragraph at a time, and the list is edited by whoever adds a doc. So the
cost gets a number and the number gets a gate, in the shape `tools/changelog`
and `tools/docs_register` already use.

Four rules, all read off the committed files — together they are the PR gate
(`check`):

1. **The mandatory list stays inside its budget**, and so does every reading
   path named in `CLAUDE.md`. The list is not duplicated here — it is PARSED
   out of `CLAUDE.md`, so adding a doc to it raises the measured sum and this
   gate is what notices. Three paths end in „and the one you need" — a route
   page, a journal entry, a tool's section — and those halves are budgeted at
   their WORST case (`WIDEST`), because an unbudgeted half is an unbounded
   path however small the fixed half stays.
2. **A large `lebend` doc carries a Stand block.** Over
   `STAND_BLOCK_MIN_TOKENS` a status blockquote is not enough: the head has to
   be a Stand block — dated, and `STAND_BLOCK_MIN_LINES` to
   `STAND_BLOCK_MAX_LINES` lines long. Shorter, it cannot say what holds, what
   is open and where the detail lives; longer, it is a second copy of the file
   it is read instead of.
3. **The map has one row per file.** `docs/index.md` promises exactly one row
   per `.md` under `docs/`; a row that disappears makes a doc invisible, a row
   that stays behind sends a reader at a file that is gone. Both are cheap to
   check and impossible to notice by reading.
4. **Every jump lands.** The whole design is jump tables — the map, the
   registers, the Stand blocks that answer with an anchor instead of prose —
   so a dead link or a dead `#anchor` does not cost a click, it makes the cheap
   path a lie and sends the reader back to loading the file. Every relative
   markdown link in the repo is resolved, and every `#fragment` against the
   headings of the file it points into, GitHub's slug rules included.

And a fifth, which is deliberately NOT in the gate:

5. **A Stand block is fresh** — dated at most `STAND_BLOCK_MAX_AGE_DAYS` ago.
   A doc that says „this is the current state" and has not been looked at in a
   month is the failure this catches: the reader trusts the summary instead of
   the file.

   It is the one rule that fires on the CALENDAR rather than on a change, and
   that is deliberate: what goes stale is the doc's claim about the CODE, and
   the code moves without the doc being touched. (The alternative — comparing
   the block's date against the file's own last commit — was considered and
   dropped: it fires on every typo fix and stays silent exactly when the code
   moved and the doc did not, which is the case worth catching.)

   Until 2026-12-10 it was part of `check`, on the reasoning that the price was
   a re-read once a month, asked of whatever PR happened to be open. The price
   turned out to be a different one. The repository rested from 2026-09-25, the
   oldest Stand block turned 31 days old on 2026-10-05, and from that day until
   2026-12-10 this gate — the CI job, and the pytest run that holds the real
   tree against `check_all` — was red on EVERY pull request, each of
   Dependabot's weekly bumps included, in the end over nine Stand blocks none
   of them had touched. A date crosses its limit because the calendar moved. No
   diff causes that and none can honestly cure it, so a gate on it is red for
   everybody at once, which teaches the two reflexes this rule exists to
   prevent: reading past a red check, and bumping a date without re-reading
   the doc.

   So, by the owner's decision of 2026-12-10, the rule keeps its limit and
   loses its veto. `fresh` runs it; `.github/workflows/docs-freshness.yml`
   calls that once a week and keeps ONE issue naming the docs that are due —
   opened when the first one crosses the limit, rewritten on every run while
   any is over it, closed when all have been re-read. Nothing in this module
   reads the wall clock: `stale_stand_blocks` is handed its day, the `fresh`
   command is the one caller that asks the clock for it, and
   `tests/test_docs_budget.py` holds `check_all` to that. If the cadence turns
   out wrong, the honest fix is still the constant with a reason, never a
   bumped date without a re-read.

**On counting tokens without a tokenizer.** This module ships its own proxy
instead of depending on `tiktoken`, for two reasons: the CI job runs
`uv run --no-project` like the register gate, so a dependency would mean
syncing extras; and `tiktoken.get_encoding` DOWNLOADS its BPE table on first
use, which would put a network fetch into every run of a gate whose whole job
is to be boring. The proxy is deterministic and offline: word-ish pieces, with
long alphabetic runs split every four characters the way BPE splits German
compounds, times a calibration factor.

The budgets below are set in PROXY units from the measured value plus 10 %, so
the gate compares like with like and the proxy's systematic offset cancels.
Cross-checked once against `tiktoken` `o200k_base` on 2026-09-04: the mandatory
list +0.6 %, the frontend path +2.3 %, the Werkbank path +0.4 %, the journal
−7.7 % (dense tables and numbers), the English agent files +14 %. That is the
accuracy this gate needs — it watches GROWTH, not an absolute budget.
"""

from __future__ import annotations

import datetime as dt
import re
import unicodedata
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
CLAUDE_MD = Path("CLAUDE.md")
INDEX = Path("docs/index.md")
DOCS = Path("docs")

# The two markers that bracket the mandatory list inside `CLAUDE.md`.
LIST_HEADING = "## Read these before substantive work"
LIST_END = "**Reading paths per track**"

# --- the proxy ---------------------------------------------------------------

# One piece per word, number or punctuation mark; an alphabetic run of more than
# four characters counts as several, which is what a BPE does to a German
# compound. `Übergangsraum` is not one token, and pretending it is would make
# every German doc look cheaper than it reads.
_PIECE = re.compile(r"[A-Za-zÄÖÜäöüßÀ-ÿ]+|\d+|[^\sA-Za-zÄÖÜäöüßÀ-ÿ\d]")
# Calibrated 2026-09-04 against tiktoken o200k_base over the 57 docs above
# 2 000 characters: the sum of proxy pieces times this factor equals the sum of
# real tokens. Re-derive it only together with the budgets.
_CALIBRATION = 0.85


def proxy_tokens(text: str) -> int:
    """A deterministic, dependency-free stand-in for a tokenizer's count."""
    pieces = 0
    for piece in _PIECE.findall(text):
        pieces += max(1, (len(piece) + 3) // 4) if piece.isalpha() else 1
    return round(pieces * _CALIBRATION)


# --- what is measured --------------------------------------------------------


@dataclass(frozen=True)
class Piece:
    """One thing a reading path asks a session to read.

    `selector` is `whole`, `stand` (the status blockquote under the H1),
    `register` (a journal's head down to its first entry) or a `## ` heading
    prefix such as `## 5. `.
    """

    path: Path
    selector: str


def _piece(path: str, selector: str = "whole") -> Piece:
    return Piece(path=Path(path), selector=selector)


# The reading paths of `CLAUDE.md` § „Reading paths per track", as sections
# rather than prose. Kept here and not parsed: the table's cells name sections
# in English prose („Stand block + §2 (frozen references)"), and a parser for
# that would fail silently the first time someone rewords a cell. The pin that
# keeps the two in step is `tests/test_docs_budget.py`, which requires every
# file named here to appear in that table.
PATHS: dict[str, tuple[Piece, ...]] = {
    "mess-runde": (
        _piece("docs/reference/messjournal.md", "register"),
        _piece("docs/reference/qualitaetsmetrik.md", "stand"),
        _piece("docs/reference/qualitaetsmetrik.md", "## 2. "),
        _piece("docs/proposals/tintenfolger.md", "stand"),
        _piece("docs/proposals/tintenfolger.md", "### 7.11"),
        _piece("docs/reference/verfahren.md"),
    ),
    "glyph-optimierung": (
        _piece("docs/reference/qualitaetsmetrik.md", "stand"),
        _piece("docs/reference/qualitaetsmetrik.md", "## 1. "),
        _piece("docs/reference/qualitaetsmetrik.md", "## 2. "),
        _piece("docs/reference/qualitaetsmetrik.md", "## 3. "),
        _piece("docs/reference/qualitaetsmetrik.md", "## 5. "),
    ),
    "komposition": (
        _piece("docs/concepts/architektur.md", "stand"),
        _piece("docs/concepts/architektur.md", "## 3. "),
        _piece("docs/concepts/architektur.md", "## 4. "),
        _piece("docs/concepts/architektur.md", "## 5. "),
        _piece("docs/concepts/architektur.md", "## 6. "),
        _piece("docs/reference/write-api.md"),
    ),
    "frontend": (
        _piece("docs/concepts/design-system.md"),
        _piece("docs/reference/frontend-stack.md", "stand"),
        _piece("docs/reference/frontend-stack.md", "## 2. "),
    ),
    "werkbank": (
        _piece("docs/proposals/optimierungs-werkbank.md", "## 3. "),
        _piece("docs/proposals/optimierungs-werkbank.md", "## 5. "),
        _piece("docs/reference/frontend-stack.md", "## 2. "),
    ),
    "werkzeug": (_piece("docs/reference/werkzeuge.md", "stand"),),
    "doku": (_piece("docs/index.md"), _piece("docs/dokument-status.md")),
}


# Three of the reading paths end in „and the one you need": the route's own
# `verfahren-*.md`, the journal entry a round cites, the section of the tool
# being changed. Which one is not knowable here — but the WORST one is, and a
# path whose variable half is unbudgeted is not a bounded path. Each of these
# is measured as the largest candidate and budgeted like everything else, so
# the gate's „every reading path inside its budget" is true of the whole read.
def widest_route(root: Path) -> int:
    """The largest duel-route page — the variable half of the Mess-Runde path."""
    pages = sorted((root / DOCS / "reference").glob("verfahren-*.md"))
    if not pages:
        raise BudgetError("no docs/reference/verfahren-*.md pages — the duel routes moved?")
    return max(proxy_tokens(page.read_text(encoding="utf-8")) for page in pages)


def widest_journal_entry(root: Path) -> int:
    """The largest `###` entry of the journal — the entry a round jumps to.

    The two index headings are excluded: the register and the headline ledger
    are already counted whole, in the `register` piece of the same path.
    """
    lines = _read(root, Path("docs/reference/messjournal.md")).split("\n")
    starts = [i for i, line in enumerate(lines) if line.startswith("### ")]
    if not starts:
        raise BudgetError("docs/reference/messjournal.md carries no `###` entries")
    sizes = [
        proxy_tokens("\n".join(lines[a:b]))
        for a, b in zip(starts, starts[1:] + [len(lines)], strict=True)
        if not lines[a].startswith(("### Register", "### Headline"))
    ]
    return max(sizes)


def widest_tool_section(root: Path) -> int:
    """The largest section of `werkzeuge.md` — the one tool a change is about."""
    lines = _read(root, Path("docs/reference/werkzeuge.md")).split("\n")
    starts = [i for i, line in enumerate(lines) if line.startswith("## ")]
    if not starts:
        raise BudgetError("docs/reference/werkzeuge.md carries no `## ` sections")
    return max(proxy_tokens("\n".join(lines[a:b])) for a, b in zip(starts, starts[1:] + [len(lines)], strict=True))


WIDEST = {
    "mess-runde-route": widest_route,
    "mess-runde-eintrag": widest_journal_entry,
    "werkzeug-abschnitt": widest_tool_section,
}

# Measured 2026-09-04 plus 10 %. A budget is not a target: the headroom is
# there so that a paragraph does not fail a PR, and a rewrite does.
#
# `mess-runde` raised the same day, deliberately and for one reason: its
# growing piece is the §14 REGISTER, which carries exactly one row per journal
# entry. Six rounds were booked on 2026-09-04, and a register that may not grow
# by a row per round is an index that cannot index — the headroom would have to
# be bought by deleting rows, which is the one thing the register forbids
# ("ein Eintrag wird nie gelöscht oder umsortiert"). Re-measured with those
# rows in and given the same 10 % headroom as every other path. What this does
# NOT license is prose: if the Stand blocks or §7.11 grow, that is the rewrite
# the gate is for.
#
# `frontend` raised on 2026-09-04 for a comparable reason: design-system.md
# gained §7.1, the Federprobe's binding numbers (postcard 480/60, the size
# ladder 20 · 28 · 40, the rule that no newline reaches the composer). They are
# READ-PATH content by construction — a frontend agent that does not see them
# rebuilds the page wrong — and the section was condensed to about two thirds
# of its first draft before this raise. Re-measured plus the usual headroom.
#
# `werkzeug-abschnitt` was raised to 4538 on 2026-09-05 and is back at its
# measured 4073 the same day. The raise was honest but a stopgap: „Benches und
# Generator" — the widest section, and therefore the measured one — stood at
# 4066 of 4073, so ANY addition failed and the gate had stopped separating a
# paragraph from a rewrite; what it failed was `--expect-root` in the five
# copy-paste command lines of the Mess-Liturgie, read-path by definition. The
# raise itself named the real fix: those five steps were a second copy of
# `.claude/skills/verify-trace/SKILL.md`, both copies had to receive the same
# flag, and collapsing them to a pointer would give the section its room back.
# That is now done, and the section measures 3704 — two tokens off the 3702 that
# set this budget on 2026-09-04. So the number returns unchanged rather than
# being re-derived: the growth was moved out of the read path, which is what the
# gate asks for, and a budget re-measured to the same value is the proof.
#
# `mess-runde` raised again on 2026-09-05, same reason as the first time and
# with the numbers this time: the path measured 18 625 of 18 644 on `main` —
# nineteen tokens of room — and „Ink-Clearance an die Feder" adds its two
# register rows, a pre-registration and its result, which is the standard shape
# of a booked arm (LF10, LF11, LF12, J5, S1 and K-F all carry the pair). 518
# tokens for the two, the rows already tightened once. Deleting a row to buy the
# room is the one move the register forbids, and shortening a finding until it
# fits is how a register stops being readable — so: re-measured at 19 143 and
# given the documented 10 % headroom, like every other path. Still no licence
# for prose: the Stand blocks, §7.11 and `verfahren.md` are the pieces this
# gate is actually watching, and they did not move.
#
# `mess-runde` raised a third time on 2026-09-06, same shape as before and with
# the same accounting. The path measured 20 545 of 21 057 — 512 tokens of room —
# and „Übergänge S2" (the Unstetigkeits-Sensor) adds the standard pair: a
# pre-registration and its result, hence two register rows. 649 tokens for the
# two, both already condensed once after this gate refused the first draft (the
# result row alone was 380 before the trim). The alternatives are the ones the
# register forbids or the ones that make it useless — deleting a row, or
# shortening a finding until it fits. So: re-measured at 21 194 and given the
# documented 10 % headroom. The watched pieces did not move; §7.11 and the two
# Stand blocks this arm touches got shorter, not longer, because a walked rescue
# path replaces an open one instead of being appended to it.
#
# And a fourth time the same day, from a branch that had cut its own raise
# against the pre-#558 number: „Kringel-Landmarke" adds ONE register row, not
# the usual pair, because that round is a sensor rather than an arm. The row
# costs 527 and is dense — every clause carries a number the entry owns (46
# loops, the two class cuts, the state shares, 24 of 27, 34 of 63, 19 topology
# losses, the two byte-identity readings) — and it was tightened twice before
# either raise. Two raises on one day is not a licence, it is two rounds landing
# together: the sum is measured ONCE here, after the merge (21 722 for all three
# register rows), rather than added up from two branches that each measured
# without the other. The entry itself needed no raise; it was trimmed to 4 500
# against the unchanged 4 503 ceiling, which is where a growing entry belongs.
#
# And a fifth time, by the branch that adopts the J4 exit trim — for ONE row,
# the second of the standard pair whose first (the round) main's raise above
# already absorbed. An adoption plus a declared re-baseline is exactly the shape
# the register exists to index: which switch flipped, on which root, what the
# two headlines did, and what a reader must not assume unchanged. The row was
# condensed twice before this raise (487 → ~305), the §7.11 row it needs was
# rewritten shorter than the version it replaces, and the branch DROPPED its own
# earlier raise to 23 567 when main's landed — a value cut against the pre-#558
# number, so keeping it would have LOWERED the budget main had just measured.
# Measured here after that merge, with every row of all four rounds in: 24 077,
# plus the documented 10 %. Four raises in one day is not a licence either; it
# is four rounds landing on one register, each measured once, after the others.
#
# `mess-runde-route` raised for the FIRST time, on the same day, by the third of
# those rounds: „Laufform LF15" measures a Kette knob (`chain_seed="chart"`), so
# it owes `verfahren-kette.md` its ledger line — and that page is the widest
# route, with three tokens of room. A ledger line is the one thing this path
# cannot avoid growing by: it is how a route says what was tried on it and what
# came out, one row per arm, and the alternative is a route page that stops
# recording. Re-measured after the merge and given the documented 10 % headroom,
# like every other path. `mess-runde` is not raised a fifth time in the same
# breath: the raise above already covers this round's two register rows and its
# §7.9/§7.11 rows, which is what the headroom is for.
#
# NOT raised a sixth time, by „Übergänge J6" (die Nahtverhandlung) — recorded
# because a raise that did NOT happen is the more useful precedent. That round
# adds what the doctrine asks of an arm that closes as a negative: the standard
# register pair, its §7.9 rescue-path row and its §7.11 open-arms row. Against
# the pre-merge number those four wanted 616 tokens more than the room left,
# and the branch had a raise written. Then the adoption above landed, its own
# raise was measured with every row of four rounds in, and the merged path
# comes out at 25 176 against 26 484 — 1 308 of room. So the raise was dropped
# rather than stacked: a budget is measured after the merge, once, or two
# branches each raise for the other's rows. The §7.11 side is a wash by
# construction anyway — the J4 row's open conversion (1) is answered by this
# arm in the same edit, so an open arm is rewritten rather than a new one
# appended — and the round owes no route ledger line: it measures a composer
# switch, not a Duell route.
#
# NOT raised again by „Kette R3 Zwei-Züge-Modell" (`sep07`), and that is the
# second half of the precedent above. That round owes `verfahren-kette.md` a
# ledger line — it measures a Kette knob — and against the PRE-MERGE budget the
# line cost 138 over, so the branch had a raise to 6947 written and measured.
# Then LF15's raise landed, which had re-measured the same page after ITS merge,
# and the merged path comes out at 6636 against 6890: 254 of room, the ledger
# line included. So the raise was dropped rather than stacked, exactly as J6's
# was above. What stays from it is the discipline it followed: the row was
# condensed once before any raise was written (the first draft cost 220), and
# it still carries both halves of an unusual verdict — a mechanism that meets
# its geometric target completely and fails on execution — because a ledger
# that records only the verdict is one nobody can act on.
#
# `mess-runde` AND `mess-runde-route` raised together on 2026-09-07 by „Kette
# R3c Binnenflächen-Bedingung im Solve", and the accounting is the one the
# entries above set. R3c is the conversion R3 named, so it owes exactly what
# the doctrine asks of a booked arm: the standard register pair (a
# pre-registration and its result), a `verfahren-kette.md` ledger line — it
# measures a Kette knob — and its §7.11 rows. The §7.11 side is not a wash this
# time: the round CLOSES R3's conversion (3) and files two arms that did not
# exist before it („der Mittelachsen-Term (R4)" and „eine Abnahmeregel je
# SCHLEIFE im Folger"), both of which the round's own numbers are the evidence
# for, plus the correction of the „Lotse-Karte nach der J4-Adoption" row — the
# Kette was NOT exempt from A37, and the row said it was. Every one of those is
# a row a later reader needs; deleting one to buy headroom is the thing the
# register forbids. Both rows were condensed once before this raise was written
# (the register result row cost 690 in its first draft, the ledger line 460).
# Re-measured with everything in: `mess-runde` 27 848 and `mess-runde-route`
# 7 038, each plus the documented 10 %.
#
# `mess-runde-route` raised once more on 2026-09-07 by „Kette K-E" — the
# humanbench tie-breaker the K-E family named as its first rescue path. It
# measures `mark_claim`, a Kette knob, so it owes `verfahren-kette.md` its
# ledger line; and the line has to carry a finding that inverts the family's
# own record, not just a verdict: on the v5 stack the same formulation leaves
# TWO aiou losers instead of the four it was rejected for in `aug21`. A ledger
# that recorded „round built" and dropped that would send the next reader to
# the `aug21` numbers as if they still held. The row was condensed three times
# before this raise was written (610 → 380 → 300 tokens) and the standing
# v6-candidate paragraph shortened alongside it; `mess-runde` is NOT raised —
# its register row fits in the headroom that budget already has. Re-measured
# with everything in: 7 765, plus the documented 10 %.
#
# `mess-runde-eintrag` raised for the FIRST time on 2026-09-07, by „Laufform
# LF16" — and the reason is the shape of that entry, not its prose. It carries
# what the doctrine asks of an ADOPTION (what flipped, what deliberately did
# not, the base and its acceptance) AND a full pre-registration of the judging
# round the adoption's write waits on, because splitting them would put an
# adoption and its own instrument in two entries that only make sense together.
# The ceiling it met was never measured against that shape: 4 503 comes from
# rounds that book one thing. The entry was condensed FOUR times against it
# (4 592 → 4 548 → 4 532 → 4 514 → 4 500) and passed at exactly +0 — then the
# PR review found a residual the fixed-point claim owes a reader (the
# harvestability gate still composes with the rows; measured 189 verdicts, 0
# disagreements), which is 125 tokens no later reader can do without. At that
# point the gate had stopped separating a paragraph from a rewrite, which is
# the state the `werkzeug-abschnitt` note above already calls out. So:
# re-measured at 4 507 and given the documented 10 % headroom, like every other
# path. What this does NOT license is a longer NARRATIVE — the trims above
# stay, and an entry that books one thing has no business near this ceiling.
#
# `mess-runde-route` raised a THIRD time the same day, by „Komma-Ausschluss",
# which landed beside K-E and LF16 rather than after them — the rounds ran in
# parallel and their raises met in the merge, so this number is measured on the
# merged page and not on any branch. That round re-baselines the word root, so
# `verfahren-kette.md` owes two things that live nowhere else: its Stand block
# must name the root the numbers were measured on (an old digest there is
# exactly the failure the `--expect-root` sensor exists to prevent), and its
# ledger owes the dated row for the re-measurement, the same shape
# „Re-Baseline auf der LF12-Wurzel" carries above it. Together they cost 231.
# The Stand paragraph was condensed twice before this raise was written (369,
# then 275, then 231) and the ledger row keeps only what a later reader must
# be able to act on: that the route is provably unmoved, and the one measured
# reason why the ink-evidence mask could not have removed the punctuation
# itself. `mess-runde-eintrag` is not raised for it — the entry sits at 2 842,
# well under LF16's ceiling. Re-measured on the merged page: 8 163, plus the
# documented 10 %.
#
# `mess-runde` raised with it, and the reason is the parallelism rather than
# any one round: THREE §14 rounds landed on 2026-09-07 (K-E, LF16 and this
# one), each owing the register the one row per entry that table exists for,
# and the 213 tokens of headroom the budget had left do not stretch to three.
# This round's share is ~500 across the whole path — a register row, a headline
# ledger row (it moves a headline, so the ledger owes the digest of the root it
# was measured on), two Stand rows in `verfahren.md`, and the Stand sentences
# in `qualitaetsmetrik.md` and `tintenfolger.md` that name the new root. The
# register row was condensed three times before this raise was written (394 →
# 230 → 160) and the ledger row twice (224 → 180); neither can shed the digest
# or the counter-finding without becoming an index nobody can act on, and
# deleting a row to buy headroom is what the register forbids. Re-measured with
# everything in: 30 920, plus the documented 10 %.
#
# `mess-runde` raised again on 2026-09-09 by „Kette K-G Saat-Registrierung",
# and the reason is a coupling between two of these budgets rather than prose.
# A round that pre-registers AND measures owes the register TWO rows, because
# `mess-runde-eintrag` is what forced the split: as one section the entry
# measured 7 942 against a 4 957 ceiling, so it became „Diagnose +
# Vorregistrierung" and „gemessen" the way every two-part round of this
# campaign is written — and the register, which carries exactly one row per
# section, then pays twice for one arm. On top of that the round leaves §7.11
# two rows (the conditional-seed conversion, and the noise-floor row it had to
# rewrite because K-G is the first start-point arm to clear that block). Its
# whole share of the path is ~1 080 tokens: ~880 in the two register rows and
# ~200 in §7.11; `verfahren.md` and the Stand blocks are untouched apart from
# one date. The register rows were condensed THREE times before this raise was
# written (1 562 → 1 194 → 1 118 → 1 055 characters, and 2 080 → 1 685 →
# 1 580 → 1 501), the §7.11 rows once, and the Kette ledger row and the
# `werkzeuge.md` tool line were cut until `mess-runde-route` and
# `werkzeug-abschnitt` fit their existing budgets rather than being raised
# with it. What the rows cannot shed is the finding itself — that the arm
# heals the word the judge named and damages the one he called good — without
# becoming an index that sends a reader into a 266 k-token file to learn what
# a round decided. Note also that main stood at 33 950 against 34 012, i.e.
# 62 tokens of room: the budget was already spent by the campaign's own
# cadence, not by this round. Re-measured with everything in: 35 098, plus the
# documented 10 %.
#
# `mess-runde` raised again on 2026-09-09, and again by parallelism rather than
# by any one round: three PRs landed on the same path that evening — round 9's
# register row and its Kette ledger line (#585), the Übergänge process page
# with the Stand and ledger rows that come with a fifth route (#586), and the
# `d`-row arm's own row here — onto the 62 tokens of headroom the path had
# left. This branch's share is 468: a register row and the two `tintenfolger.md`
# §7.11 rows (the open arm's Stand, rewritten from "offen" to "gebaut", and the
# author step the round now waits on). The register row was condensed twice
# before this raise was written (540 → 296 → 226), the author-step row once,
# and `mess-runde-eintrag` is NOT raised — the entry itself was trimmed
# paragraph by paragraph instead, to 4 956 against its 4 957 ceiling, twice
# to pay for a review finding it had to record. What is left cannot go
# without making the index unusable: which round is built and unjudged, that
# the row is byte-identical to the judged one, and that a write is waiting on a
# human. Re-measured on the merged page: 34 418, plus the documented 10 %.
#
# The two raises above were written on two branches against the same main
# (#587 the `d` row, #588 K-G); merged together, the path carries both rounds,
# so the ceiling is the re-measurement with BOTH in, plus the documented 10 % —
# neither branch's own number, and not their sum. Re-measured on the merged
# tree: 35 616.
#
# Four paths raised together on 2026-09-11 by the Wissens-PR, which books the
# THREE rounds of 10–11 September at once — the night loop on fechten · kann ·
# unter, the Welle (three builds) and the Tintenpfad arms plus combination —
# because the author asked whether everything learned is documented well
# enough to combine, and the honest answer was that code and glossary were in
# the repo while the journal, the route page and the rescue paths were not.
# The accounting is the one above, re-measured once on this tree with all
# three rounds in, plus the documented 10 %:
#
# `mess-runde` (39 178 → 43 761): three register rows, one per round — the
# night loop has no pre-registration entry to pair with, so it is ONE row,
# not the standard pair —, the Kandidat paragraph in `tintenfolger.md`'s Stand
# block (three lines, the block ends at 39 of its 40), a Tintenpfad row in
# `verfahren.md`, and eight §7.11 open-arm rows, which is what three rounds
# with a candidate each leave behind. The three journal entries themselves
# were first trimmed to 4 952 · 4 764 · 4 831 against the 4 957 ceiling.
#
# `mess-runde-eintrag` (4 957 → 5 584), same PR, verifier round: all three
# entries record the author's instruction that NO §14 entry be written before
# he accepts a sheet, and then ARE §14 entries — a later reader needs the one
# sentence that resolves that (the entries were written on the author's
# question of the evening of 2026-09-11; the numbers stay cited, not booked).
# That sentence, plus the disambiguation of „das schlechteste Wort" (worst
# delta vs worst absolute), takes the night-loop entry to 5 076; re-measured
# plus the documented 10 %. An entry over 5 000 tokens is the signal that the
# next round of this size splits its entry (as `Laufform LF17` did on sep09).
#
# `mess-runde-route` (8 795 → 10 487): `verfahren-kette.md` stood at 8 786 of
# 8 795 — nine tokens of room — and owes two ledger lines this time, one per
# Kette round (the night loop's seven switches; the Wellen-Basis as Hook A of
# the chain solver). A route page that stops recording is the one outcome
# this path exists to prevent.
#
# `mandatory` (60 852 → 67 091) and `doku` (7 937 → 8 748): `docs/index.md` is
# on the mandatory list and in the doku path, it carries exactly one row per
# file, and this PR adds two files (the Tintenpfad route page and the research
# note) — so two rows, plus the count in the map's own head. The path stood at
# four tokens of room; the research row was shortened once before this raise.
#
# `doku` (8 748 → 9 646) raised 2026-12-18 by the API body bound (PR #709):
# `dokument-status.md` names, per doc, the code whose change obliges a
# re-read, and `frontend-stack.md` §5 now owns the body bound and the
# middleware order — so its row gains `api/body_*.py` and the stack in
# `api/main.py` (a review finding: without them the limits table goes stale
# unnoticed). The addition was cut to a glob and three words first; the path
# stood at 21 tokens over. Re-measured at 8 769 plus the documented 10 %.
#
# `komposition` (9 680 → 10 756) raised 2026-09-18 by the path form of the
# word reads: `write-api.md` is the contract every `/write/*` change updates,
# and this one adds two routes (`/write/word/{text}` and `…/{text}.svg`) and
# one error body (`no_query_string`) — a table row, one paragraph and the
# narrow bucket's cell. The path stood at ~100 tokens of room. The additions
# were cut first (the row from eleven clauses to four, the 422 section from a
# heading with a JSON example to one paragraph, 10 168 → 9 778); the story
# behind them — the client that drops query strings, why the path wins in the
# limiter — moved to the glossary, which no reading path carries whole.
# Re-measured at 9 778, plus the documented 10 %.
#
# `frontend` (15 018 → 17 778) raised 2026-09-19 by the Ebenen-/Rollen-Token.
# design-system.md is the BINDING build spec and carries a table per token
# group; this adds the group that says which colour an overlay layer and a role
# may wear, on which ground, and with which stroke — plus the Strichart-Regel
# („Rollen-Etikett + Position + Strichart", and the texts name no colours). It
# is read-path by construction and by evidence: the seven files that carried
# overlay hexes and the nine German strings that named colours in prose (counted
# in this branch's own diff of `app/src/locales/de/admin.ts`) were all written
# by readers of this doc who found no rule here. The path stood at 364
# tokens of room. The addition was cut first (two tables merged into one, the
# per-token contrast columns dropped to the test that enforces them, the mono
# paragraph and the §7 rows tightened) and lands at +1 508 proxy tokens for the
# whole doc; the numbers themselves live in `app/src/styles/paper.test.ts`, not
# here. Re-measured at 16 162, plus the documented 10 %.
#
# `werkbank` (5 166 → 5 786) raised 2026-09-19 by the Buchstaben-Arbeitsliste.
# The path carries `frontend-stack.md` §2 „für die Admin-Routen", and §2 is the
# route MAP: a route that gains four URL parameters and turns its overview from
# a card wall into a work list has to change its row there, or the map stops
# being one. The path stood at FIFTEEN tokens of room — the Eigenhand
# `?reiter=`-Split of the same day (#622) had grown the neighbouring row — so
# no wording of this change could have passed. The row was cut first, three
# times: the per-parameter value lists, the „unbekannte Werte fallen zurück"
# rule and the module names all moved to the glossary entry „Arbeitsliste",
# which no reading path carries whole, leaving the row +338 characters for a
# route whose behaviour changed completely. Re-measured at 5 260, plus the
# documented 10 %.
#
# `werkbank` (5 786 → 6 137) raised again the SAME DAY by the Scope-Leiste —
# the third Phase-1 PR to touch the same route table. It adds the one thing
# that table did not say: `h=`, the hand, optional on EVERY admin route, which
# is the Werkbank reader's own business because the Korb links he follows now
# carry it. Beside it, two rewritten rows: the Vorlage is named in the
# Scope-Leiste rather than in a header chip, and the hand left `EigenhandView`
# for the admin scope (always the Vorlage's script, V19). The raise above had
# left twelve tokens of room, so every one of those sentences failed the gate.
# All three were cut before this raise — `h=` from eight clauses to four, the
# Eigenhand row from four sentences to two, and the storage key, the candidate
# union and the fallback order moved to the glossary („Hand-Stil-Kopplung"),
# which no reading path carries whole. What survived the cut beyond the row
# itself is one clause the reader cannot do without: `h=` is carried, not
# adopted — a Korb link states the hand it was filed under and does not switch
# the workbench to it. Re-measured at 5 579, plus the documented 10 %.
#
# `frontend` (17 778 → 19 689) raised 2026-09-19 by the Arbeitslisten of the
# Übergänge and the Wörter — the last two of the three overviews, and the
# fourth Phase-1 PR to touch the same route table. Both rows describe routes
# whose behaviour changed completely: a card wall became a work list, the
# matrix cell stopped drawing a picture and started stating its counters in
# words, and the two routes gained four and six URL axes. A route map that
# does not say that has stopped being one — the same argument the `werkbank`
# raise of this morning made for the Buchstaben row. The path stood at 267
# tokens of DEBT, not room, because the Ebenen-/Rollen-Token raise and the
# Scope-Leiste had both landed on it the same day. The rows were cut first,
# by 146 tokens: the per-parameter value lists (sort, status, reiter, the
# three chip tokens) and the „`reiter` heißt überall …" rule moved to the
# glossary („Arbeitsliste"), which no reading path carries whole, and the
# rule was in any case already stated once in the Eigenhand row above. What
# survived the cut is the route MAP's own job: which parameters each route
# takes, that a cell carries counters and no image, and that `l=` alone is
# the anchor letter rather than half a pair. Re-measured at 17 899, plus the
# documented 10 %.
#
# `frontend` (19 689 → 22 795) raised 2026-09-19 by the keyboard round — the
# last Phase-1 PR, and the first thing in this doc that is a BEHAVIOUR spec
# rather than a token table. §9.5 („Tastatur") is genuinely new binding
# content: what a roving list does with each key, why a wrapping grid gets no
# vertical movement, that the order ‹ › walks is the overview's and therefore
# has to be printed, and where the Kurztasten may not fire. None of it is
# derivable from the code by a reader who has not already read the code, which
# is the test this doc applies to itself. The path stood at SIXTEEN tokens of
# room — the two Arbeitslisten raises of the same day had taken the rest — so
# no wording of this section could have passed.
#
# Cut twice before this raise, by 200 tokens: the measured targets-with-token
# vs targets-without numbers behind the `--admin` split moved to the script
# header that produced them (`app/scripts/touch-targets.mjs`), where they belong
# and where no reading path carries them; the three prose paragraphs of §9.5
# were tightened to the rules themselves, with the reasoning that is not a rule
# dropped; and the two new inventory rows were halved. What is left and could
# not be: §9.5 also has to carry the ARIA half of the rule — a container that
# owns one tab stop needs a composite role, and which of the two surfaces gets
# one — because that is exactly the kind of omission a later reader would
# otherwise repeat. Re-measured at 20 723, plus the documented 10 %.
#
# `mandatory` (67 091 → 74 325) raised 2026-09-20. The path was ALREADY over on
# `origin/main` before this PR touched it — 67 553 against 67 091, +462 — which
# is how #645 („a German Fachbegriff … may be an identifier") landed: it grew
# `sprachregelung.md` by a whole section, §5, and that file is on the mandatory
# list. The growth is not waste. §5 is the answer to a standing contradiction
# between the written rule and merged code, and it is exactly the kind of thing
# a session has to know BEFORE it names anything — which is the definition of
# this path. This PR adds 15 tokens on top (one `kurzglossar.md` entry for the
# Trainingssatz, one `docs/index.md` clause), and cutting 462 tokens of someone
# else's freshly-decided doctrine to get a gate green would be the wrong repair.
# Re-measured at 67 568, plus the documented 10 %. The next PR on this path
# inherits real room and the duty to spend it carefully: `kurzglossar.md` is now
# 12 678 tokens and its own Stand block already warns that the next entry should
# be paid for by one falling below the threshold.
#
# `mess-runde` (43 761 → 48 475) raised 2026-09-24 by the own-hand follower
# input ladder („Folger-Eingabe-Leiter `sep24`"). The path stood at FOUR tokens
# of room — every round since `sep11` had landed on it — so no register row
# could have passed, and a round without one fails `docs_register` instead.
# This one owes a register row and two `tintenfolger.md` §7.11 rows (the
# R-gate/R-split arm it leaves open, and R-price on the strip). All three were
# cut before this raise: the register row from two findings and three caveats
# to the one number pair that decides it, the §7.11 rows to one clause each;
# the detail lives in the entry and in §7.9, which no reading path carries
# whole. The same PR then lands the pre-registration „Stufe 3 gezielt:
# R-gate + R-split `sep24b`" as its own commit before any arm runs — one more
# register row and a Stand update of the same §7.11 row — and that is meant to
# fit inside this ceiling, not to raise it again. Re-measured at 44 068, plus
# the documented 10 %.
#
# `frontend` (22 795 → 25 136) raised 2026-12-20 by the statistics page
# (`/statistik`, statistik-seite.md §10 PR 7). A new public route owes its row
# in BOTH route tables this path carries — design-system.md §6 and
# frontend-stack.md §2 — or the route map stops being one; the path stood at
# a handful of tokens of room, so no wording of either row could have passed. Both rows
# were cut first, twice, to the route, its name, `noindex` and the `/stats`
# 301; the build detail (tiles, decay rule, the day strip, the anchors) lives
# in the plan's §10 entry and the glossary („Statistik-Seite",
# „Tagesstreifen"), which no reading path carries whole. `werkbank`, which
# carries frontend-stack.md §2 too, still fits. Re-measured at 22 851, plus
# the documented 10 %.
BUDGETS: dict[str, int] = {
    "mandatory": 74_325,
    "mess-runde": 48_475,
    "mess-runde-route": 10_487,
    "mess-runde-eintrag": 5_584,
    "glyph-optimierung": 8_504,
    "komposition": 10_756,
    "frontend": 25_136,
    "werkbank": 6_137,
    "werkzeug": 713,
    # Raised 2026-09-07 by „Kette R3 Zwei-Züge-Modell": the path is „the one
    # tool your change is about", and its widest section is the bench/lab
    # inventory — the one place a NEW tool has to be named, which is that
    # section's whole job. `tools/pairlab/zweizuege.py` is one, and on main the
    # section stood at 4066 against 4073, i.e. seven tokens of room, so any tool
    # added anywhere in that family would fail this gate. The entry was cut to
    # four lines (switch, default, what it reports) before this raise, and the
    # alternative — a tools/ directory the inventory stops listing — is the one
    # this doc exists to prevent. Re-measured at 4134 plus the documented 10 %.
    # Raised again on 2026-09-11 by the night loop (fechten · kann · unter):
    # the follower gained SEVEN switches in one night, and the inventory has
    # to name each one or the next reader finds a `--help` the doc does not
    # know. The entry was cut to one sentence of switch names plus the five
    # glossary terms before this raise (the first draft was three times as
    # long); the section stood at 4547 exactly, so every switch name failed
    # the gate. Re-measured at 4669 plus the documented 10 %.
    # Raised again on 2026-09-12 by the Wellen-Basis building-block PR: the
    # section stood at 5131 of 5136 — five tokens of room — from the
    # `mess-runde-route` cut of 2026-09-11 above, too little for any tool
    # line. The entry was cut to the switch name, the glossary pointer and
    # „Vorgabe AUS" (three earlier drafts named `--wave-arc`/`--wave-report`
    # too and each still failed). Re-measured at 5162 plus the documented 10 %.
    # Raised again the same day by the „Schlange" building-block PR, landing
    # on top of the Wellen-Basis entry above: the entry for
    # `tools/pairlab/schlange` (a second, stand-alone follower beside the
    # chain) was kept to one bullet (what it is, that it carries no switch in
    # existing code, its call line, a pointer to the glossary) rather than
    # repeating the mechanism prose the glossary entry already carries.
    # Re-measured at 5266 plus the documented 10 %; the review round then
    # added a clause to that bullet (the §14 numbers predate the
    # `seed_curve` corner fix, so the checked-in module no longer reproduces
    # them) and the BLAS pin the glossary's call line already carried, which
    # puts the section at 5326 — still inside this ceiling.
    # Raised a third time on 2026-09-12 by the Tintenpfad adoption (A45): the
    # tool's DEFAULTS moved, which is read-path by construction — a reader who
    # does not see the eight switches runs a different follower and does not
    # know it — and `--legacy-p6` is the only way back to the stand every
    # ledger row of `sep11`/`sep12` was measured against. The entry was
    # condensed twice against the ceiling before that raise (5470 → 5377 →
    # 5354, the second pass dropped the §14 pointers the route page already
    # carries). That number and the two above it were each measured against
    # the same PRE-MERGE section, so no one of them covers another's entry:
    # re-measured once on the MERGED section — Wellen-Basis and Schlange
    # beside the Tintenpfad adoption — at 5581 plus the documented 10 %.
    "werkzeug-abschnitt": 6_139,
    "doku": 9_646,
}

# --- Stand blocks ------------------------------------------------------------

STAND_BLOCK_MIN_TOKENS = 10_000
STAND_BLOCK_MIN_LINES = 12
# The upper bound matters as much as the lower one: a Stand block is read
# INSTEAD of the file, so one that grows into an essay is a second copy of the
# doc — the thing this whole package removed.
STAND_BLOCK_MAX_LINES = 40
# The one limit `check` does not enforce — the weekly `fresh` run does (rule 5
# in the module docstring). A week is fine enough for it: the limit is thirty
# days, so a block is named at most six days after it crossed.
STAND_BLOCK_MAX_AGE_DAYS = 30

# Only `lebend` docs owe a Stand block and a fresh date: they are the ones
# claiming to describe the current state. A `bindend` decision or an
# `umgesetzt-historisch` protocol is as true as the day it was written, and
# bumping its date would be noise.
FRESH_STATUS = "lebend"

_STATUS = re.compile(r"\*\*Status \((?P<date>\d{4}-\d{2}-\d{2})\): (?P<word>[\w-]+)")


class BudgetError(ValueError):
    """A file the gate needs is missing or malformed."""


def _read(root: Path, path: Path) -> str:
    return (root / path).read_text(encoding="utf-8")


def mandatory_docs(root: Path = REPO_ROOT) -> list[Path]:
    """The docs `CLAUDE.md` calls mandatory, read out of `CLAUDE.md` itself.

    Parsed rather than duplicated so that the list and its budget cannot drift:
    adding a bullet raises the measured sum, which is exactly the moment the
    author should see a number.
    """
    text = _read(root, CLAUDE_MD)
    try:
        start = text.index(LIST_HEADING)
        end = text.index(LIST_END, start)
    except ValueError as exc:  # pragma: no cover - a renamed heading
        raise BudgetError(
            f"{CLAUDE_MD}: cannot find the mandatory list between '{LIST_HEADING}' and '{LIST_END}'"
        ) from exc
    section_text = text[start:end]
    found: list[Path] = []
    # The list opens with „Start at `docs/index.md`" — a pointer, not a bullet,
    # and just as mandatory as the bullets under it.
    for match in re.findall(r"Start at `(docs/[\w./-]+\.md)`", section_text):
        found.append(Path(match))
    for line in section_text.split("\n"):
        if not line.startswith("- `docs/"):
            continue
        # Only the SUBJECT of the bullet counts — everything before the em dash
        # that opens its description. A description regularly names further
        # docs („the FULL vocabulary stays `glossar.md`"), and counting those
        # would put a doc on the list that the list explicitly takes off it.
        subject = line.split(" — ", 1)[0]
        for match in re.findall(r"`(docs/[\w./-]+\.md)`", subject):
            path = Path(match)
            if path not in found:
                found.append(path)
    if not found:
        raise BudgetError(f"{CLAUDE_MD}: the mandatory list names no docs — did its bullet shape change?")
    return found


def stand_block(text: str) -> list[str]:
    """The status blockquote directly under the H1, as its lines."""
    lines = text.split("\n")
    start = next((i for i, line in enumerate(lines) if line.startswith(">")), None)
    if start is None or start > 4:
        return []
    end = next((i for i in range(start, len(lines)) if not lines[i].startswith(">")), len(lines))
    return lines[start:end]


def section(text: str, prefix: str) -> str:
    """The section whose heading starts with `prefix`, ending at the next heading of its level."""
    level = prefix[: len(prefix) - len(prefix.lstrip("#"))] + " "
    lines = text.split("\n")
    start = next((i for i, line in enumerate(lines) if line.startswith(prefix)), None)
    if start is None:
        raise BudgetError(f"no section starting with {prefix!r}")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(level)), len(lines))
    return "\n".join(lines[start:end])


def register_head(text: str) -> str:
    """A journal's head: everything down to its first entry after the index tables."""
    lines = text.split("\n")
    end = next((i for i, line in enumerate(lines) if re.match(r"^### (?!Register|Headline)", line)), len(lines))
    return "\n".join(lines[:end])


def piece_text(root: Path, piece: Piece) -> str:
    text = _read(root, piece.path)
    if piece.selector == "whole":
        return text
    if piece.selector == "stand":
        return "\n".join(stand_block(text))
    if piece.selector == "register":
        return register_head(text)
    return section(text, piece.selector)


def cost(root: Path, pieces: tuple[Piece, ...]) -> int:
    return sum(proxy_tokens(piece_text(root, piece)) for piece in pieces)


def measure(root: Path = REPO_ROOT) -> dict[str, int]:
    """Every budgeted quantity, in proxy tokens."""
    out = {"mandatory": sum(proxy_tokens(_read(root, doc)) for doc in mandatory_docs(root))}
    for name, pieces in PATHS.items():
        out[name] = cost(root, pieces)
    for name, widest in WIDEST.items():
        out[name] = widest(root)
    return out


# --- the three rules ---------------------------------------------------------


def check_budgets(root: Path = REPO_ROOT) -> list[str]:
    problems: list[str] = []
    measured = measure(root)
    for name, value in measured.items():
        budget = BUDGETS.get(name)
        if budget is None:
            problems.append(f"reading path '{name}' has no budget in tools/docs_budget BUDGETS")
        elif value > budget:
            problems.append(
                f"'{name}' costs {value} proxy tokens, over its budget of {budget} "
                f"(+{value - budget}). Either move the growth out of the read path, or raise the "
                "budget deliberately in tools/docs_budget and say why in the PR"
            )
    for name in BUDGETS:
        if name not in measured:
            problems.append(f"budget '{name}' measures nothing — a reading path was renamed or removed")
    return problems


def _stand_heads(root: Path) -> Iterator[tuple[Path, list[str], re.Match[str] | None]]:
    """Every doc over the Stand-block threshold: its path, its head, and the status line in that head.

    Both Stand-block rules walk exactly this — the form in the gate, the age on
    the calendar — so they cannot come to disagree about which docs are large.
    """
    for path in sorted((root / DOCS).rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        if proxy_tokens(text) < STAND_BLOCK_MIN_TOKENS:
            continue
        block = stand_block(text)
        yield path.relative_to(root), block, _STATUS.search("\n".join(block))


def _stand_date(status: re.Match[str]) -> dt.date | None:
    """The date a status line carries, or `None` when its digits are no calendar date."""
    try:
        return dt.date.fromisoformat(status.group("date"))
    except ValueError:
        return None


def check_stand_blocks(root: Path = REPO_ROOT) -> list[str]:
    """Rule 2: the FORM of a Stand block — everything about it that a diff can break.

    How OLD the block is, is deliberately not asked here. That is rule 5,
    `stale_stand_blocks`, and it runs on a schedule instead of on a PR.
    """
    problems: list[str] = []
    for rel, block, status in _stand_heads(root):
        if status is None:
            problems.append(f"{rel}: over {STAND_BLOCK_MIN_TOKENS} tokens and carries no dated status blockquote")
            continue
        if status.group("word") != FRESH_STATUS:
            continue
        if len(block) < STAND_BLOCK_MIN_LINES:
            problems.append(
                f"{rel}: {len(block)} status lines — a `{FRESH_STATUS}` doc this large owes a Stand block "
                f"of at least {STAND_BLOCK_MIN_LINES} (what holds · what is open · where the detail lives)"
            )
        elif len(block) > STAND_BLOCK_MAX_LINES:
            problems.append(
                f"{rel}: {len(block)} status lines, over the {STAND_BLOCK_MAX_LINES}-line cap — a Stand block "
                "is read instead of the file, so past that length it becomes a second copy of it. Move the "
                "detail into a section and leave the anchor"
            )
        # Part of the form, not of the age: the weekly check counts from this
        # date, and a date nobody can count from would drop the doc out of it
        # without a word.
        if _stand_date(status) is None:
            problems.append(
                f"{rel}: the Stand block is dated {status.group('date')}, which is no calendar date — "
                "the weekly freshness check has nothing to count from"
            )
    return problems


def map_rows(root: Path = REPO_ROOT) -> list[str]:
    """The doc each row of `docs/index.md` points at, in order."""
    rows: list[str] = []
    for line in _read(root, INDEX).split("\n"):
        if not line.startswith("| ["):
            continue
        first_cell = line.strip("|").split("|")[0]
        rows += re.findall(r"\]\(([^)#]+\.md)\)", first_cell)
    return rows


def check_map(root: Path = REPO_ROOT) -> list[str]:
    problems: list[str] = []
    listed = map_rows(root)
    on_disk = {str(p.relative_to(root / DOCS)) for p in (root / DOCS).rglob("*.md")}
    seen: dict[str, int] = {}
    for row in listed:
        seen[row] = seen.get(row, 0) + 1
    for row, count in sorted(seen.items()):
        if count > 1:
            problems.append(f"{INDEX}: '{row}' has {count} rows — the map carries exactly one per file")
    for missing in sorted(on_disk - set(listed)):
        problems.append(f"{INDEX}: no row for docs/{missing} — a doc nobody can find from the map is invisible")
    for stale in sorted(set(listed) - on_disk):
        problems.append(f"{INDEX}: a row points at docs/{stale}, which does not exist")
    return problems


# --- the fourth rule: every jump lands ---------------------------------------

# Directories that are not documentation: dependencies, build output and the
# committed prerender snapshots (generated HTML, not prose).
# `temp` and `ds-bundle` are gitignored local folders (round builds, scans,
# unpacked downloads, the design-system bundle); the gate has no business
# reading them — a macOS resource fork in `temp` is not even UTF-8 (2026-09-07).
_SKIP_DIRS = {"node_modules", ".git", "dist", "coverage", ".venv", "prerender", "temp", "ds-bundle"}
# `[text](target)`, with the `!` of an image excluded and an optional title.
_MD_LINK = re.compile(r"(?<!!)\[[^\]\n]*\]\((?P<target>[^)\s]+)(?:\s+\"[^\"]*\")?\)")
_ABSOLUTE = ("http://", "https://", "mailto:", "tel:")


def github_slug(text: str) -> str:
    """The anchor GitHub gives a heading — the same rule `tools/docs_register` uses."""
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.replace("*", "")
    out: list[str] = []
    for ch in text.strip().lower():
        if ch == " ":
            out.append("-")
        elif ch in "-_":
            out.append(ch)
        elif unicodedata.category(ch)[0] in ("L", "N", "M"):
            out.append(ch)
    return "".join(out)


def anchors_of(text: str) -> set[str]:
    """Every `#fragment` a markdown file offers, duplicates numbered as GitHub does.

    Fenced code blocks are skipped: a `# comment` inside one is a comment, not a
    heading, and counting it would invent anchors that do not exist.
    """
    seen: dict[str, int] = {}
    out: set[str] = set()
    in_code = False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line.startswith("#"):
            continue
        slug = github_slug(line.lstrip("#").strip())
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        out.add(slug if not n else f"{slug}-{n}")
    return out


def check_links(root: Path = REPO_ROOT) -> list[str]:
    problems: list[str] = []
    anchors: dict[Path, set[str]] = {}
    for path in sorted(root.rglob("*.md")):
        if any(part in _SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(root)
        for match in _MD_LINK.finditer(text):
            target = match.group("target")
            if target.startswith(_ABSOLUTE):
                continue
            line = text[: match.start()].count("\n") + 1
            file_part, _, fragment = target.partition("#")
            dest = path if not file_part else (path.parent / file_part).resolve()
            if not dest.exists():
                problems.append(f"{rel}:{line}: link to a file that does not exist: {target}")
                continue
            if not fragment or dest.suffix != ".md":
                continue
            if dest not in anchors:
                anchors[dest] = anchors_of(dest.read_text(encoding="utf-8"))
            if fragment not in anchors[dest]:
                problems.append(f"{rel}:{line}: dead anchor: {target}")
    return problems


def check_all(*, root: Path = REPO_ROOT) -> list[str]:
    """The PR gate: rules 1 to 4, each read off the files alone. Rule 5 stays out of it."""
    return check_budgets(root) + check_stand_blocks(root) + check_map(root) + check_links(root)


# --- the fifth rule: fresh — on the calendar, and so not in the gate ----------


@dataclass(frozen=True)
class StaleStandBlock:
    """A large `lebend` doc whose Stand block is dated further back than the limit allows."""

    path: Path
    dated: dt.date
    age_days: int

    @property
    def problem(self) -> str:
        """Rule 5 in the words the other four use: one line, naming the doc and what to do about it."""
        return (
            f"{self.path.as_posix()}: the Stand block is dated {self.dated.isoformat()}, {self.age_days} days ago. "
            f"A `{FRESH_STATUS}` doc claims to describe the current state — re-read it against the code and "
            "date it again (bumping the date alone is the one thing that makes this check worthless)"
        )


def stand_block_dates(root: Path = REPO_ROOT) -> dict[Path, dt.date]:
    """The date of every Stand block that owes freshness — one entry per large `lebend` doc.

    A head the gate refuses (no status line, digits that are no date) is left
    out: that is `check_stand_blocks`' finding, made on the PR that writes it.
    This side asks one question only, how old.
    """
    dates: dict[Path, dt.date] = {}
    for rel, _, status in _stand_heads(root):
        if status is None or status.group("word") != FRESH_STATUS:
            continue
        dated = _stand_date(status)
        if dated is not None:
            dates[rel] = dated
    return dates


def stale_stand_blocks(dates: Mapping[Path, dt.date], *, today: dt.date) -> list[StaleStandBlock]:
    """Those of `dates` that lie more than `STAND_BLOCK_MAX_AGE_DAYS` before `today`, oldest first.

    `today` is required, without a default, on purpose: nothing in this module
    reads the wall clock. The one caller that does is the `fresh` command, and
    a test hands in whichever day it wants to ask about.
    """
    stale = [StaleStandBlock(path=path, dated=dated, age_days=(today - dated).days) for path, dated in dates.items()]
    return sorted(
        (block for block in stale if block.age_days > STAND_BLOCK_MAX_AGE_DAYS),
        key=lambda block: (block.dated, block.path),
    )


def freshness_issue_body(stale: Sequence[StaleStandBlock], *, today: dt.date) -> str:
    """The text of the reminder issue for these Stand blocks: markdown, English, GitHub-facing.

    One paragraph per line, unwrapped — an issue body renders a single newline
    as a line break, so a paragraph wrapped for the editor would break
    mid-sentence on the page. Where the run that wrote it can be found is the
    workflow's to add; it is the only part this function cannot know.
    """
    if not stale:
        raise ValueError("no stale Stand block — there is no issue to write")
    count = f"{len(stale)} Stand block{' is' if len(stale) == 1 else 's are'}"
    paragraphs = [
        f"As of {today.isoformat()}, {count} dated more than {STAND_BLOCK_MAX_AGE_DAYS} days ago:",
        # The shape of these lines is a contract: before it touches the issue,
        # the weekly workflow greps for a line opening with "- `docs/", so that
        # a run which failed WITHOUT naming a doc — a crash, a checkout gone
        # wrong — can neither open the reminder nor replace its list with
        # nothing. `tests/test_docs_freshness_workflow.py` holds the two together.
        "\n".join(
            f"- `{block.path.as_posix()}` — dated {block.dated.isoformat()}, {block.age_days} days ago"
            for block in stale
        ),
        f"A Stand block is what a session reads instead of the file, and a `{FRESH_STATUS}` doc claims to describe "
        "the current state. A date past the limit says that claim has not been held against the code for more "
        "than a month.",
        "**For each doc: re-read it against the code, correct what no longer holds, then date the Stand block "
        "again.** Bumping the date alone is the one thing that makes this check worthless.",
        "No pull request is blocked by this: a Stand block's age is checked by the weekly run of "
        "`.github/workflows/docs-freshness.yml`, not by the PR gate. That run rewrites this text for as long as "
        "any Stand block is over the limit, so notes belong in comments, and it closes the issue once none is. "
        "`uv run python -m tools.docs_budget fresh` answers the same question locally.",
    ]
    return "\n\n".join(paragraphs) + "\n"
