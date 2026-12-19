### Fixed

- **A machine-read line never blocks a request.** The API no longer writes
  and flushes the line to stdout on the event loop: `api/machine_reads.py`
  puts it into a bounded queue (10 000 lines, non-blocking) and a writer
  thread started in the app's lifespan writes it. A full queue drops the line
  and counts it; a failing stdout or a raising handler is counted and warned
  about, and the thread survives it. `X-Machine-Read: 1` now means the line
  was queued, and it is never sent while no writer thread runs (nginx writes
  the hop then). Shutdown waits at most 2 s for the queue and closes the DB
  whatever happens. The apex Worker also deletes `X-Hop-Id` (takes effect
  with its next deploy; harmless until then, the proof is already deleted).
- **A proven hop on the raw origin is `synthetic`.** `source_of` checks the
  `*.run.app` host before it believes the hop's `X-Prerender-Source`.
- **A hop both writers wrote is one row.** nginx sends its `$request_id` as
  `X-Hop-Id`; the API takes it as the line's `line_id` on a proven hop, and
  the base view keeps nginx's row of a shared id — the status the crawler
  actually got — when the API answers after nginx's read timeout.
- **The route-name test checks every public route.** It walked only the
  routes FastAPI had inlined, not the included routers it keeps as wrappers.
- **Stale docs after the machine-read lines.** The docs index status, the
  glossary's „Pfad-Form", and the passages in `frontend-stack.md` and
  `infra/cloudflare/README.md` that still spoke of a crawler Plausible event
  or of hop headers nothing reads.
