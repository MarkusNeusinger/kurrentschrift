### Changed

- **The nine stale Stand blocks re-read against the code, not just re-dated.**
  After the repository had rested from 2026-09-25, nine `lebend` docs carried a
  Stand block older than the 30-day rule (`design-system.md`,
  `frontend-stack.md`, `glossar.md`, `kurzglossar.md`,
  `menschliche-bewertung.md`, `messjournal.md`, `qualitaetsmetrik.md`,
  `verfahren-kette.md`, `werkzeuge.md`). Each block was checked claim by claim
  against the tree and, where the claim concerns production, against the live
  site, then corrected and dated 2026-12-10. What moved: the API runs one
  instance (`max=1` since 2026-09-11), not three; the site's origin gate is
  armed in production although the image ships it off; the CSP is enforced;
  `react-helmet-async` and an admin sign-in page were planned and never built
  (`usePageMeta` and the Access edge stand in their place); the journal holds
  138 dated sections, not 134, and names what is pre-registered but not yet
  run (`sep24b`, the Tintentreue calibration); the qualitaetsmetrik block named
  the `sep10` fixture roots where `sep12` rebuilt them; the Wellen-Basis and the
  Schlange sit in the repo since `sep13` instead of waiting unmerged; and the
  glossary got the Tintentreue-Kalibrierung entry its index already promised
  and the Wächter-Ausgang index item it owed, and stopped calling built routes
  planned. Body passages that had become false were corrected where they would
  mislead, and the map in `docs/index.md` quotes the current counts again (122
  Kurzglossar entries, 138 journal sections, seven glossary blocks). Larger
  drift is named in the blocks and left for its own change: the component map
  of `frontend-stack.md` §7; `style-guide.md` §8 and
  `.design-sync/conventions.md`, which no longer match `design-system.md`, so
  its three-documents promise does not hold today; and the quiz hit-rate
  denominator, still set in `paper.sepiaFaint`, which is too light for text.
