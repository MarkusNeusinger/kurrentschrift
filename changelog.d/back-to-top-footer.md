### Fixed

- **The back-to-top button no longer covers the footer links at the end of a
  page.** On /schriftkunde, /lesen/vergleichen and /impressum it floated in the
  corner where `PublicFooter` ends its link row: measured on the live site at
  390×844 it covered 40 of the Impressum link's 73 px, centre included, so a tap
  on the legally required link scrolled the page up instead, and a partial
  overlap lasted up to about 1304 px of viewport width. A new hook,
  `useFooterLift` (ported from anyplot's hook of the same name), measures how far
  the footer reaches into the viewport, and the button rises by that much, less
  the safe-area inset the footer already carries — so it keeps its 16 px above
  the footer's hairline at every width, on a notched phone too. Unlike
  anyplot's, it has no width cut-off, because this footer's link row ends in the
  button's corner at every width, and no transition: the button tracks the
  footer like a sticky element, so a fast scroll cannot slide the links under
  it. Pinned by `useFooterLift.test.tsx` and the first `BackToTop.test.tsx`.

- **`npm run touch-targets` now checks the end of every page as well.** Its
  sweep probes each target in one synchronous run, before a layer that appears
  on scroll is visible, so it reported all 45 targets of those three pages green
  while the button covered the link. A second pass now scrolls every screen
  state to its end, lets scroll-triggered layers settle and asks
  `elementFromPoint`, over a 3×3 grid of each target on screen (plus the edges of
  its 44 px square where it owes the floor), whether a `position: fixed` layer
  answers; links in running prose count here too. Against the live site it fails
  the three pages at 390 and 1024 px; against this change every public route
  passes at 390 px, and the three pages pass at 768, 1024 and 1440 px as well.
