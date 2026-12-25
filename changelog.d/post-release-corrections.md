### Changed

- **The release skill says up front what a cloud session cannot do.** Pushing
  the tag and publishing the GitHub release both answer 403 there, found only
  after the merge of `v0.29.0`. The skill now names both steps as the author's
  before the merge is asked for, and keeps the check afterwards as its own. It
  also describes the one grouped **Dependencies:** line that a cut gets by
  hand, because Dependabot PRs carry no fragment.

### Fixed

- **`training_set --draw` no longer denies that `.env` is read.** Its refusal
  told the author to export `KURRENTSCHRIFT_ARCHIVE` because "the eigenhand
  tools do not read .env" — they have since #411. The message now offers both
  places, and the four docs that repeated the sentence are corrected, the
  measurement journal by a dated note under the entry rather than in its text.
- **Two more statements the `v0.29.0` read-through found wrong, corrected in
  the docs and comments.** The Content-Security-Policy ran report-only on the
  nonce path for about 30 hours, not 40. And not every tool that reads a fixture
  root names it: the word bench, the trace tools, `laufform.harvest` and
  `eigenhand.spans --check` do, while `werkzeuge.md` now lists the ones that do
  not. One released `0.29.0` entry, on the span assigner, still says that every
  such tool does; it stays as published.
