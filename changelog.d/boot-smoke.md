### Added

- **CI opens the built site in a real browser.** Every other check reads the
  build as text, and a bundle that throws on its first line is served like a
  working one: HTTP 200, the shell, an empty `#root`. `app/scripts/boot-smoke.mjs`
  now opens every public page of the app image in Chrome and expects the title
  and the h1 of its committed prerender, no uncaught exception, no missing file
  and nothing blocked by the CSP; then it imports every JS chunk once, which also
  covers the workbench views that load only with data. The same script runs
  against the live site after an `app/` deploy
  (`npm run boot-smoke -- --base https://kurrentschrift.ink`). It drives the
  runner's own Chrome through the existing DevTools client, so no dependency is
  added.

### Fixed

- **The browser checks no longer end green when Chrome dies half-way.**
  `npm run type-floor` and `npm run touch-targets` stopped without a word and
  exited 0 when their browser went away, because a call to it then waited for an
  answer that never came. Every call to a page now fails with the reason, also
  when the page crashed or hangs in a loop.
