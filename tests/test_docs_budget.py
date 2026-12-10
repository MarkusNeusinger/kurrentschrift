"""Unit tests for the reading-cost gate, and for the freshness check beside it.

The gate exists because the mandatory reading list grew to 110 997 tokens one
paragraph at a time and nobody noticed until it was measured (2026-09-04). Each
rule is pinned here against a synthetic docs tree — a budget blown, a Stand
block too short or too long, a map row missing or doubled, a dead anchor — plus
one run against the repository's real files, which is the call the CI job makes.

The fifth rule, how OLD a Stand block may be, is tested apart from the other
four because it is apart from them: it is the only one that depends on a day,
and since 2026-12-10 it is not part of the gate. Every test hands that day in.
None reads the wall clock, and `no_clock` makes sure the gate cannot either —
while it could, this file's own run against the real tree went red on a date
instead of on a diff.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from types import SimpleNamespace

import pytest

from tools import docs_budget as db
from tools.docs_budget import __main__ as cli


CLAUDE = """# CLAUDE.md

## Read these before substantive work

Start at `docs/index.md`.

- `docs/concepts/vision.md` — the vision, and it also names `docs/reference/glossar.md` in passing
- `docs/reference/kurzglossar.md` + `docs/reference/datenablage.md` — two subjects in one bullet

**Reading paths per track** (a table follows):

| Track | Read | tokens |
|---|---|---|
| Frontend | `design-system.md` | 1k |
"""

INDEX = """# Dokumentation

> **Status (2026-09-04): lebend.** Die Karte.

| Doc | Wofür |
|---|---|
| [concepts/vision.md](concepts/vision.md) | Die Vision |
| [reference/kurzglossar.md](reference/kurzglossar.md) | Die Kurzfassung |
| [reference/glossar.md](reference/glossar.md) | Das volle Glossar |
| [reference/datenablage.md](reference/datenablage.md) | Der `/data`-Baum |
| [index.md](index.md) | Diese Karte |
"""

SMALL = "# Titel\n\n> **Status (2026-09-04): lebend.** Klein genug.\n\nProsa.\n"


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    """A throwaway tree with a CLAUDE.md, a map and four small docs."""
    (tmp_path / "docs" / "concepts").mkdir(parents=True)
    (tmp_path / "docs" / "reference").mkdir(parents=True)
    (tmp_path / "CLAUDE.md").write_text(CLAUDE, encoding="utf-8")
    (tmp_path / "docs" / "index.md").write_text(INDEX, encoding="utf-8")
    for rel in ("concepts/vision.md", "reference/kurzglossar.md", "reference/glossar.md", "reference/datenablage.md"):
        (tmp_path / "docs" / rel).write_text(SMALL, encoding="utf-8")
    return tmp_path


def _big(status: str = "lebend", date: str = "2026-09-04", stand_lines: int = 20) -> str:
    """A doc over the Stand-block threshold, with a head of the requested length."""
    head = "\n".join(f"> Zeile {i} des Stand-Blocks mit genug Text, damit sie zählt." for i in range(stand_lines - 1))
    body = "\n".join(f"Absatz {i}: " + "Übergangsraum Schwellzug Laufform Kettenfit Duktus. " * 12 for i in range(200))
    return f"# Groß\n\n> **Status ({date}): {status}.** Der Kopf.\n{head}\n\n{body}\n"


# The status line `_big()` writes by default, and a head line that carries none.
STATUS_LINE = "> **Status (2026-09-04): lebend.** Der Kopf."
NO_STATUS_LINE = "> Ein Kopf, der keinen Status nennt."


def _write_big(
    repo: Path, *, name: str = "gross.md", status: str = "lebend", date: str = "2026-09-04", stand_lines: int = 20
) -> None:
    """Put a doc over the Stand-block threshold into the synthetic tree."""
    (repo / "docs" / "reference" / name).write_text(_big(status, date, stand_lines), encoding="utf-8")


@pytest.fixture()
def no_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    """Any read of the wall clock inside `tools.docs_budget` fails the test that asks for this.

    The module reaches the calendar through its `dt` name only, so that name is
    swapped for one whose `date` still parses the date of a Stand block but
    refuses to say what day it is.
    """

    class NoClock(dt.date):
        @classmethod
        def today(cls) -> dt.date:
            raise AssertionError("the PR gate read the wall clock")

    monkeypatch.setattr(db, "dt", SimpleNamespace(date=NoClock))


# --- rule 1: the budgets -----------------------------------------------------


def test_the_mandatory_list_is_read_out_of_claude_md(repo: Path) -> None:
    # Not duplicated in the module: adding a bullet must move the measured sum.
    assert db.mandatory_docs(repo) == [
        Path("docs/index.md"),
        Path("docs/concepts/vision.md"),
        Path("docs/reference/kurzglossar.md"),
        Path("docs/reference/datenablage.md"),
    ]


def test_a_doc_named_only_in_a_bullets_description_is_not_on_the_list(repo: Path) -> None:
    # `glossar.md` appears inside the vision bullet's text. Counting it would put
    # 57 000 tokens back on a list that deliberately took them off.
    assert Path("docs/reference/glossar.md") not in db.mandatory_docs(repo)


def test_a_blown_budget_fails(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(db, "PATHS", {})
    monkeypatch.setattr(db, "WIDEST", {})
    monkeypatch.setattr(db, "BUDGETS", {"mandatory": 10})
    problems = db.check_budgets(repo)
    assert any("over its budget" in p for p in problems)


def test_a_budget_without_a_path_is_reported(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # A renamed path would otherwise stop being measured in silence — the budget
    # would stay green while nothing behind it is counted.
    monkeypatch.setattr(db, "PATHS", {})
    monkeypatch.setattr(db, "WIDEST", {})
    monkeypatch.setattr(db, "BUDGETS", {"mandatory": 10_000, "weg": 1})
    assert any("measures nothing" in p for p in db.check_budgets(repo))


def test_the_variable_half_of_a_path_is_budgeted_too() -> None:
    """„Plus the one you need" must be bounded, or the path is not.

    Three reading paths end in a pick — the route's page, the entry a round
    cites, the section of the tool being changed. Measuring only the fixed half
    would let the variable half grow without ever tripping the gate, while the
    success line claims every path is inside its budget.
    """
    measured = db.measure()
    for name in db.WIDEST:
        assert name in measured, f"{name} is declared but never measured"
        assert name in db.BUDGETS, f"{name} is measured but has no budget"
        assert measured[name] > 0


def test_the_proxy_is_deterministic_and_scales_with_length() -> None:
    text = "Übergangsraum und Schwellzug, zweimal gezählt."
    assert db.proxy_tokens(text) == db.proxy_tokens(text)
    assert db.proxy_tokens(text * 3) > db.proxy_tokens(text)


def test_the_proxy_splits_german_compounds() -> None:
    # A 13-letter compound is not one token, and a proxy that said so would make
    # every German doc look cheaper than it reads.
    assert db.proxy_tokens("Übergangsraum") > db.proxy_tokens("Raum")


# --- rule 2: the form of a Stand block ---------------------------------------


def test_a_large_lebend_doc_owes_a_stand_block(repo: Path) -> None:
    _write_big(repo, stand_lines=3)
    assert any("owes a Stand block" in p for p in db.check_stand_blocks(repo))


def test_a_well_formed_stand_block_passes(repo: Path) -> None:
    _write_big(repo)
    assert db.check_stand_blocks(repo) == []


def test_a_stand_block_that_grew_into_an_essay_fails(repo: Path) -> None:
    # The cap is the point of the exercise: a block read INSTEAD of the file
    # stops helping the moment it becomes a second copy of it.
    _write_big(repo, stand_lines=60)
    assert any("over the 40-line cap" in p for p in db.check_stand_blocks(repo))


def test_a_large_doc_without_a_status_line_fails(repo: Path) -> None:
    (repo / "docs" / "reference" / "gross.md").write_text(_big().replace(STATUS_LINE, NO_STATUS_LINE), encoding="utf-8")
    assert any("carries no dated status blockquote" in p for p in db.check_stand_blocks(repo))


def test_a_date_nobody_can_count_from_fails_the_form(repo: Path) -> None:
    # The regex takes any ten digits in date shape. A 30th of February would
    # pass the gate and then drop the doc out of the weekly check in silence —
    # so it is refused here, on the PR that writes it.
    _write_big(repo, date="2026-02-30")
    (problem,) = db.check_stand_blocks(repo)
    assert "2026-02-30" in problem
    assert "no calendar date" in problem


def test_only_lebend_docs_owe_a_stand_block(repo: Path) -> None:
    # A `bindend` decision does not describe a moving state, so its head may
    # stay the three lines it always was.
    _write_big(repo, status="bindend", stand_lines=3)
    assert db.check_stand_blocks(repo) == []


def test_a_small_doc_owes_nothing(repo: Path) -> None:
    assert db.check_stand_blocks(repo) == []


def test_the_gate_does_not_ask_how_old_a_stand_block_is(repo: Path, no_clock: None) -> None:
    """The owner's decision of 2026-12-10, as the property that must not come back.

    A Stand block dated ten years ago is well-formed. Whether it is due for a
    re-read is a question about the calendar, and a calendar condition is not a
    property of a diff: no PR causes it, none can honestly cure it. So the gate
    answers the same for this tree on any day it is asked.
    """
    _write_big(repo, date="2016-01-01")
    assert db.check_stand_blocks(repo) == []


# --- rule 3: the map ---------------------------------------------------------


def test_a_doc_without_a_map_row_fails(repo: Path) -> None:
    (repo / "docs" / "reference" / "neu.md").write_text(SMALL, encoding="utf-8")
    assert any("no row for docs/reference/neu.md" in p for p in db.check_map(repo))


def test_a_map_row_for_a_deleted_doc_fails(repo: Path) -> None:
    (repo / "docs" / "reference" / "glossar.md").unlink()
    assert any("does not exist" in p for p in db.check_map(repo))


def test_a_doubled_map_row_fails(repo: Path) -> None:
    index = (repo / "docs" / "index.md").read_text(encoding="utf-8")
    (repo / "docs" / "index.md").write_text(
        index + "| [reference/glossar.md](reference/glossar.md) | noch einmal |\n", encoding="utf-8"
    )
    assert any("has 2 rows" in p for p in db.check_map(repo))


def test_the_synthetic_map_agrees(repo: Path) -> None:
    assert db.check_map(repo) == []


# --- rule 4: every jump lands ------------------------------------------------


def test_a_link_to_a_missing_file_fails(repo: Path) -> None:
    (repo / "docs" / "reference" / "glossar.md").write_text(SMALL + "\nSiehe [nirgends](weg.md).\n", encoding="utf-8")
    assert any("does not exist" in p for p in db.check_links(repo))


def test_a_dead_anchor_fails(repo: Path) -> None:
    (repo / "docs" / "reference" / "glossar.md").write_text(
        SMALL + "\nSiehe [dorthin](kurzglossar.md#gibt-es-nicht).\n", encoding="utf-8"
    )
    assert any("dead anchor" in p for p in db.check_links(repo))


def test_a_live_anchor_passes(repo: Path) -> None:
    (repo / "docs" / "reference" / "kurzglossar.md").write_text(SMALL + "\n## Ein Abschnitt\n", encoding="utf-8")
    (repo / "docs" / "reference" / "glossar.md").write_text(
        SMALL + "\nSiehe [dorthin](kurzglossar.md#ein-abschnitt).\n", encoding="utf-8"
    )
    assert db.check_links(repo) == []


def test_a_gitignored_local_folder_is_never_read(repo: Path) -> None:
    """`temp/` and `ds-bundle/` are local scratch: a macOS resource fork there is not even UTF-8 (2026-09-07)."""
    for folder in ("temp", "ds-bundle"):
        nested = repo / folder / "unpacked"
        nested.mkdir(parents=True)
        (nested / "._README.md").write_bytes(b"\x00\x05\x16\x07\x00\x02\x00\x00Mac OS X \xb0")
        (repo / folder / "notes.md").write_text("Siehe [nirgends](weg.md).\n", encoding="utf-8")
    assert db.check_links(repo) == []


def test_a_heading_inside_a_fenced_block_is_no_anchor() -> None:
    # `# comment` in a shell example is a comment; counting it would invent an
    # anchor and let a genuinely dead link pass.
    text = "# Titel\n\n```bash\n# nur ein Kommentar\n```\n\n## Echt\n"
    assert db.anchors_of(text) == {"titel", "echt"}


@pytest.mark.parametrize(
    ("heading", "anchor"),
    [
        ("Kill-Kriterien", "kill-kriterien"),
        ("Was gemessen wird — und in welchem Rahmen", "was-gemessen-wird--und-in-welchem-rahmen"),
        ("§5 Werkbank und Prozess", "5-werkbank-und-prozess"),
    ],
)
def test_the_slug_matches_githubs_rule(heading: str, anchor: str) -> None:
    assert db.github_slug(heading) == anchor


# --- the repository itself ---------------------------------------------------


def test_the_repository_itself_passes(no_clock: None) -> None:
    """The call the CI job makes — and its answer is a property of the tree alone.

    From 2026-10-05 to 2026-12-10 this test was red on every pull request: it
    held the dates of the Stand blocks against the day it happened to run on.
    With `no_clock`, a clock read anywhere under `check_all` now fails here by
    name, on the PR that adds it, instead of a month later by date.
    """
    assert db.check_all() == []


def test_every_path_doc_is_named_in_the_reading_path_table() -> None:
    """The table in `CLAUDE.md` and `PATHS` describe the same reading paths.

    `PATHS` is data and the table is prose, so they cannot be generated from one
    another; what can be pinned is that no file is measured which the table
    never mentions, and vice versa.
    """
    text = (db.REPO_ROOT / db.CLAUDE_MD).read_text(encoding="utf-8")
    start = text.index(db.LIST_END)
    table = text[start : text.index("**Read situatively**", start)]
    for pieces in db.PATHS.values():
        for piece in pieces:
            assert piece.path.name in table, f"{piece.path.name} is measured but named in no reading path"


# --- rule 5: a fresh Stand block — on the calendar, outside the gate ---------

DATED = dt.date(2026, 9, 4)
GROSS = Path("docs/reference/gross.md")
# A day on which every date these tests write is years past the limit.
YEARS_LATER = dt.date(2030, 1, 1)


def _stale(repo: Path, today: dt.date) -> list[db.StaleStandBlock]:
    """Rule 5 over a synthetic tree, asked about the day the test names."""
    return db.stale_stand_blocks(db.stand_block_dates(repo), today=today)


def test_the_walk_dates_every_large_lebend_doc(repo: Path) -> None:
    _write_big(repo, date=DATED.isoformat())
    assert db.stand_block_dates(repo) == {GROSS: DATED}


def test_only_lebend_docs_owe_a_fresh_date(repo: Path) -> None:
    # A `bindend` decision is as true as the day it was written; demanding a
    # monthly date bump on it would train everyone to bump dates without reading.
    _write_big(repo, status="bindend", date="2026-01-01")
    assert _stale(repo, YEARS_LATER) == []
    # The status word is what decides: the same doc, the same date, `lebend`.
    _write_big(repo, status="lebend", date="2026-01-01")
    assert [block.path for block in _stale(repo, YEARS_LATER)] == [GROSS]


def test_a_small_doc_owes_no_fresh_date(repo: Path) -> None:
    # The four docs of the synthetic tree are `lebend` and dated — but small,
    # so they carry a status line and no Stand block that could go stale.
    assert _stale(repo, YEARS_LATER) == []


def test_a_head_the_gate_refuses_is_not_judged_for_its_age(repo: Path) -> None:
    # No status line, or digits that are no date: `check` reports both on the
    # PR that writes them. The weekly run must not crash on either — a
    # traceback there would hide every other stale Stand block of that week.
    (repo / "docs" / "reference" / "ohne.md").write_text(_big().replace(STATUS_LINE, NO_STATUS_LINE), encoding="utf-8")
    _write_big(repo, name="falsch.md", date="2026-02-30")
    assert _stale(repo, YEARS_LATER) == []


@pytest.mark.parametrize(
    ("age", "stale"),
    [
        (0, False),  # dated the day it is asked about
        (30, False),  # exactly at the limit, which is still inside it
        (31, True),  # one day over
    ],
)
def test_a_stand_block_is_stale_from_the_day_after_the_limit(age: int, stale: bool) -> None:
    found = db.stale_stand_blocks({GROSS: DATED}, today=DATED + dt.timedelta(days=age))
    assert [block.age_days for block in found] == ([age] if stale else [])


def test_a_stale_stand_block_is_named_with_its_date_and_its_age(repo: Path) -> None:
    _write_big(repo, date="2026-07-01")
    (block,) = _stale(repo, dt.date(2026, 9, 4))
    assert block.problem.startswith("docs/reference/gross.md: ")
    assert "dated 2026-07-01" in block.problem
    assert "65 days ago" in block.problem
    # The instruction is what makes the check worth having: without it the
    # cheapest way to turn the line green is to bump the date and read nothing.
    assert "re-read it against the code" in block.problem
    assert "bumping the date alone" in block.problem


def test_the_longest_overdue_stand_block_comes_first() -> None:
    dates = {
        Path("docs/reference/a.md"): dt.date(2026, 8, 1),
        Path("docs/reference/b.md"): dt.date(2026, 6, 1),
        Path("docs/concepts/c.md"): dt.date(2026, 8, 1),
    }
    found = db.stale_stand_blocks(dates, today=dt.date(2026, 12, 10))
    assert [block.path.name for block in found] == ["b.md", "c.md", "a.md"]


# --- the reminder issue ------------------------------------------------------

TWO_STALE = {Path("docs/reference/a.md"): dt.date(2026, 8, 1), Path("docs/reference/b.md"): dt.date(2026, 6, 1)}


def _issue(dates: dict[Path, dt.date], today: dt.date = dt.date(2026, 12, 10)) -> str:
    return db.freshness_issue_body(db.stale_stand_blocks(dates, today=today), today=today)


def test_the_issue_lists_every_stale_doc_with_its_date() -> None:
    body = _issue(TWO_STALE)
    assert body.startswith("As of 2026-12-10, 2 Stand blocks are dated more than 30 days ago:\n\n")
    assert (
        "- `docs/reference/b.md` — dated 2026-06-01, 192 days ago\n"
        "- `docs/reference/a.md` — dated 2026-08-01, 131 days ago\n"
    ) in body


def test_the_issue_carries_the_instruction_that_makes_the_check_worth_having() -> None:
    body = _issue({GROSS: dt.date(2026, 6, 1)})
    assert body.startswith("As of 2026-12-10, 1 Stand block is dated more than 30 days ago:")
    assert "re-read it against the code, correct what no longer holds, then date the Stand block again" in body
    assert "Bumping the date alone is the one thing that makes this check worthless." in body


def test_no_paragraph_of_the_issue_is_wrapped() -> None:
    # An issue renders a single newline as a line break, so a paragraph wrapped
    # for the editor would break in the middle of its sentences on the page.
    for paragraph in _issue(TWO_STALE).strip().split("\n\n"):
        assert "\n" not in paragraph or all(line.startswith("- `docs/") for line in paragraph.split("\n"))


def test_there_is_no_issue_to_write_without_a_stale_stand_block() -> None:
    with pytest.raises(ValueError, match="no stale Stand block"):
        db.freshness_issue_body([], today=dt.date(2026, 12, 10))


# --- the `fresh` command -----------------------------------------------------

LIMIT_DAY = DATED + dt.timedelta(days=db.STAND_BLOCK_MAX_AGE_DAYS)
DAY_AFTER = LIMIT_DAY + dt.timedelta(days=1)


@pytest.fixture()
def two_stand_blocks(monkeypatch: pytest.MonkeyPatch) -> dict[Path, dt.date]:
    """Hand the `fresh` command two Stand blocks to judge, the older one dated `DATED`."""
    dates = {Path("docs/reference/alt.md"): DATED, Path("docs/reference/neu.md"): DATED + dt.timedelta(days=10)}
    monkeypatch.setattr(cli, "stand_block_dates", lambda: dates)
    return dates


def test_fresh_exits_0_while_every_stand_block_is_inside_the_limit(
    two_stand_blocks: dict[Path, dt.date], capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["fresh", "--as-of", LIMIT_DAY.isoformat()]) == 0
    out = capsys.readouterr().out
    assert "2 Stand blocks" in out
    assert "nothing is due for a re-read" in out


def test_fresh_exits_1_the_day_after_and_names_the_doc(
    two_stand_blocks: dict[Path, dt.date], capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["fresh", "--as-of", DAY_AFTER.isoformat()]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "docs/reference/alt.md: the Stand block is dated 2026-09-04, 31 days ago" in captured.err
    assert "neu.md" not in captured.err


def test_fresh_issue_body_prints_the_issue_and_nothing_else(
    two_stand_blocks: dict[Path, dt.date], capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["fresh", "--issue-body", "--as-of", DAY_AFTER.isoformat()]) == 1
    captured = capsys.readouterr()
    assert captured.out == _issue(two_stand_blocks, DAY_AFTER)
    assert captured.err == ""


def test_fresh_issue_body_prints_nothing_when_nothing_is_stale(
    two_stand_blocks: dict[Path, dt.date], capsys: pytest.CaptureFixture[str]
) -> None:
    # The weekly workflow reads an empty stdout as „there is no issue to
    # write" — so a fresh tree must not produce a body that merely says so.
    assert cli.main(["fresh", "--issue-body", "--as-of", LIMIT_DAY.isoformat()]) == 0
    assert capsys.readouterr().out == ""


def test_without_as_of_fresh_asks_the_wall_clock(
    two_stand_blocks: dict[Path, dt.date], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # The call the weekly workflow makes, and the one place in the package
    # where reading the clock is the point.
    class Clock(dt.date):
        @classmethod
        def today(cls) -> dt.date:
            return DAY_AFTER

    monkeypatch.setattr(cli, "dt", SimpleNamespace(date=Clock))
    assert cli.main(["fresh"]) == 1
    assert "31 days ago" in capsys.readouterr().err


def test_fresh_refuses_to_pass_by_judging_nothing(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # A walk that finds no Stand block at all — a renamed status word, a moved
    # docs tree — would report „nothing is stale", and the weekly run would
    # close the reminder on the strength of it.
    monkeypatch.setattr(cli, "stand_block_dates", lambda: {})
    assert cli.main(["fresh", "--as-of", "2026-12-10"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "judged nothing" in captured.err


def test_the_real_tree_gives_the_weekly_run_something_to_judge(capsys: pytest.CaptureFixture[str]) -> None:
    """The one run of `fresh` against the repository's own files — still without a wall clock.

    The day asked about is counted from the files: whatever dates the Stand
    blocks carry when this runs, the oldest of them is exactly at the limit on
    that day, so the answer never depends on when the test runs.
    """
    dates = db.stand_block_dates()
    assert dates, "no large `lebend` doc under docs/ — the weekly check would judge nothing"
    limit_day = min(dates.values()) + dt.timedelta(days=db.STAND_BLOCK_MAX_AGE_DAYS)
    assert cli.main(["fresh", "--as-of", limit_day.isoformat()]) == 0
    assert capsys.readouterr().out.startswith(f"{len(dates)} Stand block")
