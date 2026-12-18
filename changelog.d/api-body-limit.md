### Security

- **The API bounds a request body before anything reads it.** FastAPI reads
  and parses the body of a route with a body model before any dependency runs,
  the admin gate included, so one anonymous 30 MB body to an admin route lifted
  the process from 168 MB to 413 MB before the 401, on a service that runs as
  one 512 MiB instance. `api/body_limit.py`, taken from anyplot, now stands in
  front of the router, inside CORS, the security headers, the origin gate and
  the rate limiter: every body takes 64 KiB, a declared `Content-Length` above
  the bound is answered 413 unread (`private, no-store`, the bound named in
  `detail`), and a body without a length is counted while it is read and cut
  off at the bound. `GET`, `HEAD` and `OPTIONS` pass untouched. The routes in
  `api/body_bounds.py` take more — the strip upload (an 8 MiB PNG as base64),
  the dictionary load and the Laufform at their schema caps, and Cloud Run's
  own 32 MiB cap for the routes whose schema leaves the size open, so no admin
  tool loses a batch it could send before — but only from a request that
  carries the admin credential, checked with the gate's own decision. That is
  where this differs from anyplot, whose large routes are public: here every
  such route is admin-gated, and JSON of the cheapest shape parses into about
  24 times its size, so any megabyte bound granted anonymously would hand one
  request the instance's whole headroom. The audit's memory probe now gets its
  413 after the first chunk with flat memory. A test walks every non-GET route
  and fails on one without an explicit body decision. The Laufform and pair
  harvests and the own-hand sync measure their one-request batches against
  that cap before their first write, so a batch that cannot land stops the
  run instead of half-applying it.

### Fixed

- **API redirects stay on https.** TLS ends at Cloud Run's front end and
  uvicorn trusts `X-Forwarded-Proto` only from loopback, so
  `https://api.kurrentschrift.ink/styles/` answered 307 to
  `http://api.kurrentschrift.ink/styles` — one plain-HTTP hop for every client
  that followed it, and for a 307 the admin header along with it. A scope
  wrapper, taken from anyplot, now takes only the scheme from the header; the
  client address keeps coming from the trusted headers as before.
