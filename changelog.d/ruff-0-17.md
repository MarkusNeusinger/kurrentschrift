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
