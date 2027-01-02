### Added

- **The Spitzenregel: a stage after the follower that re-lays tips and
  crossings.** The Tintenpfad rides the medial axis of the ink, and where two
  strokes run into each other that axis is not where the pen was: it turns round
  before the tip and bends both strokes towards each other at a crossing.
  `tools.pairlab.tip_rule` reads a candidate file, marks those stretches and
  lays them anew from the clean strokes on either side; order, lifts and the
  input file stay as they are. On five plate words that it was not built on it
  passed all five gates registered beforehand: corners cut off 20 → 4 of 60,
  distance to the hand better in 5 of 5, crossing and retrace errors 14 → 7.
  Measurement layer only: it runs on no stored path yet, and on the author's own
  hand it is untested.
- **A sensor for the corners a path cuts off.** `tools.tracebench.corners`
  counts the tips of a hand-made trace that a candidate passes at more than half
  a pen width, and the candidate's own tips that lie beside the hand's path. The
  trace bench's distance moves with that error but cannot say where it sits, and
  the Tintentreue does not see it at all.
- **`--split confirm-a` for the trace bench and its picture page.** `--split
  confirm` opens both confirmation sets at once, so there was no way to measure
  on set A without breaking the seal on set B. The bench now says so when it
  runs.

### Changed

- **Every word is curated, and a rule may correct the path after the
  follower.** Two author decisions of 2027-01-02, entered where they change what
  stood there: yellow and green words are checked by hand as well
  (`admin-redesign.md` §4.8), and the sentence that the follower's decoder is
  never adjusted now has a tested stage behind it (`eigenhand-erfassung.md`
  §7.5).
