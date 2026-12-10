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
  glossary's Schnellindex got the entries it owed (Tintentreue-Kalibrierung,
  Wächter-Ausgang) and stopped calling built routes planned. Body
  passages that had become false were corrected where they would mislead;
  larger drift (the component map of `frontend-stack.md` §7, the
  three-documents promise of `design-system.md`) is named in the blocks and
  left for its own change.
