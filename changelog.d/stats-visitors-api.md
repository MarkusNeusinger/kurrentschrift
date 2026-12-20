### Added

- **The statistics read engaged visitors.** `GET /stats/visitors` (public)
  answers the last 28 days of the Plausible site's time zone
  (`Europe/Zurich`, not UTC like the other two tiles) from the Plausible
  Stats API v2: per day the unique visitors and visits, and the engaged
  visitors — the unique visitors with a `stayed_10s` event whose `input` is
  `yes`, people who stayed ten seconds and used a pointer, a finger or a key.
  The two queries go out together over an explicit range that ends on
  today, because Plausible's `28d` preset ends yesterday. A day before
  `ENGAGED_SINCE` (2026-12-20, the first full day of the event) carries no
  engaged number, nor does any day when the second query failed, and the
  totals add up only the counted days — the engaged visitors and the
  visitors beside them alike, so the tile never sets a measured part
  against an unmeasured whole. From `ENGAGED_SINCE` on, an answer whose
  engaged query failed never replaces a kept good answer (the refresh
  counts as failed and the good answer stands), though it does replace a
  kept degraded one so the visitors move on; it goes out `no-store` and is
  asked again after its failure's own delay. No key answers
  `not_configured`; a failed first query, a refusal, a rate limit or a
  missing time zone database answer `unavailable`, kept 45 s — any 4xx but
  408 10 min, a rate limit as long as `Retry-After` says (seconds or an
  HTTP-date, at most an hour), the longer delay when both queries fail. The
  tile shares the process cache and the cache headers of the other two.
  Ported from anyplot with its visitor test cases; the key travels only in
  the `Authorization` header and never into a log line (Plausible's error
  text is logged on one line, quoted, with the key and any bearer token
  redacted), and it reaches the service as the secret
  `PLAUSIBLE_API_KEY` through `--update-secrets`, which needs that secret
  to exist before the first deploy.
