### Added

- **Engaged visits are measured: `stayed_10s`.** The app now sends one
  Plausible event per visit when the site has been visible and in focus for
  ten seconds (`app/src/lib/analytics/stay.ts`, `useStay.ts`, ported verbatim
  from anyplot), with `input=yes|no` and, for a yes, `actions` from the closed
  list `move+press+click+touch+key+wheel` (a pointer counts only after 4 px of
  travel); a `no` may be followed by one later `yes` at the first real input.
  It is sent non-interactive, so bounce rate and visit duration keep their
  meaning. This is the first of the seven statistics PRs
  (`docs/proposals/statistik-seite.md` §10): it goes first so the future
  visitors tile has data from the earliest possible day.

### Changed

- **Pageviews are sent by hand, from one place.** `autoCapturePageviews: false`
  and `formSubmissions: false` in `app/index.html`; the root route's
  `VisitTracker` records each navigation once, after the page's own layout,
  and only on `kurrentschrift.ink`; a page restored from the back-forward
  cache counts again, a stale-chunk reload does not count twice. The address
  sent keeps only the campaign parameters of the query, the script's own
  outbound-link and download events lose their query in a `transformRequest`,
  and a referrer from the site itself is dropped, so a word typed into the
  Federprobe or the Lesart page (`?text=`) no longer travels to Plausible.
- **The site's `Referrer-Policy` is `strict-origin`.** The browser default
  `strict-origin-when-cross-origin` gave same-origin requests the full
  address, so the Plausible script load and every `/pa/event` POST
  forwarded to plausible.io carried a typed `?text=`. Header in
  `app/security-headers.conf` plus the same `<meta name="referrer">` in
  `app/index.html`; cross-origin requests get the origin as before.
- **Nothing is counted on `/admin*`.** The owner's visits to the public pages
  count like anyone's (owner decision E8); there is no switch and nothing is
  stored in the browser, so „keine Cookies" stays true. The rule matches the
  path the way React Router does (`/Admin`, `/%61dmin`) and also drops the
  script's own outbound-link and download events there.
- **The privacy paragraph names the ten-second count.** `analyticsBeforeLink`
  on `/impressum` now says what is counted (yes or no and the kind of input,
  never what was typed or where), in the wording of `statistik-seite.md` §8.2.

### Removed

- **The `page_not_found` event.** A 404 is now a pageview under the address
  that was asked for, which Plausible lists like any page.
