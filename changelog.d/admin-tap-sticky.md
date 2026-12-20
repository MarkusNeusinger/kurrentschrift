### Fixed

- **A sixth quick click on the wordmark no longer throws you out of admin
  again.** Five quick clicks on the public wordmark open /admin, but the fifth
  reset the count, and the admin header's own wordmark leads home, so a sixth
  click in the same burst landed straight back on the landing page. The count
  now lives in one place shared by both headers (`components/HeaderBar/
  wordmarkTaps.ts`), is never reset on the fifth click and lapses on its own
  after 800 ms, and the admin wordmark ignores clicks that belong to the
  running burst. The sibling repo fixed the same slip on its /debug gesture.
