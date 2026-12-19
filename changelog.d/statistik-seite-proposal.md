### Added

- **The Statistik-Seite plan — a public `/statistik` page like anyplot's
  `/stats` (`docs/proposals/statistik-seite.md`, status `offen`, no code,
  all nine decisions taken by the owner on 2026-12-19).** Shared links are
  counted from a per-page preview image the API serves
  (`https://api.kurrentschrift.ink/og/{page}.png`, `private, no-store`) into a
  Postgres table, as in anyplot. Machine readers follow anyplot's chain at
  full parity: content-free log lines from the API and nginx, a Cloud
  Logging sink and bucket kept for ten years, a linked BigQuery dataset the
  API reads for the tile; the Plausible bot site, which forwarded crawler
  addresses and typed words to a third party, is retired. Both carry
  Cloudflare's verified-bot verdict behind a Free-plan gate and a rule set
  that cannot be forged, a live/synthetic source so the daily crawler probes
  never reach a public number, and a hop proof without which a crawler hop
  never counts — an improvement over anyplot. Engaged visits are ten focused
  seconds plus any real input, only `/admin` is muted, and the page launches
  in its final form from day one. The plan records the live measurement that
  the site still sets Cloudflare's `cf_clearance` cookie and loads its RUM
  beacon (the owner turns both off now), the privacy-text changes, the
  owner's production steps, a seven-PR build order and the decided record;
  the glossary gets the five terms it coins. A second review is folded in:
  the hop proof is compared with `secret_matches()`, a crawler hop counts
  as live only when the site's origin gate saw the edge, the Free-plan
  verdict is settled by a day-one check instead of blocking a PR, and the
  tiles say what they count (daily unique visitors summed, preview
  fetches).
