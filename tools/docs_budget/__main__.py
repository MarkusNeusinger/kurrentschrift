"""`python -m tools.docs_budget` — the reading-cost gate, and the freshness check beside it.

    uv run python -m tools.docs_budget check                       # the four rules (the PR gate)
    uv run python -m tools.docs_budget report                      # the table, for setting a budget
    uv run python -m tools.docs_budget fresh                       # Stand blocks past their re-read limit today
    uv run python -m tools.docs_budget fresh --as-of 2027-01-15    # …or on the day you name

`check` reads the committed files and nothing else, so its verdict is a property
of the diff. `fresh` is the one command that also reads the calendar, which is
why it is not part of `check`: it runs once a week from
`.github/workflows/docs-freshness.yml` and exits 1 when a Stand block is over
the limit — or when it found no Stand block to judge at all — and 0 otherwise.

Checks only; nothing here writes a file, touches a remote or reads a database.
The rules and the reason they exist are in `__init__`'s docstring.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys

from tools.docs_budget import (
    BUDGETS,
    STAND_BLOCK_MAX_AGE_DAYS,
    BudgetError,
    check_all,
    freshness_issue_body,
    measure,
    stale_stand_blocks,
    stand_block_dates,
)


def _fail(message: str) -> None:
    # GitHub turns the `::error::` line into an annotation on the PR's checks tab.
    prefix = "::error::" if os.environ.get("GITHUB_ACTIONS") else "error: "
    print(f"{prefix}{message}", file=sys.stderr)


def cmd_check(_: argparse.Namespace) -> int:
    try:
        problems = check_all()
    except BudgetError as exc:
        _fail(str(exc))
        return 1
    if problems:
        for problem in problems:
            _fail(problem)
        return 1
    measured = measure()
    head = measured["mandatory"]
    print(
        f"mandatory reading list {head} proxy tokens (budget {BUDGETS['mandatory']}); "
        "every reading path inside its budget, every large lebend doc carrying its Stand block, "
        "the map one row per file, every jump lands"
    )
    return 0


def cmd_report(_: argparse.Namespace) -> int:
    try:
        measured = measure()
    except BudgetError as exc:
        _fail(str(exc))
        return 1
    width = max(len(name) for name in measured)
    print(f"{'what':<{width}}  {'proxy':>7}  {'budget':>7}  headroom")
    for name, value in measured.items():
        budget = BUDGETS.get(name, 0)
        print(f"{name:<{width}}  {value:>7}  {budget:>7}  {budget - value:+8d}")
    return 0


def cmd_fresh(args: argparse.Namespace) -> int:
    # The one wall-clock read in this package. `check` must never grow one: a
    # date crossing its limit is not a property of any diff (`__init__`, rule 5).
    today = args.as_of or dt.date.today()
    dates = stand_block_dates()
    if not dates:
        # A walk that found nothing would pass by judging nothing — and the
        # weekly run would then close the reminder on the strength of it.
        _fail("no large `lebend` doc found under docs/ — the freshness check judged nothing")
        return 1
    stale = stale_stand_blocks(dates, today=today)
    if args.issue_body:
        # stdout carries the issue text and nothing else, so an empty stdout can
        # only mean „nothing is stale" or „this crashed" — never half an issue.
        if stale:
            sys.stdout.write(freshness_issue_body(stale, today=today))
        return 1 if stale else 0
    if stale:
        for block in stale:
            _fail(block.problem)
        return 1
    print(
        f"{len(dates)} Stand block{'' if len(dates) == 1 else 's'}, none dated more than "
        f"{STAND_BLOCK_MAX_AGE_DAYS} days before {today.isoformat()} — nothing is due for a re-read"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m tools.docs_budget", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="budgets, the form of the Stand blocks, the map and every link — the PR gate")
    check.set_defaults(func=cmd_check)
    report = sub.add_parser("report", help="what each reading path costs today")
    report.set_defaults(func=cmd_report)
    fresh = sub.add_parser(
        "fresh", help="Stand blocks dated past the re-read limit — the weekly check, never the PR gate"
    )
    fresh.add_argument(
        "--as-of",
        type=dt.date.fromisoformat,
        metavar="YYYY-MM-DD",
        help="judge the dates against this day instead of today (which Stand blocks fall due by then)",
    )
    fresh.add_argument(
        "--issue-body",
        action="store_true",
        help="print the text of the reminder issue instead of one line per doc (what the weekly workflow files)",
    )
    fresh.set_defaults(func=cmd_fresh)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
