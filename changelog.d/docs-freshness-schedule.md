### Changed

- **A Stand block's age is asked once a week, not on every pull request.**
  The limit itself is unchanged — the Stand block of a large `lebend` doc may
  be dated at most 30 days ago — but it has left the PR gate:
  `uv run python -m tools.docs_budget check`, the CI job „Docs-Budget" and
  the pytest run that holds the real tree against it no longer look at how
  old the date is. A date crosses its limit because the calendar moved, not
  because a diff did. After the repository had rested from 2026-09-25, both
  checks were red on EVERY pull request from 2026-10-05 on, each of
  Dependabot's weekly bumps included, in the end over nine Stand blocks none
  of them had touched — and a gate that is red for everybody at once teaches
  exactly what the rule exists to prevent: reading past a red check, or
  bumping a date without re-reading the doc. By the owner's decision of
  2026-12-10 the age is asked by `uv run python -m tools.docs_budget fresh`
  instead (`--as-of YYYY-MM-DD` judges another day), which
  `.github/workflows/docs-freshness.yml` runs every Monday. That run keeps ONE
  issue, titled `Stand blocks are due for a re-read`: opened when the first
  Stand block crosses the limit, rewritten in place on every run while any is
  over it, closed with a comment once none is. What stays in the gate is
  everything a diff can break — the budgets, the Stand block's form (dated,
  12 to 40 lines), the docs map, every link and anchor — and nothing in it
  reads the wall clock any more, which `tests/test_docs_budget.py` holds it
  to. The workflow's two issue scripts are executed against a stand-in `gh`
  in `tests/test_docs_freshness_workflow.py`, because a scheduled workflow
  cannot run before it is on the default branch.

### Fixed

- **A Stand block dated with an impossible day no longer crashes the docs
  gate.** A head such as `**Status (2026-02-30): lebend.**` matched the status
  pattern and then raised an uncaught `ValueError` inside `check`. It is now
  reported as a problem of the Stand block's form, on the PR that writes it —
  the weekly check counts from that date and would otherwise drop the doc
  without a word.
