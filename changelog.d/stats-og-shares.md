### Added

- **Shared links are counted at the preview image the API serves.**
  `GET /og/{page}.png` on `api.kurrentschrift.ink` (`api/routers/og.py`)
  serves the link-preview card for each public page — `page` is a key from a
  closed list (`home`, `vergleichen` for `/lesen/vergleichen`, …, and
  `statistik` ahead of its page), never a path; an unknown key is a 404. Every
  page serves the same card for now (`app/public/og.png`, now shipped in the
  API image), with `Cache-Control: private, no-store` so an edge hit never
  answers a fetch uncounted, and a strong ETag so a conditional request gets
  its 304, which counts as served. `api/shared_links.py` (ported from
  anyplot) counts a served fetch by a messenger or social network into the
  new table `link_shares` (migration `0033`): one counter per day,
  platform (closed list, WhatsApp told from the apps that borrow its name),
  Cloudflare's verdict, page and source (`live` through the edge or
  `synthetic`); no address, no user agent. AI fetchers and HEAD probes count
  nothing (anyplot's `showyoubot` row is left out: the AI table reads it as
  You.com's crawler first, and its `outbrain` and `rogerbot` rows too: those
  are indexing and audit crawlers, not shares), only production writes (the database is
  shared), at most two pool connections and 256 pending writes, and a
  failure is logged by its type and never touches the image. The day is
  fixed at the fetch; at shutdown the lifespan waits at most 2 s for the
  writes in flight before it closes the DB, cancels the rest and starts no
  new one. A missing card is looked for again on the next request, and the
  CI image job checks the card is in the image and served. The fetch also
  writes its machine-read line under surface `og`, named by the page key.
  Counting starts once the app points `og:image` at these URLs (the next
  step).

### Fixed

- **The machine-read shutdown does no I/O of its own.** Lines still queued
  after the writer thread ended are counted as dropped instead of written on
  the lifespan thread, where a blocked stdout would have bypassed the 2 s
  stop budget and kept the DB from closing; the thread itself still writes
  everything queued before it ends, and a raising drop report no longer ends
  it early. How many lines were left unwritten is logged once by the
  lifespan, after the DB is closed.
- **The statistics plan states nginx's hop rule and the wrong-secret case
  correctly.** nginx writes every hop, not only failed ones; with a wrong hop
  secret nginx's row stays `live` and only the API's is `synthetic`; the
  deploy-transition doubles and the percent-encoded-path mismatch are named
  as accepted residuals.
