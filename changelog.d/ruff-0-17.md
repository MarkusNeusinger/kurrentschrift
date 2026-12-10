### Changed

- **Ruff 0.17.6, with the four imports it reads differently.** Ruff 0.17
  leaves a trailing pragma comment (`# noqa`, `# type: ignore`) out of the
  line width when its import sorter (I001) decides whether an import fits on
  one line — the rule its formatter already followed — so four wrapped
  imports whose first line carries a `noqa` now belong on one line:
  `tests/test_core_laufform.py`, `tools/glyphlab/cases.py`,
  `tools/glyphlab/derive.py` and `tools/tracebench/candidates.py`. 0.16.7
  asks for the wrapped form back, so no tree passes both and the lock moves
  in the same commit as the edit. Every `noqa` stays on the line its rule
  reports, and `uv.lock` changes in the ruff entry only. That disagreement
  held Dependabot's python-minor PR #687 red at „Ruff lint", fourteen other
  updates with it.
- **Ruff arrives in a Dependabot PR of its own.** `.github/dependabot.yml`
  gives `ruff` its own group ahead of `python-minor`, which now also excludes
  it. The linter is a gate as well as a dependency: a release can change its
  verdict on an unchanged tree, and the code edit that answers it now travels
  with that one bump instead of holding a dozen unrelated ones red.

### Fixed

- **A red lint step no longer hides the test suite.** In the CI job „Backend
  (ruff + pytest)" the format check and pytest now run whenever the
  dependencies installed, whatever `ruff check` found, and any red step still
  fails the job. Before, a lint failure skipped the suite, so the fourteen
  other updates in #687 never reached a test in CI.
