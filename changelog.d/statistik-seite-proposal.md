### Added

- **The Statistik-Seite proposal — a public `/statistik` page like anyplot's
  `/stats` (`docs/proposals/statistik-seite.md`, status `offen`, no code).**
  It designs the owner's four asks against the current tree: shared links
  counted from a per-page preview image the API serves, machine readers
  counted per day in Postgres instead of BigQuery, both labelled with
  Cloudflare's verified-bot verdict, engaged visitors as ten focused seconds
  plus any real input, and the page itself under the design system. It
  records a live measurement that the site still sets Cloudflare's
  `cf_clearance` cookie and loads its RUM beacon with Bot Fight Mode off,
  the privacy-text changes, the owner's production steps, a seven-PR build
  order and nine open decisions; the glossary gets the four terms it coins.
  A second opinion is folded in: the two Postgres counters
  (`machine_reads_daily`, `link_shares`) carry a live/synthetic source so
  the daily crawler probes never reach a public number, a crawler hop
  counts only with nginx's proof, the
  Free-plan fallback rule set cannot be forged, and the preview image is
  served with `no-cache` from an absolute API URL.
