### Fixed

- **A rate-limited read now waits at least as long as the API asks instead of
  failing the page.** The API's rate limiter answers 429 with an honest
  `Retry-After`, but the site's client never retried a 429 and could not even
  read the header: the public pages call the `api.` host cross-origin, and the
  API exposed only `ETag` to them. On the Federprobe that cost the whole text,
  because a wrapped text is composed line by line under one `Promise.all`, so
  one refused line failed every line. `apiFetch` now retries a 429 the way it
  rides out a cold start, and `Retry-After` (seconds or an HTTP date, capped
  at 8 s) is a floor under its own backoff rather than a shortcut past it:
  the limiter promises its next token to one request, and a page with twenty
  lines in flight shares that refill with itself. Every wait gets up to 20 %
  jitter, so calls that failed together do not come back in lockstep. Retries
  stay opt-in per call, are now ignored for every method but GET and HEAD,
  and never repeat a call its caller aborted, not even during the wait. The
  Lesart lookup on `/lesen/vergleichen` gets the three retries the other
  public reads already had, and the API lists `Retry-After` in its exposed
  CORS headers. The idea comes from anyplot's client
  ([anyplot#12174](https://github.com/MarkusNeusinger/anyplot/pull/12174));
  the per-attempt deadline that kurrentschrift's client already had stays.
