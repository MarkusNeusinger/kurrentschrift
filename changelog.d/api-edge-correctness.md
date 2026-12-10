### Fixed

- **A non-ASCII admin token or origin secret is refused, not a server error.**
  A header value reaches the API latin-1-decoded, and `secrets.compare_digest`
  raises on a `str` holding a character above U+007F, so one byte >= 0x80 in
  `X-Admin-Token` or `X-Origin-Secret` turned the cheap 401 or 403 into an
  unhandled 500 with a traceback in the log — `/health`, which reports the
  origin gate's verdict, included. The three compares now run on UTF-8 bytes
  through one comparator, `api/secret_compare.py`, ported from anyplot: a 401, a
  403 and a `mismatch`. The admin gate still answers an unset token with its
  fail-closed 503 before it compares anything.
