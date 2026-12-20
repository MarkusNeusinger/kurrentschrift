### Added

- **The statistics have their read API.** `GET /stats/machine-readers`
  (public) answers the last 28 UTC days of crawler and AI-assistant reads
  that Cloudflare verified, served and `live`, on a page, the SPA shell or an
  asset, in three audiences — for a person, AI index and training, search —
  with the unverified reads of named vendors as a number of their own; a
  preview image's fetch never counts there (it is a share).
  `GET /stats/shared-links` (public) answers the link previews fetched by
  messengers and social networks: the verified fetches are the main number,
  the unverified ones stand beside it and are never added in, and platforms
  and pages are ranked by their verified part, so a forged fetch moves only
  the side line. `GET /stats/detail?days=7|28` (admin) carries what the tiles
  leave out: the vendor matrix with every surface and its top routes, the
  vendor `other`, the `seo` and `preview` audiences, the probes, and the
  shares per page, platform and source. Ported from anyplot: the BigQuery
  reader (`api/machine_reads_query.py`, `jobs.query` over REST through
  google-auth, no BigQuery library in the image) reads `_AllLogs` directly
  and deduplicates exactly like the committed base view — nginx's row of a
  hop first — and filters like the daily view; tests read both rules out of
  the view files. Every answer says `ok`, `not_configured` or `unavailable`;
  `public, max-age=300, stale-while-revalidate=3600` goes on `ok` only,
  everything else is `no-store`. A process cache (`api/stats_cache.py`) keeps
  a tile an hour with one background refresh, the detail ten minutes, runs
  one query per key at a time, and remembers a failure for 45 s so an outage
  does not send every page load to BigQuery or the database.
  `MACHINE_READS_DATASET` defaults to `kurrentschrift.machine_reads` in the
  API's Cloud Build file; `google-auth` and `requests` are now direct
  dependencies.
