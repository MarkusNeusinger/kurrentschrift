### Added

- **`/health` names the running revision.** `version` moves only with a
  release, so nobody outside Google Cloud could tell whether a merge was live.
  The new field `revision` ends in the id of the Cloud Build that deployed it,
  the same id the commit's `deploy-api` check shows; only a revision made by
  hand has none. The deploy's smoke test asserts it before traffic moves.

### Changed

- **The Dependabot skill recommends PRs on the same lock file one at a time.**
  Each was tested without the other, and after two merges at once nothing says
  which bump broke the site.

### Fixed

- **Two quick merges no longer deploy at the same time.** Cloud Build started
  one build per push side by side, and whichever finished last stayed live,
  even if it was the older commit. On 2026-12-10 three API deploys overlapped
  and one failed. Both deploys now wait, after building and before anything
  shared is touched, until no older deploy of the same service is left
  (`infra/cloudbuild/wait_turn.py`). If the queue cannot be read, the deploy
  stops and the old state stays live. Every step now has its own time limit, so
  a hung one cannot block the queue for long.
