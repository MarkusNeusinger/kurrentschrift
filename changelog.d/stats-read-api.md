### Added

- **The statistics have their read API.** `GET /stats/machine-readers`
  (public) answers the last 28 UTC days of crawler and AI-assistant reads
  that Cloudflare verified, served and `live`, on a page, the SPA shell or an
  asset, in three audiences — for a person, AI index and training, search —
  with the unverified reads of named vendors as a number of their own; a
  preview image's fetch never counts there (it is a share).
  `GET /stats/shared-links` (public) answers the link previews fetched by
  messengers and social networks: the verified fetches are the main number,
  the unverified ones stand beside it and are never added in — per day, per
  platform and per page alike — and a platform or page is listed only with a
  verified fetch and ranked by its verified count, so any number of forged
  fetches (always unverified) changes no public number but the unverified
  ones. `GET /stats/detail?days=7|28` (admin) carries what the tiles leave
  out: the vendor matrix with every surface and its top routes, the vendor
  `other`, the `seo` and `preview` audiences, the probes, and the shares per
  page, platform and source. Ported from anyplot: the BigQuery reader
  (`api/machine_reads_query.py`, `jobs.query` over REST through google-auth,
  no BigQuery library in the image) reads `_AllLogs` directly and
  deduplicates exactly like the committed base view — nginx's row of a hop
  first, over a one-day margin before the window so a hop straddling its
  start counts as the view counts it, with the window cut to whole UTC days
  after the deduplication — and filters like the daily view; tests read both
  rules out of the view files. Each query runs in `europe-west4` with a
  1 GiB billing cap, on a session of its own thread, and fails loudly on a
  second result page. Every answer says `ok`, `not_configured` or `unavailable`;
  `public, max-age=300, stale-while-revalidate=3600` goes on `ok` only,
  everything else is `no-store`. A process cache (`api/stats_cache.py`)
  keeps a tile an hour with one background refresh (also at the turn of the
  UTC day, without a cold miss), the detail ten minutes, runs one query per
  key at a time and lets a cold miss wait at most 5 s before it answers
  `unavailable` while the query runs on (itself given up after 60 s), and
  remembers a failure for 45 s (a query BigQuery did not finish, 5 min) so
  an outage does not send every page load to BigQuery or the database; at
  shutdown it refuses new queries and cancels the running ones before the
  database closes. `MACHINE_READS_DATASET` defaults to
  `kurrentschrift.machine_reads` in the API's Cloud Build file;
  `google-auth` and `requests` are now direct dependencies.
