### Added

- **Machine reads are written as content-free log lines.** Every request a
  crawler or an AI assistant makes now leaves one JSON line on stdout, with
  the vendor and purpose (`AI_AGENTS`), Cloudflare's verdict, `live` or
  `synthetic`, a closed surface and route name, host, method and status, and
  — only for a served answer — the Tafel's `source_id` and a `glyph_key`.
  Never an address, a user agent, a query, the raw path or a requested word:
  `/write/word` is written as its route name, its text is not even read. The
  API writes what it answers (`api/machine_reads.py`, the
  `record_machine_read` middleware in `api/main.py`, production only, inside
  the origin gate, its counting fully guarded so a failure can never change a
  response); the site's nginx writes the same keys for what it answers alone
  — robots.txt, llms.txt, sitemap.xml, the SPA shell a crawler gets, the
  301s, the gate's 403 and a failed hop (`log_format machine_read` and the
  `$machine_*` maps in `app/nginx.conf`, `$machine_who` row for row equal to
  `AI_AGENTS`). A HEAD probe is answered and written by neither. On the
  crawler hop the API answers `X-Machine-Read: 1` when it wrote the line, and
  nginx writes every hop without that note itself (a failed hop, a refusal by
  the API zone's edge), hiding the header from the crawler — one line per
  hop. A Cloud
  Logging sink routes the lines to the `machine-reads` bucket and BigQuery;
  `api/telemetry/views/` holds the two views the owner runs after the merge.
  The third of the seven statistics PRs (`docs/proposals/statistik-seite.md`
  §4, §10), ported from anyplot without its MCP half.
- **The API reads Cloudflare's verdict and the crawler hop's proof.**
  `api/verdict.py` takes `X-Verified-Bot-Category` (Cloudflare's 17
  categories plus `verified`, the Free-plan fallback; anything else is
  `other`) and, on `/seo-proxy/*`, believes nginx's `X-Prerender-*` copies
  and `X-Forwarded-Host` only beside an `X-Prerender-Proof` that matches
  `SEO_HOP_SECRET` — compared in constant time over bytes
  (`secret_matches()`), so an unset secret matches nothing and a byte above
  0x7f is a `synthetic` read, not a 500. Without the proof a hop read is
  `synthetic`; the edge does not strip these headers on the API host, so the
  proof is the only guard there. Off the hop a read is `live` only with the
  edge's `X-Origin-Secret`, since the API host is a domain mapping reachable
  past Cloudflare. `api/cloudbuild.yaml` attaches the secret
  with the existing `--update-secrets` line.

### Changed

- **The hop's verdict copy is the closed category.** `$hop_bot_category` in
  `app/nginx.conf` forwards the new `$machine_category` map instead of the
  raw header, still only beside a `live` read, and `@seo_proxy` sends
  `X-Forwarded-Host` so a page line names the site host.
- **The privacy text names the machine-read lines and the verdict.**
  `data` says what a line holds, where it lies and that it goes after ten
  years; `hosting` says Cloudflare tells the site whether a request comes
  from a bot it has confirmed and of what kind, and only that verdict is
  kept (`app/src/locales/de/impressum.ts`, prerender regenerated).

### Removed

- **The Plausible bot site is retired.** `track_bot_fetch`,
  `track_asset_fetch`, `classify_asset`, `visitor_ip`, the settings
  `plausible_bots_domain` and `bot_analytics` and the whole Plausible sender
  in `api/analytics.py` are gone; the module keeps only `AI_AGENTS`. The site
  `bots.kurrentschrift.ink` saw almost nothing (18 events in 14 days), got
  the crawler's address and, through `asset_fetch.key`, the word a crawler
  asked to see written. Its history is given up without an export (owner,
  2026-12-19); deleting the site itself is the owner's step S10.
