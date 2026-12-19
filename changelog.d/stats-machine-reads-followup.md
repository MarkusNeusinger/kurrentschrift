### Fixed

- **A machine-read line never blocks a request.** The API no longer writes
  and flushes the line to stdout on the event loop: `api/machine_reads.py`
  puts it into a bounded queue (10 000 lines, non-blocking) and a writer
  thread started in the app's lifespan writes it. A full queue (or no writer
  thread) drops the line and counts it, with no logging on the request's
  thread; the writer thread reports drops at most once a minute. A failing
  stdout or a raising handler is counted and warned about, and the thread
  survives it. Shutdown waits at most 2 s for the queue, logs nothing on
  that path, and stops the writer and closes the DB also when the lifespan
  ends with an exception. The apex Worker also deletes `X-Hop-Id` (takes
  effect with its next deploy; harmless until then, the proof is already
  deleted).
- **A proven hop on the raw origin is `synthetic`.** `source_of` checks the
  `*.run.app` host before it believes the hop's `X-Prerender-Source`.
- **Every crawler hop counts once, with the status the crawler got.** nginx
  now writes every hop it proxies — a 504 after its read timeout, an
  abandoned 499, a retry, a refusal by the API zone's edge — and sends its
  `$request_id` as `X-Hop-Id`; the API takes it as the `line_id` of its own
  line of a proven hop, and the base view keeps nginx's row of a shared id.
  The `X-Machine-Read` acknowledgement between the two is removed: with
  nginx writing every hop it had nothing left to decide.
- **The route-name test checks every public route.** It walked only the
  routes FastAPI had inlined, not the included routers it keeps as wrappers.
- **Stale docs after the machine-read lines.** The docs index status, the
  glossary's „Pfad-Form", and the passages in `frontend-stack.md` and
  `infra/cloudflare/README.md` that still spoke of a crawler Plausible event
  or of hop headers nothing reads.
