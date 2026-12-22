### Changed

- **The agent files match the repository and the cloud container again.**
  `/open-pr`, `/dependabot`, `/release` and `/prime` sent a cloud session to
  GitHub tools that do not exist there. `/open-pr` §0 now finds out where it
  runs with one call and gives the REST form of every step.
- **The guides no longer copy figures that drift.** The token column of the
  reading paths and the entry counts of the glossary and the journal are gone
  from `CLAUDE.md` and `.github/copilot-instructions.md`;
  `tools.docs_budget report` prints what a path costs, and a test keeps new
  copies out.

### Fixed

- **Skills no longer pass a check that did not run.** The licence audit names a
  shallow clone, where its history checks see nothing, and `/verify-core` and
  `/optimize-glyphs` report a missing fixture root as „not run". `/verify-core`
  also expects a slant of 90° for an upright stroke, not 0°.
- **The snapshot runbook names what a snapshot leaves out:** the paths drawn by
  hand in `eigenhand_strips.pfade`, and the two commands that file them.
