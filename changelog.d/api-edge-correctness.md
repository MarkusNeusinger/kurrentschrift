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

### Security

- **An IPv6 client is rate-limited by its /64, not by each address.** The bucket
  key counted `cf-connecting-ip` by its full address, and one IPv6 subscriber
  holds a whole /64: measured in-process, 400 requests from one /64, each from a
  new address, met no 429 at all where one address was refused about 280 times,
  and the narrow bucket in front of the CPU-bound word composition let 200
  full-length requests through where one address got 20. The key now counts
  that half, and the socket peer it falls back on, by network (`network_of`,
  ported from anyplot): an IPv4 address itself, an IPv6 address its /64, an
  IPv4-mapped address its IPv4 form. Rotation inside a /64 now meets the same
  429s one address does. The forwarded hop, the unforgeable half that keeps a
  forged header out of a victim's bucket, is unchanged; documented in
  `docs/reference/write-api.md`, section "Ratenbegrenzung".
