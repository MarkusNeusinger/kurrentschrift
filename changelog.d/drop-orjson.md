### Security

- **The render endpoints no longer use `orjson`.** Its serializer can write
  past its own buffer (GHSA-x24x-6cph-g679, GHSA-gxwc-9pfr-x84p), two more
  advisories concern its parser, and no release fixes any of them. By a reading
  of its source our payloads do not reach that write, but nothing would have
  failed on the day their shape changed. `/write/glyphs`,
  `/write/glyphs/{glyph_key}` and `/write/word` now go through Starlette's
  `JSONResponse`, the standard library's encoder: the same bytes, pinned by a
  test. It is slower, 0.9 ms instead of 0.1 ms for `lesen` and 21 ms instead of
  2 ms at 100,000 numbers, so rounding and encoding moved off the event loop.
  A large batch now holds up other requests for 29 ms at a time where the same
  work on the loop took 88. A `NaN` or an infinity in a payload is now a `500`
  that nothing caches, where it used to go out as `null` and stay at the edge
  for a day.
