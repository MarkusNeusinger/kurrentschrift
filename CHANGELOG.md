# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Every PR adds ONE fragment under `changelog.d/` (`<slug>.md`, in this file's own format —
`changelog.d/README.md`; since 2026-08-30, enforced by the CI job „Changelog (fragment)")
and adds nothing to this file: `[Unreleased]` holds only what was written before the fragments
existed, and `uv run python -m tools.changelog preview` shows the whole pending section.
Correcting an entry `[Unreleased]` already carries is allowed — a bullet is identified by
its bold title, so a re-worded body is a change, and only a NEW title (or one more copy of
a title already there) is an added bullet the gate sends to a fragment.
A release is one command, `uv run python -m tools.changelog release X.Y.Z --title "…"`:
it folds the fragments under the new version heading (newest first within a category),
bumps `pyproject.toml` (`project.version` — `/docs` reads it at runtime), `uv.lock` and
`CITATION.cff` (`version` + `date-released`), and deletes the fragments — one commit.
After the merge the tag goes on the merge commit and the GitHub release is created from
the section — condensed, never copied (rule of 2026-08-28): an intro line with the merge
count, the PR range and a link to this file; the section's own headings; one bullet per
NOTABLE entry — chores, dependency bumps and small fixes are left out, and there is no
fixed count — at most two lines each: its bold title, one clause with the essence or the
headline number, its PR reference; a compare link at the end. The full text lives only
here; the release page is the index into it.
Code changes are covered here — data-only commits (chart sources,
authored templates) are covered by their `SOURCE.md` provenance records instead.
This file also merges by union (`.gitattributes`: `CHANGELOG.md merge=union`) — the net
under the cut PR and header edits, not a licence to write bullets here again; union
cannot judge a line that BOTH sides changed, so never rewrite existing lines in passing.

## [Unreleased]

## [0.29.0] — 2026-12-23 — Follow the ink

### Added

- **„Die Seite in Zahlen" at `/statistik`.** A deliberately low-key public
  page — linked only from the footer (next to „Impressum") and from the
  Impressum's counting sentence, `noindex`, in no sitemap and no
  `llms.txt`, with nginx sending `/stats` there by 301. Three tiles over the
  last 28 days in the order Besuche · Maschinenleser · Geteilte Links, each
  fetching its own `/stats/*` route and loading and failing on its own, so
  the header and intro stand at once and one broken read never takes a
  neighbour down. Every tile says exactly what its number is (daily
  visitors summed, verified machine reads by audience, preview fetches
  rather than shares), keeps the unverified count on a line of its own and
  never adds it in, worded as the claim it is, and names whose days it
  counts (UTC, or the Plausible site's zone) with the dates taken from the
  answer, never from the browser's clock. The visitor sums say over how
  many days they run while the window is only partly counted, and read
  „nicht gezählt" when no day is. A tile's day strip is one image with one
  accessible name in a single hue — a day with nothing is a solid floor, a
  day not counted a dotted one — and the numbers per day are visible text
  in a collapsible „Tageswerte" table with a 44-px opener that fits a
  390-px phone. The answers are read tolerantly (a missing count is
  nothing counted, an unknown field is ignored), and a body without this
  API's `status` — an error body, a proxy's page — degrades to the tile's
  „nicht verfügbar" instead of an error. No vendor is named; those stay
  the owner's. The Impressum's counting
  paragraphs carry the anchors `zaehlung` and `geteilte-links` the tiles
  link to, and its visitor sentence now points to the page.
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
- **Machine reads are written as content-free log lines.** Every request a
  crawler or an AI assistant makes now leaves one JSON line on stdout, with
  the vendor and purpose (`AI_AGENTS`), Cloudflare's verdict, `live` or
  `synthetic`, a closed surface and route name, host, method and status, and
  — only for a served answer — the Tafel's `source_id` and a `glyph_key`.
  Never an address, a user agent, a query, the raw path or a requested word:
  `/write/word` is written as its route name, its text is not even read. The
  API writes what it answers (`api/machine_reads.py`, the
  `record_machine_read` middleware in `api/main.py`, production only, inside
  the origin gate, its counting fully guarded so a failure can never change a
  response); the site's nginx writes the same keys for what it answers alone
  — robots.txt, llms.txt, sitemap.xml, the SPA shell a crawler gets, the
  301s, the gate's 403 and every hop it proxies (`log_format machine_read` and the
  `$machine_*` maps in `app/nginx.conf`, `$machine_who` row for row equal to
  `AI_AGENTS`). A HEAD probe is answered and written by neither. A Cloud
  Logging sink routes the lines to the `machine-reads` bucket and BigQuery;
  `api/telemetry/views/` holds the two views the owner runs after the merge.
  The third of the seven statistics PRs (`docs/proposals/statistik-seite.md`
  §4, §10), ported from anyplot without its MCP half.
- **The API reads Cloudflare's verdict and the crawler hop's proof.**
  `api/verdict.py` takes `X-Verified-Bot-Category` (Cloudflare's 17
  categories plus `verified`, the Free-plan fallback; anything else is
  `other`) and, on `/seo-proxy/*`, believes nginx's `X-Prerender-*` copies
  and `X-Forwarded-Host` only beside an `X-Prerender-Proof` that matches
  `SEO_HOP_SECRET` — compared in constant time over bytes
  (`secret_matches()`), so an unset secret matches nothing and a byte above
  0x7f is a `synthetic` read, not a 500. Without the proof a hop read is
  `synthetic`; the edge does not strip these headers on the API host, so the
  proof is the only guard there. Off the hop a read is `live` only with the
  edge's `X-Origin-Secret`, since the API host is a domain mapping reachable
  past Cloudflare. `api/cloudbuild.yaml` attaches the secret
  with the existing `--update-secrets` line.
- **The crawler hop carries the statistics headers.** `@seo_proxy` in
  `app/nginx.conf` now sets three headers on its hop to
  `https://api.kurrentschrift.ink/seo-proxy/…`, each replacing whatever copy
  the client sent: `X-Prerender-Bot-Category` (Cloudflare's verified-bot
  verdict, which the edge drops on that hop — copied only for a `live` read,
  because off the edge the caller writes it), `X-Prerender-Source` (`live`
  only when the request carried the edge's origin secret and did not arrive
  on a `*.run.app` address, otherwise `synthetic`, so the deploy smoke and
  the daily bot check never count as readers) and `X-Prerender-Proof`, the
  hop proof from the new secret `SEO_HOP_SECRET`. The proof is rendered from
  its own `app/seo-hop.conf.template`; `app/Dockerfile` defaults it to empty
  and adds exactly that name to the envsubst filter, so the image still
  boots without it, and `app/cloudbuild.yaml` attaches it with
  `--update-secrets`. Nothing reads the headers yet — that is the third of
  the seven statistics PRs (`docs/proposals/statistik-seite.md` §10).
- **Engaged visits are measured: `stayed_10s`.** The app now sends one
  Plausible event per visit when the site has been visible and in focus for
  ten seconds (`app/src/lib/analytics/stay.ts`, `useStay.ts`, ported verbatim
  from anyplot), with `input=yes|no` and, for a yes, `actions` from the closed
  list `move+press+click+touch+key+wheel` (a pointer counts only after 4 px of
  travel); a `no` may be followed by one later `yes` at the first real input.
  It is sent non-interactive, so bounce rate and visit duration keep their
  meaning. This is the first of the seven statistics PRs
  (`docs/proposals/statistik-seite.md` §10): it goes first so the future
  visitors tile has data from the earliest possible day.
- **The Statistik-Seite plan — a public `/statistik` page like anyplot's
  `/stats` (`docs/proposals/statistik-seite.md`, status `offen`, no code,
  all nine decisions taken by the owner on 2026-12-19).** Shared links are
  counted from a per-page preview image the API serves
  (`https://api.kurrentschrift.ink/og/{page}.png`, `private, no-store`) into a
  Postgres table, as in anyplot. Machine readers follow anyplot's chain at
  full parity: content-free log lines from the API and nginx, a Cloud
  Logging sink and bucket kept for ten years, a linked BigQuery dataset the
  API reads for the tile; the Plausible bot site, which forwarded crawler
  addresses and typed words to a third party, is retired. Both carry
  Cloudflare's verified-bot verdict behind a Free-plan gate and a rule set
  that cannot be forged, a live/synthetic source so the daily crawler probes
  never reach a public number, and a hop proof without which a crawler hop
  never counts — an improvement over anyplot. Engaged visits are ten focused
  seconds plus any real input, only `/admin` is muted, and the page launches
  in its final form from day one. The plan records the live measurement that
  the site still sets Cloudflare's `cf_clearance` cookie and loads its RUM
  beacon (the owner turns both off now), the privacy-text changes, the
  owner's production steps, a seven-PR build order and the decided record;
  the glossary gets the five terms it coins. A second review is folded in:
  the hop proof is compared with `secret_matches()`, a crawler hop counts
  as live only when the site's origin gate saw the edge, the Free-plan
  verdict is settled by a day-one check instead of blocking a PR, and the
  tiles say what they count (daily unique visitors summed, preview
  fetches).
- **The bot site knows twenty more crawler tokens.** `AI_AGENTS` in
  `api/analytics.py` is identical to anyplot's table again, 55 rows: Google's
  Vertex AI bot, Meta's and Amazon's documented crawlers, xAI's search index
  (ordered before the bare `xai`), Exa, Keenable, Parallel's ShapBot and
  Shap-User, Bytespider, Common Crawl, Qwant, Petal and Sogou's spider, and
  the six SEO tools under the new kind `seo`. Amazonbot and
  meta-externalagent were already served the prerendered page, but their
  reads were never counted.
- **`tests/test_app_crawler_path.py` reads the crawler map as nginx does.**
  It evaluates the shipped config against nine in-app browsers the map must
  not match and thirteen preview fetchers it must, holds the `seo` rows of
  `AI_AGENTS` against the map, pins the hop's timeouts, checks that both
  watchers look for a robots.txt line only the site's file has, and that
  every crawler user agent the daily check sends is one the map names. A new
  test in `tests/test_api_analytics.py` refuses a vendor pattern that an
  earlier one would shadow.
- **Three input stages for the own-hand strip follower, label masking on by
  default.** `tools.eigenhand.pfad` gains `--mask-labels`,
  `--resample-plate` and `--register-seed`. The Tintenpfad's decoder stays
  the plate's A45 standard in every case; what changes is what it is
  handed. With `--mask-labels`, the printed strip id, provenance line and
  word labels are cleared from the ink after binarisation. They are read
  off the same page primitives the Bogen PDF is drawn from, and the crop
  and the stored frame stay as they were. Since the author's decision of
  2026-09-24 this stage is the default, and `--no-mask-labels` switches it
  off: a label is not the hand's ink, a Bahn was riding the printed strip
  id as its first run, and a plate crop carries no printed text, so the
  plate path cannot move. With `--resample-plate`, the crop is followed at
  the plate's 31 px per x-height, and the Bahn is mapped back onto the
  strip pixels exactly. With `--register-seed`, the seed is laid on the
  hand's own x-height and baseline, read from the modes of the skeleton's
  per-column extremes and calibrated on the plate, and on the hand's own
  width. Height and width are two separate numbers; the stage falls back to
  the printed ruling when the ink cannot be read. Both stay opt-in until a
  pre-registered round carries them. The arithmetic is pure and lives in
  `core/eigenhand/follower_input.py`. A stored row names the stages it was
  produced with (`konfiguration.input`) and what they measured
  (`meta.input`); with all three off the run is the one every Bahn before
  2026-09-24 was followed with, byte for byte. The three stages are the
  input ladder of the own-hand diagnosis of 2026-09-24: the printed labels
  were being followed as ink, the pixel-denominated prices only reached
  0.44× as far as on the plate, and the seed sat on the printed ruling
  rather than on the ink. Stages 1 and 2 are no-ops on every plate word by
  construction, and the dev-19 follower output stays byte-identical with
  them on. The training export (`tools.eigenhand.training_set`) cuts its
  ink the same way, so a case's `ink.png` is the mask the follower is
  handed by default; its envelope moves to format 2 and names the cleared
  zones.
- **The own-hand follower input ladder, booked.** A new journal entry,
  `messjournal.md` §14 „Folger-Eingabe-Leiter `sep24`", records the
  exploratory round of 2026-09-24. It measured the strip follower's three
  input stages on seven boxes of the author's first sheet, each rung
  against its predecessor under a pre-registered rule. Label masking and
  plate-scale resampling did not beat their predecessors. The anisotropic
  seed registration lifted the own hand in every box (median coverage
  0.736 → 0.959) but failed the plate guard (dev-19 AIoU median
  0.7929 → 0.7895), so it is out. The entry also books three things
  beside the verdicts. A blind comparison ran, 7 : 0 for the seed
  registration, but it was not the registered pass. The diagnosis had
  misread the Absetzer sensor: the follower never counts a lift the seed
  sanctions, so the proposed Soll correction would have double-counted
  the dots, and it was dropped. And the pre-registration carried no
  pre-arm hash; the next one is therefore committed before any arm runs.
  The proposal `eigenhand-erfassung.md` records the author's decision
  that the strip follower may adapt its input while its decoder stays
  A45, that every stage has to leave the plate path standing, and that
  label masking is the default. `tintenfolger.md` §7.9 names two rescue
  paths: the seed registration on printed-sheet input only (R-gate), and
  its two scales as separate rungs (R-split). The glossary gains the
  Platten-Wächter, the plate guard every such stage answers to.
- **The next follower round, pre-registered before any arm exists.** The
  entry „Stufe 3 gezielt: R-gate + R-split `sep24b`" is committed on its
  own, and the last commit that changes it is the pre-arm hash the previous
  round lacked. Because the author squash-merges, the merge commit on
  `main` is the reference of record, named in a dated addendum after the
  merge, and the arm code comes in a PR of its own. It registers a
  three-rung ladder: label masking plus resampling as the base, then the
  seed's x-scale alone, then the vertical scale and baseline on top. A
  passing rung nominates resampling and itself as one package, since the
  seed registration was measured at the plate's scale. The seed
  registration runs only on a case cut from a printed sheet, so the plate
  path stays byte-identical by construction. Each stage-3 rung is still
  reported ungated on the plate, through the scratch runner rather than a
  repo switch, so the gate hides nothing. The arm commit turns today's
  boolean `--register-seed` into `--register-seed {k,ky}`. The metrics and
  the decision rule are unchanged. A jitter and short-chord sensor, built
  on the frozen continuity arithmetic, is reported and never decides. The
  confirmation runs on unseen boxes from S0182 on, which the next sheet,
  B0005, carries, and only on strips that the hold-out draw put into
  practice. That draw already exists: it was made on 2026-09-21 under the
  key `mn-suetterlin-2026-09-21` and is filed in the private archive. The
  earlier wording, that the draw had still to come first, rested on a
  stale local data root. The author's seeded blind pass comes before any
  adoption, and adoption stays the author's decision.
- **The Abzugs-Linse in the letter view: where the score takes its points
  off, drawn over the Tafel-Ausschnitt.** A second switch „Abzüge“ under
  „Landmarken“ in `/admin/buchstaben?g=…` opens a lens that loads only when
  opened (the re-score costs 0.3–2.5 s) and draws every located deduction of
  the chart row over the dimmed crop the ruler measured, not over the written
  form — the renderer widens round bodies, so a mark there would sit beside
  the scored ink. One mark hue for all six categories, the category carried
  by the mark's shape (band, bracket, square, ring, crosshatch, hatch,
  stipple, ticks across the edge, feelers) and the size by its width on one
  scale per letter, so no reader has to tell colours apart. What frames a
  deduction without being one — the Doppelzug zone, the Glätte corner
  windows — is context, in a hue and a thin dashed form of its own (an
  outline; a span with end bars), so a zone edge can no longer pass for a
  Chamfer edge on the same pixels. The legend chips are the „Abzüge (neu
  gemessen)“ line and the image's filter at once, read „nicht anwendbar“
  instead of a 0, name the part without a place, and say „Karte verworfen“
  where the core dropped a category's map; a „gespeichert“ line appears only
  where the stamped list value moved by more than 0.005. The five costliest
  sites stand as discs ①–⑤ on the image and as a list beside it, placed so
  no disc covers another, and never on a site apportioned 0.0000; the list
  and the image select each other, the marks are pointer sugar with 44 px
  targets, and the keyboard path is the list (one tab stop), which keeps
  every category — also one switched off on the image — and speaks the
  rank. A row the ruler cannot score gets the sentence that helps
  (resample or re-trace), not „reload“. A Senkrechte run is drawn
  exaggerated ×20, or less where ×20 would swing past 0.15 x-heights, and
  the detail names the factor.
  ⚑ files a plain letter item whose note opens with the site, its part of
  the category number and its raw numbers — no new Korb kind or stage, and
  no pre-sort question, since the lens already shows the letter on its own.
  Kurrent and Offenbacher get the list's own sentence „diese Schrift misst
  anders“.
- **Abzugs-Token in `styles/paper.ts`.** `penalty` (mark · context ·
  centerline · selected · pin) and `penaltyCropAlpha`, measured in
  `paper.test.ts` against white and against the plate ink dimmed to the
  crop's 0.35 — not layer tokens, because a fourth hue clearing 3:1 on white
  and on undimmed ink does not exist. `context` also keeps a deuteranope's
  ΔE ≥ 35 to every other token.
- **The Gleichzug score now says where it takes its points off.** A new pure
  module, `core/quality_localize.py`, re-scores one stored Sütterlin chart
  letter against its crop with the frozen naturalness metric, called
  unchanged, and splits each of the six deductions („Abzüge“) into located
  sites (Abzugsstellen) in the crop-pixel frame the ruler measured in. Ecken
  and Kreuzungsflucht are split per corner and per passage as the literal
  `(1 − q)/N`, Doppelzug per missed ink pixel as `1/denominator`; Glätte,
  Senkrechte and Deckungslücke are split in proportion, the last one across
  Dice · Chamfer · Geo by its exactly additive log terms. The quantised edge
  rim is kept as one site „ohne Ort“ instead of a thousand one-pixel marks,
  and a recomputation that ever disagreed with the metric would drop its map,
  context included, rather than draw a wrong one. Geometry with a non-finite
  number or a non-positive x-height is refused up front instead of being
  apportioned as NaN. The promise the lens is built around holds on
  all 62 frozen Sütterlin letters with zero difference: a category's sites
  add up to the number shown for it, to its fourth digit (the unrounded parts
  as well as the apportioned four-place values). The five costliest sites
  across all categories are ranked as pins by linearised score points. The
  glyph bench is byte-identical before and after (`bench_loss` 0.212277,
  every per-glyph metric dict unchanged), because no frozen ruler was
  touched; the lens costs about 100 ms per letter on top of the chart load.
- **`GET /sources/{id}/templates/{glyph_key}/penalty-sites`, the lens's
  read.** Admin-gated and `private, no-store` like `/quality`, classified
  RESERVED in the public-surface pin, computed in the threadpool from the
  chart row (variant 0) and today's ruler rather than the stamp — the stored
  components ride along as `stamped` for the „gespeichert“ line. A legacy row
  without pixel-space trace meta answers 409, and so does a row the lens
  refuses (non-finite geometry, a non-positive x-height); a Kurrent or
  Offenbacher letter answers `sites: null` with `reason: "no_components"`,
  because its metric has no deduction categories and the two metrics are
  never mixed. The overlay itself follows in the admin UI.
- **Der Grundwortschatz — the words everyday writing is actually made of.**
  A new curation layer `everyday` in the Wortvorrat, grouped by word class:
  the closed classes and auxiliaries, the everyday full verbs in the forms a
  letter really writes, everyday nouns and adverbs, and the sentence openers
  with their capital (`Ich` and `ich` shape to different glyph sequences and
  are two pool entries on purpose). Own curation rather than a copied list:
  the consulted corpus is subtitle-derived and undercounts exactly what a
  letter needs.
- **The Alltagswelle and the plan block `everyday`.** `pool everyday`
  appends the still-unplanned words as a PACKED wave — four to six short
  words per row, unlike a pin, which gives its one word the whole row. In
  plan order the block does not lead but INTERLEAVES with the frozen strips:
  five everyday rows, two frozen ones, so every Bogen carries both. Additive
  like `pins`, so the plan format stays 2.
- **The calibration instrument for the Tintentreue traffic light.** Every one
  of the eight bounds in `core/eigenhand/tintentreue.py` is borrowed — off the
  1922 plate, off the dev-19 set, or off no measurement at all — and the single
  measured value among them belongs to a known coverage failure.
  `tools/eigenhand/tintentreue_calibration.py` builds the round that replaces
  them: 30 word boxes of one hand, judged blind in three steps plus four marks,
  drawn stratified by the provisional step, with a hold-out reserve, blind
  repeats and a provenance stamp. `analyse` walks the pasted result text in the
  pre-registered order and PRINTS a `Schwellen(…)` block instead of writing one
  — adopting it is a dated step of the author's, and every fatal gate of the
  pre-registration stops the block before it is reached. A rebuild, not a mode
  of `humanbench`: that builder cuts from word-bench fixture roots, its taxonomy
  has six fit categories, and its page is published — this one never is, because
  its crops are the reserved own-hand pixels. Exactly one thing is shared: the
  page.
- **A fourth category set for the judging page.** Beside the six fit categories
  `page.py` now knows the three traffic-light steps with their four marks
  (`STRIP_CATEGORIES`, question `tintentreue`). New with it is the kind
  `detail`: a mark ADDS to the step instead of clearing it, the way a defect
  clears „Gut" in the fit taxonomy — here the step IS the verdict, and a mark
  only says which sensor should have seen it. The page's result file is tagged
  with the hand and the build digest, so a result can only be read back onto the
  build it came out of.
- **The method is written before the code.** `menschliche-bewertung.md` §8b
  carries the question, the categories, the mapping onto the three steps, the
  construction rules and the analysis plan; `messjournal.md` §14 pre-registers
  the round itself with its floors, its quantile rule, its rounding direction
  and its kill criteria. The round has not run: it needs 30 real boxes and the
  author's blind pass, so `VORLAEUFIG` is untouched and the „vorläufig" label
  still stands.
- **Der Span-Zuordner: letter boundaries for a Bahn nobody decoded.** A
  followed Bahn gets its boundaries for free — every emitted sample inherits
  the slot of the seed sample that put it there, so the assignment IS the
  alignment. A Bahn the author DREW has no decode behind it, and until now it
  reached the Streifen-Editor with no seam to drag: every boundary would have
  had to be placed by hand on a box the machine could have labelled. The new
  mode `tools.eigenhand.pfad --spans` assigns them, over
  `tools/eigenhand/spans.py`: the same composed seed the follower decodes
  against, and a monotone match from the drawn samples onto it. It follows
  nothing — the run reads the stored list, labels the Bahnen it holds and puts
  every path back untouched, so it cannot move one coordinate of anyone's
  drawing. A box whose boundaries the author corrected is left alone WHOLE and
  named, because a boundary is only meaningful next to the ones beside it;
  `--replace-authored` is refused beside the mode, since there is nothing here
  to give up. It stores only where a boundary was actually derived: a Fassung
  nobody has followed keeps its `pfade: null` — which says something an empty
  list does not — and a run that assigned nothing sends no push at all, because
  a full replacement is never free of consequence.
- **Measured before it was trusted, and the limit of the measurement is in the
  entry.** Over the 63 frozen Sütterlin words, with the follower's own
  assignment as the reference and BLAS pinned: the monotone rule agrees on
  99.5 % of samples and puts its worst boundary 0.34 x-heights off, while the
  order-free control drifts to 2.16 — a whole letter, and in the editor a seam
  the author would re-place rather than correct. So the monotone rule is the
  default. The entry says plainly what the number cannot prove: the reference
  Bahn was produced by decoding against this very seed, which makes the
  agreement an upper bound, and the measurement that breaks that circle runs
  on the author's own drawn Bahnen and owes its own pre-registration
  (`messjournal.md` §14 „Span-Zuordner `sep20`"). The round's entry point
  carries the house root precondition like every other one that reads a frozen
  root: it names the base before the first measurement and `--expect-root`
  aborts on a mismatch, so the command quoted in the entry cannot quietly
  answer with a different set of numbers after a re-export.
- **The training export of the hand-drawn Bahnen, with two hold-out sets.**
  `tools.eigenhand.training_set` cuts every word box the author traced by
  hand — a drawn Bahn or letter boundaries he corrected — into a local,
  gitignored tree, exactly as the follower reads it: the crop, its ink mask
  and the entry's own fields beside the shaped slots its `letter_spans` index
  into. It answers the author's own addition to Q4 („die hand nachgefahrenen
  linien dienen auch als trainingsmenge"): a Bahn he drew is not only a
  corrected record, it is the material the follower learns from. The status
  filter comes from the archive read and nowhere else — the strip listing
  carries no status — so a withdrawn Fassung never travels, and one withdrawn
  after an export leaves the tree on the next run.
- **`training_set --draw <key>` draws the split once, and refuses a
  second time.** Two separate Rückhaltemengen (author decision of
  2026-09-20, which answers FM3 of the Freigabe-Maschine in the same
  direction): `holdout-follower` for measuring a follower improvement,
  `holdout-release` for a hand's release check, the rest `practice`. The
  unit is the STREIFEN, because every Fassung of one is a repetition of the
  same words and its boxes were written in one stroke — splitting inside one
  would put near-identical writing on both sides of the line. Membership is a
  pure function of key, hand and strip id, drawn over the strips of the FROZEN
  plan, so it needs neither the network nor a single Bahn and is best fixed
  before the first one exists: a strip appended by a later `pool` wave then
  falls where that key would always have put it, joins the record with its
  date and is named by the run. The record lives in the Kartei, which every
  archive snapshot copies in full, and it is the one thing here that is not
  regenerable — so the draw prints the snapshot command, and both commands
  read the archive before concluding that a hand was never drawn: `sync
  --from` pushes an archived Kartei up to the API and never writes the local
  one, so a lost data root would otherwise look exactly like a fresh hand.
  Pre-registration: `messjournal.md` §14 „Trainingssatz `sep20`".
- **The export tree is pinned apart from the benches.** Its root is outside
  every `tools/*/fixtures` root and carries no `fixtures` in its name, its
  manifest is deliberately not called `manifest.json` — which is what the lab
  loaders glob for one level down — and `tests/test_eigenhand_training_set.py`
  pins all of it, including the gitignore rule and a lab loader pointed at the
  tree finding nothing. A strip has no reference trace, so a number measured
  against a drawn Bahn is not a bench number (`core/eigenhand/pfad.py`;
  eigenhand-erfassung.md §12, Prüfstein 2), and a fixture-shaped tree beside
  the bench roots is how that gets forgotten. The export also refuses a target
  inside the checkout that the one gitignore rule does not cover, and a second
  hand in the same `--out`.
- **The tools' HTTP layer is under test.** `tools/eigenhand/apiclient.py`
  carries the admin token, the `If-Match` condition and every refusal the
  chain can meet, and every existing test stubbed it out at the module seam —
  so nothing pinned the parts a stub imitates: the condition reaching the
  request verbatim (weak validators included), the `ETag` being read off the
  answer — whatever case the header arrives in — rather than reconstructed
  from the payload, `allow_404` swallowing a 404 and never a 412, and a
  refusal arriving as a refusal instead of as a value some caller then merges.
- **Der Streifen-Editor — the surface the author draws a Bahn on, over his own
  writing.** Opened from a Nachfahr-Zeile, fullscreen with every control above
  the drawing area, and a SECOND, slim editor beside the plate one (author
  decision G) rather than a props seam through it: the tested plate write flow
  is not touched, and what the two genuinely share they now share for real —
  the drawing surface is one component (`shell/TraceCanvas`), the registration
  maths stay the one module both import. Copying the geometry would have let
  the two editors disagree about where a stroke lies, which is the defect that
  looks like nothing on screen. Three things differ from the plate and are the
  reason it is its own surface: the underlay is a BLOB, because the strip crop
  route is admin-gated and `private, no-store` and a bare `<image href>` cannot
  send the admin header (the strip tiles' own loader is reused); the frame is
  the stored Bahn's registration minus the box rectangle, so a Bahn drawn,
  saved, read back and re-seeded lands on the same pixels; and „Speichern &
  weiter" walks to the next box of the list's current order without leaving the
  surface, on the `ETag` the save itself handed back — two boxes of one Fassung
  cost one read.
- **Das Absetzer-Soll beside the Bahn, with a warning when they disagree.**
  The editor shows how many joined runs the script writes this word in and says
  plainly that the target counts BODY runs only — i-Punkt and Umlaut are not in
  it, so one run more can be right and two are a different stroke order.
  Without that number, tracing quietly delivers a new Strichreihenfolge by
  picture, which is the one thing the Duktus-Prior exists to prevent.
- **Die Buchstabengrenzen are shown on the Bahn and can be corrected by hand.**
  The seam between two letters is dragged with the pen and saved as an
  `authored` span through the per-box write; the interface says why it asks —
  a corrected boundary is training material for the Span-Zuordner and survives
  every later re-follow. A boundary nobody touched keeps the follower's own
  provenance, deliberately: stamping it as the author's would freeze a guess as
  ground truth. Boundaries belong to the RUN they sit on: redrawing that run
  gives them up and says so, while Anpassen (which moves points and never their
  count) and a run drawn beside them — what the Absetzer-Soll asks for when a
  mark stroke is missing — leave them standing. The narrow rule is the point:
  the per-box write replaces the entry whole, so a boundary dropped in passing
  is a corrected one deleted for good.
- **The first component test for a re-tracing surface.** No `*.test.tsx`
  referenced the plate editor either, so the suite Q6 (b) promises had to be
  written rather than moved: the seeded Bahn's round trip through the strip
  frame, a saved box advancing on the token the save returned, a dragged
  boundary going out as the author's while an untouched one does not, the
  Absetzer warning firing on a mismatch, and a 412 reaching the author as
  something to act on with his drawing still standing.
- **An unsaved drawing is not thrown away without being asked.** „Schließen"
  and the Escape key both stop at a short confirmation while something is
  drawn. A hand-drawn Bahn exists nowhere else until it is stored — no follower
  run recreates it — which is the whole reason this surface exists.
- **Die Nachfahr-Liste — the Eigenhand's work list, one row per written word
  BOX.** The plan called it „der Filter ‚Nachfahren'", and there was nothing to
  filter: Phase 1 put the work-list machinery into the three Vorlage overviews
  only, and the strip panel orders per FASSUNG by Streifen-Befund. This is that
  machinery with the Kasten as its subject — its own row model beside
  `letterRows`/`pairRows`/`wordRows`, wired to `shell/listState.ts` and
  `shell/WorkList.tsx`, with the list state in the URL under the established
  names. Each row says what the Tintentreue found and which sensor named it,
  where the Bahn comes from, how many Absetzer the script writes the word in,
  and the ONE next step: „übersprungen: unautoriert" links into the letter view
  for exactly the keys the Skip-Eintrag named and offers no basket flag at all
  there, because a Ground-Truth gap belongs on the Tafel and not in the Korb
  (V9) — „Maske geändert" asks for `pfad --apply`
  first, and a Kasten off a Bogen printed before the cut geometry gets a
  sentence and no command at all, because that one is „nie machbar" and a
  re-follow would only write the same Skip-Eintrag again. On a box the author
  drew HIMSELF the list never offers a re-follow:
  that line is his own, and inviting the follower to replace it with one tap is
  how it would happen by accident. The order is Schwere → Streifen (author
  decision Q13, Phase 2), and the Schwere is a LADDER, not a number — rot ·
  Folger fand nichts · grau · gelb · von Hand · grün, the plan order inside a
  step. With nothing measured yet the surface says so instead of implying a
  ranking. It is fed by the one hand-wide meta-only read, so a list of every
  box costs one request and not one point of a Bahn.
- **A red Kasten can go into the Auftragskorb.** `specimen_kind` gains `strip`
  beside the two plate namespaces (Vorgabe V7) — a word item whose specimen is
  the box, addressed `S0041/F02#2`. No migration: the column is `String(16)`
  without a CHECK, and no new `kind` either, because a complaint about a
  written word is a word item wherever the word was written. The basket's link
  back resolves to the strip surface with the box in the address AND the word
  in the list's own filter, so it opens on the rows carrying that text rather
  than on every box of the hand; such a row is counted on its BOX rather than
  on the plate's Wortprobe of the same text.
- **A Streifen-Pfad box can be written on its own, and only onto the list it
  was drawn on.** `PATCH /eigenhand/strips/{hand}/{strip}/{fassung}/pfade/{box}`
  stores ONE word box's Bahn and merges it into the stored list; the read and
  the full push now answer with an `ETag` over that list, and the per-box write
  demands it back in `If-Match` (428 without one, 412 when the stored list has
  moved on). A PATCH because the editor knows one box: a full replacement would
  restate the rest of the row from a list the browser read minutes ago and
  overwrite whatever landed in between. This is the first door a Bahn can come
  through from the workbench, which is why the archive chain, the stored format
  marker and the field-level authored guard had to exist first — the route is
  what they were built for.
- **`verfahren` is stamped by the server on that route, never read from the
  body.** The per-box door exists for the author's own hand; a body claiming
  another provenance is refused rather than re-labelled, because a followed path
  stored as a drawing would be ground truth nothing could ever tell apart from
  one. A derivation keeps going through the full push, where the rules for one
  live. `displaced_authored` is deliberately not applied here and the code says
  why: it guards the author's work against a FOLLOWER run, and there is no
  follower on this path — every entry it can store is authored, so the rule
  would refuse nothing while reading like a guard. The refusal of an authored
  skip in `check_paths` is what actually keeps an empty entry from taking a
  drawing's place.
- **The Streifen-Pfad follower measures the two sensors the Tintentreue was
  missing.** Beside every followed word box `tools.eigenhand.pfad` now stores
  the **paper excursion** in x-heights and the **AIoU**, both read against
  that box's own binarised ink mask — the one the follower was already handed.
  Neither is a new metric: the excursion is the bench's standing K-D kernel
  (`tools/tracebench/excursions.py`) with its fixture wiring lifted off, and
  the AIoU is the ruler's own, which grades against an image and needs no
  reference trace. That matters because a written strip has none by doctrine.
  The numbers are measured once and stored, never derived per read (author
  decision D: „Gemessen wird gespeichert, beurteilt wird abgeleitet"), and
  the projection into the stored row is a fixed list with a test that holds it
  against every key `core/eigenhand/tintentreue.py` reads — a sensor missing
  from it would reach nobody and afterwards be indistinguishable from
  „measured 0".
- **A box the follower could not follow says why, in the same list.** Three of
  the four situations that were one indistinguishable „no entry" now write a
  Skip-Eintrag: `no_geometry` (a Bogen printed before the cut geometry),
  `unauthored` (the word needs glyphs the plate does not carry) and `gave_up`
  (the follower itself). They are not the same work — only the last is
  follower work at all — and the Nachfahr-Liste routes by exactly that.
  `not_selected` stays deliberately unwritten: `--box` narrows a RUN and says
  nothing about the other boxes, and the write is a full replacement. For the
  same reason a skip never displaces a stored path: „unauthored" depends on
  today's plate and „gave up" on this run's arms, so a box followed cleanly
  last week can produce a skip this week, and the run drops its own finding
  rather than a good Bahn.
- **One read for „which word boxes of this hand are in which state".**
  `GET /eigenhand/pfade/{hand}` answers the Streifen-Pfade of a whole hand as
  STATE and leaves the Bahnen where they are: per box its provenance, its
  Skip-Eintrag where it has one, the Tintentreue with the sensor that names it
  and its raw readings, the Absetzer-Soll and whether the box is still work —
  and not one of the few thousand points a path carries per word. Before it,
  the same question cost one request per (strip, Fassung) and put every stored
  path on the wire to answer it. The rows are STREAMED out of the database
  (`EigenhandRepository.strips_with_pfade`) and folded in plain Python, not in a
  JSONB operator: the HTTP suites run on SQLite, and a rule only the shared
  Postgres could evaluate is a rule no test here can hold — and „meta-only" has
  to hold in the process as well as on the wire, so a hand's Bahnen are never
  all resident at once. `?nur=offen` narrows the answer to the boxes that still
  want work and drops a Fassung with none left, while the per-Fassung counter
  („3 von 4 Kästen folgen") is taken before the filter — it answers the Fassung,
  not the query, and a Fassung still gets no colour of its own. Until a writer
  declares Streifen-Pfad format 2, every stored row still greys as „Format 1 —
  unvollständig gemessen", so today the filter returns everything and the
  counter's `folgt` is 0 hand-wide; that is the state of the data, not of the
  read. The Absetzer-Soll comes from
  `core.eigenhand.befund.body_runs_expected` on the server so the editor's
  target and the Tintentreue's Absetzer sensor cannot disagree. Reserved and
  `private, no-store` like the pixels it is derived from, pinned as such in
  `tests/test_api_public_surface.py`.
- **Streifen-Pfad format 2 — the API reads and accepts it, and keeps storing
  what is pushed.** `core.eigenhand.pfad.SUPPORTED_FORMATS` is now `(1, 2)`
  while `PFAD_FORMAT` stays the format this image WRITES, and the 409 fires
  only on a number the API does not know. That gap is the lockstep: the server
  admits the newer shape one release before any writer produces it, and the
  stored marker (`eigenhand_strips.pfade_format`) makes the two shapes coexist
  per row rather than per deployment. What a push declares is checked as
  CONTENT, not just stamped — a format-2 field under format 1 is refused, and
  so is a copy of `letter_spans` hidden in the free `meta` under format 2,
  because a row whose cell does not obey its own number is the mislabelling the
  marker exists to prevent.
- **A Skip-Eintrag says why a word box carries no path.** An entry of the same
  list with `status: "skipped"`, a `grund` out of a closed vocabulary
  (`not_selected` · `no_geometry` · `unauthored` · `gave_up` · `other`), an
  optional `detail`, no strokes, and registration and x-height optional (author
  decision C, 2026-09-20). Until now those four situations were one
  indistinguishable state — „no entry" — and they are not the same work at all:
  „skipped: unauthored" is a jump to the plate rather than tracing, and only
  „gave up" is follower work. One list rather than two, because a box has
  exactly one state; a closed vocabulary rather than free text, because the
  four would merge again within a month.
- **Letter boundaries are a checked field with their own provenance.**
  `letter_spans` moves out of the unvalidated `meta` into the entry itself,
  each span carrying `herkunft` (`auto` | `authored`), and its indices are held
  against the strokes they point into: the follower assigns them on the decoded
  path while the entry stores the CAPPED strokes, so a word past 4096 points or
  128 strokes could desynchronise the two silently. The refusal names the span
  and the stroke that disagree — a desynchronised span is well-formed in every
  number it carries, so only the stroke it names can refuse it.
- **Die Tintentreue — one ink-fidelity verdict per written word box.**
  `core/eigenhand/tintentreue.py` derives it on READ out of the sensors the
  follower stored, the way `befund.py` derives its verdict sheet: three
  measured steps (`folgt` · `folgt teils` · `folgt nicht`), one grey state
  carrying its reason in words, and the worst sensor deciding — a good one
  never buys a bad one a step. The thresholds are dated module constants per
  hand and ship under the label „vorläufig": they are borrowed from the plate
  and from the dev-19 set, not measured on this hand, and the blind
  calibration round replaces them once per hand. The Fassung gets a counter
  („3 von 4 Kästen folgen") and deliberately no colour of its own, which would
  be a second verdict beside `befund.vorschlag`. A shared fixture
  (`tests/fixtures/tintentreue_cases.json`) holds the Python reader and the
  SPA's `pfadRohzahlen.ts` to the same answer on the same unvalidated blob,
  as `shaping_cases.json` does for the two shapers. The pre-registration of
  the provisional bounds — with their provenance, the gates and the rulers
  that must not move — is `messjournal.md` §14 „Tintentreue `sep20`".
- **A stored format marker on every Streifen-Pfad row.**
  `eigenhand_strips.pfade_format` (migration `0032`, NOT NULL, server default
  `1`, so every existing row is stamped in place) says which Streifen-Pfad
  format that row's `pfade` cell was written in, and the read now answers with
  it. Until now the answer came from the core constant `PFAD_FORMAT`, which
  means the row said whatever the running image believed: the moment that
  constant becomes 2, every path followed under 1 would read as 2 and a reader
  would apply the newer semantics to entries nothing had measured that way.
  Two formats cannot coexist until the row itself says which it is, so this is
  the half that has to be in place before a second format may be admitted.
  A column rather than an envelope inside the JSON cell — the deferred `pfade`
  cell is not rewritten at all this way, and every reader of it keeps working
  untouched. It is deliberately NOT deferred alongside `pfade`: it is one small
  integer, and „which Fassungen still stand on the old format" is a listing
  question that must not pull a single path to answer — read together with
  `pfade`, because a Fassung nobody has followed carries the marker too
  (`pfade_format < PFAD_FORMAT AND pfade IS NOT NULL`).
- **The archive chain for hand-drawn Bahnen.** `tools.eigenhand.pull --pfade`
  brings a hand's `authored` Streifen-Pfade down out of the shared database
  into the local Kartei, `snapshot` carries them into the private archive
  unchanged, and `tools.eigenhand.sync --from` puts them back. A traced Bahn
  is the one own-hand datum born in the browser: nothing can follow it again,
  and until now neither the own-hand archive nor the DB snapshot held a second
  copy of it. The pulled record lands in the central `kartei.json` and nowhere
  else, because an archive run copies the Kartei in full while it skips an
  already filed Fassung directory as an immutable unit — a file written into
  one would never reach the archive and the run would still report success.
  It carries two versions: its own, so a later reader can tell what it is
  holding, and the `PFAD_FORMAT` the API answered under, so a restore declares
  the entries correctly.
- **A collected list of the taste questions phase 0 and phase 1 left open
  (`admin-redesign.md` §15.5).** Twenty-eight items gathered out of the nine
  PR bodies that each carried their own „open author questions" section — the
  removed header Korb badge, the 9.6 px counter in the coverage grid,
  `ScoreHelp` per row versus once in the toolbar, the Übergänge sort, the
  tab-wide score sweep, the anchor letter replacing instead of pushing
  history, `Hand: —` under V19, `h=` as metadata only, the URL word `reiter`,
  the letter picker's filled/hollow status dots, roving outside the shortcut
  switch, the two surfaces left without roving, the translucent engine
  overlay and the dotted lift connector, and the vocabulary PR's three Q10
  labels. Each says what was built (always the recommendation) and where the
  reversal sits — for most items a single constant, flag or default, and for
  the three that are not (restoring five `TerminalCommand` call sites with
  their deleted locale keys, and wiring the roving hook into two more
  surfaces) the entry says so. It decides nothing: it exists so the author
  does not have to reconstruct nine PR bodies to find the knobs.
- **The workbench can be operated from the keyboard.** The four overviews
  are **Roving-Listen**: the whole list is ONE tab stop, the arrows move
  inside it (↑/↓ between rows, ←/→ between the controls of one row,
  `Home`/`End` to the ends), and Tab leaves again. Measured at 1440 × 900,
  same stack, same data: Buchstaben **77 → 19** stops, Übergänge
  **142 → 44**, Wörter **67 → 21**, Streifen-Galerie **22 → 19** (only five
  tiles in the test stack; the saving grows with the number of hits). Focus
  hangs on the row KEY rather than the index, so it survives a filter and a
  page change and never lands on `<body>`. A wrapping tile surface gets only
  ←/→ — a flex grid has no stable column count, and a ↓ over six tiles at
  1440 px and three at 1024 px would be worse than none — and it is a NAMED
  toolbar to a screen reader, which would otherwise stay in browse mode and
  never forward the arrows at all. **Not included:** the card wall behind
  „Galerie" (154 → 156 stops — the two come from the switch and the stepper)
  and the Nachfahr-Übersicht; both are card lists of the same shape and the
  next use of the hook.
- **Every detail has a Subjekt-Stepper** — ‹ › around the subject plus the
  same movement on **Alt + Shift + ← / →**. Übergänge and Wörter had none at
  all. It follows the order of the overview the reader came from, filter and
  sort included, and because the same two arrows therefore mean something
  different after a filter click, the head names the order visibly. Not
  `Alt+←/→`: that is the browser's Back/Forward, which the admin's linking
  doctrine lives on.
- **A „Kurztasten" switch at the end of the Scope-Leiste**, its state as a
  visible word and the key combination as a caption beside it. Default on,
  remembered per browser. Off, nothing is bound; the ‹ › buttons keep
  working and the Roving-Listen stay — they are structure, not a shortcut.
  The binding never fires in an input field or while a dialog is open: the
  wizard and the Bahn-Editor own their keys themselves.
- **Both measuring grids know the workbench** (`--admin`). A run of its own,
  not the default list: without `VITE_ADMIN_TOKEN` every admin route is the
  boot-error screen, and a run over those reported 11 targets instead of
  ~420 — the type floor even reported „all routes clear" without having seen
  a single control.
- **The focus ring is a shared token.** `focusRing` lives in
  `app/src/styles/focusRing.ts`, beside `hitArea`, and the theme imports it for
  its three MUI rules. It used to be a module-private constant, which left every
  hand-built focusable without it: three surfaces carried their own `2px solid`
  at a different offset, and four — the wordmark, the two landing CTAs and the
  Lesetafel's zoom area — showed nothing but Chrome's 1 px default, the wordmark
  being the FIRST tab stop of every page on the site. The Eigenhand coverage
  cells, bare `<button>` elements with `appearance: none`, showed nothing at
  all. A keyboard walk over twelve routes now finds one ring and no other:
  2 px viridian at 2 px offset, with only MUI's text fields keeping their
  documented border-based focus. A unit test pins the IDENTITY of the object in
  the theme rules, not its equality — a second literal with the same numbers is
  exactly the drift the export is written against.
- **The Übergänge and Wörter overviews are work lists too, and their state
  lives in the URL.** `/admin/woerter` now opens as one row per Wortprobe —
  word, specimen, stored Bahnen, Nachfahr-Status, „Andere Hand" for the
  Abb.-22 plates, open basket items and the Loss once a sweep has paid for one
  — with no image at all; a row expands in place to the same two faces
  (Original · Wie geschrieben) the card wall showed, and `?ansicht=galerie`
  brings that wall back as the opt-in. `/admin/uebergaenge` keeps its letter
  bar and its free-text field, but a matrix cell now STATES what is known
  about its combination instead of composing a picture of it: how often the
  plates wrote it, whether the library stores an override (`generiert` ·
  `Entwurf` · `Override`) and how many basket items point at it, each as a
  word rather than a border colour — which is the one piece of state on that
  page a red-green-deficient reader could not read at all. Mini renders stay
  one switch away in the gallery and under a focused join. Everything is
  derived from reads the admin already makes: no new route, no new request.
- **Six URL axes for the Wörter list, because it genuinely has six.**
  `ansicht` · `sort` · `seite` · `filter` (the free-text „Proben filtern") ·
  `status` (Alle · Offen · Nachgefahren · Unvollständig) · `reiter` (which of
  the three tabs) — the author's decision Q5 (a), spelled out in German
  because a link the author pastes somewhere has to stay readable. The shared
  `shell/listState.ts` grew those three axes as declared parts of a view's
  `ListSpec` rather than a second mechanism beside it, so one reader and one
  writer still keep the rules that make a link work: an unknown value falls
  back to the default, a default never appears in the URL, and a parameter the
  view does not declare travels through it untouched.
- **Both overviews carry their filter chips' honesty rules.** A chip counts
  how many rows it alone would select, and carries no number while the read
  behind it has not answered; a cell prints no „0 Vorkommen" and no
  „generiert" on a read that never landed; and „nichts gefunden" says whether
  the source is empty, the selection matches nothing, or the evidence is still
  missing — only the first two can be undone with „Filter zurücksetzen".
- **Übergabekarte: the local step that is due, shown instead of hidden.** The
  Eigenhand Bestand now carries a block „Am Rechner weiter" — one card per
  step the server can see is open, with the title, the doctrine reason, the
  command in monospace with its REAL parameters and a copy button, „Danach
  hier: …" and the order hint. Which cards are due is decided once and
  server-side (`core/eigenhand/faellig.py`, Phase 1: fetch the standing setup ·
  push the Übergangsraum weights · pull the OLDEST outstanding Bogen, with any
  further open ones named beside it so an abandoned sheet cannot hide the one
  just printed · sync the
  strip images that never came up); the list rides on the existing Bestand read
  as `faellig`, so there is no new route and no second request to keep in sync.
  The commands are built in Python beside the rules because a command is code;
  the German copy lives in the locale keyed by the rule id, and an id this
  bundle does not know renders no card rather than a blank one. A card is
  invisible while nothing is due, and it shows only what the server SEES — a
  snapshot or a local ingest leaves no trace in the database and is named in
  the order hint instead of pretended to be confirmable.
- **`report --faellig`: the same list, printed at the machine.** The
  clipboard does not reach from the tablet to the writing machine, so the
  Bestandsbericht gains the terminal twin of the cards: it asks the server
  (`--api`/`--token` through the existing admin client, never the database) and
  prints the due commands in the server's own order. Deliberately the ONE mode
  of this tool that reads the API — a due list answers „what has not reached
  the server yet", which read locally would always look done — while every
  other mode stays fully offline and makes no HTTP call at all.
- **Scope-Leiste: the admin says what each page is about.** A row under the
  workbench header with two fields — „Vorlage: Sütterlin · suetterlin-1922"
  and „Hand: mn-suetterlin Eigenhand (meine Hand)" — that SHOW both scopes and
  never switch them; the field the open page is about carries `aria-current`
  and a viridian rule beside it, so the highlight survives a colour-vision
  pass. Until now the header named one scope and named it everywhere: the
  Vorlage chip and the Vorlage's basket kept standing over `/admin/eigenhand`,
  which belongs to a hand, while the hand was named on no other page at all.
  That is a labelling error, so the fix is a bar that states both rather than a
  control that changes one.
- **`h=` — the hand travels in every admin link.** All `focus.ts` builders
  take the hand as their last argument, so every URL without one stays
  byte-identical; the Auftragskorb's links always carry it, and so does every
  jump the workbench writes — a subject change inside a view and an Absprung
  into another view alike, so a scope holds for a whole walk. An id that
  cannot be one is dropped, and it never moves the tab title: the title names
  the subject, and the hand is not one. It is carried, not yet adopted — an
  opened link states the hand the task was filed under and does not switch the
  workbench to it.
- **The Buchstaben overview is a work list, and its state lives in the URL.**
  `/admin/buchstaben` now opens as one row per authored letter — glyph, key,
  score chip, the score's deductions and the chips that say what is missing
  (gesperrt · Laufform · n Vorkommen · n im Korb) — with no image at all; a
  row expands in place to the same four faces the card wall showed, and
  `?ansicht=galerie` brings that wall back as the opt-in. Measured on a
  throwaway stack with 31 letters, the page fell from 10 451 px and 31 images
  to 3 480 px and none. Nothing on the surface turns a missing read into a
  number: a chip whose own read has not answered carries no count, and „kein
  Score" waits for the score read rather than describing one that is still in
  flight. Filter chips (combined with AND, each count saying how many rows that
  chip alone would select), the sort and pages of 24 with „alle zeigen" all
  write into the query string — `?ansicht=liste|galerie&filter=&sort=&seite=` — because the state
  of a list is what a link to it has to carry, and `localStorage` cannot
  travel to another device. A new pure module `shell/listState.ts` owns those
  four names and preserves every other parameter untouched, so the subject
  keys survive a filter click and a letter opened from the list comes back to
  the same page of the same filter.
- **The Eigenhand statistics view reports the hand's pen.** The new Statistik
  sub-view states the median nib half width of the chosen hand, beside
  labelled placeholders naming the three figures that need compute still to be
  written. `GET /eigenhand/bestand/{hand}` carries it as `nib_median` plus the
  `nib_readings` it rests on, so the view needs no read of its own and the
  figure is the one the Befund chips already compare against: it comes from
  `core.eigenhand.befund.hand_nib` over the hand's accepted, measured
  Fassungen, not from the stored strip images, whose upload is opt-in. A
  Fassung that could not be measured is dropped rather than averaged in —
  `befund.py` files an unmeasured pen as `0.0`, and counting those would
  quietly report a hairline hand.
- **Overlay layer and role tokens, plus a `mono` token.** `app/src/styles/paper.ts`
  gains `layer`/`layerDash` (Spur · Pfad · Engine), `role`/`roleDash`
  (Tafel · Platte · Eigenhand) and a system monospace stack, and the design
  system carries them as a binding rule: a layer or a role is recognised from
  **Rollen-Etikett + Position + Strichart**, never from colour alone — and a
  stroke style is the dash pattern AND the line cap, because `[2, 2]` under SVG's
  default cap draws square dashes rather than the documented dots. A new
  `paper.test.ts` enforces it. Drawn OPAQUE, every layer clears 3:1 against white
  and against the plate ink and every role against both paper grounds; no token
  wears viridian; each pair's deuteranope separation is asserted, with the one
  collision the period palette cannot resolve (Ocker vs Zinnober) named so it can
  never widen unnoticed. Where a layer is drawn TRANSLUCENT over a scan the floor
  is deliberately not met — the ink underneath has to stay readable, so the engine
  silhouette at 0.42 composites to 1.81:1 on white and 1.71:1 on the ink — and
  every such opacity is a named token (`layerAlpha`) whose composited contrast the
  test measures by name, so no tune moves it silently. The role tokens ship ahead
  of their consumer, which arrives with the Rollen-Spalte.
- **The Freigabe-Maschine proposal — how an ever-growing hand gets released
  again and again (`docs/proposals/freigabe-maschine.md`, status `offen`,
  no code).** The author's decision Q24 (i) of 2026-09-18 asked for the
  target picture NOW, before the phase 5 schema PR, so that the per-hand
  variant band (Q19 a) and the hand preview route (Q22 a) are built to fit
  it. The reason is his second guiding sentence: the own hand is the
  optimisation target and keeps growing, so the role change of `vision.md`
  „Drei Rollen" is not a one-time switch but the first of many deliveries —
  and today there is not even a log of which `apply-laufform` changed what
  (scenario S10). The proposal settles what a Stand is (a complete,
  create-only set of ONE hand's running-form rows under ONE variant number
  in that hand's band, plus a header that keeps the apply report the HTTP
  response throws away today), how the band is cut (`hands.laufform_variant`
  is the band BASE — a datum per HAND, the next free hundred of its script,
  so a script with two plate hands such as Kurrent fits — a Stand number is
  base + running index, 100 per hand, never reused, zero DDL on
  `templates`), and how a Stand comes to be (copy-then-insert, because
  `/write/word` reads a missing row as a chart fallback; copied from the
  hand's working line — its newest Stand since the last pointer movement,
  otherwise the delivered one — so that partial applies accumulate as they
  do today while a rolled-back Stand passes nothing on; the manual
  `PUT`/`DELETE …/laufform` become Stand operations; the first own-hand
  Stand starts empty, never as a relabelled plate form).
  The delivery pointer is an append-only log resolved as source → hand →
  newest row, NOT one pointer per style: the reading quiz stays with the
  1922 forms after the role change (author, 2026-09-07), so two hands of one
  script deliver at once, and `/write/word.svg` titles its picture with the
  source. Delivering and rolling back are the same act — one appended row
  with a mandatory reason — and stay a terminal act the author decides, never
  an admin button. Regression is per hand and deliberately different: a plate
  Stand runs the frozen word ruler as an A/B of two roots with identical
  references; an own-hand Stand gets NO headline (Prüfstein 2) but coverage,
  evidence, within-hand form movement, a pre-registered never-harvested
  holdout and the blind human pass — and an own-hand delivery must leave the
  plate's fixture rows and headline untouched. Archive snapshots stay
  create-only and stop being the rollback. It also names what the three
  design sketches proposed and the doc rejects, six questions only the
  author can answer (FM1–FM6), and a build order that slots into
  `admin-redesign.md` §15.3.
- **Reading the code for that proposal turned up four things the plan had
  not seen, recorded in its §3.** The public `GET /sources/{id}/templates`
  lists every variant of a script with its `advance`, so an undelivered
  own-hand Stand would be publicly visible even with `/write/glyphs` closed
  — a second leak beside the one Q19 names. A plain `glyph_pairs.hand_id`
  column (Q23 a) does not separate two hands, because the unique key
  `(style_id, left_key, right_key, variant)` does not contain it. The pooled
  pen reads `half_widths` without a variant filter while every running-form
  row copies its chart row's widths, so each retained Stand would silently
  re-weight the public stroke width. And the own hand's source pools nothing
  at all. None of it is fixed here; each lands in the schema PR or in a
  question to the author.
- **The project's reference words are pinned into the Eigenhand strip plan.**
  `pool pin` appends one strip per reference word the plan did not already
  carry — the two §9 words `lesen` (Pflicht-Anker) and `denen` (the
  generalisation word) plus five words of the frozen dev-19 development
  split. The twelve dev-split words now exist three times over: as a plate
  sample, as the author's own strip and as a system rendering — the
  word-level bridge between Tafel, Platte and Eigenhand, which comparing them
  only through items never gives. `lesen` and `denen` are not on the 1922
  plate; they gain an own-hand strip beside their rendering, a two-way
  comparison. The other seven were already planned and stay where they are
  (a pin says "write this early", not "write this again"); the new strips are
  `S0182`–`S0188`, and `S0001`–`S0181` stay byte-identical — now held by a
  recorded digest instead of by a promise in prose.
- **Rohzahlen-Chip: the follower's sensors per word box, as numbers.** With
  „Pfad zeigen" on, the Eigenhand strip panel now prints one chip line per
  Kasten — ink the Bahn never visits (percent), Absetzer, Sprünge, Haken —
  read out of the path data the switch already loads, so it costs no extra
  request. Labelled „Zahl, kein Urteil": nothing here is coloured or judged,
  because the Tintentreue traffic light lands in the same place later and the
  two must not be confused. A single sensor the follower never wrote reads as
  a dash and a Bahn carrying none at all as „nicht gemessen" — never as 0,
  because `ink_unvisited_share: 0` is the best reading a Bahn can get and the
  two would otherwise look alike. Over a whole strip each line names its
  Kasten by the index `--box` takes, so a row holding the same word twice
  still says which cut a reading belongs to.
- **Filters in the Auftragskorb drawer.** Three selects — Status, Ebene and
  Stufe — narrow the basket the admin already holds, and the grouping stays
  the one by status with the handed-back rows on top. Grouping BY Stufe was
  the obvious alternative and cannot work: a stage is a diagnosis written by a
  transition, so a freshly filed row carries none — the bulk of the queue —
  and all of them would fall into one nameless bucket, while the handed-back
  rows could no longer stay on top. The counts in the title and the header
  badge keep reading the unfiltered rows — a filter that changed them would
  let the workbench claim work was finished by hiding it. Choosing „Erledigt"
  reveals the archive on its own, so the filter and the „erledigte anzeigen"
  switch never contradict each other, and an empty list now says which of the
  three silences it is — and only names the switch when flipping it would
  really bring a row back.
- **`apply-laufform` keeps a running form with the hand it belongs to.**
  `templates` is keyed per style and carries no hand dimension, so a second
  hand's apply would have written over the plate's running forms. A hand now
  writes a style's Laufform row if it is the hand registered on the style's
  teaching chart (`sources.hand_id`) or the row's own stamp
  (`trace_meta.laufform.hand_id`) names it. The stamp clause holds without any
  registration, so a row derived from another hand is protected either way. A
  row without a stamp — every row the manual harvest PUT ever wrote — belongs
  to the registered plate hand; while no chart of the style registers one,
  which is the state of every style today, any hand of the style may still
  write it. Registering a chart protects those rows, and it is how a plate
  hand takes a stamped row back. Reported in the endpoint's existing per-key
  idiom (200 with a `foreign_hand` skip naming `owner_hand_id`) rather than a
  route-level refusal, because a hand can own some of a style's rows by stamp
  and not the rest. Inert on today's data, where exactly one hand exists.
- **`.claude/skills/verify-frontend/seed-local-admin.py`, a loopback-only
  seeder for the throwaway stack.** A migrated local database holds the styles,
  the chart sources and the quiz words and nothing else, so the Eigenhand view
  opens empty and no write flow can be clicked. The script prints a Bogen,
  accepts its rows, stores a synthetic strip image per row and follows every
  word, with invented `meta.tintenpfad` numbers spread over a good, a middling
  and a bad word box — including the `0.0` and the `null` that a `||` reader
  gets wrong. Its `--hand` is confined to a reserved `wegwerf-` namespace, so no
  real hand can be named, and it refuses to write when the API reports a hand it
  did not create. It is a skill asset rather than a `tools/` module because
  `tools/` is the measurement layer and writes no database, and nothing it
  writes may ever be measured.
- **`tests/test_seed_local_admin.py` covers the seeder's guards.** They are what
  stands between a mistyped flag and a plain overwrite of the author's hand
  setup, and they are pure enough to test: loopback and remote URLs, a hand
  outside the reserved namespace, a foreign hand that `--reseed` must not talk
  past, a malformed Fassung id, and the reruns that are meant to succeed.
- **The path form of the word reads: `GET /sources/{id}/write/word/{text}`
  and `…/write/word/{text}.svg`.** The same answer as `?text=…`, with the
  text as the last path segment — for clients that lose the query string on
  the way. A strict AI fetch client (Claude's web_fetch, 2026-09-18)
  normalises an unseen URL to the closest one it has already seen and drops
  the query; the API then answers a correct 422 that such a client shows
  only as a status code, so an assistant asked to show a word in Sütterlin
  failed silently. Cache-key normalisation and corporate proxies do the
  same, so the fix removes the failure mode rather than working around one
  client. The query form stays; the narrow rate-limit bucket meters the
  path form by its text like the query form (`api/rate_limit.py`), the
  public/reserved split lists both routes, and llms.txt plus the Tafel
  page's machine block carry ready-made example URLs, because the same
  client also refuses paths it has never seen.
- **Admin-Redesign plan (`docs/proposals/admin-redesign.md`).** A greenfield
  plan for the admin area, written for discussion before anything is built:
  the browser walk through today's four views and the Korb as an Ist-Befund,
  three design options (Evolution · hand-centred · queue-centred) with the
  information and the buttons each screen carries, the shared specification
  of the per-letter and per-join statistics from the own-hand strips (the
  „folgt der Tinte?" gauge, the re-trace triage, derivations, the „in meiner
  Hand" preview), typical usage scenarios, and the numbered question
  catalogue the owner answers first. Six Fable design lenses, three judges
  and an adversarial critique round produced the material; nothing in the
  app changes with this PR.
- **The Saat-Korrespondenz: a measured way from the decoded path to a
  Laufform anchor set.** `tools/laufform/saatkorrespondenz.py` walks the
  bookkeeping the Tintenpfad already carries — decoder state → seed sample →
  place in the composed letter → chart anchor — so an occurrence can be read
  off a pen path without distributing anchors over its arc length, which is
  the one thing that would silently redefine what a Laufform measures. The
  link `core/compose.py` does not record is not estimated but PROVEN per
  point (exact affine slice identity, residual below 1e-6); an anchor without
  a proof, or without a seed sample on the ink, is uncovered and says so.
  `tools.laufform.harvest --occurrences tintenpfad` is the arm that uses it,
  and `--apply` refuses the arm. At the default `fit` the harvest's drafts,
  occurrences and word records come out byte-identical; the one thing that
  does change there is `--diag-csv`, which gains the three `corr_*` columns —
  empty on every fit row — so a diagnostics file is not byte-comparable across
  this change. Author decision A48, way 1 of the three in `tintenfolger.md`
  §7.11, measured and filed as „Laufform A48 `sep13`" in `messjournal.md` §14.
- **Der Streifen-Pfad: the followed pen path of a written word, stored as data
  beside the image.** A Fassung carried a picture, a verdict, a Befund and a
  Fleckenmaske — but no ductus; the image said WHERE the ink is and never in
  which order the pen laid it down. `eigenhand_strips.pfade` (migration `0031`)
  now holds, per written word box, the strokes in the word's own units — the
  same frame `word_instances.strokes` uses — the registration in the strip's
  pixels, the Verfahren, the follower configuration, the day, and the size of
  the Fleckenmaske it was followed under. It is computed offline and stored
  through `PUT /eigenhand/strips/{hand}/{strip}/{fassung}/pfade`, because the
  API image ships no `tools` and the server can therefore never follow a path
  itself. The column is deferred beside the PNG, so no Bestand read drags every
  path of every Fassung along, and a path deliberately never enters
  `word_instances`: that table's rows are the frozen Tintenfolger reference set.
- **`tools.eigenhand.pfad` — follow, look, and only then write.** It reads the
  strip image, the Bogen layout and the box rectangles over the admin API, cuts
  each word out and runs the Tintenpfad over it with the configuration the
  campaign settled on (`tip_read` · `rail=tentfit` · `edt_upsample=4` ·
  `ink_bridge_xh=1.0` · `hairpin_tip` · `ride_back` · `tip_grey_stop` ·
  `self_jump`), which travels into the stored row. A dry run is the default;
  `--apply` writes the shared database and belongs behind an archive snapshot.
- **One path overlay, two surfaces.** „Pfad" joins the layer buttons in Wörter
  and „Pfad zeigen" lays the same drawing over strips and word crops in
  Eigenhand: a colour ramp in writing order, a dot where the pen touched down,
  an arrow head at each stroke's end and **dashed connectors for the Absetzer**
  — the part a single flat colour hides completely, because a lift looks
  exactly like a corner. Herkunft and date stand beside it — and a Fassung
  whose paths came out of several runs says „verschiedene Läufe" instead of
  lending them the first word's; `WordInstanceOut` carries its `updated_at` for
  that, and the strip listing every box's pixel rectangle.
- **Schlange — an elastic-curve (snake) follower kept as a building block,
  never wired in.** The author's own physics statement about the "Welle"
  round ("die anderen Versuche aber richtig behalten") applies here as much
  as to its sibling Hook: rather than the chain's per-anchor deltas, every
  welded pen run of a word evolves as a discrete snake in the
  coarse-to-fine EDT valley — a semi-implicit metric step
  `(I + ℓ⁴·D2ᵀD2)⁻¹` so neighbouring nodes move as one wave, arc-length
  reparametrisation with the ductus corners kept as breakpoints, a bending
  energy on the curve (free at the corner rows), the chain's own coverage
  pull capped and averaged per node, and the affine seed of iteration 17.
  Measured on the twelve loop words against TWO baselines, each arrow named
  with its own left side. Physics **against iteration 17** (18 · 162 · 29.87):
  paper reversals 18 → 0, ink reversals 162 → 78, Papier-Strecke
  29.87 → 4.47 xh — the best physics result of the round. Ruler **against the
  production base** (dev-19 0,045881): 0,045881 → 0,051445, 6 : 13 on three
  named classes — and against iteration 17 the same run reads
  0,044431 → 0,051445, 2 : 17, so the ruler is lost against either. An honest
  partial negative, kept for the mechanism rather than the artefact: the new
  `tools/pairlab/schlange.py` is a second, stand-alone follower beside
  `tools.pairlab.chain` — it borrows eleven private helpers by name from
  five modules (`tools.pairlab.chain` and `.follow` among them; a test
  pins every signature) but adds no switch to any of them, so the chain
  solve stays byte-identical by construction. No DB, no `core/` change, no
  fixture change. The numbers above were measured on the module as it stood
  before this PR's own review round fixed a real `seed_curve` corner-index
  off-by-one (a shared and a non-shared seam had their arc-length offsets
  swapped, moving a corner from its true arc length 80.0/90.0 to 100.0/70.0
  — wrong on almost every fixture word, not the untriggered edge case the
  fix's own commit message called it); the fixed module no longer
  reproduces them (`das` measures 600 vs. 625 stroke points pre- vs.
  post-fix) and re-measuring it is left to whoever next picks this building
  block up.
- **The Wellen-Basis moves from a private branch into the repo as a kept
  building block, off by default.** `build_chain_problem(wave_spacing=…)`
  re-parametrises the chain solver's free per-anchor deltas as
  `deltas = B @ c`, a clamped cubic B-spline design matrix over the seed's
  arc length, one block per pen stroke, continuous across a letter seam
  except at a retrace letter (the t's bar), whose tail ends its own block at
  the seam and the block that resumes is anchored back to it. Only
  `unpack`/`_pack` change, so
  every energy term, the retrace guard, the reports and the analytic
  gradient (the exact chain rule `Bᵀg`) keep reading per anchor; a
  one-anchor zigzag simply has no representation in the basis, so no term
  has to price it. The follower carries it as `--wave-spacing` (plus
  `--wave-arc seed|current` for the abscissa and `--wave-report` for the
  field-coherence numbers alone); at `wave_spacing = 0` geometry, bounds,
  gradient and the solve itself stay byte-identical to the follower before
  this PR — only the serialised `weights` blob every artefact carries gains
  the three new fields (`wave_spacing`, `wave_arc`, `wave_report`).
  Measured (§14 "Welle `sep11`", `docs/proposals/tintenfolger.md` §7.9):
  13 rows, zigzags 49 → 11 (−78 %), paper distance −54 %, dev-19 0.041403,
  15 : 4 against the base arm — but ink reversals rise 162 → 200 (+23 %)
  and the mandatory anchor `das` worsens by +0.0782: a coherent field
  cannot repair a misplaced affine seed pointwise. The author's own words
  are the reason it stays in the tree rather than in a branch: "die anderen
  versuche verfahren aber richtig behalten vielleicht brauchen wir die mal
  noch oder nehmen uns davon noch bausteine zum optimieren des tintenpfad"
  (2026-09-12) — kept as a building block for the Tintenpfad work, not
  adopted as a default. Two review-round hardening fixes: a subnormal
  `--wave-spacing` (e.g. `1e-320`) no longer overflows the span-count ratio
  to `inf` and crashes on `round()`; `wave_report`'s coherence walk now
  starts a resumed block from its `anchor_row` too, so the seam-to-connector
  jump at a retrace letter is no longer invisible to `lipschitz_per_xh`,
  `max_step_xh` and `n_pairs`. Glossary: Wellen-Basis (extended with the
  switches and the repo date).
- **Four more measured arms of the Tintenpfad, for the corners at reversal
  points and three named residues, all off by default.** The author saw
  „die ein oder andere Ecke, die komisch aussieht bei den Umkehrpunkten".
  The corner is the thinning's: a hairpin turned where the skeleton ends,
  half a nib short of the ink's tip. `hairpin_tip` (Haken-Spitze) reads the
  tip at every same-strand hairpin as the run ends are read — the strand's
  rest and the ridge walk to the end of the mask, out and back, every
  vertex on ink. `ride_back` (Rückfahrt statt Absetzen) is the ß rule as a
  decoder rule without an ink evidence: a seed lift whose landing lies
  behind the pen on its own strand is ridden back over that rail, so the ß
  stem is written down and up as the hand writes it; the three `muß` rows
  halve their distance to the hand trace. `tip_grey_stop` (Grauwert-Stopp)
  lets every tip walk — run ends and hairpins — stop one step before the
  crop's grey reads paper, the reversal sensor's own test, so a walk no
  longer runs through the pale halo of a round cap. `self_jump`
  (Selbstsprung) lets the decoder pass a node its strand visits twice, which
  removes the two lifts the finer rail had introduced in `will` and
  `Galoppieren`. A fifth arm, a corner instead of a Hermite bow between
  anti-parallel tangents, was measured on its own branch
  (`tintenpfad-ecken-ecke-statt-bogen`) and is not shipped: it never fires
  on this plate, the sharpest transition cosine is −0.43, so the corners
  the author saw were cut-off hairpins, not bridges. Every default run
  stays stroke-identical
  to the delivered Tintenpfad; the numbers of the round stay on the progress
  page and in the PR until a §14 entry books them.
- **Three measured arms of the Tintenpfad, each a reading of the ink or a
  rule of the decoder, all off by default.** The author asked to optimise
  the strand-decode follower and test whether it becomes the best method,
  under his standing condition that no point may move without its
  neighbours. `tip_read` walks every free run end along the strand and then
  along the ridge of the distance transform until the frozen ink mask ends —
  no fixed amount, the mask is the stop — so the Anstrich and Auslauf the
  thinning cut short are written to the tip (the four `und` rows lose their
  bare exit stroke). `rail=tentfit` with `edt_upsample` reads the ridge with
  a least-squares tent over ±2 px on a four-times finer raster of the same
  distance transform, cut by the mask's own adaptive threshold inside the
  mask's edge band; the pixel moves along its normal only, capped as before,
  and the raw kink median falls from 9.7° to 8.0° without a low-pass on the
  path. `ink_bridge_xh` turns a decoder lift into a chord only where the
  crop's grey across the straight gap reads faint ink below the paper level;
  a blank gap stays a lift (two of nine tested gaps qualify, `haben` and
  `schießen`, both inside the mask). Two further arms were built and measured
  as honest negatives and stay off: a stub filter that absorbs junction
  strands under 0.25 xh changes no stroke, and a double-ink evidence for the
  ß stem never fires because the plate's stems read one to one-and-a-third
  pen widths. A companion switch `spur_at_ends` keeps the thinning's fork
  spurs at strand ends and is measured inert on this plate. Every default
  run stays stroke-identical to the delivered Tintenpfad (only the new
  weight fields at their off values appear in the artefact); the numbers of
  the round stay on the progress page until a §14 entry books them.
- **The one-row round on the `d` running form is judged, and its class clears
  both thresholds without a single vote against.** Round 10 — 48 screens, the
  stored rows against the same composition plus ONE overlaid Laufform row
  (`d`), everything else identical down to the pinned registration — returned
  `d-rein` **0 : 10 for the candidate at 0 % ties**: every one of the ten words
  that draws a `d` without a `u` neighbour went to the candidate, and so did
  both mirrored repeats of that class. The instrument is the strongest so far:
  8 of 8 mirrored pairs named the same arm, and on the four DECIDED pairs the
  judge switched sides with the mirroring every single time; the 26 bit-identical
  null probes were all read as "no difference". The global line still says
  `adopt: false` — by construction, because those 26 null probes are a tie
  floor of exactly 65.0 %, computed in the pre-registration before anyone
  clicked, which is why the plan reads the verdict inside `d-rein`.
- **The round's own artefacts are in the repo** (`data/humanbench/runde-10-*`):
  the result text, the narrow key with its class per screen, the analysis JSON
  (reproduced byte-identically from the full key, checked) and a provenance
  stamp carrying both arm checksums, the root export the round was built
  against, and — for the first time in a word round — a clean build worktree.
  The full key, the payload, the two arm files and the candidate card stay out.
  The stamp says what the narrow key cannot recompute, and here that is the
  verdict itself: it shows that `d-rein` was decided ten times, not for whom.
- **`tools.pairlab.tintenpfad`, the Tintenpfad — a strand-decode follower
  that follows the ink first and assigns the letters afterwards.** Stage 1
  builds STRANDS from the frozen skeleton after the ink evidence (spur
  pruning, smoothest-continuation pairing at every junction, a sub-pixel
  rail read off the distance transform along the normal); stage 2 decodes
  the affine-registered seed through them by a Viterbi — monotone rides,
  priced hairpins, jumps and paper boardings, a hysteresis against
  out-and-back jumps — and emits the strand pixels themselves as the pen
  path, Hermite-bridged at jumps and arc-length-uniform. Every constant is
  frozen in `TintenpfadWeights` and travels into the candidate;
  `--legacy-p5` reproduces the prototype's measured row; every sensor the
  judges asked for (unvisited ink, excursions by kind, truncation, kink and
  turn distributions, label agreement, displacement coherence) is written
  per word. Measurement layer only: `core/` untouched, the chain follower's
  default byte-identical (the It.17 recipe re-run matches
  `temp/coarse-sep10/affine/a1/cand.json` on every stroke of all 13 rows).
  No adoption and no §14 entry — the artefact under `temp/wellen-sep11/`
  is the author's to judge. Glossary: Strang · Strang-Dekodierung.
- **Seven follower switches from the night loop on fechten · kann · unter.**
  The author refused to judge round 11 („die Buchstaben folgen nicht der
  Tinte, die springen wild hin und her") and asked for three bad candidates
  to build on until the ink runs roughly right. Each switch names one defect
  and is off by default, so every default fit is byte-identical:
  `--bar-bridge` plans the t's crossbar pen-down as `compose_word` draws it
  (the chain lifted at the t's foot — the author's own find);
  `--chain-seed grid-scale` searches a letter's WIDTH as well as its place,
  with a symmetric cost over the ink that letter owns, and `--seed-ramp`
  carries the scaled exit into the next connector so no chord runs through
  the paper; `--paper-weight` is the Tinten-Klammer, a steep hinge past one
  pen width from the skeleton; `--soll-source ink` lets the topology guard
  demand a crossing only where the ink has a branch point (the chart's `e`
  has a loop, this hand's `e` is a hairpin); `--kink-weight` is the
  Unstetigkeits-Preis, the author's 2026-09-06 Leitsatz as a term with an
  exact gradient (corners and lifts exempt); `--seed-form laufform`,
  `--no-init-terms` and `--seed-min-gain` are the loop's controls;
  `--letter-smooth` (Formglätte, second differences of a letter's
  displacement from its seed) is the loop's measured negative, kept as the
  control it was; `--chain-seed affine` is the Gauß-Verschiebung
  (`tools/pairlab/affinereg.py`): per letter an affine map — shift, x/y
  scale, rotation, shear — registered on the blurred ink image coarse to
  fine, the author's own picture of two signals laid over each other until
  their difference is minimal, and the first seed with which fechten and
  unter follow the plate without one excursion into the paper. The numbers of the loop stay on its progress page until a
  §14 entry books them — the author's own condition.
- **`tools.tracebench.reversals` prints the Papier-Strecke beside the
  reversal count.** A straight chord through the paper reverses nowhere and
  counted zero; its length in x-heights (`paper_len_xh`, the path walked at
  one pixel over the sensor's own paper test) is the second sensor the loop
  needed, and the one that caught the seed chords.
- **The seed is measured as a chain arm for the first time, and it is an honest
  negative worth keeping.** Author decision A39 runs rescue path (1) of round 9:
  `--chain-seed grid` starts each letter's translation block where the bounded
  grid search finds that letter on the ink instead of at the composed placement
  — a start point, not a claim and not an objective, so the weights, the guard,
  the evidence and the ruler are byte for byte the ones the production chain
  runs. It fails: the standing aiou gate tears at `Wer` (−0.0187) and `das`
  (−0.0074), `cross_missing` goes 11 → 13, and the dtw p90 rises. It also heals
  exactly the word the judge called „richtig schlimm" — `unter` gains **+0.1072
  aiou** and loses all five of its paper reversals, because the base run is
  reverted to init there and the arm's is not — while damaging exactly the one
  he called good. Reference-free the Soll distance falls 85 → 74 and the paper
  reversals 49 → 42 (45 → 32 without `regieren`, which starts MIXED because one
  of its slots ends at the block bound and is therefore left unseeded — the only
  one of four such words that gets worse, so the mixed start is a plausible
  cause and not a proven one). The whole aiou spread turns out to be the guard
  rather than
  the ink: 28 of 63 words change their verdict, the ones moving to `revert-init`
  lose 0.0770 median and the ones leaving it gain 0.1034, while the 35 unchanged
  move ±0.0005. No default flips, no proposal goes to the author; the two
  conversions and the composer's e-width task are registered in
  `tintenfolger.md` §7.9. Pre-registration, measurement and the round-11 build
  are in `docs/reference/messjournal.md` §14 „Kette K-G Saat-Registrierung
  `sep09`".
- **`tools/pairlab/seedgap.py` — the seed-gap inventory, and it splits the
  defect the judge named into two halves with different cures.** Round 9 ended
  with the author asking why the same `e`→`r` pair reads well in `Wer` and
  „richtig schlimm" in `unter`/`regieren`, and the answer pointed at the SEED:
  the Kette starts from the composed word, and where that start sits on the
  wrong ink the solver settles there. The sensor measures, per letter slot, how
  far the chain's own seed anchors lie from the plate ink — once as the
  whole-letter translation the bounded grid search wants (**Saat-Versatz**, a
  placement error the solver's translation block can absorb) and once as the
  per-anchor distance that survives that translation (**Saat-Rest**, the
  composed letter's shape not being the hand's). Splitting them is the point:
  only the first half is reachable from the follower at all, and the second is
  the standing composer task „e-Breite" (`tintenfolger.md` §7.2), which moves
  `core/compose.py` and is therefore an author decision, not an arm.
- **`tools/tracebench/reversals.py` — the paper-reversal sensor, landmark-aware
  by construction.** The first count of the same defect was withdrawn on the
  author's objection because it counted the DUCTUS: `Galoppieren` led its table
  with 23 reversals, every one of them a real turning point inside the ink. This
  one counts a reversal only where the vertex lies in the PAPER, which is where
  the eye reads a zig-zag — the same lesson the Kringel catalogue taught, that a
  sensor without landmark awareness measures the ductus instead of the defect. A
  report bound to no gate, and its numbers are stable across the thinning
  threshold and both paper definitions rather than balanced on one.
- **`--window-xh` for a humanbench word round: show the place, don't hide it in
  the word.** Round 9 asked the judge to compare two centerlines over a whole
  word at 2× magnification and got 44 „no difference" out of 44 — a 0.05 xh
  needle is a few screen pixels there. The flag cuts the screen to an excerpt
  around the point where the two arms part worst (`arm_gap_site`, the midpoint
  of the worst-separated pair, so a mirrored repeat gets the same frame as its
  original) and trades context for resolution. Both panels still share ONE
  window and both arms are still drawn in full, so §8's blindness is untouched;
  the stamp carries `window_xh` either way, because a windowed round's numbers
  must never be pooled with a whole-word round's. Construction rule §3.4a in
  `docs/reference/menschliche-bewertung.md`.
- **The `d` running-form row becomes an arm of its own, pre-registered and
  built.** Round 8 threw out the 15-row chart-seeded card as a whole, and its
  per-row decomposition found exactly one row that cleared both thresholds:
  `d` at 10 : 2 of the decided words with 14.3 % ties — the row the judge named
  unprompted. That number was conditional, because all fifteen rows moved at
  once. On the author's decision A40 the row now stands alone: a fresh harvest
  on the production root (twice, byte-identical, 227 occurrences), an overlay of
  that ONE row over the stored rows, and a short human round over the 40 words
  it takes to carry blind repeats. Two byte comparisons keep the round anchored
  to the judged one instead of merely resembling it — the harvested row comes
  out identical to the one round 8 showed (the comma exclusion touched no word
  drawing a `d`), and the base arm's composed words are identical too. The
  pre-registration, the ruler numbers (0.108153 → 0.108339, pairs unmoved) and
  the visibility figure the round is bound to (median `arm_gap` 0.1030 xh
  against a declared 0.05 floor) are in `messjournal.md` §14 „Laufform LF17
  `sep09`"; the write of the row stays the author's step and a declared
  re-baseline, with the script prepared as a dry run by default.
- **The Übergänge route has a process page, and the register gate now demands
  its ledger lines.** Twenty §14 entries between `aug29` and `sep08` measured
  the join grammar — J1 to J6, the two sensors S1 and S2, the `aug30` basket
  round — with no `verfahren-*.md` to land on, which is why rounds 5, 6 and 7
  each shipped without one; the round 7 filing named that as a finding. Author
  decision A43 of 2026-09-09 creates
  `docs/reference/verfahren-uebergaenge.md` in the shape of its four siblings:
  Steckbrief, current state, one ledger row per measured arm, every number a
  dated quote from the entry it belongs to. `tools.docs_register` learned the
  route with it, so an Übergänge entry without its dated ledger row now fails
  the „Docs-Register" job the same way a Kette entry does.
- **The page is honest about not being a duel route.** Kette, Lotse, InkSight
  and Nullprobe compete to follow the ink of a written word; Übergänge is the
  layer underneath that all four compose on, and it earns a ledger because its
  arms move adopted defaults — today the exit trim (A37), tomorrow whatever
  replaces it. `verfahren.md` says so under its route table and also says why
  Laufform, Lineal and Feder, which appear in the same register column,
  deliberately have no page.
- **The blind trace round on the K-E mark claim is judged, filed and booked as
  an honest negative.** Round 9 — 54 screens, the shipped production chain v5
  against the same run plus `--mark-claim`, both arms drawn as followed
  centerlines over the plate's own ink, so the accuracy question and the tag
  `VERGLEICH` — returned **no decided screen at all**: 44 of 44 words "no
  difference", 100 % ties against a ≤ 25 % threshold, and a candidate share
  that has no denominator. Three of the four pre-registered falsifiable
  expectations fall. `ziel` was claimed visible FOR the candidate and is not:
  the `die-2` healing the whole family was founded on (Soll 5 → 4, aiou
  +0.0227) is not an eye finding, and the half sentence "the V needle is gone
  by eye" in the `sep07` entry was a builder's construction note, never a human
  verdict. `riss` was claimed visible for the base and is not either: the
  standing −0.003 aiou gate punishes something at `regieren` and `muß` that no
  human sees. Only the null controls hold, 6 of 6 correct — so the answer habit
  is not the explanation.
- **The round's own artefacts are in the repo** (`data/humanbench/runde-09-*`):
  the result text, the narrow key with its suspicion class per screen, the
  analysis JSON (reproduced byte-identically from the full key, checked) and a
  provenance stamp carrying both arm checksums, the root export the round was
  built against and the dirty-worktree flag of its build commit. The full key,
  the payload, the two arm files, the two follower candidates and the strata
  file with its per-word displacements stay out. The stamp says what the narrow
  key can and cannot recompute: everything except the mirroring flag and the
  arm naming, which is exactly what makes "10/10 same arm across mirrored
  repeats" readable.
- **The blind word round on the chart-seeded Laufform card is judged, filed and
  booked as an honest negative.** Round 8 — 75 screens, the stored rows against
  the 15 rows a write would install, placement pinned — goes 20 : 13 to the
  base among the 33 decided screens (39.4 % against a ≥ 60 % threshold) at
  47.6 % ties (against ≤ 25 %). Both thresholds fail, so this is not the J4
  shape where only the tie bar broke: the direction points at the base too. The
  round itself carries the claim — ten of twelve mirrored repeats name the same
  ARM at six of twelve naming the same side — and its instrument is clean,
  with all six null controls called "no difference". Per class the
  pre-registered visibility claim does not hold: `zeile-stark` ties 54.2 % and
  `lineal-verlierer` 50.0 %, both of them the classes that were claimed to be
  visible, while the unclaimed `zeile-schwach` comes closest to a verdict at
  26.1 % ties and 52.9 % candidate. The write of the card does not happen; the
  chart seed stays the harvest default, which is what decision A38 actually
  settled.
- **The pre-registered fallback was run before anything was discarded, and it
  is exact rather than approximate.** Dropping `Z` touches only the three words
  that draw a `Z`, so the remaining 60 screens ARE the 14-row card byte for
  byte — and they move the verdict from 39.4 % / 47.6 % to 38.7 % / 48.3 %.
  `Z` carries a third of the RULER loss and is the least conspicuous row of the
  card to the eye (1 : 1 at one tie), which is the finding: the ruler's loss
  and the eye's verdict are not the same axis.
- **A per-row decomposition carries the asymmetry rule one step further**
  (`data/humanbench/runde-08-zeilen.json`). Attributing each judged word to the
  rows its composition actually uses — the same gate `compose_word` applies to
  an overlay — reproduces the round's own null-control set exactly, and then
  separates the card: `d` takes 10 of its 12 decided words (83.3 %) at 14.3 %
  ties, the only row above the class floor to clear both thresholds and the one
  the judge named unprompted; split by its `u` neighbour it is 10 : 0 without a
  single tie. Against it, `h` takes 0 of 8 and `n` 3 of 15. The two rows the
  word ruler rewards most — `p` at 3 : 0 better and `w` at 4 : 2 — are two the
  eye rejects outright, which prices `menschliche-bewertung.md` §9a row by row
  instead of leaving it a maxim. The rows overlap, so the table ranks them and
  adopts none; the `d` row is proposed as its own pre-registered arm on today's
  root, which needs the author's yes and its own dated entry.
- **The round's own artefacts are in the repo** (`data/humanbench/runde-08-*`):
  the result text, the narrow key with its suspicion class per screen, the
  analysis JSON, the per-row decomposition and a provenance stamp carrying both
  arm checksums, the frozen root the round was built against and the
  dirty-worktree flag of its build commit. The full key, the payload, the two
  arm files, the candidate card and the strata file stay out — the judgement is
  the one part of the chain that cannot be recomputed, so it is the part that
  is kept.
- **The blind word round on the J6 seam negotiation is judged, filed and booked
  as an honest negative.** Round 7 — 75 screens, the shipped production (A37,
  exit trim on) against the same stack plus seam negotiation, placement pinned
  — goes 14 : 9 to the BASE among the 23 decided screens (39.1 % candidate
  against a ≥ 60 % threshold) at 63.5 % "no difference" against a ≤ 25 %
  threshold. Reported per class as the pre-registration requires and never
  pooled: `naht-stark` 9 : 10 at 34.5 % ties, `naht-schwach` 0 : 4 at 85.7 %,
  and the six null controls answered correctly six times out of six. The
  instrument is clean where it can be checked — twelve mirrored repeats, ten
  naming the same ARM, and the seven side agreements ARE the seven double
  ties, so no pair ever named the same side while naming one; both
  disagreements are decision-against-tie, never base against candidate. The
  measured reason is dose, not direction: the arm moves the drawing by a median
  of 0.0221 x-heights against the 0.1186 floor of round 5's strong class, and
  within this round the decided screens carry 0.0311 of displacement against
  0.0146 for the tied ones. The author's note, verbatim, says the same thing:
  "nicht besser nur bischen weniger wellen mal da oder dort".
- **The round's own artefacts are in the repo** (`data/humanbench/runde-07-*`):
  the result text, the narrow key with its suspicion class per screen, the
  analysis JSON and a provenance stamp carrying both arm checksums, the root
  export the round was built against and the dirty-worktree flag of its build
  commit. The full key, the payload, the two arm files and the strata file with
  its per-word displacements stay out — the judgement is the one part of the
  chain that cannot be recomputed, so it is the part that is kept.
- **The K-E tie-breaker round is built, and building it found that the ruler
  has changed sides.** Author decision of 2026-09-07 („ja, Urteilsrunde") runs
  rescue path (1) of the closed K-E family — the pre-registered methodology case
  in its purest form, where the `aug21` aiou median over the moved words was
  −0.0002 and four local coverage losses stood against a target that healed on
  every axis. Re-run against today's production chain v5 instead of the v4 it
  was rejected on, `--mark-claim` now moves 38 of 63 words, drops the
  reference-free Soll distance 85 → 82, reads +0.0008 median aiou, and leaves
  only TWO words under the standing −0.003 gate (`regieren`, `muß`) — all four
  of the named `aug21` losers are winners or neutral today, while `die-2` still
  heals (Soll 5 → 4, +0.0227, the V needle gone). The `aug21` gate stays torn
  and is not softened, so the round decides. Round 9: 44 screens plus 10
  mirrored repeats, both followed TRACES over the plate's own ink, judged on
  §8's accuracy question. Pre-registration, construction measurement and the
  analysis plan are in `docs/reference/messjournal.md` §14 „Kette K-E `sep07`".
- **`tools/humanbench/tracearm.py` — the arm producer for a round whose
  candidate is a trace, not a composition.** `wordarm.py` composes a word and
  draws it as ink for the authenticity question; this one takes any
  `tools.tracebench` file-provider candidate (the ink-follower's own
  `--candidate-out`) and hands the builder the followed path in the fixture
  entry's frame. It is a frame translation and nothing else — the same
  separation `wordarm`'s docstring argues for, so an instrument can never drift
  away from the ruler that has to confirm its candidate.
- **Die Fleckenmaske: the printer's toner specks removed as data, never as
  pixels.** The author's colour laser drops loose toner in the right part of
  every sheet, and cleaning does not help — the specks land inside a filed
  strip as foreign ink, and inside the writer's verdict box they can fake a
  tick. Both halves he asked for are now one mechanism. `ingest` finds the
  isolated specks per row and files them as a list of circles in the strip
  crop's own millimetres, with the QC flag `flecken:<n>` and the circles drawn
  over the crop on the Siebung page; `/admin/eigenhand` gets a „Flecken
  radieren" mode where the pointer becomes a round brush (0.3 / 0.6 / 1.0 mm)
  — a click sets a circle, a click on an existing one takes it away
  (automatic ones included), „Rückgängig" walks back and „Speichern" replaces
  the list through the admin-gated `PATCH /eigenhand/strips/{hand}/{strip}/
  {fassung}/flecken`. **The stored bytes are never modified.** That is the
  two-channel doctrine `without_rulings` already runs on: the strip is the
  reserved dataset's primary evidence, so the mask is DATA and
  `crop.without_flecken` fills the circles with the LOCAL paper level (read
  off a ring around each — a scan's paper is neither white nor even, and a
  white disc on it reads as a hole) when the image is served. Deleting the
  mask brings the raw strip back byte for byte, and `?flecken=mit` (the „roh"
  toggle) shows it at any time. The automatic pass is deliberately timid,
  because a missed speck costs one brush click while an erased i-dot destroys
  ground truth: it touches only what is small (≤ 0.6 mm across), touches no
  letter, stands 2.5 mm clear of the writing, does not sit as a dot above a
  letter within its x-extent, and lies inside the writing window rather than
  on the printed strip id or the clear-text label. The Befund is measured on
  the masked plane, so a speck can no longer count as a body run or drag the
  pen width — and a hand edit RE-MEASURES it, through the same entry point
  (`befund.measure_plane`) on the same plane (`crop.working_plane`) that
  `apply` reads, so erasing a speck cannot leave the ranking it distorted
  standing. Stored per Fassung in `meta.json`, in the Kartei and in
  `eigenhand_fassungen.flecken` (migration `0030`, nullable and additive).
- **The Streifen-Befund: what one written Fassung says about itself.** When a
  strip is filed, `apply` now measures six fields off the ink itself — the pen
  (median half width on the medial axis, read against the plate's pen AND
  against this hand's own median), the continuity of that axis (Knick, Wackler,
  Bogen, Krümmungsverlust from the frozen #558 arithmetic), the counters the
  ink encloses against the per-loop expectation of the Kringel catalogue, the
  ductus (body runs against the number the script joins the word into), how the
  ink sits in the ruling, and the §5-shaped composite that orders them. Out of
  that comes a **suggestion** (`sauber` · `brauchbar` · `neu schreiben`) with
  the ONE reason that dominates it, in the author's own words („Knick im
  Übergang", „Kringel zu", „Strichfolge weicht ab", „Feder zu dünn/dick",
  „wackelig"). This is what makes it safe to upload strips that are not yet
  perfect: the loop write → scan → Befund → tick → rewrite the weakest shows
  which Fassung of a strip is the weak one and why, instead of making the
  Bestand wait for flawless sheets. **Nothing rejects automatically** — the
  tick on the paper stays the verdict, „ersetzt durch F0n" only says a later
  Fassung came out cleaner, and a Fassung leaves the training data solely
  through `redo --retire`. Stored is the MEASUREMENT alone
  (`eigenhand_fassungen.befund`, migration `0029`); the suggestion, its reason,
  the composite and the rank among a strip's Fassungen are derived on read —
  the same doctrine as the derived strip state, because a rank changes the
  moment a better Fassung arrives. Visible in `report --befund` (with the
  rewrite list, weakest first) and in `/admin/eigenhand` as chips per Fassung,
  sortable by them. Thresholds are pre-registered from the physical scale and
  from constants this repo already calibrated; no bench headline reads any of
  it.
- **Landmarken-Linse: the detected structure of a letter, drawn on the
  letter.** A „Landmarken" switch in the workbench's Buchstaben detail
  overlays what the structure detectors find on the written form — crossing
  as a ring, retrace zone as a band along the path, lift as a tick, corner
  as a square, Kringel as a circle scaled to its measured aperture `D0`,
  merge as a hatched band — for the chart ductus and, where one exists, the
  Laufform. Every marker carries its numbers and a ⚑; the empty area of the
  letter carries one too, so „here a marker is MISSING" can be reported at
  all. The layer is generated, so the lens offers exactly that one handle
  and no way to hand-patch it (optimierungs-werkbank.md §3/§8). It closes
  the gap the author named: the structures that carry the Duktus-Soll, the
  Tintenfolger counters and the Kringel catalogue were visible only inside
  a measurement run, never on the surface where the ductus is authored.
- **`GET /sources/{id}/templates/{glyph_key}/landmarks`.** Both stored rows
  in one admin-gated read — a second round trip would show two different
  moments of the same letter — with every landmark in template units, the
  ductus loop finder's anchor ranges, and the catalogue rows NO detected
  loop could be paired with. That last list is the honest half: the `t`
  holds three plate counters the finders see no loop for, and showing
  nothing there would claim the letter has no Kringel.
- **`work_items.kind = "landmark"` and the stage `landmark_detector`.** A
  complaint about one detected structure reuses the letter's `glyph_key` —
  the landmark layer is derived from that row, so a second key column would
  be a second name for the same thing — and the lens itself writes which
  marker with which numbers into the note's first two lines, so a working
  session can reproduce it from the row alone. No migration. The new stage
  is the one entry in the §5 vocabulary that names no step of the writing
  path: the letter was right and the detector wrong, which is why it sits
  last in the triage order.
- **The decision that the author's own hand becomes the hand the site
  writes in.** `docs/concepts/vision.md` gains a „Drei Rollen“ section that
  separates the three kinds of writing material the project works with and
  says what each is for: the public-domain plates stay the historical form
  basis — the geometry the canonical templates are fitted to, and the
  Schriftkunde evidence, with the ductus over them the author's own work as
  ever; the written word specimens of the 1922 Sütterlin plate stay ground
  truth for tracing and the frozen ruler the benches measure against; and the
  author's own hand becomes the DELIVERED writing hand of the public pages —
  hero, Federprobe, practice sheet, and the reading quiz the author names,
  where one didactic sub-question stays open — once its Bestand covers the
  alphabet and the transitions. The reasons are recorded with it: a pen,
  ink, paper and capture device recorded as the hand's standing setup with
  each Fassung carrying its session's effective values, rather than a printed
  plate whose nib has to be reconstructed; a sheet at >= 300 DPI against word
  crops that sit at 30–35 px per x-height, which removes the reading floor
  and makes a merged counter less likely without pretending it can reopen ink
  that physically ran together (the counter chain of 2026-09-06/07 measured
  where that loss happens); letters and transitions written on demand when
  one is missing; and a source whose rights lie wholly with the author. Two
  paths are recorded as rejected — the plate staying the delivery hand, and
  the own hand staying training-only — while historical everyday hands are
  deliberately open, in the author's own words that they are written less
  like a textbook. `docs/proposals/eigenhand-erfassung.md` §2 carries the
  operational half: what „covers the alphabet and the transitions“ reads off
  the existing Bestand (>= 3 accepted Fassungen per glyph from the Bestand's
  glyph layer, the transition-space-weighted Erstbeleg-Quote from the
  report), that no tool or step changes, and that the switch itself is a
  separate later owner decision with a declared re-baseline and a public-copy
  change whose locale keys are listed.
- **Feder-Entfaltung — the pen taken out of the EVIDENCE at a counter.** The
  ink follower is pulled onto the skeleton of the frozen mask, and around a
  small counter that skeleton is not a pen path: two pen capsules that pass
  within a couple of pixels of each other paint one ribbon whose medial axis
  hugs the hole more tightly than either pass did. Two earlier arms argued
  against that evidence — a post-hoc push off the hole (R3) lost its smoothness,
  and the same condition priced inside the solve (R3c) could not break a
  symmetric configuration, because at a fused spot the ink term itself sits on
  the lump axis. The new `tools/pairlab/counterevidence.py` corrects the
  evidence instead: every skeleton pixel closer to an open catalogue counter
  than the plate's own half width is dropped, and the level set one half width
  outside that counter takes its place, clipped to the ink and reaching only as
  far around the hole as the dropped pixels did. It is a construction rather
  than a fit — every point of that level set lies where a pen leaving the hole
  open must have run — so no fade length has to be chosen: the solver does the
  smoothing.
- **`--counter-evidence` on the ink follower, default off**, with
  `--counter-evidence-half-width` for the pen that is taken out and
  `--counter-evidence-size-classes` for the catalogue classes it corrects. The
  correction replaces the case's skeleton where the K-C ink-evidence mask does,
  so seed windows, solve fields and coverage targets read ONE evidence; the
  bench's frozen `ref_mask.png`/`ref_skel.npz` are untouched, and every consumer
  outside the follower never builds the corrected case, so the harvest is
  byte-identical by construction. Three refusals keep it a mechanism rather than
  a knob — never invent ink, never lose the loop, never widen what is already
  right — and every run stamps the per-loop verdicts into its report, refusals
  included.
- **The raster diagnostic that had to come first.** Before any of the above:
  is the fused lump real ink, or an artefact of a 30-pixel crop? Measured three
  ways on the same counters — the frozen adaptive mask, a global 50 % level set
  of the grey, and that level set on 4x bicubic grey — plus the medial-axis
  indicator at both scales. The crop turns out to be an unscaled slice of the
  committed plate; the repo's second committed scan of that same plate carries
  about 5 % LESS resolution for it, because its larger pixel count belongs to a
  whole book page and not to the plate; the grey reads the same counter as the
  mask at 1x and a slightly smaller one at 4x; and the indicator survives the
  sharper reading. The fusion is ink. The numbers and the pre-registered
  decision rule are in `docs/reference/messjournal.md` §14 "Kette R4
  Feder-Entfaltung `sep07`".
- **Binnenflächen-Bedingung — the counter condition as a term in the solve.**
  The two-stroke model's statement about the ink is unchanged: where the plate
  holds a counter open, no pen sample can have passed within the plate's own
  half width of it. What moves is where it is stated. As a post-hoc push (R3,
  R3b) the condition's aim and its smoothness both hang on one blend length —
  measured, not argued: 107 of 108 counters opened, but the aperture landed
  within the pre-registered tolerance in only 83 of them, and the correction
  added 1626 kink events because the fade is shorter than the spacing of the
  points it fades over. The new `tools/pairlab/counterfield.py` states the same
  condition as a quadratic hinge on the signed distance field of the plate's
  `offen` counters, priced like the ink term and folded back onto the far
  sparser anchors, so the solver trades aperture against smoothness with the
  machinery that already keeps a trace smooth. It leaves the post-hoc
  scaffolding behind — no fade (the anchors are the smoothing) and no closure
  acceptance rule (the structure guard already rejects a round that loses an
  initialisation crossing) — and keeps everything else, the scope included, so
  the conversion changes where the condition is stated and nothing else.
- **`--counter-constraint` on the ink follower, default off**, with
  `--counter-weight` on the ink term's own scale, `--counter-half-width` for the
  pen the condition is stated for and `--counter-size-classes` for the catalogue
  classes it binds. The field is built once per word from the
  plate and the frozen Kringel catalogue — never from a Laufform row, so it
  cannot close the harvest fixed point — and it enters the follower's ROUNDS
  only: `chain.fit_word_chain` is untouched, so every other consumer of the
  chain, the harvest included, is byte-identical by construction. Every run
  stamps the per-loop scope into its report, refusals included.
- **The per-loop aperture reader.** `python -m tools.pairlab.counterfield
  <candidate> [--base <candidate>]` prints, for every catalogue loop in scope,
  the plate's counter, the expectation it implies and the aperture the
  candidate's own trace draws around it — one instrument for both sides of a
  paired round.
- **Zwei-Züge-Modell — deconvolve the pen instead of thinning the blob.** Where
  two pen strokes fuse around a small counter, `skeletonize` returns the axis of
  the fused lump rather than the two pen paths, and every consumer of that axis
  inherits an aperture 0.035–0.104 xh too tight before any fit runs. The new
  `tools/pairlab/zweizuege.py` takes the other route: the pen's half width is
  known (0.0968 xh, the plate's own), a Gleichzug pen paints the Minkowski sum
  of its path with a disc of that radius, so **no pen sample may sit closer than
  `w_pen` to a counter the plate holds open** — and the correction pushes the
  samples that do exactly far enough out along the counter's distance field.
  Three rules keep it a mechanism rather than a knob: it acts only on catalogue
  loops the plate holds `offen` in the size classes where the instrument decides
  (`klein`, `mittel`) and only where the plate shows a hole in that very
  occurrence; the displacement fades out C¹ over half a nib of arc, an attempt
  at a seamless join that the round then measured as too short; and a push that
  pulls the loop's own self-crossing open is reverted rather than reported as a
  widening.
- **`--zwei-zuege` on the ink follower, default off.** The correction runs after
  the last follower round on the assembled pen path — the smallest insertion
  point that exists: no chain solve changes, no `core/` byte moves, and it reads
  the plate plus one frozen pen constant, never a Laufform row, so it cannot
  close the harvest fixed point. Every run stamps its per-loop verdicts into the
  report, refusals included, because a loop the model declines is as much of a
  reading as one it corrects.
- **Two blend lengths on the follower's command line.** `--zwei-zuege-taper`
  and `--zwei-zuege-smooth` expose the arc lengths of the correction's C¹ fade
  and its anti-raster average, because that is the one length the measurement
  moved: both are stated in x-heights while the trace is sampled in points, and
  at 0.0265 xh per sample the shipped defaults span 2.7 and 1.4 samples.
- **The two sides of a join now agree on an angle instead of one dictating
  it.** The author's rule of 2026-09-06 — „in der letzten Kurve wird etwas
  weiter gedreht oder im Eingang, so dass sich beide Seiten auf einen
  Kompromiss einigen und die Verbindungslinie in einem perfekten Winkel raus-
  und wieder reinfließt" — becomes `compose_word(seam_negotiation=True)`
  (default off, so nothing production renders moves). At each end of a
  generated join the letter and the connector read their direction over the
  same 0.05 xh the eye reads the seam on, meet at the circular mean, and both
  turn there: the letter by at most 8° over its last (or first) 0.3 xh, the
  connector by whatever is left. The turn is a planar twist about the seam
  POINT, which therefore does not move — no coupling height and no placement
  changes, the failure that closed the P3 entry rules. Past 45° of
  disagreement the rule keeps its hands off: that is a turn the ductus writes.
  Measured under „Übergänge J6" in `docs/reference/messjournal.md` §14 — the
  eye-scale seam angle falls, on top of the exit trim, from 2.67°/10.80°
  (departure/arrival) to 0.01°/0.01° over 240 joins, and the arm is NOT
  adopted: it costs two extra `gleichzug_doublings` on the two-letter drills,
  where a connector has to absorb about 32–33° next to the `d`'s own ink.
  `--seam-negotiation` on
  `tools.wordbench.run` and `tools.humanbench.wordarm`, with
  `--seam-negotiation-max-jump` for the narrower post-hoc J6b arm that trades
  the biggest arrival class for that constraint. Side finding worth the
  author's attention now that the exit trim ships (A37): the negotiation
  closes the departure seam WITHOUT it and more cheaply — 12.67° → 0.02°
  against the trim's 2.30°, at +0.000376 on the word ruler against its
  +0.000582, and without its measured side effect on the arrival. The two
  rules aim at the same seam from opposite sides and are alternatives rather
  than complements.
- **The blind word round on the J4 exit trim is judged, filed and read class by
  class.** Round 5 — 75 screens, base against `exit_trim` with the placement
  pinned — goes 34 : 2 to the candidate among the 36 decided screens (94.4 %
  against a ≥ 60 % threshold), while the pre-registered tie threshold of ≤ 25 %
  fails at 42.9 %. Per class the contradiction dissolves: `naht-stark` meets
  BOTH thresholds (26 : 2, 9.7 % ties), `naht-schwach` runs 8 : 0 for the
  candidate at 72.4 % ties — the class the pre-registration itself had
  described as one where a difference is unlikely to be visible. The instrument
  is clean where it can be checked: the three untouched control words are
  called "no difference" three times out of three, and ten of twelve mirrored
  repeats name the same ARM at only four of twelve naming the same side.
  `adopt: false` stands as the tool reported it; flipping the switch is a
  rendering-affecting change and therefore the author's call, exactly as the
  LF11 round was.
- **The round's own artefacts are in the repo** (`data/humanbench/runde-05-*`):
  the result text, the narrow key with its suspicion class per screen, the
  analysis JSON and a provenance stamp carrying both arm checksums, the root
  export it was built against and the dirty-worktree flag of its build commit.
  The full key, the payload, the two arm files and the strata file with its
  per-word displacements stay out — the judgement is the one part of the chain
  that cannot be recomputed, so it is the part that is kept.
- **The harvest can be seeded from the chart instead of from its own last
  output.** `tools.laufform.harvest --chain-seed chart` (and the matching
  `tools.tracebench.run --chain-seed`) starts the chain solve on a composition built
  WITHOUT the running-form rows. The default seed composes the word from those
  rows, so a harvest reads the rows it is about to replace and its map depends
  on its own previous map — measured in `messjournal.md` §14 „Laufform LF15".
  Default off; a non-default seed labels a trace-bench run `chain+<seed>` so a
  report can never be mistaken for the frozen baseline.
- **The harvest names its base and can be run against a candidate map.**
  `--expect-root` states and checks the fixture root the run reads, the way
  every bench does — the harvest is the tool whose output a running-form write
  puts into production, so it owes its base's identity. `--laufform` composes
  against a candidate map instead of the root's own rows (the same file and
  overlay semantics `wordbench.run --laufform` has), which is what makes the
  harvest-twice self-check one command per step instead of a patched root.
- **Kringel-Landmarke — a per-letter, per-loop expectation instead of one
  threshold.** Whether a loop has to stay open is not a number for the whole
  hand: it is a property of one loop of one letter, read off the plate. The new
  frozen catalogue `tools/tracebench/kringel_catalogue.json` carries, for all 46
  loops of 27 Sütterlin glyphs, how wide the plate holds the loop (`D0`), which
  size class that is in widths of the plate's own pen (`klein` · `mittel` ·
  `gross`), and — over every occurrence — whether the plate keeps it `offen`,
  `wechselnd` or as a `punkt` (a Punktkringel, closed by construction and never
  a defect). `tools/tracebench/kringelcat.py` builds it from one frozen fixture
  root; `tools/tracebench/kringel.py` is the sensor that reads it.
- **A Kringel column in the trace bench report, report-only.** Every word line
  gains `kringel <lost>/<offen>`, and the block gains `kringel_lost` and
  `kringel_wechselnd_zu`. Only loops the plate holds `offen` count as losses;
  `wechselnd` closures are carried apart because the plate closes those itself,
  and `punkt` loops are exempt. No scored number reads the column — the word
  and pair headlines stay byte-identical (0.108444 · 0.148236), and the trace
  report is line-for-line unchanged beside the new column.
- **A report-only continuity sensor for the composed word centreline.** The
  word bench and the trace tools all measure how FAR a path sits from a
  reference; none of them asks whether the path is continuous with itself, so
  a kink and a smooth bow through the same endpoints score alike. The
  reference-free shape terms that do exist — smoothness, corner crispness in
  the Sütterlin naturalness metric — live one level down, on the single
  letter, and never see the generated join. The new
  `cont_*` columns measure the missing quantity — the tangent jump at a point
  that is not a ductus event, the mid-stroke direction wobble, and the
  Pfeilhöhe over a two-nib chord — with every window derived from the pen
  rather than from a round, and with crossings, retrace zones, pen lifts and
  reversal corners exempt and counted. Frozen and report-only: the headline
  `bench_loss` and `pair_loss` stay byte-identical, and `core/word_metric.py`
  is untouched.
- **Pinned words reach the first sheet of a frozen plan.** `python -m
  tools.eigenhand.pool pin` appends a strip of its own for every word in
  `corpus.PINNED_FIRST` and registers it in the plan's new `pins` block,
  which `plan.ordered_strips` puts at the head of plan order — so the print
  queue, the coverage progression and the Bestand all lead with it. The
  frozen strips are untouched (append-never still holds, guard included), and
  a pin leaves the front the ordinary way, by being written. First pinned
  word: `Kurrentschrift` on `S0181`, row 1 of the next Bogen.
- **The stranded-anchor repair can be told where the loops are, and it ships
  loop-blind.** The repair asks whether one anchor is a lone excursion and
  answers it from step lengths alone — but inside a tight counter that same
  description fits the apex the loop is MADE of, and chording the apex to its
  neighbours (which lie on the loop's two strands) draws the chord straight
  through the hole. `tools/pairlab/anchors.py` gains `LOOP_AWARE_REPAIR` and a
  `loop_ranges` argument that names the anchor ranges over which the CHART row
  closes a loop (`core.aggregate.loop_ranges`, occurrence-independent — reading
  them per occurrence would make the repair depend on the excursion it is
  judging); with the switch on, a flagged anchor inside such a range is left
  alone. The module still imports nothing project-side: the caller passes the
  ranges. Measured on the `sep05` root: of 235 accepted occurrences 20 are
  repaired, 12 of them carry a measurable counter, and all four whose repair
  lands inside a loop lose aperture (median 0.0410 xh, worst 0.1068) while the
  eight outside move it by at most 0.0021.
  `tools/laufform/harvest.py` wires it to the OCCURRENCE repair only
  (the trace repair works on assembled word strokes, which carry no anchor
  ranges) and exposes it as `--loop-aware-repair`, memoising one loop-range
  computation per glyph key and skipping it entirely while the switch is off.
  Default off, so every stored occurrence stays reproducible.
- **The loop-faithful running form, measured and left switched off.** An
  elementwise median over occurrences whose loops disagree — about where they
  sit and how big they are — returns a loop tighter than any of them, and a
  counter that closes is read as a different letter. `core/aggregate.py` gains
  `loop_ranges` (where the chart row closes a loop, read off the drawn spline
  and mapped back by arc length, because at a crossing the two strands are
  spatially adjacent) and `align_loops` / `loop_faithful_median`, which register
  every occurrence's loops onto the stack's own median place and size before the
  median is taken. The median shift is zero and the median factor one by
  construction, so the registration introduces no free parameter and no target
  outside the stack — the row keeps its place and the stack's median loop radius.
  That is not a bound on the resulting aperture, and the docstring says which
  guarantee is which. Behind `LAUFFORM_LOOP_WINDOW`, default 0 — off, and off
  means byte-identical rows. Measured as arm LF13 and NOT adopted: two of five
  gates are red (aperture, ruler); the switch ships off. `tools/laufform/
  smoothrow.py` gains `--loop-window` to build the candidate cards.
- **A diagnosis of why the counters close at the plate nib, measured along
  the whole chain.** `docs/notes/kringel-binnenflaechen-2026-09-06.md` takes
  every counter of the nine loop-losing glyphs that the plate's ink and the
  composition share, and follows it from the ink through the frozen skeleton
  and the stored Kette v5 fit to the composed row — all as one comparable
  quantity, the centerline loop aperture, from which a Gleichzug counter is
  exactly `D0 - 2h`. (For `p` that shared counter is the large loop; its
  collapsed shaft loop is a separate chart-versus-Laufform finding, read off
  the stored rows rather than matched to the plate.) The composed loop is 0.10–0.20 xh
  narrower in diameter than the plate's, and about three quarters of the
  Kette's own share of that (per matched loop, median 0.75) is inherited from
  the medial axis rather than made by the fit: where two pen passes merge
  around a tight counter, `skeletonize` returns the axis of the merged blob
  instead of the two paths. The stored row is narrower again than the
  occurrences it stands for — in direction nine times out of nine, though the
  note says plainly which comparison would be needed to charge that amount to
  the estimator. The composer itself loses nothing (<= 0.0008 xh against the
  row), so the two places worth an arm are the evidence and the estimator, not
  the fit. Report only: nothing built, adopted or written, and the four
  resulting candidates are named with a one-line pre-registration sketch each
  in `tintenfolger.md` §7.9.
- **The composer can read its ink clearances in nib radii — measured, and
  deliberately left switched off.** The placement clearances of
  `core/compose.py` are stated in x-heights but were every one of them
  calibrated at the chart-pooled Gleichzug pen (half-width 0.07251), so a
  heavier pen fills the same skeleton gap with more ink and the letters
  crowd. `compose_word(nib_clearance=True)` reads them in nib radii instead,
  floored at the calibrated value — and it stays off, because the measurement
  says it does not do what it was licensed for: at the plates' own pen
  (half 0.097) the frozen word set's Gleichzug doublings stay at 21, and
  coverage rises. The reason is geometric rather than numeric, which is the
  finding worth keeping: eight of the nine doublings a heavy pen opens are
  the covering join lying alongside the very body it lands on, and a
  placement distance moves the join and that body together — the ninth is an
  intended arm fusion, body against body, which sits below every clearance by
  design. The switch survives because the rule
  is the right shape for the day the delivered nib changes; below the
  calibration pen it is a strict no-op, so the golden fixture and both bench
  headlines are byte-identical. `tools/humanbench/wordarm.py` gains the
  matching `--nib-clearance`. Full pre-registration, gates and the residual —
  nine letterforms whose counters close outright under the heavier pen, which
  no placement rule can reach — in `docs/reference/messjournal.md` §14
  „Ink-Clearance an die Feder `sep05`".
- **The blind word round on the J5 class rule is judged, filed and booked as an
  honest negative.** Round 6 — 38 screens, base against `apex_handover` +
  `stem_depart` with the placement pinned — goes 20 : 1 to the base among the
  21 decided screens, and the sharpest reading is per class: `stem_depart`,
  which had passed every gate on 2026-09-04 and improved both headline numbers,
  loses the eight words where it alone fires by 7 : 0. The five words the word
  ruler had credited to the apex arm all go to the base as well, so the metric
  is measurably rewarding what the eye rejects. Measured out of the round's own
  payloads, next to the judge's note that the up-strokes "were unnaturally
  straight lines": the generated handover runs 1.67–1.84 x-heights with a
  sagitta of 0.001–0.002 xh and deletes an Anstrich that carried 0.015–0.040,
  against the chart cell's 0.136–0.187. Author decision A36 therefore leaves
  `stem_depart` off, which also makes the announced golden re-bake moot — no
  `/write/word` answer moves. Numbers, per-class table and four rescue paths
  are in `messjournal.md` §14 „Übergänge J5 `sep05`", the register row and the
  §7.9 row ship with them.
- **The round's own artefacts are in the repo** (`data/humanbench/runde-06-*`):
  the result text, the narrow key with its suspicion class per screen, the
  analysis JSON and a provenance stamp carrying both arm checksums. The key,
  the payload and the two arm files stay out, as the method requires — the
  judgement is the one part of the chain that cannot be recomputed, so it is
  the part that is kept.
- **The import weight of `api.main`, measured inside the real image on every
  PR.** Both serve-image rounds closed on the same gap: their numbers came from
  a venv shaped like the image, never from the image. The CI job „Image (build +
  container smoke)" already builds `api/Dockerfile` and loads it into the local
  daemon, so one `docker run` now pipes `.github/scripts/importtime_report.py`
  into the image's own interpreter and prints the total (min of 5 fresh
  interpreters), the ten most expensive modules by self time, and the
  SERVE-vs-BOTH split using the module sets the 2026-09-04 note fixed verbatim.
  BLAS threads pinned, ~17 s, and **output only** — a threshold on a shared
  runner would be noise with a veto, and the number is for a later round to
  quote. The script travels over stdin because the image deliberately does not
  ship `tools/`.
- **The trace tools now say which fixture root they measured, and can be
  pinned to it.** Since #478 the word bench opened each run with
  `root: <name> exported_at=…` / `digest=<12 hex>` and refused to measure a
  base `--expect-root` did not name. The trace tools — the ones a campaign
  entry actually quotes — kept scoring silently against whatever root sat on
  disk. All thirteen entry points of `tools/tracebench` and `tools/pairlab` that
  read a fixture root carry the same sensor now: `tracebench.run`, `.k0eval`,
  `.view` and `.excursions`, plus `pairlab` itself and `follow`, `spanmeas`,
  `chainbench`, `bindab`, `gradlab`, `peaklab`, `landmarklab` and `harvest` —
  all through ONE implementation in the new `tools/wordbench/roots.py` rather
  than a copy each. The check runs before the first measurement, so a mismatch
  aborts naming both digests instead of producing a number against the wrong
  base; `tracebench.run --json` and `pairlab.follow --json` carry the full
  digest under `roots`, and a round passes the same prefix to every one of
  these calls. The roots are gitignored, so an undeclared re-export left no
  other trace — the gap the audit of 2026-09-02 could no longer reconstruct.
- **A stored baseline has to come from the same root, too.** Announcing the root
  pins the run, not what the run is compared against, and a `--compare` report
  from another export pairs happily and prints a cross-root delta that reads
  like a result. `wordbench.run --compare`, `tracebench.run --compare`,
  `tracebench.view --rows` and `pairlab.spanmeas --base` now read the stored
  file's own `roots` block and refuse a foreign base BEFORE scoring, so a run
  that cannot be paired never spends the minutes either. `spanmeas --json`
  therefore writes an object (`roots` beside `rows`) instead of a bare row list;
  the old shape is still read, with a warning that its base cannot be checked —
  the same degradation an archived report without `roots` gets everywhere else.
- **Two operating patterns written down where they are needed.**
  `.claude/guardrails.md` gains a prod-touching section for the runbook the
  harness classifier refuses: one script in the scratchpad, one `! bash` line
  for the author with `rollback` as its argument, and a read-back from the
  session afterwards instead of trusting "done". `/verify-api` gains the
  contract-version duty for tools that write shared state — the payload
  carries the version, the SERVER answers `409` on a mismatch, as
  `tools.lesarten.sync` and `api/routers/lesarten.py` do since the versioned
  Lesart fold.
- **The Federprobe takes a postcard, and a typed break is written as a
  break.** The field grows from 48 characters to 480 — eight written lines
  of sixty, the practice sheet's own line length — and becomes multiline:
  Enter starts a new line, and that line boundary survives into the writing.
  The planner splits on the typed breaks first and wraps each paragraph as
  before, so a hard break is always a break while an over-long typed line
  still wraps; one blank row renders as one paragraph gap (several collapse
  into it, leading and trailing ones are dropped). No newline ever reaches
  the API — the composer reads one as an ordinary space and would write the
  break as a gap mid-line — and the wrap planner keeps 60 characters as the
  hard cap per composition request. The counter under the field says
  `n/480`, newlines included, and the share link carries them as `%0A`. The
  one input no line plan can rescue — a run of 160+ characters without a
  space, which breaks at nothing and which the composer refuses — is
  reported and named instead of written or cut, the way the practice sheet
  reports a row its ruling is too narrow for.
- **A Schriftgröße switch instead of a zoom: klein · mittel · groß.** A step
  sets the x-height the text is WRITTEN at — 20 · 28 · 40 px per template
  unit — so the pen writes larger rather than a finished picture being
  magnified, and a larger step honestly wraps into more lines. The ladder is
  anchored on the ink floor of 14 px and rises in √2 steps above it, which
  puts `klein` exactly where a full desktop line already wrote (measured
  20.8 px per unit at 1440 px) and makes `mittel`, the default, visibly
  larger. Where the frame cannot carry a step, the longest word — which is
  never hyphenated — caps it, and the floor still holds: on a 360 px phone
  all three steps meet at ~14 px. The choice is remembered per reader and
  rides on the share link as `?size=`, the URL winning over the stored
  preference so a shared link reproduces the sender's view. Browser pinch
  zoom is untouched, which is why no zoom of our own was built.
- **CI builds the app image and runs the gate against it.** `app/Dockerfile`
  was hadolinted but never *built* before Cloud Build, i.e. after the merge —
  and what it produces is not a program that fails to import but an nginx
  whose config is rendered at container start. The new `app-image` job runs
  the real image three ways: gate off (200, `off`, `off-seen`), armed (403
  bare, 403 with a wrong secret, 200 with the right one, `/_health` still
  exempt and naming each verdict) and armed with no secret (refused, which is
  what the tagged map keys buy). It also greps the refusal page and the
  container log for the secret and validates the rendered config with
  `nginx -t` — never `nginx -T`, which would print the secret into the log.
  `tests/test_app_origin_gate.py` holds the six files the mechanism is spread
  over against each other, including the rule that no `proxy_pass` may forward
  the gate header to an upstream.
- **A written text wraps into lines instead of shrinking under the ink
  floor.** Where the measured frame would put a line under 14 px of x-height
  — the design system's own floor for the smallest type it allows —
  `WrittenWord` breaks the text at word boundaries and composes each line
  on its own, so a line runs as ONE continuous pen stroke from its Anstrich
  to its Auslauf and "Zug um Zug" holds per line rather than per text. On a
  360 px phone the audit's 29-character sentence goes from 7.1 px per
  template unit on one line to 16.2 px over three; on the desktop nothing
  moves. The floor is a promise about the RESULT: the split is planned from
  the text's average advance, and a line that comes back from the composer
  denser than that average is re-planned with its measured width, so a
  breakable line never stays under the floor. Owner decision 2026-09-04:
  the two alternatives — a scale floor
  with a horizontally scrolling surface, and a viewport-coupled character
  cap — are rejected. A single word too wide for the frame is not
  hyphenated; it stays one line below the floor.
- **g and p as a reading trap, in the quiz and in the readings.** The
  reading quiz now names what separates them after a wrong pick — the g
  closes a round loop below the line, the p goes down straight and carries
  its bow at the upper right — and the Lesart search folds the two into one
  look-alike class, so `Rappe` and `Ragge` finally reach each other. The
  pair is documented in `orthographie-regeln.md` §3, which is what the
  catalogue requires before it explains anything at all.
- **A DOM environment for the SPA test suite, and the first test that needs
  one.** `jsdom` joins the devDependencies and `QualityView.test.tsx` opts into
  it per file (`@vitest-environment jsdom`), driving the real click through
  React's own `act` with `postResample`, `getQuality` and the context's
  `refreshCrop` mocked. Everything else keeps rendering to static markup, which
  is enough for markup facts — but the bug above only exists across a click and
  the refetch that click triggers, so no markup assertion could have caught it,
  and both cases in the new file fail against the unfixed component.
- **The chain solver can start on the connector production actually draws —
  and measuring it exposed a noise floor under the whole bench.**
  `tools/pairlab/chain.py` initialised every join from a hand-written mirror of
  the join block frozen on 2026-07-11, the one consumer the production-connector
  switch deliberately left alone because moving it shifts the starting basin of
  every chain fit. `--connector-init production` now replays the recorded
  `core.compose._connector_centerline` call instead
  (`tools/pairlab/prodconn.py`); `mirror` stays the default and the archaeology
  path. Arm K-F ran both over all 63 word specimens and was rejected — but the
  finding that outlived it is that on 23 of those specimens the two inits differ
  by at most 1.8e-15, pure last-bit arithmetic ordering, and nine of them still
  flip the structure guard's accept/reject verdict, with per-word ink swings from
  −0.030 to +0.080. The chain arms' ±0.003 gate therefore cannot decide a
  start-point change at all, which is why the next round measures that floor
  before any further init arm.
- **A class rule for the chart forms the plate contradicts, measured and
  booked.** Author decision A4 answers audit finding 33 with a rule instead of
  five wizard re-traces, and `core/compose.py` now carries both halves behind
  their own switches, default off: `apex_handover` hands a bound join over at
  the apex of a long unlooped lead-in (the geometric class that selects t, ſ, k
  and — a finding of the dissection — ß), and `stem_depart` generates the d's
  Auslauf the way every other join is generated, riding the letter's own stem
  down to the departure height the plate was measured at. Two switches rather
  than one because the doctrine measures a single knob at a time; the ladder
  and every gate are in `messjournal.md` §14 „Übergänge J5", pre-registered
  before the first number.
- **A blind word round on the authenticity question, built and unjudged.** The
  humanbench word mode can now compose an arm with either join rule
  (`tools/humanbench/wordarm --apex-handover/--stem-depart`, stated in the arm
  file so no round inherits a default silently), and round 6 pairs the base
  against the class rule over the 22 words it moves plus twelve null controls —
  identical panels where "no difference" is the only right answer, which is
  what makes the tie option itself measurable.
- **The evidence floor now guards the card, not just the write.** `tools/laufform/smoothrow.py`
  grew a `--floor` that defaults to the write path's own
  `LAUFFORM_MIN_OCCURRENCES`: a glyph whose fresh harvest carries fewer
  occurrences is not re-derived from too little evidence at all, and drops out
  of the card — so walking the file with a PUT per key can never meet a row
  `PUT …/templates/{key}/laufform` refuses with a 422. It costs nothing in
  measurement, because the file is an overlay: an unnamed key keeps its frozen
  row, which is exactly the row a carried-over entry would have repeated. The
  floor used to live only in the endpoint, so a card could be built, measured
  and carried all the way to the write before it was refused — or, worse, be
  waved through with an author statement nobody had thought about. The report
  names each omitted key with its reason („no usable fits" is a gap in the
  harvest, „under the floor" a gap in the evidence), and every finished card
  closes by saying whether it can be walked with a PUT per key — measured
  against all three gates the endpoint stands on, floor plus the spike and head
  row gates, because a row can clear the floor and still carry a spike (the
  per-anchor control arm does exactly that). `--keep-stored` copies the omitted
  rows back for a card meant as a snapshot — patching a fixture root needs the
  complete list, since `templates_laufform.json` is not an overlay.
- **The Laufform survey flags the rows under the floor.**
  `tools/laufform/inventory.py` knew two flags, „über τ" and „Kopf", and used
  the floor only to pick the trusted rows that set τ — so a stored row below it
  was silently counted out instead of named. It now carries a third flag and
  its own summary line, which is what the 2026-09-02 audit had to reconstruct
  by hand and what the re-harvest of `sep04` needed to notice that the two rows
  the audit found had become three.
- **`dspan`, an extension-normalized shape distance for letter joins.**
  `dconn` start-aligns the composed and the measured connector, so a rule that
  moves the boundary between letter and connector — the exit trim measured and
  rejected in the J4 arm — makes the composed curve longer at the head and
  reads as a shape change; two thirds of that arm's failing number were this
  artifact. `tools/pairlab/spanmeas.py` compares only the stretch both curves
  share, clipped back from their common arrival, which removes the artifact by
  construction instead of by a threshold nobody could place: on the arm's own
  121 joins the move drops from +0.0615 to +0.0036 xh and the fall share rises
  from 20 % to 49 %, landing where that entry's hand-cleaned reading landed
  (51 %) without needing its ad-hoc baseline run. A new sensor beside the
  frozen ruler, never an edit of it.
- **A departure sensor for the Lotse route (`tools/inkpilot/forensics.py`).**
  It measures every emitted point of the follower's path against the inked
  BODY — the skeleton widened by its own `width_map`, so the question is
  "outside the ink", not "off the centreline" — and labels each departure
  with the mechanism that placed it there. Alongside it records
  `map_slack_xh`, the composed map's own distance from the ink at the same
  spot, which is what separates a departure the follower INHERITED from the
  composition from one it manufactured itself. The module mirrors
  `pilot_word` rather than putting a hook into it, so the follower stays
  untouched during a measurement round, and `assert_matches_pilot` holds the
  mirrored strokes against the real ones bit for bit on every run.
- **Every arm the word round can judge is now a switch the composer already
  had.** `wordarm.py --exit-trim` hands the composer's own `exit_trim` flag
  through, so the rejected J4 exit-collinearity arm can be drawn dry — no core
  change, the default stays off and the golden fixture holds. Together with
  `--laufform` and `--nib` that covers both rounds the author decided on, and
  the arm file records which switch produced it: which knob was on is the one
  thing a round cannot reconstruct from the drawn geometry afterwards.
- **Two pre-registrations for the rounds themselves**, written before the pages
  were built: the plate nib (audit finding 20) and J4 as the third rescue path
  of its `tintenfolger.md` §7.9 row. Both name what a result may license — for
  the nib that is deliberately less than adoption, because the audit's own side
  condition is already broken dry (`gleichzug_doublings` 13 → 21).
- **The reading cost is a number with a gate now.** `tools/docs_budget`
  (CI job „Docs-Budget", `uv run python -m tools.docs_budget check`) measures
  what a session must load before it starts working — the mandatory reading
  list and each of the seven reading paths named in `CLAUDE.md` — and fails
  when one grows past its budget. The list is READ OUT of `CLAUDE.md` rather
  than copied into the tool, so adding a bullet moves the measured sum instead
  of quietly widening the list. It also checks the three things that make the
  cheap path actually cheap: a `lebend` doc over ~10 000 tokens carries a dated
  Stand block of 12 to 40 lines, `docs/index.md` holds
  exactly one row per `.md` file under `docs/`, and every relative markdown
  link and `#anchor` in the repo resolves. Tokens are counted by a
  deterministic proxy shipped with the tool rather than by `tiktoken`: the job
  runs on the standard library like the other docs gates, and `tiktoken` would
  download its BPE table on every run. The budgets are stated in proxy units,
  so the gate compares like with like; the cross-check against `o200k_base` is
  in the module docstring.
- **A Stand block for `glossar.md`.** At 57 000 tokens it was the one large
  `lebend` doc still opening with a four-line status. It now says what the file
  is for, that the Schnellindex is the way in, and that the short glossary is
  what a session reads instead — which is also the first thing the new gate
  asked for.
- **A short glossary, chosen by counting.** `docs/reference/kurzglossar.md`
  carries the 77 terms that actually turn up where a session reads them.
  Selection in two reproducible steps: a term becomes a candidate when it
  occurs, matched with word boundaries, in at least two of three sources — the
  code (`core/`, `api/`, `tools/`, `alembic/`, `app/src/`), the agent files,
  and the bodies of the last 40 merged PRs — which yields 92; three named
  classes then drop out (a hit that comes from ordinary German prose, a term
  already covered by another entry, a measurement label only one journal entry
  uses). One or two sentences each, every entry linking into its themed block
  of the full glossary, which stays the lookup instance and keeps its
  Schnellindex. It replaces `glossar.md` on the mandatory reading list, where
  56 000 tokens of vocabulary were more than half the budget.
- **Stand blocks on the six large docs.** `qualitaetsmetrik.md`,
  `messjournal.md`, `menschliche-bewertung.md`, `frontend-stack.md`,
  `werkzeuge.md` and `architektur.md` now open with a dated block of at most 40
  lines saying what currently holds, what is open and where the detail lives —
  every summary sentence carrying the anchor of the section it summarises. It
  is what a session reads instead of the file.
- **Per-track reading paths in both agent guides.** A table naming, per kind of
  work, the sections to read and roughly what they cost: a measurement round
  reads the journal's register rather than its entries (≈ 15k instead of 143k),
  a frontend change reads the design system plus two sections of the stack doc.
- **`check` refuses a fragment that still says `(#NNN)`.** The PR reference
  stays optional — a fragment without one is the normal case — but the
  placeholder shipped as written reads as a reference in the released
  section and points nowhere, and nothing caught it. The complaint names the
  file and the line; a placeholder quoted in backticks is prose about the
  rule, not a reference, and passes.

### Changed

- **Working on Todoist tasks no longer asks for permission each time.**
  `.claude/settings.json` allows reading, adding, changing, rescheduling and
  completing tasks, and writing comments, under the name the connector has in
  a cloud session and under its local one. The comment tools write to tasks
  and to projects alike, and a rule cannot tell the two apart. Deleting, and
  every other change to projects, sections and labels, still asks. The six
  entries for scheduled tasks carried a server name that no longer exists and
  now match again.
- **The agent files match the repository and the cloud container again.**
  `/open-pr`, `/dependabot`, `/release` and `/prime` sent a cloud session to
  GitHub tools that do not exist there. `/open-pr` §0 now finds out where it
  runs with one call and gives the REST form of every step.
- **The guides no longer copy figures that drift.** The token column of the
  reading paths and the entry counts of the glossary and the journal are gone
  from `CLAUDE.md` and `.github/copilot-instructions.md`;
  `tools.docs_budget report` prints what a path costs, and a test keeps new
  copies out.
- **The daily bot check asks as Yandex and Baidu too, and names a Cloudflare
  challenge.** nginx fetches every prerendered page from
  `api.kurrentschrift.ink` through the edge, with the crawler's user agent but
  from a Google address. On anyplot's zone two managed rules took that for a
  forged crawler and challenged it, and its check stayed green because it asked
  as Googlebot. `.github/workflows/bot-serving-check.yml` now probes both, says
  "Cloudflare challenged nginx's hop" instead of reporting a broken page, and
  otherwise follows anyplot's version again: the `/.well-known/llms.txt`
  redirect, the three user agents missing from the list (`Amzn-User`,
  `meta-externalagent`, `xAI-Bot`), one run at a time, and no alarm issue
  opened or closed from a branch.
- **The Cloudflare docs say what the zone runs today.** `infra/cloudflare/README.md`
  gains a section on Bot Fight Mode, JavaScript Detections, the RUM beacon and
  Precursor (all off), with the one API call that turns JavaScript Detections
  off on the Free plan and the rule to repeat it after every Bot Fight Mode
  toggle. A second new section records the zone's other rules, which so far
  stood only in the dashboard: the rate limiting rule with its expression, the
  cache rule, the redirect, and that no custom rule is in use. The README also
  records that the Free plan fills `cf.verified_bot_category` with Cloudflare's
  own strings, Google's search crawler included, so the single Transform Rule
  stays, and that the Plausible Worker is not mirrored in the directory yet.
  It and both agent guides now say that the site's own origin gate is armed in
  production, not only that the image ships it switched off.
  `docs/reference/frontend-stack.md` no longer calls Bot Fight Mode active.
  The comment in `app/nginx.conf` says the Transform Rule exists and
  only `$prerender_category` is still unported. The statistics plan marks S1,
  S2, S10, S12 and S13 (a) done.
- **Link previews fetch their image from the API, where a share is counted.**
  Every prerendered page now declares `og:image` and `twitter:image` as
  `https://api.kurrentschrift.ink/og/{key}.png` with its own page key, and
  the SPA shell (`app/index.html`) as `home` — so a messenger or social
  network fetching the preview reaches `api/shared_links.py` with the edge's
  verdict instead of nginx's static file. The key table lives in
  `app/src/lib/seo/prerender.ts` as `OG_PAGES`, the TypeScript twin of the
  API's, and `tests/test_shared_links.py` holds the two equal (keys, routes,
  order) and pins both `index.html` lines. The Impressum and the 404 have no
  key and keep the uncounted `/og.png` on the apex rather than borrow
  `home`'s, which would count their shares as shares of the landing page;
  `/og.png` also stays served for previews cached before the switch. The
  privacy paragraph says what a share leaves behind — a count per day,
  service and page, with Cloudflare's verdict, in the database and without a
  retention limit — and, since every crawler page's head changed, all ten
  sitemap dates moved with it. The daily bot-serving check also probes
  `/og/home.png` on the API's origin, as a HEAD with a browser user agent so
  the probe counts no share, and a test keeps every share platform that
  reads the page inside nginx's `$is_bot` — one outside it would get the SPA
  shell and count every share as `home`.
- **The hop's verdict copy is the closed category.** `$hop_bot_category` in
  `app/nginx.conf` forwards the new `$machine_category` map instead of the
  raw header, still only beside a `live` read, and `@seo_proxy` sends
  `X-Forwarded-Host` so a page line names the site host.
- **The privacy text names the machine-read lines and the verdict.**
  `data` says what a line holds, where it lies and that it goes after ten
  years; `hosting` says Cloudflare tells the site whether a request comes
  from a bot it has confirmed and of what kind, and only that verdict is
  kept (`app/src/locales/de/impressum.ts`, prerender regenerated).
- **The apex Worker deletes the verdict and hop headers.**
  `infra/cloudflare/kurrentschrift-api-proxy.js` drops
  `X-Verified-Bot-Category` and the three `X-Prerender-*` headers before it
  forwards, because its subrequest skips the zone's Transform Rules and would
  otherwise pass a client-written verdict on. Takes effect with the next
  Worker deploy. `infra/cloudflare/README.md` documents the Transform Rule
  that sets the verdict (with its Free-plan fallback pair), the deletes, and
  in the rollback block that a crawler read counts `live` only while the app
  service holds the origin secret.
- **Pageviews are sent by hand, from one place.** `autoCapturePageviews: false`
  and `formSubmissions: false` in `app/index.html`; the root route's
  `VisitTracker` records each navigation once, after the page's own layout,
  and only on `kurrentschrift.ink`; a page restored from the back-forward
  cache counts again, a stale-chunk reload does not count twice. The address
  sent keeps only the campaign parameters of the query, the script's own
  outbound-link and download events lose their query in a `transformRequest`,
  and a referrer from the site itself is dropped, so a word typed into the
  Federprobe or the Lesart page (`?text=`) no longer travels to Plausible.
- **The site's `Referrer-Policy` is `strict-origin`.** The browser default
  `strict-origin-when-cross-origin` gave same-origin requests the full
  address, so the Plausible script load and every `/pa/event` POST
  forwarded to plausible.io carried a typed `?text=`. Header in
  `app/security-headers.conf` plus the same `<meta name="referrer">` in
  `app/index.html`; cross-origin requests get the origin as before.
- **Nothing is counted on `/admin*`.** The owner's visits to the public pages
  count like anyone's (owner decision E8); there is no switch and nothing is
  stored in the browser, so „keine Cookies" stays true. The rule matches the
  path the way React Router does (`/Admin`, `/%61dmin`) and also drops the
  script's own outbound-link and download events there.
- **The privacy paragraph names the ten-second count.** `analyticsBeforeLink`
  on `/impressum` now says what is counted (yes or no and the kind of input,
  never what was typed or where), in the wording of `statistik-seite.md` §8.2.
- **Pillow 13.** `uv.lock` moves Pillow from 12.3.0 to 13.0.0, the major
  Dependabot proposed in #678; that PR's checks were stale from the retired
  Stand-block date check and could not be rerun. The full backend suite
  passes unchanged on 13.0.0, and the `pyproject.toml` floor stays at 12.3.0.
- **robots.txt welcomes every crawler, Bytespider included.** The group that
  declined Bytespider on bandwidth grounds is gone from `app/public/robots.txt`,
  as it is in anyplot since 2026-11-09: the owner decided that every crawler is
  welcome, and blocking returns only on evidence from the request logs. The
  Cloudflare edge still answered Bytespider, TikTokSpider and Timpibot with 403
  on 2026-12-10; the owner lifts that block on the day this ships, because a
  permission the edge contradicts is not the one that applies. The deploy smoke
  in `app/cloudbuild.yaml` and the daily `bot-serving-check` now recognise the
  static file by its `Sitemap:` line, which the API's own robots.txt lacks
  while it shares `User-agent: *`, so a misrouted request still fails them.
  `docs/reference/crawler-richtlinie.md` records the decision and moves the
  exception to „Verworfen“ with its return condition.
- **The crawler map is anyplot's again, and a person in Snapchat's in-app
  browser is no crawler.** The `$is_bot` map in `app/nginx.conf` matched the
  word `snapchat`, which Snap's preview fetcher carries and the app's in-app
  browser too, so a person opening a link inside Snapchat would get the
  prerendered page instead of the app. The entry now names the fetcher
  (`snap url preview`); `signal` is gone, because Signal's fetcher signs as
  `WhatsApp/2` and `whatsapp` serves it; and the crawlers of six SEO tools
  (Semrush, Ahrefs, DataForSEO, Majestic, Moz, Haloscan) get the prerendered
  page by their own tokens. The block is byte-identical to anyplot's again,
  comments included. anyplot's second route to the prerendered page, by
  Cloudflare's verified-bot category, is not part of it: it reads a header
  that only a Cloudflare Transform Rule sends, and setting that rule up for
  this zone is a step of the owner's that comes first.
- **The crawler hop gives up after 10 seconds.** `@seo_proxy` connects within
  3 seconds and waits 10 seconds for the API, where nginx's default of 60
  seconds each let a hanging API hold the request slots that people share
  with crawlers; `proxy_next_upstream_timeout 10s` keeps that limit whole
  across the API host's addresses. Same values as anyplot.
- **Ruff 0.17.6, with the four imports it reads differently.** Ruff 0.17
  leaves a trailing pragma comment (`# noqa`, `# type: ignore`) out of the
  line width when its import sorter (I001) decides whether an import fits on
  one line — the rule its formatter already followed — so four wrapped
  imports whose first line carries a `noqa` now belong on one line:
  `tests/test_core_laufform.py`, `tools/glyphlab/cases.py`,
  `tools/glyphlab/derive.py` and `tools/tracebench/candidates.py`. 0.16.7
  asks for the wrapped form back, so no tree passes both and the lock moves
  in the same commit as the edit. Every `noqa` stays on the line its rule
  reports, and `uv.lock` changes in the ruff entry only. That disagreement
  held Dependabot's python-minor PR #687 red at „Ruff lint", fourteen other
  updates with it.
- **Ruff arrives in a Dependabot PR of its own.** `.github/dependabot.yml`
  gives `ruff` its own group ahead of `python-minor`, which now also excludes
  it. The linter is a gate as well as a dependency: a release can change its
  verdict on an unchanged tree, and the code edit that answers it now travels
  with that one bump instead of holding a dozen unrelated ones red.
- **The nine stale Stand blocks re-read against the code, not just re-dated.**
  After the repository had rested from 2026-09-25, nine `lebend` docs carried a
  Stand block older than the 30-day rule (`design-system.md`,
  `frontend-stack.md`, `glossar.md`, `kurzglossar.md`,
  `menschliche-bewertung.md`, `messjournal.md`, `qualitaetsmetrik.md`,
  `verfahren-kette.md`, `werkzeuge.md`). Each block was checked claim by claim
  against the tree and, where the claim concerns production, against the live
  site, then corrected and dated 2026-12-10. What moved: the API runs one
  instance (`max=1` since 2026-09-11), not three; the site's origin gate is
  armed in production although the image ships it off; the CSP is enforced;
  `react-helmet-async` and an admin sign-in page were planned and never built
  (`usePageMeta` and the Access edge stand in their place); the journal holds
  138 dated sections, not 134, and names what is pre-registered but not yet
  run (`sep24b`, the Tintentreue calibration); the qualitaetsmetrik block named
  the `sep10` fixture roots where `sep12` rebuilt them; the Wellen-Basis and the
  Schlange sit in the repo since `sep13` instead of waiting unmerged; and the
  glossary got the Tintentreue-Kalibrierung entry its index already promised
  and the Wächter-Ausgang index item it owed, and stopped calling built routes
  planned. Body passages that had become false were corrected where they would
  mislead, and the map in `docs/index.md` quotes the current counts again (122
  Kurzglossar entries, 138 journal sections, seven glossary blocks). Larger
  drift is named in the blocks and left for its own change: the component map
  of `frontend-stack.md` §7; `style-guide.md` §8 and
  `.design-sync/conventions.md`, which no longer match `design-system.md`, so
  its three-documents promise does not hold today; and the quiz hit-rate
  denominator, still set in `paper.sepiaFaint`, which is too light for text.
- **A Stand block's age is asked once a week, not on every pull request.**
  The limit itself is unchanged — the Stand block of a large `lebend` doc may
  be dated at most 30 days ago — but it has left the PR gate:
  `uv run python -m tools.docs_budget check`, the CI job „Docs-Budget" and
  the pytest run that holds the real tree against it no longer look at how
  old the date is. A date crosses its limit because the calendar moved, not
  because a diff did. After the repository had rested from 2026-09-25, both
  checks were red on EVERY pull request from 2026-10-05 on, each of
  Dependabot's weekly bumps included, in the end over nine Stand blocks none
  of them had touched — and a gate that is red for everybody at once teaches
  exactly what the rule exists to prevent: reading past a red check, or
  bumping a date without re-reading the doc. By the owner's decision of
  2026-12-10 the age is asked by `uv run python -m tools.docs_budget fresh`
  instead (`--as-of YYYY-MM-DD` judges another day), which
  `.github/workflows/docs-freshness.yml` runs every Monday. That run keeps ONE
  issue, titled `Stand blocks are due for a re-read`: opened when the first
  Stand block crosses the limit, rewritten in place on every run while any is
  over it, closed with a comment once none is. What stays in the gate is
  everything a diff can break — the budgets, the Stand block's form (dated,
  12 to 40 lines), the docs map, every link and anchor — and nothing in it
  reads the wall clock any more, which `tests/test_docs_budget.py` holds it
  to. The workflow's two issue scripts are executed against a stand-in `gh`
  in `tests/test_docs_freshness_workflow.py`, because a scheduled workflow
  cannot run before it is on the default branch.
- **The collinearity deduction reads „Kreuzungsflucht“ everywhere it is
  labelled.** List, cards, Diagnose and wizard said „Kreuzung“ — the word the
  Landmarken-Linse uses for a detected crossing on the same page. Only the
  deduction was renamed; the landmark keeps its word. The score breakdown's
  label column grows with the longer name, measured from the strings as
  before.
- **The Diagnose quality view says what helps on a row without pixel
  anchors.** Its 409 used to read the generic „erst neu laden“, which cannot
  help; it now says to resample or re-trace in the wizard, with the raw line
  still folded underneath.
- **A script with exactly one own hand opens on it.** The admin's hand scope
  used to fall back from the hand chosen this session to the hand last
  chosen for the script, and otherwise to none — so every fresh browser, the
  tablet above all, stood on „Hand: —" and an empty Eigenhand picker beside a
  script that has one hand to offer, until the author picked the obvious
  once per device. `resolveHand` now has a third step before „none": the
  script's ONLY hand. Never the first of several — with two hands of one
  script the field still waits for a pick, because a default by code point
  would put a scope nobody chose into every Korb link — and never an
  invented id for a script without a hand. The default is not stored as a
  pick, so a second hand arriving later leaves the choice to the author.
  The author's tip of the open taste question „Hand: —" (admin-redesign.md
  §15.5 Nr. 13). Every script opens on its hand: Sütterlin on
  `mn-suetterlin`, Kurrent on `mn-kurrent` and Offenbacher on
  `mn-offenbacher` — the latter two created on 2026-09-23 as setups without
  material, which the candidate list reads beside the hands that hold
  sheets.
- **The admin-redesign plan books the close of Phase 2: all thirteen PRs
  shipped, the calibration round open.** Docs only, no code.
  `docs/proposals/admin-redesign.md` §15.6 gains a second table — one row
  per PR with its number and, where the built thing differs from the
  planned row, what differs. Two rows changed shape in the building: the
  plan called the Nachfahr-Liste "der Filter ‚Nachfahren'" and there was no
  Eigenhand work list to filter, so a whole list surface with one row per
  word BOX was built instead; and the plan expected one rebuilt editor
  dialog, while author decision G made it a second, slim editor sharing one
  drawing canvas with the plate one. PR 12 (`pfad --spans`, #650) never
  needed the named exception of the wave's ordering, and PR 13 shipped its
  instrument (#649). **Still open is the ROUND of PR 13**, a completion
  condition of the phase: it judges 30 word boxes blind that were measured
  under format 2, and none exists yet. Today only the follower measures — a
  Bahn drawn by hand stays grey while it is unmeasured, because
  `pfad --messen` is not built. So the traffic light stands
  and is not calibrated, and its eight thresholds stay labelled
  provisional.
- **§4.7 gains the author decisions of rounds 2 and 3.** D — the tool
  measures the two missing sensors while following and the row stores them
  ("measured is stored, judged is derived"), because the pixels are only
  there while following and `core/` may not import `tools`. E — a Fassung
  gets a counter ("3 of 4 boxes follow"), never a colour, because a second
  colour over the same Fassung would stand beside `befund.vorschlag` with a
  vocabulary of its own. F — the calibration instrument goes into the plan
  now and is built last. G — a second, slim strip editor, the plate flow
  untouched, with the drawing surface extracted into one shared component
  rather than copied. H — **TWO separate hold-out sets, against the
  recommendation**, which answers FM3 of the Freigabe-Maschine in the same
  direction and is booked there too. I — existing Fassungen stay grey,
  because a Bahn followed under format 1 never saw sensors 4 and 5. Three
  further decisions of the same day ride along: a German Fachbegriff without
  an established English term may be an identifier (the rule itself lives in
  `docs/reference/sprachregelung.md` §5 and is cited, not restated), the
  sensor "Sprünge und Haken" is read and shown but not graded until the
  calibration gives it a bound, and hand-corrected letter boundaries survive
  an ordinary re-follow.
- **A followed path now stores its own letter boundaries.** They were computed
  on every run and then dropped on the wire, because format 2 keeps them in a
  checked field and the tool still wrote the free-meta copy. They go into the
  checked field now, and they are dropped where the DELIVERED strokes cannot
  carry them — `cap_word_strokes` thins a Bahn past 128 runs and downsamples
  past 4096 points, after which every index is still well-formed and points at
  ink that was re-cut underneath it, which is the one failure the server's
  check cannot see.
- **`werkzeuge.md` splits the Eigenhand chain in two.** The capture — plan,
  Bogen, scan, Siebung, storage — keeps its section; what sits ON a stored
  strip (Bahn, boundaries, training set, report, archive) gets its own. Whoever
  reads up on `pfad` no longer loads the whole capture chain with it, which is
  what the section budget asks for rather than a raised number.
- **FM3 of the Freigabe-Maschine is decided: (b), two separate hold-out
  sets.** `docs/proposals/freigabe-maschine.md` §10 recommended one set for
  both the follower and the release check; the author decided against that on
  2026-09-20. The question is struck from its Stand block, and with it the
  hard ordering constraint „FM3 before Schritt 4": the draw runs over the
  frozen strip plan rather than over a harvest, so it hangs on no step.
- **A German Fachbegriff with no established English term may now be an
  identifier — the language rule says so instead of contradicting the code.**
  `sprachregelung.md` said "Code: English, no exceptions" and carved out
  untranslatable domain terms only as "an English identifier and one
  explanatory comment", while merged code has practised the opposite since
  `core/laufform.py` and `core/eigenhand/befund.py` — `class Befund`,
  `def befund`, and in `core/eigenhand/tintentreue.py` `class Tintentreue`.
  Copilot reported the gap as a finding on #638, and every further module of
  the Eigenhand chain would have drawn the same one. Author decision of
  2026-09-20, now written into `sprachregelung.md` §5 as a dated Stand:
  **comments and docstrings stay English without exception**, and the
  identifier question is settled by one test — *is there an established
  English term a reader of this domain would recognise?* Yes gives
  `stroke_width` for Schwellzug, `slant_deg` for Schräglage, `apiErrorText`
  for Fehlerschicht, each keeping the older "English identifier + one
  explanatory comment" form unchanged; no leaves the German word standing,
  because `verdict` is a worse translation of „Befund" than the word itself
  and the terms are already the glossary's and three settled docs'.
- **The carve-out is per term, not per module — three terms qualify today.**
  §5.2 admits exactly Befund, Tintentreue and Laufform: glossary headwords
  that carry no English gloss there. §5.3 names the other German identifiers
  in those same modules for what they are — legacy, not licence. `deckung` is
  coverage (the glossary glosses it that way itself), `duktus` is the
  `ductus` the rest of `core/` writes, `kringel` is a loop (the same module
  already has `_loops`/`LOOP_*`), `unstetigkeit` is the discontinuity that
  `core/continuity.py` is named after, and `Schwellen`/`Kastenzaehler`/`rang`
  are thresholds, a box counter and a rank. They stay only because the
  language rule is forward-only and never restyle-swept, and they are no
  precedent for the next name. Further limits: identifiers only — schema keys
  stay English, the `GRUND_*` **values** remain the German display strings
  they were, and a German identifier without a glossary entry is not covered.
  The third Verworfen item in §3 is marked superseded and kept as history,
  since its reasoning is why §5 is cut this tightly. `CLAUDE.md`,
  `.github/copilot-instructions.md` and the `/write-docs` skill carry the
  corrected rule in the same commit — the Copilot guide with the full test and
  all three tables, since that reviewer reads the file and does not follow
  links — and `tests/test_agent_instructions.py` now pins the carve-out and
  its identifier-only boundary as a mirrored rule, so dropping it from one
  guide fails the suite.
- **A refused Streifen-Pfad push now names the command that puts it right.**
  The two terminal writers already echo the `If-Match` token of their own read,
  so the server refuses a merge made on a list that has moved (412). What the
  operator got back was the server's words alone — correct, and addressed to a
  client rather than to the person at the keyboard. `tools.eigenhand.pfad
  --apply` now stops with the exact follow-up run for that Fassung —
  deliberately without `--replace-authored` (whatever landed in between is
  precisely what a blanket override would give up again) and explicitly
  against the backend that refused, since `--api` otherwise falls back to
  production and a drill would hand out a remedy aimed at the real data — and,
  when the run covered a whole strip, names the Fassungen behind it that it
  never reached.
  `sync --from` counts that Fassung as NOT restored, names it — with the
  server's own line — beside the ones whose strip row is missing, drops its
  „already there"/„left alone" numbers because they were read off the very
  list the server declared superseded, and carries on through the rest of the
  Kartei: one moved list says nothing about the other forty, and the closing
  refusal still ends the restore loudly and non-zero.
  The 412 arrives as its own refusal type (`StaleRead`), so a caller can add
  that sentence without matching on the server's prose, and nothing anywhere
  retries: re-sending the same merge against the list that is there now would
  be the lost update the token just refused, with one extra step.
- **A word box states its printed ruling.** `GET` of a strip listing and of a
  Fassung's Bahnen carry `nominal_baseline_row` and `nominal_xh_px` beside
  `rect_px`, from the same `frame_for_box` call. A box whose follower gave up
  carries neither frame nor scale — its Skip-Eintrag has none by construction —
  and that is exactly the box the author draws by hand, so the editor needs a
  frame for it. It is NOMINAL and labelled „Saat" wherever it is used: where
  the writer was asked to write, never where the hand wrote.
- **A gallery tile carries its box's Ampel again.** The tiles lost the „Maske
  geändert" warning when the free-standing chip gave way to the Tintentreue in
  the list; the hand-wide read now reaches the crop tiles too, so a picture
  says what the list says about the same box — one reader for both surfaces
  rather than a second fetch with its own rules.
- **The Streifen surface hosts two surfaces over one hand.** `?ansicht=liste`
  is the Nachfahr-Liste, `?ansicht=galerie` the pictures with Befund chips,
  Fleckenpinsel and the Bahn layer, unchanged — the same Liste/Galerie switch
  every overview has, and no second Unteransicht for it (V2; V14 makes the
  compact list what an overview opens as). What the two can answer differs and
  is stated rather than hidden: the word search narrows both, the coverage item
  only the gallery, because a box row carries its word and never the items that
  word covers — so a jump from a coverage cell now asks for the gallery
  explicitly. A settled keystroke in the search no longer rebuilds the whole
  query either, which would have thrown the list's sort, page and filters away
  on every search.
- **„Maske geändert" is one statement again.** The free-standing warning chip
  in the Bahn caption of a Fassung was computed in the client from `flecken_n`,
  at a time when nothing else could say it. It is a grey state of the
  Tintentreue per box now, so the chip beside it had become a second statement
  of the same thing in a second vocabulary; the Nachfahr-Liste prints it next to
  the verdict, with the step it asks for. The gallery's Bahn caption keeps the
  Herkunft and the seed caveat and no longer carries the mask warning.
- **The full `PUT …/pfade` demands the same `If-Match`, and both terminal tools
  send it.** An `ETag` on the answer alone protects nothing; only the condition
  on the write path does. The window this closes is the older of the two: a
  restore (`tools.eigenhand.sync --from <snapshot>`) reads a Fassung, merges its
  archived boxes into what is up there and pushes the whole list back, so a box
  drawn in the workbench in between was overwritten by a run that then reported
  success. `tools.eigenhand.pfad --apply` merges the same way. Both now echo the
  token of their own read (`tools/eigenhand/apiclient.py` carries `If-Match` and
  hands the answer's `ETag` back), and a stale push is refused with 412.
- **A write that lands on a Streifen-Pfad list takes the row under a lock.**
  The token covers the long window between a caller's read and its write; the
  row lock covers the short one inside a single request, where two writes
  carrying the same still-valid token would otherwise both pass and the second
  would drop the first. No-op on SQLite.
- **A weakened validator of the same digest is accepted (`W/"…"`).** Cloudflare
  weakens a strong entity tag whenever it re-encodes a response, and these
  answers are gzipped at the origin and leave through that zone — a strict
  comparison would refuse every save on the one deployment path the workbench
  has. The value is a content digest and this is an application lock, not a
  cache validator, so the weakened form says exactly as much.
- **The `/verify-frontend` throwaway seeder reads before it pushes a path.**
  Its client hands the answer's `ETag` back (`AdminApi.answer`) and the path
  push echoes it. Without that every seeded run would have stopped on a 428
  before filling a single path row, which is the one flow the throwaway stack
  exists for (found in review).
- **CORS exposes `ETag`.** The admin is same-origin today — the apex behind
  Cloudflare Access, the Vite proxy in dev — so nothing changes there; without
  it the token would go missing the day the workbench is served from anywhere
  else, and that reads as „saving is broken", nowhere like a CORS setting.
- **`PFAD_FORMAT` is 2 — the second release of the lockstep.** The API has
  read and accepted format 2 since the release before, so the tool moving is
  a one-sided change; every push now declares 2 and every row is stamped with
  it. Rows followed under 1 keep saying so, which is the whole point of the
  stored marker: the traffic light greys them („Format 1 — unvollständig
  gemessen") instead of claiming colours for sensors nothing computed. The
  follower's own letter boundaries stop travelling in the free `meta`, where
  format 2 refuses them; they return as the checked field with
  `pfad --spans`. Boundaries the author corrected by hand are untouched and
  ride along as before.
- **A restore recognises the Bahn it put back itself.** `sync --from` compared
  the live box against the archived entry for equality, and a format-1 Bahn
  restored under format 2 comes back normalised — so a second run over the
  same snapshot would have reported its own first restore as a box the author
  had changed. It now asks the question the closing count already asked: did
  everything that was sent come back.
- **The authored rule compares FIELDS instead of whole boxes.**
  `displaced_authored` weighed `verfahren` and `box_index` and waved everything
  inside the entry through; it now reports per box AND per field, so a push
  that keeps the `verfahren` and drops the hand-corrected boundaries is refused
  by name, while a box that only carries corrected boundaries is no longer
  locked against an ordinary re-follow — the boundaries just have to come back
  with it. `tools.eigenhand.pfad` carries them over by itself, keeps a
  hand-corrected stroke's boundaries whole, and where the fresh Bahn cannot
  hold them at all keeps the stored entry and says so, because re-indexing a
  hand-drawn boundary is the Span-Zuordner's work and not a silent repair
  inside a merge. An answer BY HAND passes for both fields — boundaries lie on
  a Bahn and do not outlive it, and guarding them against the author's own
  re-draw left him no move at all. A Skip-Eintrag is never such an answer,
  whatever `verfahren` it claims: it says there is no path in this box, and
  letting it through would delete a drawing without the 409 and without the
  archive check that hangs off `--replace-authored`.
- **A push declares the format its BODY is in, not the one this image writes.**
  Both tools push entries they did not produce — `tools.eigenhand.pfad` merges
  around the boxes it did not follow and carries the author's boundaries onto
  its own result, `tools.eigenhand.sync` restores what an archive holds — so a
  declaration taken from `PFAD_FORMAT` would have been refused by the very
  content rule above, and the carry-over could never have reached the one kind
  of box it exists for. `core.eigenhand.pfad.push_body` answers it from the
  content, and only ever upward. A body promoted that way also gives up the
  follower's own copy of the boundaries in the free `meta`, because format 2
  refuses it — they are an `auto` derivation the next run makes again, and the
  run names the boxes rather than dropping them quietly.
- **A skipped box may not claim `verfahren: "authored"`.** That provenance
  means a path the author DREW, and everything downstream of `is_authored`
  assumes one: the 409 locks the box, `pull --pfade` archives it,
  `--replace-authored` demands it be archived first. An authored skip was a
  phantom drawing that nothing could ever be lost from — and on an empty row
  the displacement guard had nothing stored to catch it with.
- **`pull --pfade` carries hand-corrected letter boundaries into the archive
  too.** The one Ziehweg filtered on the Bahn's `verfahren` alone, so a
  followed path whose boundaries the author had corrected was never pulled,
  never snapshotted and never restored — the phase's own rule („the archive
  chain stands before anything can create hand work") would have held for one
  of the two pieces of hand work only.
- **The SPA wire types carry the format-2 entry.** `EigenhandPfad` gains
  `status`, `grund`, `detail` and `letter_spans`, and `strokes`,
  `registration_px` and `xh_px` become what the API really answers with. The
  surfaces that draw or count a path take skips out through one narrowing
  predicate (`bahnenOf`) rather than a hand-written filter each, because a skip
  reaching the overlay is not a wrong picture but a crash.
- **`format` is required on a Streifen-Pfad push.** The wire default was bound
  to the moving constant, which was safe only while exactly one format was
  admitted: now that the guard lets two through, a push naming no format would
  claim whichever number this image writes and the row would be stamped with
  it. Every writer in the repo already names it; the repo's own test helper now
  does too.
- **The two wire defaults for the path format follow the constant.**
  `EigenhandPfadeIn.format` and `EigenhandPfadeOut.format` were written out as
  `1`; they now bind to `core.eigenhand.pfad.PFAD_FORMAT`, so a push that names
  no format still means „the format this API reads" once that number moves.
  Nothing else changes: the write still admits exactly one format and still
  produces only format 1, and it now stamps what it admitted onto the row
  instead of forgetting it. Noted at the field: the INPUT default has to become
  a REQUIRED field before the constant is bumped, or a push that names no
  format would claim the newer number once the lockstep guard admits two.
- **The Eigenhand strip surface is a set of files, not one 1318-line panel.**
  `StripsPanel.tsx` had grown to hold the blob loader, the path loader, the
  viewport observer, the Bahn overlay and its caption, the raw-reading chips,
  the Befund chips, the strip tile, the gallery tile, the gallery with its
  pager and the Lupe — all beside its own listing, filter and switches. Each is
  now its own module next to it, and the panel keeps what it alone owns: the
  listing, the search, the shared zoom, the three switches and the Fleckenmaske
  write-back. Nothing about the surface changes — the rendered strip list and
  the filtered gallery are identical before and after, down to the markup, and
  no suite moved. It is preparation: the Tintentreue traffic light, the
  per-Kasten Nachfahr-Liste, the editor entry point and the box PATCH all land
  on this surface, and four changes fighting over one file is how a panel that
  size gets worse rather than better.
- **A restore that leaves a hand-drawn Bahn behind now ends loudly.**
  `sync --from` closes with how many were restored, how many were already
  there and how many are NOT, counted off the server's own answer, and fails
  on the last count — typically a run without `--mit-streifen`, where no strip
  row exists up there for a path to hang off. A silent partial restore is the
  failure this chain exists to prevent. An archive that holds no drawing at
  all says so too, since that looks identical to a hand that never had one.
  The restore fills only the boxes the server has no path for; one that
  already carries another path is left as it is and named, so a drawing
  corrected in the workbench or a box deliberately handed to a follower is
  never silently reverted.
- **`sync --from` reads the Kartei from the newest snapshot of the hand.**
  The files around it were already layered newest-first, but the Kartei came
  from the directory that was named — and since a hand-drawn Bahn rides in the
  Kartei and nowhere else, naming a stamp one too far back would have restored
  an older set of drawings and reported a clean run. The run says which
  snapshot the Kartei came from.
- **`--replace-authored` refuses while the drawing is not archived.**
  `tools.eigenhand.pfad` used to only warn before handing a hand-drawn path
  over to a follower run, and afterwards the drawing existed nowhere. It now
  checks that this exact Bahn is in the Kartei — a copy pulled before the
  author corrected his own trace does not count — and the refusal names the
  one command that resolves it. No second override flag beside it.
- **The DB snapshot's manifest names the `eigenhand_strips.pfade` gap.** It
  was silent about the one column it does not carry, so a reader took the
  snapshot for more complete than it is. The new `known_gaps` entry says that
  a followed path is re-made by re-running `tools.eigenhand.pfad` and that a
  hand-drawn one's master is the own-hand archive tree's `kartei.json`.
- **The Admin-Redesign plan books Phase 2 and its first round of author
  decisions.** Plan only — this change ships no code, and none of the three
  decisions below is implemented yet. `docs/proposals/admin-redesign.md`
  gains §4.7 for the three decisions of 2026-09-20 and §15.6 for the
  thirteen-PR slice of the phase. A hand-drawn path is **to be** pulled down
  as a ROW IN THE CENTRAL `kartei.json`, the way the Fleckenmaske already
  travels — the archive run copies the Kartei in full every time, so
  `snapshot.py`'s immutability assumption stays intact and needs no change,
  which is why that option was recommended. `--replace-authored` **is to
  refuse** while the box is not archived, with no second override flag (today
  it still only warns): the price is one `pull --pfade`, the gain is that
  truth cannot disappear on request. And "skipped" **is to become** its own
  entry type in the same list — `status` + `grund` mandatory, no strokes —
  because a box has exactly one state and two lists would eventually
  contradict each other; today all four skip paths still `continue` without
  an entry.
- **Phase 2's hard ordering is stated, with the reason for each step.** §15.6
  fixes four points that are not tidiness: the archive chain stands before
  anything can write a traced box, because such a path is the first own-hand
  datum that lives only in the shared DB and `/dbsnapshot` does not cover that
  column; the stored format marker stands before anything reads a format,
  because otherwise every existing row reads as format 2 and the traffic light
  claims colours for sensors that were never computed; the field-level guard
  for authored spans stands before a surface can correct one; and the per-box
  PATCH comes last of the four, because it is the first point at which a
  hand-drawn path exists at all. Each PR row carries its effort, its
  dependency and the author decision behind it, and the six still-open
  questions D–I are marked against the PR they gate, each with the path taken
  if no decision arrives.
- **Twenty-two claims of the proposal found wrong, twenty-one corrected in
  place here, each with its file:line proof** (the twenty-second, a stale
  Stand block, had already been pulled along by #632).
  The heaviest: `spans_of` gives a connector sample the
  label of the INDEX-NEAREST labelled sample, ties going to the PREVIOUS one
  (`tools/pairlab/tintenpfad.py:2018-2033`), so a connector is split down the
  middle and `connector_spans` cannot be cut out of `letter_spans` — they stay
  out of format 2. `PFAD_FORMAT` lives in `core/eigenhand/pfad.py:55`, not in
  the router, and the lockstep has five writers rather than three, the
  verify seed script among them. Two of the listed per-box states are
  properties of the whole Fassung ROW, and per box four causes are today the
  same state "no entry". Authored spans do NOT reuse the existing rule: that
  one is box-wide and hangs on `verfahren` alone, so a field comparison is new
  work in three places. `tools/tracebench/excursions.py` is already
  reference-free — it measures against the specimen's own cleaned ink — and
  only its fixture wiring is unsuitable, which turns sensor 4 into a rewiring
  rather than a new sensor. "Worst sensor wins" is not `_summarise`, which
  folds WORDS: the meant block is `severity = max` plus the `GRUND_ORDER`
  tiebreak. The archive chain as described silently loses data, and the
  analogy "archived like image, verdict and mask" reverses the direction —
  those are pushed up, a traced path has to be pulled down. The 409 was
  described too narrowly in three ways. `StripsPanel` grew to 1318 lines
  instead of shrinking, and the "Nachfahren filter" is a whole new list
  surface with one row per BOX.
- **Phase 1 of the Admin-Redesign is booked as delivered in its plan
  (`docs/proposals/admin-redesign.md`).** §15.4 now carries all eight PR
  numbers — 1 Vokabular #621 · 2 Eigenhand-Reiter #622 · 3 Scope-Leiste and
  `h=` #626 · 4 Übergabekarte and `report --faellig` #625 · 5 Arbeitslisten I
  #624 · 6 Arbeitslisten II #627 · 7 Nicht-Hover-Durchgang #629 · 8 Tastatur
  #631, with the phase's decisions booked in #623 — and one line per PR on
  what it actually shipped, read out of the merged PR bodies rather than out
  of the plan's own promises. The status blockquote, the §15 Stand paragraph
  and the plan's row in `docs/index.md` say the same thing: phases 0 and 1
  are delivered in code, the production data step V1 is still the one open
  piece of phase 0, phase 2 (Tintentreue and Nachfahren) is next and starts
  with a read-only reconnaissance, and phase 5 stays blocked on the author
  (FM1–FM6 of `freigabe-maschine.md`, the read sweep over the admin API
  before M1, and V1). Every change is a dated Stand, nothing is rewritten
  silently.
- **The plan says once, plainly, what phase 1 was never seen doing.** Every
  browser verification of the wave ran on a throwaway Postgres with SYNTHETIC
  data — the reserved dataset is not seedable and no PR of the wave touched
  the shared database or the deployed API, not even reading — so the POPULATED
  letters, joins and words surfaces have not been seen with real data before
  the author's own look in the production admin. What is measured are ratios
  and mechanics (page heights, image counts, tab stops, hit targets), never
  product numbers. The one follow-up that closed the phase is named with it:
  issue #628, the inert `Typography color="text.secondary"` prop under MUI 9,
  fixed by #633 on the same day.
- **The site icon is the engine's own written K, not a show-font letter.**
  `favicon.ico` and `apple-touch-icon.png` were a capital K set in
  GL-GermanCursive, rendered once by hand, that collapsed into a green
  smudge at 16 px. `python -m tools.favicon` now fetches the written K from
  `/write/glyphs/K.svg`, fits its outline into the icon square with the
  wordmark's viridian dot, and writes `favicon.svg`, a 16/32/48 `favicon.ico`
  and the 180 px touch icon from that one geometry — Pillow only, no browser.
  The icon is re-buildable after a re-trace, like the share card.
- **No state of the workbench lives in a hover any more.** Every `Tooltip` and
  every native `title=` under `/admin` was classified by one mechanical
  question — is the tooltip's child focusable at all? Whatever carried a state,
  a reason, a number or an instruction while hanging on a non-clickable chip, a
  `Typography`, a `Box` or the `<span>` around a disabled control is visible
  text now, or sits behind an `InfoHint` — a real button with the focus ring and
  a 44 px target that opens on click and therefore works under a finger too. A
  tooltip that merely DESCRIBED its own button went the same way: what it said
  was not a name, and naming is the one job a tooltip keeps. Among them: why
  „Einrichten" and „Diagnose" are grey (a line in the chart toolbar), why a sort
  option cannot be picked, the six sensor readings behind a strip's Befund, a
  pair's raw numbers, the note on a clipped word specimen, the wording of a load
  error, the seven definitions of the Landmarken legend, and how the
  Fleckenmaske's brush works. New in `design-system.md` as **§9.4 (binding)**,
  with the rule „one `InfoHint` per row and subject", and pinned by a source
  guard so the next native `title=` on a chip fails a test instead of a review.
- **A letter row's deductions have one honest explanation instead of six tiny
  ones.** Each category was a 22 px `Typography` with its own `tabIndex` — a tab
  stop with no focus ring, up to 72 of them on a list page, and none of them
  reachable by finger. Every number stays visible; what explains them is
  `ScoreHelp`, the one `InfoHint` of the row, which also says what the score is,
  why a form carries none and what „Fit ⌀" measures. Measured on the throwaway
  stack: not one tabbable `span` left on `/admin/buchstaben`, and every one of
  its 79 stops wears the viridian ring.
- **The header's Auftragskorb ⚑ no longer carries a count badge.** MUI sets that
  digit in 12 px, under the type floor, and it said in colour what the
  Scope-Leiste says in words one row down. The icon keeps a named `aria-label` —
  which now carries the count itself, because on a phone the bar scrolls its
  active field into view and the Vorlage field can sit off screen — and gains
  the 44 px target.
- **The four standing terminal hints in the Eigenhand views became state.**
  `setup --pull` under the setup panel (shown on every hand, saved row or not),
  the `pull --sheet` line under the print result (gone after a reload, while
  the Bogen stayed outstanding for days), the `universe --push` command in the
  Quoten panel and the `sync --mit-streifen` line under an empty strip list
  (all-or-nothing, never „4 of 37") are now cards that appear because a state
  is open and disappear when it closes. The panels still say WHAT is missing
  and where the step stands, so the same step is no longer stated in two
  places. The sentence that carried a command with „…" instead of the strip
  and Fassung is now a card at the Fassung itself, with the real ids — and it
  copies the dry run: pushing what was written up is the point of the chain, so
  a card may hand over a write, but never one that REPLACES what is there.
  `pfad --apply` stays in the order hint behind the snapshot that belongs in
  front of it, and `universe --push` — the one eigenhand write that overwrites
  an existing build — names that snapshot too.
- **The own hand is workbench state, not a field on the Eigenhand page.** It
  lives in the outer admin provider, above the per-Vorlage remount, so two
  Vorlagen of one script share it; it is always a hand of the Vorlage's
  script, falling back to the last hand chosen for that script and otherwise
  to none (`handScope.ts::resolveHand`). The candidates are the union of
  `GET /eigenhand/hands` and `GET /eigenhand/setups`, because the first knows
  only hands that already have a sheet or a Fassung. The Eigenhand page keeps
  the picker — it is the one place the hand is chosen — and offers exactly
  the hands of the open Vorlage's script.
- **The Vorlagen-Chip left the header.** It was the same link to the same
  picker as the bar's Vorlage field, and dropping it is what buys the
  two-row phone header: the four area links now scroll with snap points
  instead of wrapping onto a third row.
- **The Auftragskorb says whose basket it counts.** The open count rides the
  bar's Vorlage field as visible text, and the header's ⚑ names the Vorlage
  in its label. Before, the scope was stated nowhere — not even in the
  tooltip.
- **The Admin-Redesign plan books Phase 1's three author decisions and the
  delivered Phase 0.** `docs/proposals/admin-redesign.md` gains §4.6 for the
  decisions of 2026-09-19 and pulls the affected Vorgaben along in the same
  pass, so no surface is specified twice. The Eigenhand sub-views move from
  `?ansicht=` to `?reiter=` (V2, V7, §7.1–§7.2, §15.1): `ansicht` stays with
  the list/gallery display mode of the overviews, and `reiter` means "which
  tab of this page" everywhere — the two meanings would otherwise have met in
  one URL on the strips surface, which already has two display modes. The
  Scope-Leiste's `Hand:` field always names the Eigenhand, with the role gloss
  on it, because the plate hand is derived per Vorlage and keeps being named
  at its own statistics panels; one label meaning two things depending on the
  route is the confusion the bar exists to end. And the subject stepper moves
  to `Alt+Shift+←/→` (V24, §5.1 idea 18, §9.2): `Alt+←/→` is Back/Forward in
  Chrome, Edge and Firefox on Windows and Linux, and the admin's whole linking
  doctrine rests on the back button. The same note retires the plan's WCAG
  2.1.4 citation for the shortcuts switch — SC 2.1.4 exempts modifier-based
  bindings — and puts the real reason in its place.
- **Phase 0 is recorded as delivered, with what is still open.** §15.2 ticks
  its nine rows with their PR numbers and names the one outstanding step: the
  prod data step V1 (`UPDATE sources.hand_id`), which has no admin route and
  is therefore SQL on the shared Cloud SQL, awaiting the author's in-session
  confirmation with a snapshot first. §15.3 records that the Freigabe-Maschine
  proposal now exists, that its six Rückfragen FM1–FM6 are open and block the
  Phase 5 build, and the two findings its schema PR must carry — the public
  `GET /sources/{id}/templates` lists every variant (a second leak beside
  `/write/glyphs?variant=`), and `glyph_pairs` is unique over
  `(style_id, left_key, right_key, variant)`, so Q23's `hand_id` has to enter
  the KEY rather than sit beside it. A new §15.4 carries the eight-PR slice of
  Phase 1 in merge order.
- **Three plan claims corrected against the code.** The origin chip says
  `automatisch (Tintenpfad)` only on the STRIP, where `eigenhand_strips.pfade`
  stores the Verfahren per box; on the PLATE it says plain `automatisch`,
  because `word_instances` has no follower column (`provenance` is
  `traced | authored`) and the harvest writes that provenance as a constant —
  naming a method there would be an unbacked claim. Q17's wording called
  `lesen`, `das` and `denen` "MVP-Anker"; `architektur.md` §9 names `lesen` +
  `das` the Pflicht-Anker pair and `denen` the Generalisierungs-Wort, and the
  1922 plate sidecar writes neither `lesen` nor `denen`, so the pin closes a
  three-way bridge for the dev words and a two-way one for those two. The
  decision itself stands; all fourteen words stay pinned. And V23's working
  name `paper.layer.*` is retired: the token PR shipped seven sibling exports
  (`layer`, `layerDash`, `role`, `roleDash`, `mono`, `strokeStyle`,
  `layerAlpha`), with the 3:1 floor holding for opaque marks and two named
  exceptions carrying their measured numbers. The translucent exception also
  records which second channel each surface actually renders: two of the six
  draw a dashed line, the other four draw the engine as a fill whose channel
  is opacity and silhouette, per the Strichart-Regel's own clause for
  surfaces.
- **`/admin/eigenhand` is four sub-views behind `?reiter=`.** Bestand,
  Streifen, Statistik and Drucken now share the route instead of standing
  under each other on one very long page; a bare `/admin/eigenhand` — and any
  unknown value — lands on Bestand, exactly the way `focus.ts` sends an
  unknown subject to a view's overview. The parameter is `reiter` — "which tab
  of this page", the word the admin's other tab strips will take — rather than
  `ansicht`, which stays with the list/gallery display mode of the overviews
  still to be built. The switch is a `ToggleButtonGroup` of links, so each view
  is linkable, middle-clickable and walked by the back button, and a coverage
  cell that used to scroll down to the strips gallery now navigates to it with
  the filter in the URL (`item`/`wort`). The hand, the single Bestand read
  behind all four views and the last print job's sheet ids stay in the shell:
  reading per view would have fetched the same payload four times and lost the
  `angenommen` counter the gallery breaks its cache on, and a hop to the
  Bestand and back would have left the printed Bögen on the server with
  nothing on screen able to name them.
- **One noun for the line: „Bahn", on the plate and on the strip.** The same
  followed or traced line was called „Pfad" on the Eigenhand page, „Spur" in
  the Wörter intro, „Nachfahrung" and „Pfad" on the two layer buttons and
  „Bahn" in the chips — four names for one thing, each of them defensible
  where it stood and none of them readable together. Every German admin string
  now says „Bahn" (author decision 2026-09-18, Q8 b). Because the two layer
  buttons show the SAME line, the second one is named after what it adds:
  „Bahn" + „Bewegung", which is what its hint has said all along. The locale
  KEYS, the module names and the `belege/` directory keep pointing at the data
  field `eigenhand_strips.pfade`, whose glossary name „Streifen-Pfad" stays a
  field name and never a UI word — a new vitest over the six namespaces that
  talk about a drawn line (`werkbank`, `words`, `belege`, `joins`, `eigenhand`,
  `compare`) keeps the split from rotting back, with terminal commands and the
  follower's own name „Tintenpfad" exempt.
- **Where a line came from, as a chip that says it plainly.** A strip's path
  row carries its own `verfahren`, so the origin leaves the caption and stands
  beside the „Saat"-Chip as one of its own, reading „automatisch (Tintenpfad)"
  or „von Hand" instead of the raw column value — only where the Verfahren
  themselves disagree does the chip stay away, because then no single one is
  true of the Fassung; a word followed again on another day changes the
  caption, never the origin.
  A Verfahren the UI does not know is handed back unchanged rather than
  relabelled, because the column is free text and a silent swap would turn a
  foreign follower into a Tintenpfad. A plate line says only „automatisch":
  `word_instances` records no follower, and rows harvested before the
  Tintenpfad became the standard one may have been laid by the Kette — naming
  a method there would be a claim the row cannot back.
- **The three roles get their labels, and „Beleg" gets its one meaning back.**
  Tafel · Platte · Eigenhand now live as shared `shell.role*` strings with
  their first-appearance glosses („Platte (historische Hand)", „Eigenhand
  (meine Hand)"), ready for the Scope-Leiste to name a scope without inventing
  its own wording; the Eigenhand page carries its gloss once at the top. The
  last „Beleg" on a plate surface — the Übergänge detail's „Platten-Beleg" —
  becomes „Bahn der Platte (nachgefahren)", so the word counts accepted
  Fassungen in the own-hand Bestand and nothing else. The ten leftover strings
  of the retired `/admin/belege` page went with it; nothing rendered them.
- **The German admin copy stops naming colours.** „erster Zug grün, letzter blau"
  is the exact sentence a colour-blind reader cannot use, and it breaks again on
  every palette tune. The captions name the meaning; the layer legend carries the
  colour and, since it now draws the line's stroke style rather than a dot, the
  distinction as well.
- **A terminal command is readable at the size it is meant to be typed at.**
  `TerminalCommand` takes the `mono` token and its size from `variant="body2"`
  (17 px) instead of a hard 14 px below the caption floor, and the sixteen other
  places that spelled `'monospace'` by hand now read the same token.
- **The glossary's pre-written „Freigabe-Maschine (geplant)" entry points at
  the new proposal, and the terms it coins get their own entries**
  („Laufform-Stand", „Auslieferungs-Zeiger", „Vergleichsstreifen" — themed
  block plus Schnellindex, all still „geplant"). „Varianten-Band (geplant)"
  now carries the proposed cut and the Band-Regel. `docs/index.md` has the
  row, and `admin-redesign.md` §15.3 step 1 links the doc it asked for.
- **`PINNED_FIRST` also carries words the pool already curates.** The reference
  words are derived from `TRACEBENCH_DEV_IDS`, not copied, so the pin list
  cannot drift away from the split it names, and the occurrence number of a
  repeated specimen (`und-3`) is stripped because it is a sample identity, not
  a word. The dependency runs one way: the curation reads the frozen split, and
  no bench headline ever reads the strip plan.
- **The word editor opens on an untraced Wortprobe, seeded.** It is handed a
  starting row in the shape it already takes — identity and registration
  frame off the sidecar, slot labels from the shaper, no strokes — so the
  tested write flow is called rather than rebuilt: the same props, the same
  single-item `PUT`, and the first authored trace of a specimen simply
  creates its row, which the server has always accepted. The hand comes from
  the source's own occurrences, with `sources.hand_id` behind it; where
  neither resolves, saving stays disabled with the reason on screen rather
  than writing under a guessed writer. Two samples are context rather than
  work and get no entry: another writer's, and an untraced one whose own ink
  is clipped — that one „lässt sich nicht von Hand nachfahren und ist darum
  weder Arbeit noch Versäumnis", and its chip says so beside the gap.
- **The word detail counts „n Bahnen" beside „n Wortproben".** „Beleg" is the
  Eigenhand Bestand's counting unit and was doing double duty as the name for
  a plate trace (author decision 2026-09-18, Q8 a). The head of the detail now
  says how many samples this hand has of the text and how many of them already
  carry a stored Bahn — the gap between the two is the work that is left — with
  a foreign writer's samples on a third chip of their own. Only this chip is
  renamed, and **Bahn** enters the glossary with it.
- **The Admin-Redesign plan reads `teil-umgesetzt`.** These repairs are the
  first delivered stage of its Phase 0, so — as the docs lifecycle asks, in
  the same PR as the code — the plan's status header and its row in
  `docs/index.md` move from `offen` to `teil-umgesetzt`; nothing else in the
  plan changes here.
- **`/verify-frontend` can now drive an admin write flow without touching the
  shared database.** A new §1b brings up a throwaway Postgres and a local API
  and SPA in one exported shell, with two preflights — one refusing any
  `DATABASE_URL` outside loopback or a `/var/tmp` throwaway socket, one asking
  the database itself whether it already holds the reserved dataset, because a
  Cloud SQL Auth Proxy puts the shared database on `127.0.0.1` too — a positive
  discriminator (a freshly migrated database has no hand, because no migration
  seeds the reserved dataset), a teardown and the `/dbsnapshot` trap that made
  an almost-empty archive look like safety. Local dev shares one database with
  production, so until now "verified in the browser" either meant a read-only
  click-through or a write into the author's hand-made data; the gap `CLAUDE.md`
  lists as one without a loop now has a recipe, and the guardrail line itself
  follows once the recipe has survived a few PRs.
- **The browser probe finds the local Chromium too.** `cloud-probe.mjs` looked
  only under `PLAYWRIGHT_BROWSERS_PATH`/`/opt/pw-browsers`, which exists in the
  cloud container and not on the machine where the admin is actually clicked —
  so a session without the chrome-devtools MCP had no browser gate at all and
  quietly fell back to "built and type-checked". It now also looks under
  `~/.cache/ms-playwright`, and its default viewports are the three the skill
  names once: 1440×900, 1024×768 (the tablet the author re-traces on) and
  390×844.
- **`/verify-frontend` §3 gained a colour-vision-deficiency pass.** Three
  ordered questions — is hue the only channel, does the mark clear 3:1 against
  its own (white) ground, does each pair survive a deuteranope simulation —
  because the overlay colours are judged against paper while the work surfaces
  are white, and the second red/green pair travels through tokens rather than a
  literal hex.
- **The author's decisions on the Admin-Redesign plan are booked where they
  bind (`docs/proposals/admin-redesign.md`).** On 2026-09-18 the author
  answered the whole question catalogue — all 25 questions, the two
  sub-points, the defaults V1–V26 and the small print. Each decision now
  stands as a dated line under its question in §12 and in one consolidated
  table (§4.5), with his three additions quoted verbatim (Q4, Q10, Q15) and
  the two guiding sentences that follow from them: hand-traced strip paths
  and hand-corrected letter boundaries are ALSO the training set that makes
  the follower and the span assigner better, and the own hand is the
  optimisation target while the plate stays the yardstick. The chosen form
  — A first, the C building blocks as phase 4, B selectively, phase 5 in
  parallel — gets its implementation section (§15: phases 0–5, the Phase 0
  PR slicing, the parallel phase 5 track that starts with a
  Freigabe-Maschine proposal), and what was not chosen moves to §13 with
  its reason. Two decisions go against the panel's recommendation and the
  text follows them: a tested write flow MAY be rebuilt when its suites move
  in the same PR (Q6 b), and the English UI labels stay (Q8 without c).
  Nothing is built with this PR; the status stays `offen`. §15.2 names who
  flips it, and the same-PR lifecycle rule holds as written: the first
  merged PR that delivers a row of §5.2 carries the flip (the header line and
  the `docs/index.md` cell, nothing else in that doc) — possible without a
  conflict because the wave's PRs are merged one after another.
- **The declared doctrine deltas are executed in their owning docs, each as
  a dated update.** `optimierungs-werkbank.md` §6: exactly one hand as the
  subject, a second hand only collapsed, labelled and never averaged in
  (Q3 a). `eigenhand-erfassung.md` §7.3: one pre-registered calibration per
  hand for the Tintentreue thresholds (Q10 b); §7.5 and §8.1: a hand-traced
  path is not derivable, is archived, is never replaced by the follower and
  is read by the harvest before `tintenpfad` — and it is training data the
  dev-19 headline never reads (Q4 a); §9: the harvest writes `instances` and
  `pair_instances`, never `word_instances`, and the source question is
  settled as `sources.kind='eigenhand'` (Q20 a, Q21 a).
  `tintenfolger.md` §2.5 names the training set next to the frozen sets.
  The glossary gains the planned terms these decisions coin.
- **A 422 for a request that arrived with no query string at all says so.**
  When every reported problem is a missing query parameter and the request
  carried no query, the body is `{"error": "no_query_string", "missing":
  [...], "hint": ...}` with the path form named where the route has one
  (`api/http.py::no_query_string_body`), `private, no-store`, instead of
  FastAPI's default `detail` list; every other validation failure keeps
  that list. The hint is conditional — the server sees only that no query
  arrived, not who lost it — and llms.txt keys its one-line rule on the
  `error` value, not on the status: a 422 carrying `no_query_string` means
  the query string was lost on the way, use the path form. Agents read
  that file before they touch the API. The bot asset telemetry
  (`classify_asset`) counts the path form under the same `word_svg` /
  `word_json` assets as the query form.
- **Two author decisions on the Tintenpfad adoption round are booked where
  they bind.** **A46:** the `ride_back` decoder rule keeps riding back
  capital-letter stems (`Pulver`'s `P`, `Einen`'s `E`) exactly as it does the
  ß stem — no lowercase gate; the Ecken-Runde's open question and its
  `docs/proposals/tintenfolger.md` §7.11 line are closed. **A47:** Gate (4)
  of the Tintenpfad-Adoption round (`sep12`) stays booked as "not readable" —
  the adoption's verdict continues to rest on Gates (1)–(3) alone. A new open
  arm is filed in §7.11 for the rescue path: a follower-aware stack criterion
  for `tools.tracebench.k0eval` that recognizes when two different followers
  are being compared and either reads each follower's own flags or reports
  the check as not applicable, instead of firing a warning that means
  nothing — own pre-registration, own PR, not built here.
- **The Tintenpfad is the campaign's standard follower.** The author's
  decision A45 makes the declared eight-switch configuration the DEFAULT of
  `TintenpfadWeights` (`tools/pairlab/tintenpfad.py`) after a formal round on
  the fresh `sep12` fixture root: the strand decoding beats the chain paired on
  the hand's own trace. The stand every earlier ledger row was measured against
  stays reproducible as a whole configuration — `--legacy-p6` for the arm as
  delivered on `sep11`/`sep12`, `--legacy-p5` for the prototype's ladder row —
  so no measured number loses the stack it was quoted against. Neither
  inherits the adopted stand's NAME any more: an unlabelled `--legacy-p6` or
  `--weight` run labels its artefact `tintenpfad+legacy-p6` /
  `tintenpfad+turn_cost=30`, the bench provider's own spelling, and only the
  adopted stand is called `tintenpfad`. `/verify-trace` — the single copy of
  the measurement liturgy — makes that run the standard follower run and
  keeps the Kette's recipe beside it as the building block it now is.
- **The trace bench can decode a Tintenpfad candidate itself.**
  `tools.tracebench --candidate tintenpfad` runs the follower's own
  `follow_case` instead of taking a candidate file, with `--tintenpfad-stand`
  and `--tintenpfad-weight` for a single measured arm — a field named twice is
  refused rather than silently last-won, so the run label a report carries
  cannot stand for two different candidates, and the inspection page draws the
  `tintenpfad` label in the follower colour with its own one-line description
  instead of treating it as an unknown file candidate. The `chain` provider
  stays exactly what it was: since A45 a building block rather than the duel
  base, and still fully measurable.
- **The Laufform harvest chooses its follower.** `--follower tintenpfad`
  (the new default) lays the stored word trace with the strand decoding and
  carries the decode's letter spans into the word record, which names the
  follower that laid its strokes in `measurements.fit_path` as well as in
  `measurements.follower`; `--follower chain` is
  the pre-A45 path, byte for byte. The switch moves only what the harvest
  SHOWS — the occurrences, the medians and every gate are still read off the
  per-letter fit — and an `--apply` run has to name its follower rather than
  inherit a default that moved under it.
- **The three rounds of 10–11 September are booked in the repo, not only in
  their artefacts.** The author asked whether "all of it is documented
  cleanly enough that we can combine the best of everything we learned",
  and the honest answer was no: code, glossary and tool entries were in,
  the LEARNING was not. Three §14 entries in `docs/reference/messjournal.md`
  now carry the night loop on fechten · kann · unter (seven Kette
  switches, the guard finding, the second sensor, It. 18 as a candidate —
  explicitly booked as a workshop round WITHOUT a pre-registration, with
  the three source discrepancies and the withdrawn `die` finding named),
  the Welle (three builds against the author's physics condition:
  Tintenpfad confirmed, Wellen-Basis and Schlange as honest partial
  negatives, each with the verifier's own sensors) and the five
  Tintenpfad arms plus their combination (three carry, two honest
  negatives, the combination a candidate; the PR text's swapped 9 : 10 /
  10 : 9 corrected from the reports). Around them: a Verfahren page for
  the Tintenpfad route (`docs/reference/verfahren-tintenpfad.md`, ledger
  with the three states, "Kandidat" as its state), its row in
  `verfahren.md`, the Kette ledger lines for the night loop and the
  Wellen-Basis, a route section, §7.9 rescue-path rows and §7.11 open arms
  in `docs/proposals/tintenfolger.md`, the research note
  `docs/research/wellen-recherche.md` condensing the four literature
  reports (trajectory recovery, coherent deformation, snakes, and what the
  journal had already rejected — with the repo's own measured numbers:
  sample step 0.0286 xh, ripple period 0.29 xh, DOF per word, kernel
  eigenspectrum), glossary entries for Wellen-Basis, Schlange and
  Hand-Überschuss, and the Tintenpfad as a display name. The route is
  registered in `tools.docs_register` (`ROUTE_PAGES`) in the same PR, so a
  future Tintenpfad §14 entry without its ledger line fails CI instead of
  relying on honour. No adoption, no headline moved; every number cites
  its artefact path, and the head-of-file counts (map rows, journal
  tokens, entry sizes) are measured with `tools.docs_budget`, not scaled.
- **The `d` running form is written, and the word ruler is re-baselined on the
  root that write produced.** On the round's result the author put the single
  row into production (decision A44): one PUT of `d` (n = 11 occurrences, 120
  anchors) as variant 100 on `suetterlin-1922`, snapshots either side, readback
  deviation 0.000000, nothing else in the database touched. Both fixture roots
  were then rebuilt over HTTPS and the headline re-measured with BLAS pinned:
  words 0.108153 → **0.108339** (+0.000186), pairs **byte-identical** at
  0.148236, `worst_word` still `regieren` 0.233052, on
  `a4eb48420ccb…` / `e3a5d03d0f37…`. This is a declared re-baseline — numbers
  from before the write are no longer paired with these, and `--expect-root`
  pins the new base for every future round. The dry overlay prediction of the
  pre-registration is reproduced **byte for byte**, and not only in the
  headline: all 96 entries match to the last digit, which proves independently
  that the stored row IS the card that was judged.
- **The ruler's sign carries no information about this verdict, and that is
  now measured rather than argued.** Over the fourteen moved words the ruler
  reads 5 better : 9 worse; inside `d-rein` it is 3 : 7 and costs +0.001459 at
  the median. The eye names all ten anyway — including both words the ruler
  punishes hardest (`der-2` +0.007563, `Feinde` +0.004178) and both it rewards
  hardest (`Soldaten` −0.004612, `laden` −0.002505). The same constellation
  carried `exit_trim` on `sep06` (+0.000582) and did NOT carry the fifteen-row
  card on `sep08`; the +0.000186 here is a sixteenth of what that card would
  have cost.
- **The pairs root did not stay byte-identical this time, and the entry says
  why instead of glossing it.** Each of the three roots keeps its own copy of
  the stored Laufform rows (words 21 · pairs 14 · abb22 18), so a row write
  necessarily moves all three; on top of that the pairs root had not actually
  been re-exported on `sep07`, so today's `--set all` also stamps it with a
  fresh `exported_at`. Compared file by file against the previous roots, all
  three differ in exactly two files — `manifest.json` and the `d` key of
  `templates_laufform.json`, largest anchor deviation 0.044500 xh, digit for
  digit the maximum the pre-registration had measured against the stored row.
  Every other file is identical — 255 of 257 in the words root, 135 of 137 in
  the pairs root, 427 of 429 in abb22 — and the pairs NUMBER is unmoved because
  the Abb. 20 drills are too short for the run-length gate and never see a
  Laufform row at all.
- **What the row does not fix is filed as its own arm, on the right route.**
  All four `und…` words went to the BASE, 4 : 0 without a tie, both mirrored
  repeats confirming — descriptively, at n = 4 below the class floor, but
  unanimously, and it is exactly where round 8's two base votes for the `d`
  column sat. The row is better where `d` stands alone and worse where `d`
  meets `u`, which makes it a seam question for the Übergänge route rather
  than a row question; it is registered as an open arm with its own
  pre-registration to come and deliberately **no knob named yet**, plus its
  rescue-path row. The duel numbers are likewise flagged: Kette and Lotse
  still stand on the `sep07` root and owe a re-measurement on this one.
- **`kurrentschrift-api` and `kurrentschrift-app` run as one instance each.** The
  API goes from max 3 to max 1 with concurrency 30 (was 15), min stays 1; the app
  keeps max 1 and gets concurrency 80 (was 15). The scale-outs were the cold
  starts that min=1 had left: in the ten days to 2026-09-10 every one of the 14
  AUTOSCALING starts was the owner's admin page firing 10–30 calls at once while
  the warm instance sat at a concurrency of 2–3, and Cloud Run pinned one or two
  calls of each burst to a new instance for its full 8–14 s start. With one
  instance a burst queues on the warm one for a few hundred milliseconds; the
  heavy endpoints already run in the request threadpool. The old reasoning that
  max=1 forces a deploy to replace the only instance predates the candidate
  chain: the limit is per revision and the smoke warms the candidate before
  traffic moves. Owner decision 2026-09-11, mirrored in anyplot. (#593)
- **The `mess-runde` reading budget is raised, and the accounting is in
  `tools/docs_budget`.** A round that pre-registers AND measures owes the §14
  register two rows, because the per-entry ceiling is what forced the split in
  the first place — as one section this entry measured 7 942 against a 4 957
  budget. The round's whole share of the path is ~1 080 tokens: ~880 in those
  two register rows and ~200 in the two §7.11 rows. They were condensed three
  times first, and the Kette ledger row and the tool-inventory line were cut
  until `mess-runde-route` and `werkzeug-abschnitt` fit their existing budgets
  rather than being raised alongside. Main itself stood at 33 950 against
  34 012 — 62 tokens of room — so the budget was spent by the campaign's
  cadence before this round arrived. Re-measured at 35 098 plus the documented
  10 %.
- **„alle Routen" keeps meaning the four duel routes.** The phrase expands to
  a page list inside the gate, and the one register row that uses it is the
  `aug17` re-baseline of the 19-word dev set — a day on which the Übergänge
  section did not exist. Expanding it over every entry in `ROUTE_PAGES` would
  have demanded a ledger row for a measurement that never happened, so the
  duel four are now their own named tuple.
- **Author decision A41 of 2026-09-09 closes the resolution branch of the
  Kringel work.** The R4 rescue row in `tintenfolger.md` §7.9 had one path
  left after the 2026-09-07 research — an own scan of a physical copy at 600
  to 1200 dpi — and the author's answer is no: „glaub eher nicht, haben ja
  dann meine geschriebenen Wörter". The higher-resolution source for the
  counters is the own-hand harvest, not a better photograph of the 1922 plate.
  The row records it where it binds; the five rescue paths beside it are
  untouched, and the dating side finding (the Commons file page says 1917
  where `SOURCE.md` says 1922) stays as a provenance note, now moot for a
  purchase.
- **The K-E claim family is closed for good, and the lever the round found is
  the SEED, not the claim.** The pre-registration said a No "closes the claim
  family definitively and moves it to rescue path (2)", so `mark_claim` stays
  off and nothing is put to the author. What the round adds is a direction:
  the autopsy over the two arm files shows both of them carrying the same
  dominant defect — zig-zag retrace zones that leave the ink and run over the
  PAPER, 29 : 27 across the 44 judged words, with the claim moving them both
  ways (`Sprünge` 4 → 0 and `die`/`die-2` 1 → 0 heal, `regieren` 4 → 9 and
  `Zügel` 2 → 5 get worse). That is the judge's "schlimm zu schlimm aber
  bischen anders" measured. And it answers the question he asked back: where
  the composed seed lands within the solver's step budget the chain is clean,
  where it misses by more than `max_delta` the solver squashes the path onto
  the wrong ink — diagnosed at `unter` in the `aug20` K-C autopsy and open
  since then as the composer's e-width task, which now has an addressee from a
  human round. Rescue paths, the §7.9 row and the §7.11 arms ship with the
  entry.
- **The word mode's visibility floor is not a property of the displacement
  alone.** `menschliche-bewertung.md` §8a carries that as an observation and a
  BUILD obligation, never as a threshold, and extends round 7's obligation to
  TRACE rounds: five of the judged words move by at least the 0.1186 xh at
  which round 5's strong class was decided at 9.7 % ties — up to 0.3221 — and
  every one of them was called "no difference". The instrument was intact
  while that happened (null probes 6 of 6, 77 s and 74 s spent on the two most
  conspicuous screens against a 3 s median). So a round that calls a class
  visible now names the displacement AND the frame in which that displacement
  would be visible; a round whose two arms carry the same dominant defect asks
  about a difference the display cannot show next to it.
- **The ad hoc sensor behind that autopsy was corrected before it was
  quoted, and the retraction is in the entry.** The first count scored every
  reversal and therefore scored the plate's own ductus — arcade tops, loop
  turns, all inside the ink — which put `Galoppieren` near the top at 23 : 24;
  the author objected that `Galoppieren` looks fine, and the image agrees. The
  corrected count keeps only reversal vertices whose pixel lies in the paper.
  Same lesson as the Kringel catalogue: a sensor that does not know the
  landmarks measures the ductus instead of the defect. It is an autopsy, not a
  ruler, and the entry says so.
- **The Flecken eraser gets a 1.5 mm brush.** The first real sheet (B0001)
  carried a smear beside strip S0181 — several toner particles fused into one
  blot 2.3 mm across — which the automatic pass leaves to the brush by design
  (a ceiling that caught it would sit inside the i-dot's size class). With
  0.3 / 0.6 / 1.0 mm the author had to cover it with a row of small circles;
  the fourth size covers it in one click. The server's ceiling of 3.0 mm is
  unchanged; it caps the circle's size, and where the circle lands stays the
  author's call — the brush never was a guard against painting over ink.
- **J6 is closed, and so is the narrower arm J6b.** The pre-registration was
  deliberately two-stage: a result of ≥ 60 % would have licensed J6b rather
  than the default, and below 60 % the arm is shut. At 39.1 % neither opens, so
  `seam_negotiation` stays off and J6 has now failed twice against two
  different instances — at the ruler on 2026-09-06 (gate (c), the Gleichzug
  doublings of the pair drills rising 3 → 5 on `dp`/`ds`) and at the eye today.
  The two failures say different things and together point a successor
  somewhere: the dose is too large on the `dp`/`ds` two-letter drills and too
  small everywhere else to be seen. Five rescue paths ship with the entry, the sensor
  population first, in `messjournal.md` §14 and `tintenfolger.md` §7.9/§7.11.
- **The word mode now records that it has a visibility floor.**
  `menschliche-bewertung.md` §8a carries it as an observation and a BUILD
  obligation, not as a threshold — a threshold read off a round's own class
  declaration is the same re-tuning the pre-registration practice exists to
  prevent. What it does require is that a round which calls a class "visible"
  names in advance the displacement at which it claims that, and justifies it
  against the two measured points (0.0221 xh → 34.5 % ties, 0.1186 xh →
  9.7 %). The alternative it names is a frame rather than a threshold: a round
  that shows the seam itself instead of hiding it inside a whole word.
  `Sichtbarkeitsschwelle` is a coined term, so it ships with its glossary entry
  and index line.
- **Two author decisions of 2026-09-07 are written where they bind.**
  Collect-list question 4: the
  larger IIIF derivation of the plate that the R4 rescue row named as the
  remaining path does not exist — Commons carries the 1917 scan in one
  version, the SUB Hamburg IIIF of the 1926 edition tops out at 2278 × 3040
  per page with a coarser line pitch, the DNB BookReader of the 1922
  edition serves 1838 × 2486 at `reduce=1` and upscales everything below
  it (measured), and HathiTrust, the Internet Archive and Google Books hold
  no scan; the row and a dated note in the R4 journal entry now name the
  one path left, an own scan of a physical copy. Question 5: the reading
  quiz stays with the 1922 forms for now while the other public surfaces
  switch to the author's hand (`docs/concepts/vision.md`, sub-question 3,
  and the two places in the role section and `eigenhand-erfassung.md`
  that still called it open), so the hand switch leaves the quiz out
  instead of taking it along by default.
- **The plate's commas leave the reference ink, and the word bench is
  re-baselined on the root that produces.** Four word specimens — `Gewehr`,
  `Zügel`, `streiten` and, in the cross-hand abb22 set, `a22-dank` — carried
  the comma that follows them on the plate inside their reference crop, so
  the frozen ruler measured ink no letter can produce and every arm inherited
  that foreign signal on exactly those words — as a penalty on three of them
  and, on the fourth, as a fit its registration leaned on. Each comma was
  verified on the frozen
  mask first (its own connected component, 31–94 px, 0.41–0.83 x-heights clear
  of any letter ink, fused with none) and then excluded through the mechanism
  the fixture format already has: an `exclude` rect in
  `data/sources/suetterlin-1922/words.json`, the same remedy `regieren` has
  carried since `aug31`. Darkness cannot do this job — the commas sit at
  `rel` 0.13–0.23, deep inside the ink-evidence mask's real-ink class — which
  is why the fix belongs in the reference definition rather than in the fit's
  filter. Words 0.109026 → **0.108153** on the new root `ccb036a5eb20…`
  (`Zügel` −0.028918, `Gewehr` −0.014439, `streiten` −0.011649, the other 60
  bit-identical); pairs stay **byte-identical** because their root was
  deliberately not rebuilt. Both followers are provably untouched: 63 of 63
  Kette rows stroke-identical, 63 of 63 Lotse rows byte-identical, dev-19
  digit-for-digit unchanged. The one word that gets worse is the finding, not
  the flaw: cross-hand `a22-dank` loses 0.039863 because the comma had been
  carrying its registration.
- **The running-form harvest now seeds from the chart, so it is a fixed
  point.** `tools.laufform.harvest` defaults to `--chain-seed chart`: the
  chain solve starts on a composition built WITHOUT the running-form rows, so
  the harvest no longer reads the rows it is about to replace. Under the old
  default that feedback did not settle — three iterations moved the worst row
  0.0582 → 0.0627 → 0.0627 xh and carried the accepted occurrence set
  235 → 232 → 239 with them, which made every re-harvest card blurred by the
  order of magnitude the arms measure in. Seeded from the chart the second
  pass reproduces the first map byte for byte, occurrences included. Author's
  decision A38 of 2026-09-07; the measured cost side is in
  `messjournal.md` §14 „Laufform LF16". `--chain-seed composed` stays
  reachable and reproduces every round before `sep06`, and the trace bench and
  the follower keep their own `composed` default — their `chain` candidate is
  the frozen base every measured arm is graded against, and a base that slides
  under the route makes every stored delta unreadable.
- **A word round's question now follows its arms instead of a default.** Ink can
  be asked whether it looks written; a centerline cannot, so a round built from
  trace arms asks „welche Linie folgt der Tinte besser?" and tags its result
  file `VERGLEICH`. `build.py::draws_ink` reads that off the arms and writes it
  into both the payload envelope and the provenance stamp, so a result file can
  no longer claim to answer a question the round never asked.
- **The `mess-runde-route` docs budget is raised to 8541** (measured 7765 plus
  the documented 10 %). The round measures a Kette knob and therefore owes
  `verfahren-kette.md` a ledger line, and that line has to carry the finding
  that inverts the family's own record — two aiou losers instead of four — or
  the next reader is sent to the `aug21` numbers as if they still held. The row
  was condensed three times first; `mess-runde` is not raised.
- **The Fleckenmaske is the one field of the capture chain whose master is the
  server.** Specks are found locally at import, but they are erased in the
  workbench — so `sync` fills a row that has none (reported as
  `flecken_filled`) and never overwrites one that does, and the new
  `tools.eigenhand.pull --flecken` brings the hand-edited lists back into the
  Kartei and the Fassungen's `meta.json`. `null` („nobody has looked yet") and
  `[]` („looked, nothing to erase") are kept apart all the way through, because
  the fill rule turns on the difference: an emptied mask that came back as
  `null` would be open to the stale automatic list again. The mask carries its
  detector format like the Befund does, so a newer tool at an older API gets a
  409 instead of a silent reinterpretation. The Kartei is what carries the
  masks into the archive (it is re-filed in full at every snapshot, while an
  archived Fassung directory is never rewritten) and back out of it through
  `sync --from`.
- **The continuity arithmetic and the skeleton graph move into `core/`.** The
  word bench's Unstetigkeits-Sensor and the writing-order recovery both
  computed things the Streifen-Befund needs — and the API image ships `core/`,
  not `tools/`. `core/continuity.py` (Knick · Wackler · Pfeilhöhe ·
  Krümmungsverlust with their frozen window ladder) and `core/skeleton_graph.py`
  (nodes and edges of a thinned ink mask) are now the single source;
  `tools/wordbench/continuity.py` and `tools/routeg/graph.py` read from there
  without a single number moving. The plate pen and the Kringel catalogue come
  from `core/landmarks.py`, where the Landmarken-Linse already put them, and
  the import's ink threshold now lives where ink is read. Tests pin each of
  those connections as an IDENTITY, so a move can never decay into a copy.
- **The structure detectors moved to `core/landmarks.py`.** Self-crossings
  (§13a), the v2 pierce test with the retrace/touch/overlap classification
  (§14 `aug16`) and the loop aperture with its size class and plate-read
  state (§14 `sep06`) now live in one place, and `tools/pairlab/landmarks.py`,
  `tools/tracebench/counters.py` and `tools/tracebench/kringel.py`
  re-export them under their old names. Moved verbatim, thresholds and
  provenance included: `core/` may never import `tools/`, so serving the
  same detectors over HTTP needed a shared home rather than a copy — and a
  copy would drift on the first threshold change, leaving the lens and the
  bench disagreeing about a letter while both claimed to detect crossings.
- **A frozen word case carries its ink mask.** `WordCase` gains `mask`, loaded
  from the fixture entry's `ref_mask.png` beside the skeleton it was thinned
  from. The counters of the plate's ink are evidence in their own right, and
  re-binarising the crop to recover them would move goalposts the metric holds
  fixed.
- **The exit trim is the production default, and the golden fixture is
  re-baked to say so.** Author decision A37 of 2026-09-06 adopts `exit_trim`
  after the blind word round went 34 : 2 for it; `compose_word` now applies it
  unless a caller says otherwise, so every `/write/word` answer moves (the edge
  cache holds the old one for up to 24 h, as after the LF11 write). Measured on
  the unchanged frozen root, so the two numbers are paired: words 0.108444 →
  0.109026, pairs byte-identical, seam departure +7.59° → −0.70° with the
  absolute median falling 12.67 → 2.30, and `gleichzug_doublings` unmoved at
  14. The word ruler rises knowingly — the round showed its whole cost sits in
  the class where the eye votes 26 : 2 for the trim. `EXIT_TRIM_MIN_KINK_DEG`
  stays 0.0: the same round measured the narrowing, and while it does enrich
  the strong-seam class from 10° on, it never separates the two — the only rung
  that buys ruler back gives the seam repair up to do it.
- **The measurement tools follow the shipped default instead of overriding
  it.** `wordbench.run`, `humanbench.wordarm` and `pairlab.spanmeas` trade
  `--exit-trim` for `--no-exit-trim`, which is now the pre-adoption base and a
  candidate arm like any other — a bench run with no flags measures what
  production writes, which is the whole point of the headline. `wordarm` reads
  the default off the composer's signature, so an arm file that says nothing
  records the boolean it actually drew with, and its `join_rules` block gained
  `exit_trim` beside the two J5 switches.
- **The continuity sensor, frozen the same day and knowing nothing about this
  arm, agrees with the eye.** S2 was built, frozen and accepted against the
  UNTRIMMED composition, and none of its constants comes from this round. On
  the same root against the same base, the trim takes `cont_kink_total` from
  402 to 337 — 65 discontinuity events fewer — with the survivors flatter
  (`cont_kink_deg_median` 19.75 → 18.52), less wobble (2.707 → 2.482) and the
  sagitta measured AROUND THE GENERATED JOINS more than halved
  (`cont_bow_join_median` 0.0091 → 0.0042). It is a report column and no gate,
  so it decided nothing here; it is simply the place where two instruments that
  know nothing of each other say the same thing. The corollary is booked with
  it: the S2 entry's own numbers now describe the composition BEFORE the trim,
  where they are correctly filed and stay untouched.
- **The word ruler and the eye are measurably opposed on this arm, and the
  entry says so with the decomposition.** Re-measured on today's frozen sep05
  root, the trim costs +0.000581 on words, leaves the pairs byte-identical and
  drops the seam departure from +7.59° to −0.70° (absolute median 12.67 →
  2.30). The whole ruler loss sits in `naht-stark` (+0.036888 against −0.000262
  in the weak class) — the class where the eye votes 26 : 2 for the trim; of
  the 30 words the ruler punishes, 18 go to the candidate and none to the base.
  The obvious narrowing was measured rather than argued: the existing
  `exit_trim_min_kink_deg` knob does enrich the strong class from 10° on (71 %
  of it still firing against 59 % of the weak one), but it never SEPARATES the
  two — they carry the same kink, +7.90 against +7.44, and differ in
  displacement. Between 5° and 25° every rung costs MORE than the full trim and
  from 10° on the seam repair is handed back; only 30° pays 0.000202 of the
  0.000581 back, and it does so by firing on five of 63 words. The global flip
  is therefore the smaller honest mechanism, and the entry recommends it.
- **The tie threshold now carries the observation that it also measures the
  class mix.** `menschliche-bewertung.md` §8a records, as an explicit proposal
  and not as a silent rule change, that a round which deliberately cuts a
  predictably invisible class will break a threshold defined over all screens —
  along with the reason the proposal is not adopted yet: a threshold that
  follows the round's own class declaration can be softened by cutting the
  classes differently.
- **The „26 closing words" of the counter diagnosis are re-read through the
  catalogue.** On that diagnosis's own path — its eight loop keys, and only
  where the plate shows the hole in that very occurrence — 27 words close at
  half width 0.097, of which **24 carry a real `offen` loss and 3 only a
  `wechselnd` one**, so the honest figure replacing 26 is 24. Over ALL loops the
  number goes the other way: **34 of the 63 word specimens** lose an `offen`
  loop, and beside them stand 19 counters no composed loop accounts for at all —
  a topology loss, not a narrow one.
- **The Eigenhand Bogen prints a fainter lineature.** Every ruling of the
  capture theme moved down one step — baseline 0.22 → 0.12 mm (what the
  auxiliary lines used to be), waist 0.15 → 0.10, ascender/descender 0.12 →
  0.08, slant grid 0.10 → 0.06; the word-box and verdict-box frame stays at
  0.12 because the writer has to find and tick that box. The lineature only
  has to guide the hand for the seconds a row takes, and everything it does
  after that is damage: faint cyan still prints (0.06 mm is 1.4 dots at
  600 dpi), while every millimetre of it that is NOT on the paper is one the
  ingest cannot mistake for ink or smear into a measured stroke. Positions,
  Passmarken and the printed ruler check are byte-identical — only stroke
  widths moved.
- **The harvest is measured, and it is not where the counters go.** LF13 read
  the step from Kette fit to stored occurrence as a loss of 0.016–0.057 xh of
  aperture and named it the campaign's next lever. Read on ONE chart-anchored
  range at both ends — instead of a raster loop matched to a plate counter at
  one end and the range at the other — the step is −0.0002 to +0.0077 xh over
  the five counter-carrying keys, 40 of 44 occurrences move by less than
  0.01 xh, and of the other four exactly one LOSES ground. The two rulers agree
  occurrence by occurrence (0.0000 median
  difference at both ends), so the earlier number was a loop-identification
  difference, not a movement: 21 of 39 joined occurrences agree to 0.0011 xh and
  18 disagree by a median of 0.067, in words where a neighbour's loop falls
  inside the 0.45 xh matching window. The one real step inside the harvest is
  the stranded-anchor repair, above.
- **The merge indicator is calibrated, and the glossary now says so.** Where two
  pen strokes fuse around a tight counter, `skeletonize` hands the follower the
  axis of the fused blob instead of the pen's path.
  `(D0_skeleton − plate) / (2·w_pen)` reads 1.0 where the medial axis IS the pen
  path and falls where it is not; measured over the 202 counters of the word
  plates it rises monotonically with counter width across six bands (0.609 →
  0.878, the `S` alone at 0.970), which is the acceptance its pre-registration
  demanded. This is a measurement result, not a shipped column: the calculation
  lives in the round's scratchpad scripts like the rest of the campaign's
  instruments, and no aperture term reaches a fit loss before the sensor is
  frozen into one.
- **The Laufform round now knows where its counters are actually lost.** Measured
  against the exact occurrence stack a row was derived from (the LF12 harvest
  re-derives all 18 stored rows byte-identically), the estimator costs 0.005–0.029
  xh of loop aperture, while the harvest ahead of it — dissecting a chain word fit
  into a centered 120-anchor occurrence — costs 0.016–0.057 xh. The diagnosis of
  2026-09-06 could only bound that step from outside; it is now attributed, and it
  redirects the next arm from the median to the dissection.
- **The LF12 running forms are written, and every headline is re-baselined on
  the root that write produced.** The author put the dry-measured LF12 card
  into production — 18 Laufform rows re-derived from the occurrences of
  today's chain, and the `S` row deleted (decision A35: it stood at n = 2 and
  produced no usable fit at all in the fresh harvest, so `S` composes from the
  chart form now). Both fixture roots were then rebuilt over HTTPS and every
  headline re-measured on them with BLAS pinned: words 0.109218 → **0.108444**,
  pairs 0.148198 → **0.148236**, Kette dtw 0.045830 → **0.045384**, Lotse
  0.056080 → **0.053393**, all on `eaa195aa7c84…` / `0fbde2d72b64…`. This is a
  declared re-baseline — numbers from before the write are no longer paired
  with these, and `--expect-root` pins the new base for every future round. The
  Lotse is measured alongside so the duel keeps both routes on ONE root.
- **The word mode now says how many null controls a narrow class needs.** The
  repeat pool is `n − min_gap − REPEAT_JITTER`, so round 6 asked for six blind
  repeats, got a reported four, and could never have carried an adoption claim
  — `menschliche-bewertung.md` §8a carries the arithmetic and the corollary
  that a round supporting the status quo does not need that floor at all. The
  same round is also the first to carry null controls: twelve bit-identical
  pairs, twelve correct "no difference" answers, which establishes that the tie
  option is live and used where it belongs — and not, as an earlier draft of
  this text claimed, why the LF11 round tied so often on panels that were not
  identical. That question stays open.
- **The trace round's five-step liturgy has one copy again, and
  `werkzeuge.md` its budget back.** The measurement liturgy of a Tintenfolger
  round stood twice: once in `.claude/skills/verify-trace/SKILL.md`, once as
  five copy-paste command blocks in `docs/reference/werkzeuge.md` — and #540
  had to write the same `--expect-root` flag into both. The doc now carries a
  pointer instead: what the skill does, when it is invoked (**before** a round,
  as a checklist, not looked up afterwards), and that it is the executable
  form. What stays in `werkzeuge.md` is what a tool index is for — the five
  entry points of `tools/tracebench` and `tools/pairlab/follow`, where their
  flags are documented, and the invariants that hang on them. The Stand block
  says the same in one line, because a session reads it instead of the file.
  The section falls from 4125 to **3704** proxy tokens, two off the 3702 that
  set its budget on 2026-09-04, so the stopgap raise #540 took —
  `werkzeug-abschnitt` 4073 → 4538 — **is reverted to 4073 unchanged**: the
  growth was moved out of the read path, which is what the gate asks for, and a
  budget re-measured to the same number is the proof. The glossary's `k0eval`
  entry and the skill's own opening paragraph now name which file holds which
  half.
- **The 2026-09-02 audit's register brought up to the 2026-09-05 state.** The
  synthesis note's `Erledigungsstand` table is its one living part — the 39
  findings and their ranked write-up stay frozen. Verified against `gh pr
  view` and the merged commits since 2026-09-03: eleven more rows close
  (Sperr-Doktrin #513, the campaign journal's move to `messjournal.md` #521,
  the pairlab production-connector re-measure #527, the deploy-api trigger's
  `app/prerender/**` include checked live, the 121 stale branches deleted, the
  Federprobe's three stages #535/#537, the letter-detail example-word bank
  #539, the `/tafel` CLS root cause and fix #522, the privacy wording #507,
  `dev_ids()` reproducibility #510, the lint parking lot and `apiFetch`
  timeout #515/#481), one moves from an open decision to measured-but-not-yet-
  applied (the chart-form class rule and generated d-Auslauf, #530), and the
  proof floor under the Laufform rows turns out to cover four lines today, not
  two (#529). A new dated block lists the four post-audit A-items that came
  out of the same work and never had a row of their own (#534, #536, #532,
  #533, plus their immediate follow-ups #540/#541/#542/#538). Summary counts
  recomputed: 33 done, 5 partial, 1 measured and rejected, none untouched.
- **The one measurement the serve-image note left open, taken — and it confirms
  the verdict.** #523 measured the API's import graph in the working venv, which
  carries the `dev`/`test`/`viz` extras the image never sees, and named the open
  item: run the sets inside the Cloud Run image. There is no container runtime on
  the measuring machine and a build submission is not a measurement budget, so
  the next honest thing was built instead — a venv shaped like the image
  (`uv sync --frozen` with no extras, `UV_COMPILE_BYTECODE=1`, `compileall` over
  `api`/`core`/`alembic`, the same lockfile), sets interleaved rather than
  blocked, min of 31. `import api.main` reproduces to the millisecond (911 against
  910), the whole trace half costs **52.7 ms of 911 ms**, and a new
  `-X importtime` split puts it at **34.9 ms of 791 ms of self time — 4.4 %**.
  The split also shows what the estimate never looked at: the web/DB/API frame is
  **47.9 %** of the import, and `api.routers.eigenhand` alone (64.9 ms) costs more
  than `scipy.ndimage` and scikit-image together. The extras turned out not to
  matter, the conclusion stands, and nothing was moved — the round is its own
  dated note beside the first one, because a `Befund-Journal` is superseded by a
  new round rather than continued.
- **The Edit/Write rule now says what it outranks.** Three delegated agents
  in one day edited tracked files with `sed -i` and heredocs, two of them for
  the single-token `(#NNN)` fill on a changelog fragment, because auto mode
  hands an agent a reminder that prescribes exactly that — and it arrives
  later in the context than `CLAUDE.md`, so it reads as the more recent
  instruction. The rule in `CLAUDE.md` and `.github/copilot-instructions.md`
  now states the precedence explicitly, and `.claude/guardrails.md` § "Delegated
  agents run on Opus by default" carries the two lines every agent brief has
  to spell out: repo files only through Edit/Write, and all `git` inside the
  agent's own worktree — a fourth agent's `git checkout -b` in the SHARED
  checkout moved a ref the author's own tree uses.
- **`/open-pr` knows what "ready to merge" means since the review ruleset
  changed.** `review_on_push` is `false` in both repos since 2026-09-03, so a
  fix push starts no Copilot run and the absence of a `copilot-*` check on the
  new head SHA is normal, not a reason to keep waiting. The merge-readiness
  conditions now read: non-Copilot checks completed and green (deduped by name,
  newest wins, so a superseded run is not read as red), a Copilot review that
  actually exists on the PR — the head check run only says whether a round is
  still running, since a run reaches `completed` with conclusion `cancelled`
  and delivers nothing — and zero unresolved threads. `mergeable=UNKNOWN` is
  GitHub still computing; a conflict (`mergeable=CONFLICTING`, in the richer
  `mergeStateStatus` enum `DIRTY`) gets no CI at all and is reported, not
  waited out.
- **Commit-message and PR-body files are named after the branch.** `/open-pr`
  now says so: the scratchpad is shared by every agent of one session, so a
  generic `commitmsg.txt` / `prbody.md` is overwritten by a parallel agent,
  and a later re-read commits someone else's text. The file is written and
  consumed in the same step — it is scratch input to one command, not a
  record.
- **A numeric UI rule is verified against the measured result.**
  `/verify-frontend` § 3b generalises its two a11y measurements into the rule
  they are instances of: a floor, a minimum size or a cap is checked on the
  page, never against the plan that was supposed to satisfy it. The case is
  the 14 px x-height floor of PR #535, whose planner sized lines from an
  average advance and left `/lesen/vergleichen` at 13.9 px — a rule broken by
  the code enforcing it, visible only in the browser.
- **Shortening a text that carries claims is now a checklist.** `/write-docs`
  gains the claim-by-claim diff duty: shortening drops qualifiers before it
  drops sentences, which is how the `/impressum` privacy section lost an
  overstated retention period, a condition on the objection right and part of
  a rights list inside an otherwise good edit. The author's own sentences stay
  verbatim, and site copy regenerates `app/prerender/` in the same push so
  crawlers stop being served the old claims.
- **The Schreibtafel's „im Wort sehen" example now comes from the curated word
  bank for 64 of 66 letters, not from a hand-written map beside it.** The
  letter detail page (`/tafel?g=<key>`) reads the bundled offline copy of the
  quiz bank, and that copy had been left out of the bank's 2026-08-29 gap
  closure: it still held 42 high-frequency words, which between them never
  contain a j, an x, a ß or 19 of the capitals. So 40 of the 66 spelled glyphs
  had no modern bank word and 35 had none at all — the website audit's finding
  29 — and #476 answered them from a 35-entry constant written next to the
  bank rather than in it. The 35 curated entries the DB bank already carried
  for exactly those letters are now copied into the bundled bank verbatim
  (word, pinned distractor and `era` straight from `quiz_words.json` — the
  same curation, no new source), taking it from 42 to 77 words. The example
  words are therefore era-tagged, shared with the quiz and honest about the
  Fugen rule again, and the offline quiz gets a wider draw as a side effect.
  The constant keeps two entries: German writes a lowercase q only inside the
  qu unit and a lowercase c only inside ch/ck, so their cluster word is where a
  reader actually meets them — no bank word can do better. A test pins that
  every spelled glyph has an example, that only those two reach the constant,
  and that none of them has to fall back to the historic layer.
- **The compose rate limit counts characters, not requests.** One token of
  the narrow bucket buys one full-length composition (160 characters) and a
  shorter text costs proportionally less, down to an eighth. The configured
  numbers are unchanged — 60 per minute, burst 20 — but they no longer read
  as "60 requests", because what the 2026-09-01 audit measured scales with
  the text: the same line costs the same whether it arrives whole or in four
  pieces. Metering per request made that untrue in the one direction that
  matters, and the postcard showed it — a 480-character text wraps into up
  to ~57 written lines, each its own composition because each line is its
  own continuous pen stroke, and one page view spent more than the whole
  burst. It now spends 3 to 7 tokens of 20 — 3 at the small step, ~7 at the
  large one, whose short lines pay the eighth-token floor rather than their
  length. A full-length request still costs exactly one token, and the wide
  bucket still bounds the request count.
- **The Lesart vocabulary's content hash covers the fold, not only the
  words.** A word is findable only under the key it was stored with, so a
  new look-alike pair silently strands every word it re-buckets. The fold
  now carries a version (`core.lesarten.LESART_KEY_VERSION`) that goes into
  the build hash — the same word list under a changed table is a new build
  and can no longer be refused as already live — and into the build's source
  label, so `GET /lesarten/dictionary` reports a generation bucketed by an
  older fold as `stale`. Bumping the table without reloading is now visible
  instead of silent: the API refuses a build from another fold outright (it
  computes the buckets itself, so a loader running ahead of the deploy would
  store the old ones under the new label), and the Lesart page says the
  vocabulary is being switched over rather than calling a reading unique.
- **`engines.node` says `>=22.22.2`, the floor the install actually applies.**
  `.npmrc` has `engine-strict=true`, so the manifest's range is enforced at
  install time — and jsdom wants `^22.22.2`, which made the declared `>=22` a
  promise the tree could not keep: a Node 22.5 machine passed the manifest and
  was then refused by the dependency, with the version buried in an
  `EBADENGINE` line. `>=22` had in fact been understated since Vite 8
  (`>=22.12.0`); the floor now names what `npm ci` enforces. Nothing moves for
  the paths that build this app — `.nvmrc`, CI's `node-version: 22` and
  `node:22-alpine` all resolve to the newest 22.x.
- **The SPA shell is `no-store` instead of `no-cache`.** Not the sister-file
  sync the old comment warned against, but a consequence of the nonce measured
  against this config: `sub_filter` clears `Last-Modified` and `ETag` on any
  response it rewrites, so the zero-byte 304 that `no-cache` was chosen for is
  gone either way — a conditional request now answers 200 with the full 17,287
  bytes. Same bytes as `no-store`, without its guarantee that no nonced
  document sits in a cache.
- **The frontend deploy smoke checks the nonce before promoting.** Ported from
  the sibling with its two corrections already in: `--compressed`, so a
  precompressed shell cannot sail past, and a 32-hex-digit match, so an empty
  nonce cannot agree with empty `nonce=""` tags. The static tests can only
  prove the config text agrees; this proves the candidate image's response
  does.
- **The Kette's dev-19 numbers are re-baselined on today's fixture root.** The
  standing figures dated from 2026-08-26, three re-exports and the September
  rectangle repair ago, which the Lotse round had already shown makes numbers
  across that boundary incomparable. A fresh run of the unchanged v5 follower
  puts the Kette at dtw 0.045830 median · p90 0.094197 · aiou 0.7694 · soll
  distance 76, so both duel routes are finally measured on one root — the
  Kette still leads the Lotse (0.056080). The formulation did not move; the
  root did.
- **The word bench can run either arm of the class rule** —
  `--apex-handover` / `--stem-depart`, on `--exit-trim`'s opt-in pattern, each
  naming itself in the header and the JSON so a rung can never file itself
  under the baseline's name.
- **pairlab measures the production Übergang again, not a copy of it.** The
  join dissection used to regenerate connectors with a hand-written mirror of
  `core.compose`'s join block that had been frozen since 2026-07-11, while the
  real `_connector_centerline` was rebuilt three times and grew garland, fork
  and Absatz branches. It now records `core.compose`'s own call during the
  composition and replays it at the independently fitted placement
  (`tools/pairlab/prodconn.py`), so the dissection carries no join grammar of
  its own any more and the next rebuild in `core/` reaches it on its next run;
  the 2026-07-11 copy stays in `tools/pairlab/analyze.py` only as the chain
  solver's start point and as the reference the divergence is measured against.
  On the frozen Sütterlin sets the two curves differed on 89 of 248 joins
  (median 0.056 xh, capital-restart joins 1.04 xh), and the production
  connector sits closer to the plate — `gen_chamfer` median 0.0434 → 0.0392.
  Report-only: no headline, no ruler and no composed geometry moves, and the
  chain solver keeps its frozen initialisation on purpose.
- **`docs/index.md` is a map again.** Exactly one row per `.md` file under
  `docs/` — 59 rows for 59 files, checkable against the tree — with its
  purpose and when to open it, and nothing repeated from the docs themselves:
  12 466 tokens down to 4 139. The lifecycle vocabulary and the table of
  Nachzieh-Pflichten moved into the new `docs/dokument-status.md`, so the
  starting page is not also the maintenance manual. Together with the short
  glossary the mandatory reading list falls from 110 997 to 53 865 tokens.
- **`/tafel` holds its three sections open while they load, instead of showing
  a spinner.** The route's whole measured layout shift was one moment: until
  `/sources` answered, the page was a centred „lade Vorlage …" exactly one
  viewport tall, so the footer stood inside the viewport — and when the three
  script sections mounted at once, the document went to 3132 px (mobile) /
  4494 px (desktop) and pushed the footer out. The page now draws its own
  header and its three sections at their finished height from the first paint:
  the real script names and Feder captions (both fixed copy, so they never
  move in), a box the size of the state chip, each plate at its own aspect
  ratio, and the provenance card. Measured the way the shift was measured for
  #517 — real Chrome over CDP, Slow 4G + 4× CPU, cache off, three runs per
  viewport — CLS falls from 0.0969 to 0.0007 on mobile and from 0.1125 to
  0.0004 on desktop, and what is left is the site header's own webfont swap,
  which the old page had too. The reserved page is 41 px (mobile) / 59 px
  (desktop) short of the finished one, all of it the Original/Geschrieben
  toggle on the one written script, which is below the fold on both. The
  shimmer honours `prefers-reduced-motion` by not running at all.
- **What the scientific stack actually costs the API's process start, measured.**
  The 2026-09-02 audit proposed splitting `core/pipeline.py` so `/write` would
  stop dragging scipy, scikit-image and the rest into every start, and put the
  saving at „another ~0.5–0.8 s". The observation holds — all five heavy package
  roots stand in the process after `import api.main` (1540 modules, 637 of them
  from numpy, scipy, scikit-image, shapely and Pillow), and the five
  function-local imports the repo has keep none of those roots out, because
  every root also has a module-level path. The estimate does not hold: the
  render path needs `scipy.interpolate` and `shapely` itself
  (`core/template.py` splines the anchors and unions the silhouette), and
  importing `scipy.interpolate` already brings 355 of scipy's 375 modules.
  Min-of-15 runs with a warm bytecode cache put the trace-only third-party
  extras at **8 ms** and the whole trace half at **46 ms** of a 910 ms import —
  5 % of the import, all of it measured locally, so what it becomes inside the
  container is named as the one open measurement rather than asserted.
  `docs/notes/` carries the sets verbatim, the compressed package sizes, and
  both candidate remedies with their price; no import was moved.
- **The campaign journal is its own document.** §14 of
  `docs/reference/qualitaetsmetrik.md` — 7 366 lines, two thirds of the file
  and the single largest thing an AI session had to load to answer a question
  about the metric — moved verbatim into `docs/reference/messjournal.md`, with
  `docs/reference/messjournal-archiv.md` waiting for the entries whose arm is
  finished. The move is provably pure: sorting the lines of the old file and of
  the new ones gives the same multiset once the 93 lines of new prose are
  subtracted, so no entry changed a word and all 83 anchors are unchanged. The
  section keeps the number **14** because its entries are cited as „§14
  «Titel»“ about 350 times across the repo; a one-off script rewrote the 120
  citations that name the file, leaving `CHANGELOG.md` and the two dated audit
  notes of 2026-09-02 alone as historical records. `tools.docs_register` reads
  the journal from its new home, accepts a register row that links into the
  archive page, and keeps taking the headline pair from the metric document's
  status blockquote, which is still the one place the current headlines stand.
- **Dependencies:** 22 Dependabot PRs and one bump by hand. The python-minor
  group of December (#703) takes `fastapi` 0.141.1 → 0.165.2, `pydantic` 2.14.4,
  `numpy` 2.5.5, `shapely` 2.2.0, `asyncpg` 0.32.0, `alembic` 1.20.1, `httpx`
  0.29.0 and `pytest` 9.2.0; `anyio` 4.14.2 (#614), `urllib3` 2.8.0 (#666),
  `pyjwt` 2.15.0 (#667) and `ruff` 0.17.8 (#725) came on their own. In `app/`
  `react` goes 19.2.8 → 19.3.1 (#603, #686), `react-router-dom` to 7.18.8
  (#724), `@mui/material` to 9.6.0 (#670), `vite` to 8.4.4 and `eslint` to
  10.17.0 (both #726), and `brace-expansion` to 1.1.22 (#691). Three major
  versions: `vitest` 4.1.11 → 5.0.0 with its coverage provider, by hand because
  the pair cannot move one half at a time (#579; 5.1.2 since #702), `jsdom`
  30.0.1 → 31.2.0 (#706; 31.3.0 since #726), and the `setup-uv` action 7.6.0 →
  10.0.1 (#570; 10.4.2 since #671). Pillow 13, ruff 0.17.6 and the lock refresh
  of eight packages have entries of their own.

### Removed

- **The Plausible bot site is retired.** `track_bot_fetch`,
  `track_asset_fetch`, `classify_asset`, `visitor_ip`, the settings
  `plausible_bots_domain` and `bot_analytics` and the whole Plausible sender
  in `api/analytics.py` are gone; the module keeps only `AI_AGENTS`. The site
  `bots.kurrentschrift.ink` saw almost nothing (18 events in 14 days), got
  the crawler's address and, through `asset_fetch.key`, the word a crawler
  asked to see written. Its history is given up without an export (owner,
  2026-12-19); deleting the site itself is the owner's step S10.
- **The `page_not_found` event.** A 404 is now a pageview under the address
  that was asked for, which Plausible lists like any page.
- **The Eigenhand page no longer mints the first hand from a typed id.** The
  hand field was free text while no hand existed and seeded itself with an
  invented default, so printing a Bogen under that id created the hand. Both
  go with the scope: the field is now a picker over the hands the server
  knows. Creating the first hand of a script is `tools.eigenhand.setup`, which
  writes the server record — the page names that command where it used to
  point at its own printer.
- **The inline-script hash machinery, with the hashes it protected.**
  `tests/test_csp_policy.py` no longer carries the HTML tokenizer that
  recomputed the two sha256 values from `app/index.html`; five checks on the
  nonce path take its place, including the one that refuses any drift between
  the header's variable and the stamp's.

### Fixed

- **Skills no longer pass a check that did not run.** The licence audit names a
  shallow clone, where its history checks see nothing, and `/verify-core` and
  `/optimize-glyphs` report a missing fixture root as „not run". `/verify-core`
  also expects a slant of 90° for an upright stroke, not 0°.
- **The snapshot runbook names what a snapshot leaves out:** the paths drawn by
  hand in `eigenhand_strips.pfade`, and the two commands that file them.
- **A single probe that times out no longer ends the daily bot check
  unnamed.** GitHub runs a step with `bash -e`, so a failed `curl` in an
  assignment stopped the run on the spot: no error line said which probe it
  was, and every later check was left out.
- **A sixth quick click on the wordmark no longer throws you out of admin
  again.** Five quick clicks on the public wordmark open /admin, but the fifth
  reset the count, and the admin header's own wordmark leads home, so a sixth
  click in the same burst landed straight back on the landing page. The count
  now lives in one place shared by both headers (`components/HeaderBar/
  wordmarkTaps.ts`), is never reset on the fifth click and lapses on its own
  after 800 ms, and the admin wordmark ignores clicks that belong to the
  running burst. The sibling repo fixed the same slip on its /debug gesture.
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
- **API redirects stay on https.** TLS ends at Cloud Run's front end and
  uvicorn trusts `X-Forwarded-Proto` only from loopback, so
  `https://api.kurrentschrift.ink/styles/` answered 307 to
  `http://api.kurrentschrift.ink/styles` — one plain-HTTP hop for every client
  that followed it, and for a 307 the admin header along with it. A scope
  wrapper, taken from anyplot, now takes only the scheme from the header; the
  client address keeps coming from the trusted headers as before.
- **A route that fails now shows a German page inside the site, not a bare
  sheet with an English exception.** `RouteError` rendered a chromeless page —
  no header, no `<main>`, no footer with the Impressum link, an `h5` instead of
  an `h1`, one sentence promising that a reload would fix every error, and the
  raw exception printed under it in production. It now sits in `PublicLayout`
  like the 404, with a `PageHeader` title, a reload button and a way to the
  start page, and two texts: a stale chunk after a deploy (a reload is the fix)
  and an unexpected error (a reload is only worth a try). The exception goes to
  the console only, where React and React Router already log it; the tab
  title and the `noindex` come from a new `seo.routeError` entry; and if the
  chrome itself throws, the same message falls back to bare paper instead of
  emptying the tab. The workbench gets its own surface, `AdminRouteError`, as
  the `errorElement` of a pathless route inside the admin layout: a failing
  view keeps the header, the Scope-Leiste and everything the providers had
  loaded, where the root boundary used to unmount the whole admin.
- **The automatic reload after a stale chunk heals the tab again after the
  next deploy.** The guard stored a "spent" flag in `sessionStorage` that
  nothing removed, so after one deploy-time reload an open tab never healed
  itself again for the rest of its session (reproduced on the live site). The
  flag now names the address it was spent on: a second failure at that address
  is the loop the guard exists for and gets the manual page, a failure anywhere
  else gets a reload of its own, and a route that renders at another address
  ends the episode (`routes/staleChunk.ts`, released by
  `routes/ReleaseReloadGuard.tsx` from `RootBoundary` and, because the
  workbench catches below the root, from the workbench's own route layer, so a
  view that fails never counts as rendered). The
  success path never releases the address it reloaded for, because the admin
  layout commits its boot screen before it asks for a view's chunk — releasing
  there would re-arm the loop in every reloaded document. The fail-closed branch
  stays and widens: without `sessionStorage`, or when the record does not
  stick, no automatic reload happens at all.
- **The back-to-top button no longer covers the footer links at the end of a
  page.** On /schriftkunde, /lesen/vergleichen and /impressum it floated in the
  corner where `PublicFooter` ends its link row: measured on the live site at
  390×844 it covered 40 of the Impressum link's 73 px, centre included, so a tap
  on the legally required link scrolled the page up instead, and a partial
  overlap lasted up to about 1304 px of viewport width. A new hook,
  `useFooterLift` (ported from anyplot's hook of the same name), measures how far
  the footer reaches into the viewport, and the button rises by that much, less
  the safe-area inset the footer already carries — so it keeps its 16 px above
  the footer's hairline at every width, on a notched phone too. Unlike
  anyplot's, it has no width cut-off, because this footer's link row ends in the
  button's corner at every width, and no transition: the button tracks the
  footer like a sticky element, so a fast scroll cannot slide the links under
  it. Pinned by `useFooterLift.test.tsx` and the first `BackToTop.test.tsx`.
- **`npm run touch-targets` now checks the end of every page as well.** Its
  sweep probes each target in one synchronous run, before a layer that appears
  on scroll is visible, so it reported all 45 targets of those three pages green
  while the button covered the link. A second pass now scrolls every screen
  state to its end, lets scroll-triggered layers settle and asks
  `elementFromPoint`, over a 3×3 grid of each target on screen (plus the edges of
  its 44 px square where it owes the floor), whether a `position: fixed` layer
  answers; links in running prose count here too. Against the live site it fails
  the three pages at 390 and 1024 px; against this change every public route
  passes at 390 px, and the three pages pass at 768, 1024 and 1440 px as well.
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
- **A non-ASCII admin token or origin secret is refused, not a server error.**
  A header value reaches the API latin-1-decoded, and `secrets.compare_digest`
  raises on a `str` holding a character above U+007F, so one byte >= 0x80 in
  `X-Admin-Token` or `X-Origin-Secret` turned the cheap 401 or 403 into an
  unhandled 500 with a traceback in the log — `/health`, which reports the
  origin gate's verdict, included. The three compares now run on UTF-8 bytes
  through one comparator, `api/secret_compare.py`, ported from anyplot: a 401, a
  403 and a `mismatch`. The admin gate still answers an unset token with its
  fail-closed 503 before it compares anything.
- **A red lint step no longer hides the test suite.** In the CI job „Backend
  (ruff + pytest)" the format check and pytest now run whenever the
  dependencies installed, whatever `ruff check` found, and any red step still
  fails the job. Before, a lint failure skipped the suite, so the fourteen
  other updates in #687 never reached a test in CI.
- **A Stand block dated with an impossible day no longer crashes the docs
  gate.** A head such as `**Status (2026-02-30): lebend.**` matched the status
  pattern and then raised an uncaught `ValueError` inside `check`. It is now
  reported as a problem of the Stand block's form, on the PR that writes it —
  the weekly check counts from that date and would otherwise drop the doc
  without a word.
- **A first hold-out draw now refuses when it cannot look at the archive.**
  `training_set --draw` read „no archive configured" the same as „no draw
  filed". On 2026-09-24 this checkout's Kartei was of 2026-09-09 while the
  draw of 2026-09-21 sat only in the archive, so a plain `--draw` with no
  archive configured would have made a second, different split of a
  create-once artefact. The draw now needs an archive root that exists
  (`--archive`, or `KURRENTSCHRIFT_ARCHIVE` exported or set in the checkout's
  `.env`). A hand the archive does not know yet still draws, because that
  answer comes from looking.
- **The admin-redesign plan no longer says Phase 2 has two PRs open.**
  `docs/proposals/admin-redesign.md` said "geliefert bis auf zwei PRs" in its
  status blockquote and its §15 Stand, "Elf der dreizehn" in §14 step 9 and
  "Elf sind gemergt, zwei offen" above the second §15.6 table, while the same
  paragraphs said all thirteen had merged: #649 and #650 landed before #648,
  which booked the wave. All four places now say thirteen, each with a dated
  note on what it said before. The one open item is the calibration ROUND of
  PR 13. The plan had tied it to the first hand-drawn Bahn; it now states
  the code's rule, which is at least 30 boxes measured under format 2. Today
  only the follower measures, so a follower run is the only way to get
  there. A Bahn drawn by hand stays grey ("von Hand gezeichnet") while it is
  unmeasured, because `pfad --messen` (V21) is not built. Whether a
  hand-drawn Bahn belongs in the round once it is measured is new open
  question 34 in §15.7: `menschliche-bewertung.md` §8b names the follower's
  Bahn as the round's subject, and the calibration filter asks only whether
  a box was measured. §15.5 item 13
  now says that every script opens on its one hand, because `mn-kurrent` and
  `mn-offenbacher` exist as setups since 2026-09-23. The S9 scenario gets a
  dated note to the same effect. Two unreleased changelog fragments carried
  the same stale counts and are corrected in place.
- **The plan no longer lists the hold-out draw as still to come.** §15.7
  item 32 named drawing the two hold-out sets as an author step ahead of the
  first Bahn, but the draw for `mn-suetterlin` was made on 2026-09-21: key
  `mn-suetterlin-2026-09-21`, over 265 strips, practice 160 ·
  holdout-follower 49 · holdout-release 56, filed in the private archive.
  The item now says so in a dated note, and so do the status blockquote,
  §15.3 and `docs/index.md`. The note also records why the plan missed it:
  the local data root still held the Kartei of 2026-09-09. Its second reason,
  that the eigenhand tools do not load `.env`, was wrong: they see the archive
  wherever `--archive` or `KURRENTSCHRIFT_ARCHIVE` (exported, or set in the
  checkout's `.env`) names it. Without either, a local `training_set --draw`
  would have missed the draw and allowed a second one. The note also names the
  next sheet generated in the admin, the first to carry the pinned reference
  words `S0182`–`S0188`, as `B0005`, because `B0002`–`B0004` were printed on
  2026-09-08 and are still out. Which strip lies in which set is written
  nowhere, so the author stays blind to it.
- **Admin copy that still promised what has shipped.** The strip editor's
  "no letter boundaries" line said the Zuordner "kommt später", but
  `tools.eigenhand.pfad --spans` exists since #650, so the line now names the
  command. The Statistik view said the Tintentreue distribution "braucht die
  referenzfreie Ampel (Phase 2)", but the Ampel exists. The line now says
  where the per-box verdict is shown and that the hand-wide count is what is
  not built yet. The Rohzahlen hint said the Ampel would judge "später … an
  derselben Stelle", and now says where it judges today: in the list under
  "Nachfahren" and on the word crops of a filtered gallery. The whole-strip
  tile shows the same hint and has no Ampel, and the hint says so.
- **Lifts are called dotted, as they are drawn.** The Bewegung legend and two
  layer hints called the Absetzer "gestrichelt", while `liftConnector` draws
  them with `strokeStyle.dotted`. A legend that names the wrong stroke style
  fails the reader the Strichart rule is for.
- **The join detail spells its letters as glyphs.** The page's h1 and the
  browser tab read "Übergang longs → t" while the pickers beside them showed
  ſ. One function, `joinSubject`, now spells both from the glyph registry
  ("Übergang ſ → t"), and the two "Buchstabe …" buttons under the join do the
  same.
- **`/admin/edit/<key>` keeps its letter.** The retired chart-editor address
  redirected to the Buchstaben overview and dropped the subject. It now opens
  `/admin/buchstaben?g=<key>`, and the view's own reader still sends an
  unknown key to the overview.
- **The commonest words of the language were missing from the strip plan.**
  Of the 50 most frequent German words, 28 were in the Wortvorrat, 13 were
  planned at all, and exactly one stood in the first 40 strips; of the 300
  most frequent, 169 were missing from the pool entirely. The cause was the
  builder: both phases measure a word by the joins it carries, and joins grow
  with word length, so `Schwindsucht` beat `ist` every round. A new phase A0
  lifts every word class to a floor it is owed, and it runs FIRST — phase A
  can consume a whole wave by itself, so a floor queued behind it starves in
  exactly the waves that matter — bounded to a third of a wave so the even
  build-out survives. The head of the print queue drops from 7.0 to 5.0
  letters per word.
- **Five claims the code PRs could not correct, because the wave reserved
  this file for the docs PR.** §7.2 still called the strip surface "der
  Filter ‚Nachfahren'" in its own Flächen line; no V-row said that
  `?reiter=streifen` opens on the LIST and that the gallery is the
  `?ansicht=galerie` opt-in (V14 now says it, and names why the flip back is
  not a one-line constant); V20 and §6.4 described the write path more
  narrowly than it was built — the token hashes `{format, pfade}` rather
  than `pfade` alone, the ladder is 428 · 412 · 409, `If-Match: *` is
  refused while a weak validator of the same digest is accepted, a row lock
  covers the short window inside one request, and `displaced_authored`
  deliberately does not apply on the per-box path; §6.4 and §6.7 did not
  record that the editor needs the box's NOMINAL ruling from the API
  (`nominal_baseline_row` + `nominal_xh_px` — a box whose follower gave up
  carries no registration at all and would otherwise have no frame); and
  §6.4 still had the Absetzer target as `body_runs_expected` + Markenzüge,
  while it counts BODY runs only.
- **`docs/proposals/eigenhand-erfassung.md` §7.5 still described the
  Streifen-Pfad as format 1 only.** It now carries the two-release lockstep,
  the three real schema changes of format 2 (skip entries, span provenance,
  the field-level authored guard), the content rule enforced in both
  directions, `format` having become mandatory on the write path, and the
  fact that the surface which writes an `authored` box exists. The
  field-level protection of hand-corrected letter boundaries is no longer
  written as future work.
- **`CLAUDE.md` and `.github/copilot-instructions.md` still said the
  measurement journal carries 132 dated entries.** It carries 134.
- **Five ways a hand-drawn Bahn could have been lost or falsified, each with
  the test that catches it.** The editor's canvas now appears only once THIS
  box's protected crop is under it — never while the blob is in flight, never
  after it failed, and never over the previous box's picture, because a Bahn
  drawn on the wrong ink looks exactly like one drawn on the right ink. A
  failed background re-read of the hand's boxes no longer clears them: it used
  to take the Nachfahr-Liste's error branch, which unmounted the open editor
  past its own discard guard and deleted whatever was drawn on it. A pen-down
  that never moves no longer marks the surface changed — the canvas drops that
  tap again, and saving one would have rewritten an untouched follower Bahn as
  the author's own and dropped the sensors measured on it. The letter
  boundaries are kept or given up by the IDENTITY of the run they sit on
  instead of its sample count, so undoing a run and drawing a replacement with
  as many samples no longer resends the old — possibly hand-corrected —
  boundaries against unrelated geometry, while an Anpassen drag still keeps
  them. And the gallery's Ampel re-reads on the same token as the strip
  listing, so a saved Fleckenmaske no longer leaves the tiles showing the
  pre-save Tintentreue.
- **A skipped word box is no longer described as a missed measurement.** The
  Tintentreue read a Skip-Eintrag's sensors like any other box's, so a box whose
  entry states outright that there is no path came back grey as „unvollständig
  gemessen" — a sentence about a measurement nobody owed, and a re-merge of the
  four situations author decision C had just split apart. It now answers
  „übersprungen: unautoriert / aufgegeben / keine Bogen-Geometrie / nicht
  gewählt / ohne Angabe", read BEFORE any sensor. That also closes the latent
  half of it: `meta` is a free blob a skip carries through untouched, so a
  follower that one day records why it gave up would have handed the light a
  full diagnosis block on a box with no Bahn — and an all-green one would have
  called a path that does not exist the best kind there is, taken it off the
  work list and counted it in „3 von 4 Kästen folgen".
- **The soft ink is back: `color="text.secondary"` was inert under MUI 9.**
  `Typography` resolves its `color` prop through theme variants only — the
  simple palette keys and the camel-case text keys
  `textPrimary`/`textSecondary`/`textDisabled`. A dotted path matched no
  variant and was silently swallowed, so 164 call sites across `app/src`
  stood in full ink instead of the colour the theme intends for them —
  visible on every admin page, in the quiz, on the 404 page and in the boot
  screen. Neither the type check nor `propTypes` catches it (the prop ends in
  `| (string & {})`), so `app/src/theme/paletteProp.guard.test.ts` now stands
  in the way: it reads the sources and rejects a dotted path on every
  component that resolves its colour through variants.
- **Ochre is a mark colour, not a text colour.** The eight sites that wanted
  `warning.main` or `success.main` as a text colour were inert for the same
  reason — and would not have been worth it as text either: `#cc7722` reaches
  3.37:1 on white, enough for a dot or a bar, too little for a caption. The
  warning lines stay ink and carry their meaning in words, the success lines
  take `paper.viridianText` (5.85:1), and the penalty bar beside them still
  carries severity as a graphic. The rule is written down in
  `docs/concepts/design-system.md` §2.
- **The status dot in the letter grid carried its state in colour alone.**
  Green against orange at 7 px is the same grey to a deuteranope. „Canonical"
  is now a filled disc and „nur Bbox" a hollow ring of the same size — shape
  carries, colour confirms. The open case in design-system.md §9.4 stays open
  as an author decision: the grid is read daily, and the old two-colour dot
  is one line away.
- **Four controls under the 44 px floor, found by the first admin run:** the
  gallery card's „Öffnen" (64 × 32.5, twenty per page), „Laufform
  überschreiben" in the letter detail (163 × 32.5), „Erneut versuchen" on the
  boot-error screen (125.6 × 36.5, in both shells) and „Seite neu laden" on
  the route-error screen (112 × 36.5). The last two are the same blind spot:
  a route run measures only the states a route reaches by itself, and no
  route reaches its own error screen — where each is the ONLY control.
- **The technical message of an error stood at 13 px**, under the caption
  floor of 14 — both the expandable summary and the raw line beneath it.
- **The prerendered crawler pages declared no icon.** A crawler never
  receives `index.html`, so its only icon candidate was the `/favicon.ico`
  fallback. `prerender.ts` now emits the same three icon links as the SPA
  shell, absolute, on all eleven pages.
- **The Eigenhand gallery's Lupe could not be reached by keyboard.** The opener
  was an `<img onClick>` with no role, no `tabIndex` and no key handling; it
  escaped the ESLint rule only because the JSX element is called `Box`. It is a
  `ButtonBase` with its own name now („S0001 · F01 groß ansehen") that opens on
  Enter — driven and confirmed in the browser. The same for the Auftragskorb
  row, which was a `<p role="link">` with a hand-rolled Enter/Space handler.
- **Touch targets under the 44 px floor in the workbench.** „Buchstabe wählen",
  the ‹ › step and the letter chip in the header, the four `?reiter=` switches
  and the strip zoom group of the Eigenhand page, the ~90 coverage cells, the
  buttons of the basket drawer, the chart toolbar, the actions of every view and
  panel head, and the chips that navigate from a word to its letters and joins
  all grow to the floor — grown, not overlaid, because they stand close
  together. Measured with one instrument over seven admin states (the four
  routes plus the three detail views), on synthetic material: 87 shortfalls
  before, none after, identical at 1440, 1024 and 390 px wide. `type-floor` over
  the same routes goes from four to none.
- **`touch-targets` measured the wrong element on an input field.** MUI renders
  a select as a combobox `div` plus an invisible `<input>` that exists only so
  the control submits with a form; the script measured that 21 px shim instead
  of the 44 px field root. A field is measured at the FIELD now — the same
  thought that already measured a control wrapped in a `<label>` at its label. A
  field root under the floor still fails. The change accounts for exactly two of
  the shortfalls above, which is why the before number was re-taken with the
  corrected script rather than quoted from the old one.
- **„Alle Kombinationen ansehen" no longer drops the letter it was asked
  about.** The button navigated to `/admin/uebergaenge?l=a`, a half-given pair
  was read as no focus at all, and the matrix opened on whatever authored
  letter came first — so the one question the button exists for was answered
  about a different letter. The anchor is the URL's `l=` now, the way back out
  of a join keeps it, and the matrix's own letter bar writes it.
- **Opening a join or a word no longer wipes the rest of the query string.**
  Both views rewrote the whole query on every focus change, which is how an
  overview's filter, sort and page were gone the moment a subject was opened
  and back again. They merge now, exactly as the Buchstaben view already does.
- **A failed override read no longer reports every combination as
  „generiert".** The matrix answered an admin-gated 401 with an empty list of
  stored overrides, which every cell then stated as a fact about the library.
  It stays unknown instead, and the grid says so once above itself.
- **Saving a Bahn keeps the list you came from.** The save re-named the
  specimen in the URL through the clean link builder, which writes `w` and `s`
  and nothing else — so the filter, the status, the tab, the page and the
  scope's `h=` were dropped by the one navigation that had not been converted
  to a merge. „Alle Wortproben" lands on the list as it was left again.
- **„Schlechteste zuerst" now means it, or leaves.** The ranking a score sweep
  pays for survives opening a word and coming back, because the measurements
  live above the overview that is unmounted on the way in. Where there is
  nothing to rank by — after „Neu laden", in a tab that was never swept, on a
  pasted link, after a sweep in which every request failed — the sort leaves
  the URL instead of standing there next to a disabled button and a list in
  the plate's own order.
- **No invented hand id any more.** The Eigenhand page defaulted to
  `` `mn-${styles[1] ?? 'suetterlin'}` `` — one writer's prefix plus a
  position in the styles array, an id no read had ever returned. A script
  without a written hand now says so.
- **„No hand" is no longer said about hands nobody read.** The two reads
  behind the picker are admin-gated and a 401 is not retried, so a silent
  failure used to leave an empty field and „noch keine Hand erfasst" standing
  as claims about data that never arrived. Until they answer, the bar's Hand
  field stays blank; when they fail, the Eigenhand page says why.
- **Opening a letter no longer wipes the rest of the query string.** The
  Buchstaben view rewrote the whole query on every focus change, which is why
  the overview's sort was gone the moment a letter was opened and back again.
  It merges now, and „Alle Buchstaben" returns to the list as it was left.
- **„Ohne Laufform" is read from the stored template rows instead of from a
  failed render.** The card wall discovered a missing running form by drawing
  variant 100 and catching the „not available" answer, which a list without
  images cannot do; the admin context now derives the set of letters that have
  one from the template read it already made — and the Laufform apply re-reads
  it, because a set can go stale where a per-render probe could not.
- **The admin's overlay colours were unreadable twice over.** The pen-path green
  reached only 2.71:1 on the white work surfaces it is drawn on, and over plate
  ink it met the engine's red in a pair no reader with a red-green deficiency can
  separate; a second such pair sat inside the token map, where the aggregate
  sketch drew vermilion against dark green. Both are gone: the traced line is one
  blue on both grounds, and the engine keeps the red and is dashed where it lies
  over a crop. Visibly recoloured: the letter sketches, the lens statistics, the
  letter and word comparisons and the join view — the traced median turns from
  dark green to blue, and on the letter sketches the Laufform reference moves
  from red to Ocker and from a dashed to a dotted stroke, because it has a name
  of its own now (`current`) instead of borrowing the selection colour, and
  because the 4:3 dash is the engine layer's signature. Seven files had the hexes
  hard-wired, including the tracebench figures, which now agree with the admin on
  the engine.
- **The word detail shows a Wortprobe that carries no trace yet.** The detail
  of `/admin/woerter` built its list from the stored `word_instances`, so a
  sample the harvest never traced answered the overview's own deep link into
  it with „keine nachgefahrene Wortprobe" — no crop, no occurrence boxes, no
  way into the editor, in the one place where that tracing is done. The list
  is now built from the plate's word SAMPLES, each paired with its stored
  trace where one exists, and the spine card draws the trace-only parts (pen
  path, Herkunft, fit chips, Abstandsprofil) only where there is a trace
  instead of vanishing with it. A sample from another writer's plate (Abb. 22)
  says so on its own chip and is counted under its own name, never into this
  hand's numbers and never offered the editor — it stands as context, which is
  all it may ever be. An Abb.-20 pair drill of the same two letters stays in
  the Übergänge view unless it already carries a trace.
- **Dropdown options meet the touch floor above the phone breakpoint.** MUI's
  own 48px minimum for a menu option stops at `sm`, which left the admin's
  selects at about 42px on a tablet — under the binding 44px of
  design-system.md §9.3, on the device most likely to be touched. The floor
  now sits in the theme, so every select inherits it.
- **A hand-drawn Streifen-Pfad could be deleted by a follower run.** The write
  path is a FULL replacement, so once the author draws a pen path himself, a
  later `tools.eigenhand.pfad` run took it away in two ways — by answering the
  box with a followed path, and by simply leaving the box out. No hand-drawn
  path exists yet — the rule ships before the first one can be lost, because it
  cannot be retrofitted afterwards. Now a stored box
  whose `verfahren` is `authored` is ground truth: `PUT
  /eigenhand/strips/{hand}/{strip}/{fassung}/pfade` refuses the WHOLE push with
  409 before anything is committed. Whole and not per box, unlike the plate
  twin `PUT /word-instances`, because this answer has no `skipped` channel and
  a silent skip would leave the operator believing the run had been stored as
  followed. Authored over authored passes — that is the author correcting his
  own trace, and it is what keeps a drawing surface possible later.
- **`tools.eigenhand.pfad` merges around a hand-drawn path instead of
  provoking the refusal.** A whole-row re-follow would otherwise fail over the
  one word the author drew himself, so the run keeps that box's stored path and
  drops its own result for it, saying so on the way. `--replace-authored` (the
  query parameter `?replace_authored=true`) is the only way to hand a drawing
  over, and deliberately not a button in the workbench: no browser code sends
  that parameter, so giving up hand work stays an explicit act at the keyboard.
- **The admin detail pages no longer scroll sideways.** The workbench header
  hid its plain-text `h1` with a hand-rolled style object, and inside MUI's
  `sx` a `width: 1` is not one pixel but 100 % of the nearest positioned
  ancestor — which in the admin is the full-width paper ground. Every letter,
  join and word page therefore ran 16 px past the window on desktop and 8 px
  on a phone. It now uses MUI's own `visuallyHidden`, so the heading stays in
  the accessibility tree and the page ends where the viewport does.
- **The browser tab names the workbench subject.** Admin routes kept whatever
  title the last public page had set — a cold load showed the site default —
  so two open tabs were indistinguishable. `AdminLayout` now sets
  `document.title` from a pure `adminTitle(pathname, search)`, reading the
  same subject the view's heading spells out: „Buchstabe n · Werkbank",
  overviews „Buchstaben · Werkbank". Deliberately not through the public
  `usePageMeta`, which would also mint canonical and Open Graph tags for a
  gated route.
- **Two expected 404s left the admin console.** The pair editor asked for one
  override row and the Eigenhand setup panel for one hand's setup, both
  treating the 404 as „none yet" — the normal answer for nearly every pair
  and for a hand before its first session, and a red console line every time.
  Both now pick their row out of the list route the server already offers,
  which costs no extra request and answers 200. Picking from a list made the
  pair variant part of the identity everywhere it was not: the Übergänge
  matrix keyed its badges without it, and because the list arrives ordered by
  variant, a second variant of a pair would have badged the cell whose editor
  opens — and whose geometry the composer renders — from variant 0.
- **Plan claims the Phase 0 reconnaissance proved wrong, corrected after
  checking each against the code.** The 16 px overflow comes from the
  hand-rolled visually-hidden `h1` in `shell/Panel.tsx`, not from a grid
  track; the Korb drawer already groups by status and lacks a way to SELECT
  a group; the Laufform owner stamp lives at
  `templates.trace_meta["laufform"]["hand_id"]`; the `apply-laufform` cases
  live in `tests/test_api_aggregates.py`; grouping the Korb by stage cannot
  work while open rows carry no stage; the overlay green is a contrast bug
  (2.71:1 on white) as well as a colour-vision one, with a second red/green
  pair behind tokens. Also fixed: `vom-scan-zum-schreiben.md` and the plan's
  §4.4 still gave the glyph rebuild a `min_n` of 4 — the route default has
  been 1 since issue #273.
- **Following an own-hand strip skipped words the hand actually writes.** Three
  of seven words on the author's own strips were refused as „unauthored", for
  two reasons that both had nothing to do with his ink. A ligature whose
  canonical template is absent now decays into its letters, exactly as
  `/write/word` and the labs already did — `ch` is authored nowhere by design,
  so every word holding it (`gefährlich`, and the author's own
  `Kurrentschrift`) fell out. And the ductus seed now comes from the source's
  LIVE templates instead of the frozen word-bench fixtures: those carry only
  the 34 glyph keys the 63 bench words need, so `immediately` failed on a `y`
  the hand has had all along. A bench word composes frozen because it is scored
  against a frozen reference; a strip is never scored against it, and only the
  style-level constants (`style_ratio`, `width_resolver`, `constant_nib_units`)
  still come off the manifest. The bench paths read the frozen root unchanged.
- **A width-less arm is drawn as a centerline again, not as ink.** The page
  decides its display from the panel — filled shapes or per-stroke widths mean
  „this draws ink", so the specimen is faded to 45 % and the cartographic casing
  drops away — but the builder emitted a widths array of zeros for an arm that
  had no widths at all. A trace arm would therefore have been judged on a faded
  crop without the halo that makes a dark line legible inside dark ink, which is
  the safeguard `menschliche-bewertung.md` §3.5 exists for. All-zero widths are
  now emitted as none.
- **The Fleckenmaske now catches the printer's real particles.** The first
  real sheet (B0001, scanned at 600 dpi) measured the laser's specks at
  0.25–1.0 mm across, and the detector's ceiling of 0.6 mm — set before a
  real scan existed — left the two largest to the brush. The ceilings are
  now 1.2 mm and 0.6 mm², calibrated between the measured particles and the
  hand's own i-dots (1.0 mm² and up with the M nib), which the size rule
  keeps out before clearance and position are even asked. A smear beyond
  that stays the brush's.
- **Three printer specks could fake the writer's tick.** `read_pen_mark`
  measured plain ink coverage of the verdict box, and three toner dots came to
  more than the 4 % a tick needs — filing a row the author never accepted. The
  reading now drops isolated speck-sized components first and then asks for an
  extent no accumulation of dots can have: a tick is a stroke, a speck is a
  dot.
- **The join dissection replays the trim instead of quietly measuring the
  untrimmed curve.** `pairlab.prodconn` had named this exactly: the trim
  replaces the generator's return value inside `compose_word`, "harmless while
  the switch is off — should it ever become the default, this function has to
  grow the same post-processing or the dissection will quietly measure the
  wrong curve". It now does. The recorder additionally captures
  `_exit_trim_index` for every join the rule is eligible on — with or without
  a cut, because a join production did not trim can become trimmable once the
  letters move — plus `_cut_exit_stub`, which runs only when the curve was
  really replaced and so distinguishes "no cut" from "narrowed away". `replay`
  shifts that stub with its letter and calls the same core functions again, so
  the cut is RE-DECIDED at the fitted placement rather than frozen at the
  composer's. Two limits are named in the docstring: the eligibility guards
  stay production's, like every other recorded flag, and a composition
  recorded under the min-kink narrowing is not silently widened.
- **Words no longer collide when the next one starts with a left-reaching
  capital.** `SPACE_ADV` advanced the cursor — the end of the Endstrich to
  the next letter's entry point — but several Sütterlin capitals carry their
  bow far left of their own origin (K −1.64, C −1.42, F −1.16, G/Q/O/A ≈
  −0.8, I −0.45, X −0.18 x-height), so "Die Federprobe" wrote the F inside
  "Die". The word gap is now measured between INK: the first glyph after a
  space is placed at whichever is further right, the anchor advance or the
  new `WORD_INK_GAP` floor past the previous word's rightmost ink. The floor
  (0.43) sits below every boundary the anchor advance already writes wide
  enough — the tightest is 0.4395 after a final t, the common case 0.4777 —
  so ordinary words stay byte-identical; the mirrored case moves too, where
  a word ending in w or v used to leave its bow inside the next word.
- **`api.routers.eigenhand` was never the most expensive module — that was the
  garbage collector.** The 2026-09-05 note put it at the top of the import graph
  with 64.9 ms of self time, "more than `scipy.ndimage` and scikit-image
  together", and left the cause open. Measured against `gc.disable()`, the module
  costs **15.1 ms** while every neighbour holds its number: two thirds of it is a
  generation-2 collection that falls due inside its body, and `-X importtime`
  bills every pause to whichever import it interrupts. The whole import pays
  71 ms to the collector and half of that lands on this one module, purely
  because it is the fifth router imported and registers 17 routes in a row — a
  throwaway route registered first moves the block elsewhere. What remains is
  0.89 ms per route against `api.routers.templates`' 1.00 ms: the biggest router,
  not the most expensive one. Nothing to defer, nothing changed; the finding is
  its own dated note, including the lesson that a single `-X importtime` self
  time is not a statement about a module until the GC pauses are measured out.
- **The penalty breakdown no longer writes „Deckungslücke" across its own
  bar.** The label column was a hard-coded 78 px — about nine characters of the
  monospace face it is set in — so the longest category name of the Sütterlin
  naturalness metric ran 32 px past its box and painted over the bar it belongs
  to, at every viewport. The column is measured from the labels themselves now
  (`labelColumnChars`, in `ch` because the face is monospace, and over the whole
  category set rather than the rows that happen to clear `PENALTY_EPS`), so the
  bars stay aligned across both cards and a renamed category re-measures itself
  instead of clipping. Pinned by `labelColumn.test.ts`. Only the Sütterlin
  metric reaches this surface at all: the Kurrent metric returns no
  `components`, so its cards carry no per-category breakdown.
- **The Diagnose modal stops scrolling sideways on a phone.** Its
  processing-stage columns were sized from `window.innerWidth − 64`, which is
  the page's gutter and not the modal's: the paper is a further 32 px narrower
  and pads another 32 px inside, so at 390 px every column stood 47 px wider
  than the box holding it, the dialog scrolled horizontally and the crop was cut
  off at the right edge. `useColumnWidth` now measures the container it is
  handed instead of the window — through a `ResizeObserver`, so a breakpoint
  change or the modal's own scrollbar re-measures too — and the dialog goes
  full-screen below `md` like the setup wizard, which buys back the 64 px of
  margin. Desktop is unchanged (420 px columns at 1440 px). The two score cards
  were already stacking at that width; they were not the cause.
- **The Worker deploy recipe was missing the one part that makes it work.**
  `infra/cloudflare/README.md`'s scripted `PUT` sent the module without
  `filename=worker.js`, so Cloudflare matched the `main_module` name against
  curl's local path instead and answered `No such module: worker.js`
  (measured live). The multipart part now carries the filename, with the
  reason beside it.
- **The replay button no longer stands in the writing.** The ↺ hangs inside
  the ink box, so wherever that box hugged the writing it sat on the last
  letters: in the quiz it was inside a 62.5 px letter box and read like a
  part of the form, on the very page that asks the reader to tell forms
  apart. Both written surfaces now reserve ground for it — a gutter beside
  the ink where the white frame is wider than the writing (it is, on every
  surface that shows the button), a strip under the line where it is not.
- **The written box is measured, not assumed.** `WrittenWord` and
  `WrittenGlyph` sized their box from the caller's `maxWidth` constant while
  the browser squeezed the ink into the real frame, which left a 22 px line
  of writing inside a box three times as tall. The frame's width is now
  measured (`useAvailableWidth`) and caps the caller's constant, so the box
  is the writing's own size.
- **The Diagnose modal confirms „Neu ableiten & speichern" again.** The success
  note was never on screen for a single frame: `apply()` raises the flag and
  then bumps `cropCacheBust`, and the render-phase reset that clears the view's
  transient state hung off a key carrying exactly that counter — so the one
  acknowledgement of a WRITE to the shared production database was wiped in the
  very pass that apply's own refetch triggered. The note is now adjusted on the
  selection (source + glyph), the only change that can make it stale, and a
  second attempt clears it up front so a failing re-run cannot report success
  and failure side by side. Website audit finding A39.
- **The Lotse route's "unexplained jump" was a transcription, not a
  measurement.** The route page carried `0.0585 → 0.0545` as an open
  question since `aug26`. The `aug20` artifacts still exist: no Lotse report
  of that round measures 0.0545, and the value is the dev-19 rank-9 word
  (`laden`) where the median is rank 10 (`will`, 0.058522). The only word
  that could have moved the median is provably unchanged between the two
  dates, so the jump never happened. Resolved on the route page and in the
  journal; the dated entry itself stays as written, only its reading
  changes.
- **The standing dev-19 numbers are marked as pre-`sep01`.** Scoring the
  untouched `aug20` candidate bytes against today's fixture root reproduces
  15 of 19 words to the last digit and moves four — the `sep01` word-rectangle
  repair showing through, because an old candidate carries its own
  registration and no longer shares a frame with a repaired reference. The
  route page now says so, and quotes the freshly measured Lotse figures for
  the current root.
- **Two word rounds no longer share one resume namespace.** The rounds over one
  fixture set draw the same words in the same order under the same display ids,
  so a browser key built from the ids alone was shared: the second round would
  have opened on the first one's verdicts, silently, part-answered. Each round
  now carries its own key, derived from its identity — mode, number, seed and
  the arms it drew — and the page says which round it is above the question.
  That is the resume half of the defect `menschliche-bewertung.md` §3.6b was
  written for: what could not be settled about the LF11 round afterwards was
  not only what the page had drawn but which page the judge had in front of him.
- **Correcting a bullet in `[Unreleased]` no longer reads as adding one.**
  The fragment gate compared bullet SETS, so re-wording an entry the base
  already carried was indistinguishable from writing a new one and got the
  same refusal — "gained a bullet, it belongs in a fragment" — for a change
  that added nothing. A bullet is now identified by its bold title
  (`tools/changelog`, `bullet_title`), collapsed over the line breaks so a
  correction may reflow the very line the title runs over, and counted rather
  than set-differenced so a second copy of a title cannot slip in behind the
  first: a title the base lacks is an ADDED bullet and is still refused, a
  title it has is a CHANGED one and passes. The same title makes the
  unterminated `- **…`
  detectable at all, so the check the sibling repo already had comes along.

### Security

- **git ignores the files a Laufform harvest writes.** `tools.laufform.harvest`
  writes its drafts, occurrences and word records into the directory it was
  started from, usually the repo root, and no ignore rule covered them. They are
  learned geometry, reserved outside the MIT grant, so one `git add -A` could
  have published them; none ever was. `.gitignore` now names `laufform_*.json`
  and `laufform_*.csv`, and `.gcloudignore` and `.dockerignore` do too, because a
  manual `gcloud builds submit` does not read `.gitignore`. A new test,
  `tests/test_tool_output_paths.py`, fails when a tool spells out a default path
  that git would offer for a commit.
- **The dev server answers only on the machine it runs on.** `npm run dev` and
  `npm run preview` listened on every network interface, and a dev bundle
  carries `VITE_ADMIN_TOKEN`: any device that reached the machine could read
  the admin token from it. `npm run dev -- --host` exposes a single run to the
  network on purpose.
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
- **Eight dependency bumps that Dependabot left behind, landed in one lock
  refresh.** aiohttp 3.14.5 (with yarl 1.25.1), certifi 2026.11.20,
  dnspython 2.9.2, Mako 1.4.3, multidict 6.9.1 and pyasn1 0.6.5 in `uv.lock`;
  cross-spawn 7.1.2 and undici 8.14.1 in `app/package-lock.json`. Their
  Dependabot PRs had gone red on the since-retired Stand-block date check and
  did not answer a rebase request; multidict stays on 6.x, the version its
  PR asked for, rather than the 7.x major the resolver would pick.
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
- **A git worktree no longer reads the main checkout's `.env`.** The API, the
  Alembic environment and four tools (`tools.dbsnapshot`, `tools.eigenhand` and
  both `export_fixtures`) called `load_dotenv()` without a path, which walks up
  the directory tree from the calling file. In a worktree nested in the main
  checkout without a `.env` of its own, that walk reached the main checkout's
  file and loaded its `DATABASE_URL` — the shared production database — and the
  real `ADMIN_TOKEN` into a local server, a migration or a fixture export that
  never asked for them. Every reader now names `<checkout root>/.env`, and
  `core/config.py`'s `env_file` points at that same file instead of one relative
  to the working directory. A missing file is still skipped, so Cloud Run and CI
  are unchanged, and an exported variable still wins over the file. **Working
  in a worktree against the shared database on purpose now needs an explicit
  `export DATABASE_URL=…`** — and `ADMIN_TOKEN` / `KURRENTSCHRIFT_ARCHIVE` for
  the snapshot and own-hand tools — or the main checkout. The new
  `tests/test_dotenv_path.py` scans every tree a process starts from for a
  reader that could reach another `.env`, and imports `api.main` from a
  worktree-shaped copy below a decoy `.env` to prove it ends up with no
  database. The same fix as anyplot#12105, which closed this trap after two
  delegated sessions there reached production through it.
- **The verify skills no longer answer a stale schema with a migration.**
  `/verify-api` and `/verify-frontend` said „if the schema is stale: `uv run
  alembic upgrade head`", behind a preflight that passed exactly when the
  target WAS the shared database — DDL from a branch's unreviewed revision,
  run against production. A stale schema now means the branch carries a
  revision the deploy job has not run: do not migrate. Reads run against the
  deployed schema, a flow that needs the new one runs on the throwaway stack
  (`/verify-frontend` §1b), and the shared database gets DDL only from the
  `kurrentschrift-migrate` job; the `/verify-api` preflight now reads
  `user=kurrentschrift db=kurrentschrift` as a stop for any DDL.
  `tests/test_agent_instructions.py` pins that no agent file outside
  `/verify-migrations` and the throwaway recipe pairs a stale schema with
  `alembic upgrade head`.
- **The Content-Security-Policy is enforcing.** The header is
  `Content-Security-Policy` instead of `Content-Security-Policy-Report-Only`;
  the directive string is byte-identical, `report-uri` included, so a source
  that is actually blocked still reports and `api/routers/csp.py` keeps
  logging the `disposition` that separates an enforced block from a watched
  one. The switch is five days earlier than the week the file planned, and it
  rests on what the report channel said rather than on confidence: Report-Only
  since 2026-09-02, about 30 hours of it on the nonce path, produced no report
  from the site's own code — only the deliberate probe, and once two reports from a
  single client whose injected Cloudflare JavaScript Detections script had not
  been stamped, where every fetch since shows all five script tags including
  Cloudflare's carrying the header's nonce. Under enforcement such a client
  simply does not run Cloudflare's bot script, and the page is unaffected. What
  a report channel cannot see was read out of the code instead: no Workers, no
  WebAssembly, no `eval` and no `new Function`, and `createObjectURL` only for
  downloads and images, which `blob:` in `img-src` already allows. The sister
  site has run the same policy enforcing since 2026-09-04 without a report of
  its own.
- **The rollback is written down where the switch is.** `app/security-headers.conf`
  now carries both halves: rename the header back and deploy, or — faster than
  a build — put the traffic back on the previous Cloud Run revision with
  `gcloud run services update-traffic`. `tests/test_csp_policy.py` gained the
  check that pins which of the two names the repository is shipping, so the
  file can never quietly disagree with what the edge serves.
- **The site container has an origin gate too, and it ships switched off.**
  `api/origin_gate.py` closed the API service's direct `*.run.app` door and
  named the app service's as the one it could not close from its own side:
  `kurrentschrift-app` stands with `ingress=all`, serves the whole site from
  its raw Cloud Run URL with no bot challenge, no WAF and no rate limit, and
  relays any crawler user agent through `@seo_proxy` to
  `api.kurrentschrift.ink` — where the edge stamps the API's secret
  legitimately, so the API gate cannot tell. `app/origin-gate.conf.template`
  is the nginx half of the same mechanism: same secret, same five verdicts
  (`off` · `off-seen` · `ok` · `missing` · `mismatch`), rendered at container
  start by the base image's own `20-envsubst-on-templates.sh`. Nothing is
  armed by merging it — the image defaults `ORIGIN_GATE=off`, the service
  declares no environment variables, and `/_health` already reports
  `X-Origin-Gate`, so every route into the container can be measured before
  anything is switched on. The runbook is `infra/cloudflare/README.md`
  § "The site's own origin".
- **Both callers that legitimately skip the edge now stamp their own header.**
  The pre-traffic smoke in `app/cloudbuild.yaml` reads `ORIGIN_SECRET` from
  Secret Manager inside the step (not through `availableSecrets`, which
  resolves at build start and would fail every build until the secret exists)
  and asks `/_health` for the verdict before any content probe, so a
  wired-up-wrong secret is reported as itself rather than as a mystifying 403
  on the home page. `.github/workflows/bot-serving-check.yml` sends the header
  from the `ORIGIN_SECRET` repository secret on all 32 probes and reads
  `/_health` first: `missing` and `mismatch` are hard failures with a message
  naming the secret, because an armed gate plus a missing secret would
  otherwise open an incident saying every crawler page is broken.
- **`script-src` trades its two sha256 hashes for a per-request nonce.** nginx
  mints one from `$request_id` — 16 random bytes as 32 hex digits — sends it in
  the policy and stamps the same value onto every `<script>` tag of the shell
  with `sub_filter`, at server level so both routes to the shell carry it. The
  reason is a script this repository does not write: Cloudflare JavaScript
  Detections injects one into every HTML response at the edge, and its body
  carries a per-response ray id, so no hash can ever cover it — while a
  Free-plan zone with Bot Fight Mode on cannot turn the injection off. A nonce
  can cover it, because Cloudflare reads the response header and stamps its own
  script with what it finds; verified live on the sister site first, including
  the two scripts Cloudflare creates inside its hidden iframe. **The policy
  ships `Report-Only`** so that the report channel can measure whether the edge
  honours the nonce here before anything is blocked on it.
- **The report week can now name the script it is reporting.** `script-src`
  asks for `'report-sample'` and `POST /csp-report` logs the sample beside the
  rest, through the same sanitiser and deliberately outside the dedupe key.
  Without it a browser sends an empty sample — measured on the live site — and
  a nonce policy collapses every inline violation onto one
  directive/blocked/document row, so the log could only say "an inline script
  was reported", which is not an answer to the question the week exists to ask.

## [0.28.0] — 2026-09-04 — The Schreibtafel in detail, the site hardened on every route, the smooth running forms adopted

### Added

- **The privacy section says what permits the processing, and what a visitor
  may do about it.** It listed purposes, retention and recipients but never the
  ground for any of it, and neither the right to object nor the right to
  complain appeared at all. Six short paragraphs now cover it: who is
  responsible, what the server records and why — including the per-address
  request counting and the security reports the browser sends — the count
  without cookies, where it runs, the legitimate interest that permits it under
  the Swiss data protection act and, for visitors from the EU, the GDPR, and
  the rights with the supervisory authority named (#507).
- **The Schriftkunde explains why „wenn" reads as „weu".** The doubling stroke
  over n and the bow over u are both marks above the letter, which is exactly
  where a first-time reader slips — the author hit it in his own reading. The
  Reduplikationsstrich entry now names the collision and the shape that
  resolves it: the doubling stroke is straight, the u-bow is curved. Both
  halves are documented in `docs/schriftkunde/` (#511).
- **The 2026-09-02 audit now says what became of it.** The synthesis grew one
  appended section, `Erledigungsstand (2026-09-03)`: a row per finding, per
  track and per author question, each carrying either the PR and date that
  settle it or the decision still outstanding. The report above and below it is
  untouched — it is a Befund-Journal, a dated snapshot
  that is never rewritten, so the state belongs beside it rather than inside
  its findings. The raw-findings document points at that section from its head
  (#509).
- **`npm run touch-targets` measures the touch rule instead of asserting it.**
  It sweeps every interactive element on every public route — 217 of them — and
  skips exactly the rule's one exception, recognised the way §9.2 marks it on the
  page: an underlined `<a>` is running-prose text, while chrome that only looks
  like a link sets `textDecoration: none` and is measured like everything else.
  For each axis where a control is drawn under 44px it asks
  `document.elementFromPoint` at the edge of the 44px square and requires the
  control itself to answer. That catches the way this rule breaks silently — an
  `overflow: hidden` clips the `hitArea()` pseudo-element, the drawing is
  unchanged and the target shrinks back unnoticed — which a computed-size check
  would sail past. Verified against a deliberately broken control: removing
  `hitArea()` from the replay button is reported, and only that one (#504).
- **A test now guards the public history against reserved-data leaks.**
  `tests/test_reserved_history.py` walks every blob ever committed outside
  the code trees and fails on any that carries a render payload — a payload
  key AND a long run of numbers, so prose or a generator script that merely
  names a field does not fire. Known blobs are pinned by content hash, never
  by path: a path exemption would wave through a NEW dump written to the same
  place, which is the mistake being guarded against. `data/` is scanned like
  anything else — it holds data by definition and is the likeliest home for
  such a file. It covers every reserved wire shape, not just templates:
  occurrences (`anchors`, `half_widths`, `strokes`) and aggregates
  (`cluster_center`, `offset_center`) too, plus the render geometry
  (`silhouette_px`, `outline_polygon`, `fitted_outline_px`), the pair
  overrides (`connector`, which `PairInstanceItem` carries as well) and the
  bbox authoring data (`points`, `slant_xs`) — the list was walked field by
  field against `api/schemas.py` rather than grown one review at a time. It looks for the
  numbers next to the key rather than anywhere in the blob, with a minimum
  count PER key, because the schemas differ: four anchor points is eight
  coordinates, while a word occurrence is schema-valid at a single two-point
  stroke — four numbers. No global floor covers both. Only a missing `git` or a
  shallow clone lets it skip; an error from `rev-list` or `cat-file` fails it,
  because a guard that skips on its own errors keeps CI green without ever
  looking. Two batched `cat-file` calls put the whole sweep at about three
  seconds (#500).
- **A „So geht es“ three-step on the landing, between the hero and the three
  scripts.** The page answered what this is in ten seconds but never where to
  start: five tool cards of equal rank and no path through them. The step
  carries one sentence and one link per area, in the order the top nav names
  them — Nachschlagen, Lesen, Schreiben — and points at each area's entry
  rather than repeating the inventory the cards below already hold. Built from
  the existing `PaperCardLink`, so the focus ring, the link colour and the
  touch target come from the theme instead of a new component (#503).
- **`POST /csp-report` — where the report-only week's findings land.** It
  counts and logs; it writes nothing, touches no table and returns no body. It
  understands both wire formats — `report-uri` posts one object, the Reporting
  API posts an array with camelCase fields — although only the first is
  declared: a browser walk measured that adding `report-to` makes Chromium
  ignore `report-uri` and then deliver nothing at all (200 s, no request), while
  without it the same violation arrived in under a second. A channel that
  silences the working one without replacing it is worse than no channel, so
  `report-to` waits until a report is seen arriving through it over HTTPS. One
  log line per *distinct* violation and one per hundredth repeat — a violation
  that fires ten thousand times is a different finding from one that fires
  twice, and the running count is where that shows. Every logged value is
  sanitised (the fields are attacker-controlled, so a newline would otherwise
  forge log entries), the body is capped at 64 KB and the memo is bounded. It
  is the one public write operation of this API, so it is named and argued in
  `tests/test_api_public_surface.py::PUBLIC_WRITES` rather than simply added
  (#497).
- **The Cloudflare Worker in front of the admin route is in the repo.** The
  apex `kurrentschrift.ink/api/*` reaches the API through a Worker
  (`kurrentschrift-api-proxy`) that existed only in the Cloudflare dashboard:
  nothing in the repo said it was there, what it did, or that the whole admin
  UI depends on it. `infra/cloudflare/kurrentschrift-api-proxy.js` is now its
  source — a mirror of the deployed bytes, so a `diff` against the running
  script stays meaningful — beside a README with the route, the `secret_text`
  binding, `compatibility_date`, both deploy paths (dashboard and the multipart
  script `PUT`) and the `off`/`off-seen`/`ok` measurement that verifies a path
  before the origin gate is armed (#495).
- **IndexNow: every deploy tells Bing, Yandex, Seznam, Naver and Yep which
  pages changed.** Bing Webmaster Tools' first recommendation for the site. A
  public key file (`app/public/kurrentschrift-indexnow-….txt`, served by nginx
  like the other machine files) proves control of the host, and the new
  `.github/workflows/indexnow-submit.yml` POSTs the ten sitemap URLs to
  `api.indexnow.org` on every push to `main` that touches `app/**` — the same
  paths that trigger the Cloud Build deploy — or on demand. Ten pages make the
  whole sitemap the natural unit; a diff-to-route mapping would be more code
  than the site has routes. Google does not take part and keeps reading the
  sitemap; the protocol is free (#491).
- **An index over the campaign journal.** `qualitaetsmetrik.md` §14 opens
  with two tables: one row per dated entry (date, route, arm, type and
  verdict, linked to the section) and the headline ledger the running text
  never got — every wordbench headline since `aug14` with the fixture root
  it was measured on. 80 entries and ~47,000 words were previously
  navigable only by reading them. The journal runs from `## 14.` to the end
  of the file, because a round appends its section there and that lands
  after the §15 heading, as LF11, J4 and J4b did (#489).
- **`tools/docs_register`, the gate that keeps the registers current.**
  `uv run python -m tools.docs_register check` requires a register row for
  every §14 entry, a number the journal already carries behind every ledger
  row, and a process-page ledger row for every duel-route entry; the CI job
  „Docs-Register" runs it beside the changelog gate. Three "same PR" duties
  written only in prose had decayed at once — a duty without a gate decays
  exactly that way (#489).
- **`tintenfolger.md` §7.11 „Offene Arme".** The next steps a closed round
  named used to live only in the running text of the entry that named them;
  they are now collected as a table, split into what a session can measure
  and what only the author can do. No numbers — those stay in §14 (#489).
- **The exit-side collinearity rule, opt-in and measured — and rejected.**
  `compose_word(exit_trim=True)` cuts a sawtooth exit's chart stub back to the
  point where the straight to the unchanged coupling point continues the
  letter's own direction, centerline and silhouette both, and draws the join as
  that straight — the A-side mirror of `entry_trim`, the class rule the audit
  of 2026-09-02 asked for. The autopsy behind it is sharper than the finding
  was: the chart stub ends in a finishing flick (`e` turns from 45° to 9° over
  its last 0.05 xh, `i` turns downward), while the composer reads its departure
  over 0.12 xh and aims the connector there. The cut walks back no further than
  the foot turn, so the letter body is never touched, and it happens after the
  next glyph has been placed, so the placement stays byte-identical — the
  experimental control the pre-registration demanded. It does what it promised:
  the class seam angle goes from +12.52° to −1.39°, joins kinking past 10° from
  103 to 15, `bench_loss` 0.109255 → 0.108720, pairs untouched. It is still not
  adopted: `dconn` against the hand's dissected joins falls in only 20% of them
  (51% once the length artifact is taken out, still short of the 60% gate), so
  the switch defaults to off, the golden fixture is untouched, and the numbers,
  the post-hoc narrow-class arm and four named rescue paths are recorded in
  `qualitaetsmetrik.md` §14 „Übergänge J4/J4b" (#488).
- **`--exit-trim` on the word bench**, with `--exit-trim-min-kink` to narrow the
  rule to the joins that actually kink. A candidate arm's own measurement, never
  the headline — the same discipline `--overrides` and `--laufform` carry, and
  the run says so in its header (#488).
- **A sensor for the wobble no ruler was looking at.** `zigzag_rate` in
  `core/laufform.py` counts how often a rendered Laufform row reverses its
  curvature per x-height, and the Laufform inventory prints it beside every
  row's own chart form. The stored running forms reverse 6.9 times per
  x-height against the chart's 0.2, which is visible in every bound word —
  and it stayed invisible to every green number because the word bench and
  the ink follower both resample it away before they score. A defect no
  instrument can see is a defect nobody can fix, so the instrument came
  first (#486).
- **A median that cannot carry that wobble.** `spline_basis_median` in
  `core/aggregate.py` projects each occurrence onto a clamped cubic B-spline
  over the chart row's own arc length — the chart's corners entering as
  knots so a corner stays a corner — takes the median over the control
  points, and evaluates back onto the original anchors. The per-anchor
  median it stands beside medians all 120 anchors independently, so nothing
  couples a neighbour and the estimator's own noise reaches the page.
  `tools/laufform/smoothrow.py` builds candidate maps from it without
  touching the database (#486).
- **The form distance of a Laufform row (LF10) — pre-registered, measured,
  not adopted.** `core.laufform.form_distance` measures how far a running-form
  row leaves its chart's path: per anchor the distance to the other side's
  rendered centerline of the same stroke, in chart nib radii, in both
  directions; the pre-registered gate quantity is the worse directional p90,
  because the defects it was built for (a flat segment instead of the v's
  diagonal, the E's cross stroke sitting sideways, the P's bow beside the
  chart) are local while the hand's legitimate deviation is global and
  smooth. The inventory (`tools/laufform/inventory.py`) gains the columns
  `form`/`f-med`/`f-max`, a data-derived τ_form with the pre-registered
  sensitivity variants in its footer, black markers in `--png` for the anchors
  at or above the row's own p90 (on the side the worse direction measures
  from), and `--laufform FILE` to measure
  candidate rows (harvest drafts, row backups) over the root's charts without
  any DB write. Measured on the 2026-09-01 export: τ_form 1.40 (the w), the
  stored reference row P sits at 1.01 — the pre-registered kill fired, so no
  write path reads the quantity and no row was touched; the entry, the
  autopsy and the rescue paths are in `qualitaetsmetrik.md` §14 („Laufform
  LF10") and `tintenfolger.md` §7.9 (#474).
- **`hitArea()` — an invisible 44px touch target that leaves the optics
  alone.** The replay ↻ over the ink, the Kurrent-i of `InfoHint`, the quiet
  „beenden" and the Federprobe chips are deliberately small marks; making them
  physically bigger would shout where the design whispers. A centred `::after`
  of `max(100%, 44px)` gives the thumb what it needs instead
  (`app/src/styles/hitArea.ts`); toggle groups grow to 44px below `sm` via the
  theme. design-system.md §9.3 carries the rule — marked as a proposal until the
  author adopts the 44px floor, since WCAG itself is already met (#485).
- **`app/scripts/type-floor.mjs` — the standing grid under the type floor.** It
  walks every public route in a real browser, reads the computed font size of
  every element rendering text of its own and fails under 14px. No new
  dependency: it drives Chrome over the DevTools protocol using Node 22's
  built-in WebSocket. `npm run type-floor`; against the live site it reports the
  17 places above, against this branch none (#485).
- **A back-to-top button on the three long content pages.** /schriftkunde is
  about twenty phone screens tall and its only inner navigation is the jump list
  at the very top, unreachable after the first screen. The button appears after
  two screens of scrolling, is 44×44, and jumps rather than glides under
  `prefers-reduced-motion` (#485).
- **The page gutter now includes the safe area.** `index.html` opts into
  `viewport-fit=cover`, so on a notched phone in landscape the first ~47px of
  each edge sat under the cutout while nothing in the app compensated.
  `PageContainer` and `PublicFooter` state their padding as
  `max(designed, env(safe-area-inset-*))`, which keeps the designed gutter
  everywhere and yields only where the device asks for more (#485).
- **A word mode for the human judgement pass, on the authenticity question.**
  `tools/humanbench/build.py --word-arms BASE CANDIDATE` builds a round that
  shows one whole specimen word from a frozen word-bench fixture root with two
  compositions drawn over it as INK — filled silhouettes for the letter
  bodies, capsules of their own width for the generated connectors — and
  `page.py --question authentic` asks „Welche Zeile sieht echter geschrieben
  aus?“ instead of the accuracy question. It is the only instrument in the
  project that can see the three defects every frozen ruler resamples away or
  never measured: the anchor-median zigzag of a Laufform row, the too-thin
  stroke, and the kink at a connector's seam. Until it existed, every
  improvement to the ductus was unprovable and every adoption a matter of
  taste (`docs/reference/menschliche-bewertung.md` §8a).
- **A pre-registered decision for paired rounds, written before the first one
  was run.** `analyse.py` gained the five-step paired plan — side reliability
  from the mirrored repeats, side balance, the verdict, the per-class split,
  drift — and adopts a candidate only at ≥ 60 % of the decided screens with
  ≤ 25 % „kein Unterschied", and only when the repeats show the judge was not
  answering by position. Both denominators are printed, because the two
  conditions ask different questions and putting the ties in both would count
  the same fact twice.
- **`tools/humanbench/wordarm.py`, the reference producer of the arm files.**
  It composes one arm from the frozen fixtures by importing the word bench's
  own composition and placement, so a human verdict and the automatic ruler
  can never be about different pixels; `--laufform` feeds a candidate running
  form, `--nib` a different pen, `--registration-from` pins the placement so a
  systematically shifted arm cannot become a tell. The builder composes
  nothing itself — an instrument that computed its own candidate could drift
  away from the ruler that has to confirm it — and it refuses two arms that
  were not composed against the same fixture root, style or export: those
  carry different crops, slots and registrations, and the round would still
  build a clean-looking verdict over two measurements that were never the same
  one.
- **A rootless path for the migrations gate, verified end to end.**
  `/verify-migrations` now leads with the `pgserver` wheel (no Docker, no
  root), gains the `.env` trap as §0 — `alembic/env.py` calls `load_dotenv()`,
  so an un-exported `DATABASE_URL` silently aims at production — a single-head
  check as the fourth check, and the snapshot precondition before any
  DROP/rewrite revision (#484).
- **Four new skills for procedures that had none.** `/verify-trace` turns the
  five-step Tintenfolger measurement liturgy into a checklist with the BLAS
  pinning in the command line rather than in prose, and the "base and arm are
  the same stack but one knob" rule as an abort condition — the failure that
  produced two wrong measurements in two days. `/dbsnapshot` carries the
  create-only archive rules and the correct entry point. `/release` covers the
  fold, the tag on the merge commit and the condensed-notes rule.
  `/dependabot` covers the weekly batch and the `update-branch` trap (#484).
- **`tests/test_agent_instructions.py` pins the agent guides against drift.**
  136 backticked paths must resolve, 48 `§N` references must hit a real
  heading (a range like `§3–§6` asserts every section in it), and 22 rules
  must be present in BOTH `CLAUDE.md` and
  `copilot-instructions.md` — the two files claim to stay in sync, and until
  now nothing checked it (#484).
- **Explanatory paragraphs on /quiz and /federprobe, and a guard that keeps
  the sitemap honest.** The two tool pages carried 111 and 129 words of main
  content; they now open like the hubs do, in the SPA and in the prerender.
  Each `<lastmod>` is a page's visible „Stand“ line, so `npm run prerender`
  runs `scripts/check-sitemap-lastmod.mjs`, which holds every date against
  the git history of the files that page renders (`PageSpec.sources`) and
  steps aside on a shallow clone (#483).
- **A glossary section for the public product names.** Schreibtafel,
  Lesetafel and Grundtafel meant three different things with no entry
  anywhere, and „Tafel · Chart“ is a fourth; §7 names them, with Federprobe,
  Lese-Quiz, Lesart prüfen, Übungsblatt and the „Zug um Zug“ motif — which is
  a promise, not decoration: what it labels must be a real composition, never
  the fallback font (#483).
- **The word bench now states which base it measured.** Every run prints two
  header lines per fixture root — `root: <name> exported_at=…` and
  `digest=<12 hex>` — from a new `root_digest()`: SHA-256 over the sorted list
  of (relative path, size, SHA-256 of the bytes) of every file under the root.
  The roots are gitignored, so a re-export used to leave no trace at all; the
  audit of 2026-09-02 found a headline pair whose base nobody could
  reconstruct. `--expect-root <prefix>[,…]` turns the expected base into a
  precondition and aborts before composing anything, and the manifest's
  `page_sha256` is now re-checked by the measuring run instead of only by the
  rebuild path. The frozen Sütterlin roots as of this change are
  `suetterlin-1922` `219182189b93` and `suetterlin-1922-pairs` `9f94ba7523f5`,
  both `exported_at=2026-08-14T06:02:45+00:00` (#478).
- **`seam_deg`: the kink where a connector meets its letters is now a number.**
  A report-only column per join — `dep` how far the generated connector leaves
  the letter's own last direction, `arr` how far the next letter starts off the
  connector's arrival — read over 0.05 xh of arc, deliberately smaller than the
  0.12 xh window the composer aligns its tangents on, since measuring the
  residual kink on the construction's own window would return zero by
  definition. On the frozen 1922 word plate the composer departs +11.87°
  (|Δ| 13.10) and arrives −3.26° (|Δ| 11.18) over 206 of 214 joins; connectors
  carrying a capital's prefixed ornament retrace are excluded and counted,
  genuine ſ/w/r/v reversals are kept. Both headlines stay byte-identical across
  the introduction (`bench_loss` 0.108091, `pair_loss` 0.148489), as the report
  column rule requires (#478).
- **CI builds the shipped API image and smokes it before the merge.** A fifth,
  parallel `image` job builds `api/Dockerfile` without pushing (GHA-cached) and
  runs a container smoke that needs no database: `/health` answers, the OpenAPI
  `info.version` must equal the `pyproject.toml` version — the exact assert
  that would have caught the missing `pyproject.toml` COPY of #473, which a
  reviewer found and no gate did — and the files the runtime stage is expected
  to serve or run must be present, pinning the COPY list against a future stage
  rebuild. hadolint runs over both Dockerfiles at threshold `warning` with the
  four current findings named and excepted, so a new warning blocks while the
  deliberate ones do not.
- **The app deploy runs the candidate chain the API already ran.**
  `app/cloudbuild.yaml` deploys with `--no-traffic --tag=candidate
  --revision-suffix=b$BUILD_ID`, smokes the candidate URL (a human UA gets the
  SPA shell, Googlebot gets the prerender marker through `@seo_proxy`,
  `/robots.txt` still carries the Bytespider rule, `/llms.txt` declares a utf-8
  charset) and only then shifts traffic. That service carries the whole crawler
  path in `app/nginx.conf` — the file whose breakage served every bot an HTTP
  502 for four weeks in the sister project — and went live unchecked until now.
- **A code of conduct and a pull-request template.** Contributor Covenant 2.1
  with the same contact address as `SECURITY.md`, and a template naming this
  repo's three actual PR duties: a fragment under `changelog.d/`, a glossary
  entry for a new Fachbegriff, and the matching `/verify-*` skill.
- **The full audit of 2026-09-01/02 is on record.** Twenty independent
  auditors swept repo, docs, skills, API, core, tools, frontend, content,
  live site, written output, CI, security and the task backlog. The synthesis
  over their reports is the synthesising auditor's proposal rather than a
  decision: what the author settles arrives later, each in its own PR. Both
  documents are Befund-Journale, dated snapshots that are never continued —
  the raw reports and the synthesis (39 ranked findings, 14 parallel tracks,
  11 questions for the author) now live under `docs/notes/` instead of an
  untracked working copy that the next `git clean` would take with it (#475).
- **`tools/wordbench/repair_boxes.py`, the repair as a repeatable
  measurement.** It re-measures on the raw binarised plate and lifts only
  the edges whose clearance fell below the plate's standard — 169 of the
  202 specimens sit at exactly that 3 px and are left byte for byte alone,
  because every rect it touches is a fixture and a stored trace
  registration that has to move with it. What counts as the word's own ink
  is decided by the line's own lineature rather than a pixel count:
  components outside ±1.35 x-heights belong to the neighbouring line,
  punctuation hangs entirely below the Mittellinie and is never pulled in
  (every right-edge candidate of the first pass was a comma), pale
  bleed-through fails a darkness comparison against the word's own stroke.
  An edge that would grow by more than two x-heights is reported instead of
  applied, as a backstop behind those rules rather than a rule of its own:
  at one x-height it refused `regieren`, whose last letter really is cut.
- **`tools/wordbench/shift_registrations.py` for the other half.** A stored
  trace registers in crop-local pixels, so a moved rect origin leaves it
  beside its own ink — vertically that shows as „Rahmen veraltet", and
  horizontally nothing catches it at all. The correction is exactly that
  origin shift, no re-tracing. Which crop a row currently counts from is
  recorded rather than guessed: a shifted row carries its origin as
  `measurements.rect_origin`, and a row without that stamp belongs to the
  `--baseline` sidecar. That makes the run exact and repeatable on both
  axes; a `baseline_row` comparison alone cannot see a repair that moved
  only `x0`, and two of the real ones are exactly that. It writes to the
  shared database, so it is dry-run by default (#471).
- **A tracing-status filter over the admin word specimens.** The Wörter
  overview gets a status select beside the search field — Alle · Offen ·
  Nachgefahren · Unvollständig — so "what is still to trace?" is a choice
  rather than a scroll through the whole list hunting for a missing chip.
  A specimen counts as done only on a stored hand-drawn trace: an automatic
  fit is what the manual pass exists to replace, so it stays open.
- **`incomplete` specimens in the words.json sidecar.** Some word specimens
  can never be traced by hand because their own ink is clipped — a cut-off
  i-dot, a last letter running off the plate rect. Flagging the entry
  (`"incomplete": true`, the reason in its `note`) takes it out of the open
  work list and out of the tracing tally's denominator, where it would
  otherwise sit forever as an unreachable "still open", and shows it as a
  chip on the card and in the word detail. It stays a specimen: the intact
  part is still measurable. The flag is data rather than a click because
  the rect corners are frozen bench fixtures — re-cutting a clipped
  specimen larger would re-baseline the word bench. `/word-samples` now
  carries `incomplete` and `note` (#470).
- **`tools/ogcard` rebuilds that card on command.** A card bound to a template
  instead of a font has to be re-buildable when the template is re-traced, so the
  composition is a tool rather than a one-off image:
  `uv run python -m tools.ogcard`. One public GET, no database, no admin token;
  it renders with the headless Chromium Playwright already installs for
  `/verify-frontend` and checks the result before writing (right size, paper in
  all four corners — the silent failure when a browser sizes the window instead
  of the viewport). The composed geometry is fetched and never committed; only
  the published raster lands in the repo.
- **`St` joins the closed ligature set as its one cased member.** The 1922
  plate writes capital S into t without a lift (Korb #9), unlike `Sc` and
  friends, which correctly restart at the baseline. Both shaping twins now
  fold exactly `S`+`t` into the new `St` glyph key (`STEIN`/`sT` never
  fold, a Fuge blocks the cluster), the decompose fallback keeps the
  capital S so words render exactly as before until the author traces the
  St chart form in the wizard, and the shared shaping fixture pins
  `Stein`/`Straße`/`Stube` on the new key (#463).
- **Changelog fragments: one file per PR under `changelog.d/`, folded in at
  the release cut (`tools/changelog`).** Every PR used to add its bullets
  under `[Unreleased]` of the one shared file, and every sibling merge
  conflicted the others exactly there — the union merge driver of #461
  heals the local rebase, but GitHub's mergeability check ignores it, and a
  branch that moves changelog lines came out of the rebase duplicated. Now a
  PR adds `changelog.d/<slug>.md` in the changelog's own format
  (`### Category` over bold-titled bullets) and touches nothing else. The
  new CI job „Changelog (fragment)" runs
  `uv run python -m tools.changelog check --base origin/main`: a fragment
  per PR except data-only PRs and the `skip-changelog` label, and no bullet
  written into `[Unreleased]` directly; `preview` prints the pending
  section; `release X.Y.Z --title …` folds the fragments (newest first
  within a category, by the commit that added them) plus whatever
  `[Unreleased]` still holds under the new heading, bumps `pyproject.toml`,
  `uv.lock` and `CITATION.cff` and deletes the fragments — the cut the
  header used to describe as hand steps. Standard library only, pinned by
  `tests/test_changelog_tool.py` including the gate against a throwaway git
  repository; the union driver stays as the net under the cut PR itself
  (#462).
- **A letter of the Schreibtafel in detail (`/tafel?g=<key>`).** Tapping a
  written letter on the Sütterlin sheet still re-writes it in place — and
  now opens it below the sheet: the stroke order as numbered starts on the
  finished form with a stepper („Zug 2 von 3") that shows the letter after
  stroke n and the strokes still to come as a hairline, the Ansatz and
  Auslauf of the Übergang as hollow rings, the live write-in at two tempi
  (normal, langsam = 3×), the documented look-alikes written beside it
  (the SpecimenStrip over `lib/lesarten`'s table: n → u, e, m; ſ → f, s;
  s → ſ …) and „im Wort sehen" — a jump into the Federprobe with the
  shortest bank word that shows the letter as written (a non-final s for
  the ſ, a final s for the round s, an initial capital). The key rides the
  URL like the admin's focus, so a letter is shareable and a deep link
  switches the sheet to the written view. Vision goal 3, „Buchstaben in
  Aktion"; the ligatures it names (ch, ck, ſt, tz, qu) are not traced in
  the public source yet and so have no detail. Website audit 2026-08-29,
  item 5/8.
- **The Übungsblatt takes a text: Vorschrift lines on the ruling
  (`/schreiben/uebungsblatt`).** Type lines into the worksheet and each is
  set in the written script (Sütterlin) on a row of the chosen ruling, a
  grey copy on the row beneath to trace over (switchable), then empty rows
  to write it freely — vision §2's content-aware practice sheet. The composition is the Federprobe's (`GET /write/word` per line
  through the shared render cache, debounced, remembered by its text); the
  browser only places it (`lib/uebungstext.ts`: template units onto the row
  baseline with the Mittelband as x-height; a pending line keeps its row; a
  line too wide for the ruling or without a row left is named under the
  field instead of drawn; letters not yet written are listed) and draws the
  same shapes in the SVG preview and the PDF (`ContentStream.polyline` for
  the connectors, even-odd fills for the letters). Ships client-side on the
  Lesetafel's PDF builder instead of the WeasyPrint backend architektur.md
  §15 planned — no rendering dependency in the API image, no new route; §15
  carries the dated note. `lettersFromKeys` moved to `domain/glyphs` (three
  pages share it now). Website audit 2026-08-29, item 7/8.
- **Lesarten are real words now — from a dictionary in the shared database.**
  The Lesart page offered letter swaps („Mnhme") as readings; the owner's
  verdict: a reading must be an existing word. `GET /lesarten?text=…`
  answers the vocabulary words that differ from the guess by look-alike
  letters alone — same length, every differing letter a documented pair
  (`core/lesarten`: the look-alike table's classes make a bucket key,
  so a query is one indexed lookup; ranking by summed pair distance, the
  project's own bank words first on a tie). The vocabulary is the
  igerman98/frami dictionary's ≈ 720 000 affix forms ∪ the quiz bank,
  loaded by `tools.lesarten.sync` through the admin API into `lesart_forms`
  (migration `0028`, generation-switched like the Übergangsraum: a load in
  progress never shows a half vocabulary; the same build again is a 409).
  The GPL dictionary bytes stay gitignored (`data/corpora/igerman98/`,
  `SOURCE.md` with the licence reasoning: use without conditions, duties
  only on redistribution, which a handful of words per query is not);
  `quellen-und-rechte.md` §5 and `datenablage.md` §1 record the decision.
  The page shows the words with every differing letter marked, bank words
  labelled, the dictionary named; `lib/lesarten.ts` keeps only the
  look-alike table (pinned to its Python twin by `test_lesarten_core.py`).
- **The Schreibtafel prints: „Lesetafel als PDF".** One button on `/tafel`
  builds, in the browser, an A4 sheet per Vorlage to lay beside an old
  letter — the Schriftkunde's own advice, until now met only by the screen.
  The written script (Sütterlin) comes as filled letter silhouettes from the
  same render payloads the page draws, reflowed into rows on a faint
  ruling with proportional widths (WrittenSheet's rule) and an Antiqua
  label under each letter (the long ſ by name — WinAnsi has none); Kurrent
  and Offenbacher come as their public-domain plates, rasterised through a
  canvas to JPEG and embedded, with the source's attribution in the footer.
  `lib/pdf.ts` grew from the worksheet's one-page writer into a small
  document builder (`PdfDocument` + `ContentStream`: lines, even-odd ring
  fills, Helvetica text, JPEG XObjects, multi-page) that `lineaturePdf`
  now sits on unchanged in behaviour; `lib/lesetafel.ts` is the pure
  composer (`lesetafel.test.ts` pins layout, labels, page count and a
  resolving xref). Website audit 2026-08-29, item 6/8.
- **„Lesart prüfen" — the reading aid for a person with an old letter on
  the desk (`/lesen/vergleichen`).** Type what you believe a word says and
  the engine writes it in Sütterlin; beside it the readings that would look
  the same on the page — `lib/lesarten.ts` swaps exactly one letter per
  card against its documented look-alike (n/u, e/n, n/m, i/j, t/l, f/h,
  ſ/f for a non-final s, umlaut ↔ base letter, the capital clusters L/K/R,
  N/M, B/V; at most eight, a click makes a reading the new guess) — so the
  eye compares against the original instead of against memory. Below,
  the classic confusable pairs written side by side with the feature that
  tells them apart. The guess is shareable (`?text=`), the page has its
  hub card, sitemap, llms.txt and prerender entries (the look-alike table
  is in the crawler page as text), and links into the Schriftkunde's
  „Einen alten Brief entziffern" anchor. Vision goal 5's didactic half,
  without HTR — the person reads, the engine supplies the candidates.
  The Schriftkunde's specimen strips moved into the shared
  `components/SpecimenStrip` (with `useSpecimenPayloads`) that both pages
  use. Website audit 2026-08-29, item 4/8.
- **Page titles and H1s name what people search for; the hubs explain
  themselves.** Every indexable `<title>` now leads with the search term
  and ends with the brand („Sütterlin-Quiz: alte deutsche Schrift lesen
  üben · kurrentschrift.ink", „Übungsblatt Sütterlin & Kurrent als PDF ·
  …", „Sütterlin-Alphabet und Kurrent-Alphabet: die Schreibtafel · …"),
  pinned by `seoCoverage.test.ts` (Sütterlin | Kurrent | deutsche Schrift |
  Schreibschrift in the title, brand present, ≤ 80 chars; Impressum and the
  noindex 404 exempt). The tool pages' H1s carry the term too via a new
  `heading` beside the short `title` that nav, cards and breadcrumbs keep
  (quiz, tafel, scribe); the hubs `/lesen` and `/schreiben` get an H1 with
  the term, their short name as eyebrow, and one explanatory paragraph each
  (`hub.*.about`: what Kurrent and Sütterlin are, for whom the tools are —
  facts from the Schriftkunde), so a first-time visitor and a crawler no
  longer meet a 140-word page of two cards. The prerender derives the last
  breadcrumb label from the route's nav label instead of the now-long
  title. `/seo-proxy` answers HEAD like GET without a body (it answered
  405, which a link checker reads as a dead page). SEO audit 2026-08-29;
  the Search Console / Bing registration stays the owner's step, `hreflang`
  comes with the English reading half (8/8).
- **The Schriftkunde writes its letter peculiarities and gets a jump list.**
  Each row of „Buchstaben-Besonderheiten" now carries a specimen strip
  beside it — the letters the row talks about (ſ · s · f, u · n, e · n · ä,
  ſ · z · ß), written live by the engine from the public Sütterlin source
  and labelled with their Antiqua letter (design-system §9's marked
  specimen; a click writes a letter again). The strips load in one batch
  when the section comes near and withdraw — no error box in prose — when a
  glyph has no canonical or the engine is unreachable; the caption that
  calls them "live geschrieben" goes with them. The fourteen sections
  carry stable ids (`sections/schriftkunde/sections.ts`: `#grundbegriffe`,
  `#buchstaben`, `#entziffern` …) plus the three script cards (`#kurrent`,
  `#suetterlin`, `#offenbacher` — the targets the Kennwerte JSON-LD already
  linked), and „Auf dieser Seite" under the page header jumps to them; a
  `/schriftkunde#…` URL lands there after the lazy chunk mounts. The crawler
  prerender carries the same ids on its `<h2>`s, the same list as a `<nav>`
  and names each row's specimens by their Antiqua labels. `WrittenGlyph`
  gained `showReplay` for small specimens whose caller offers its own replay
  gesture. Website audit 2026-08-29, item 3/8.
- **The quiz word bank reaches every letter.** Every traced Sütterlin glyph
  was quizzable in letters mode, but the frequency-led WORD bank had no
  word at all with C, Q, X, Y, q, x, y, Ä, Ö, Ü and only 1–6 words with
  I, J, U, R, O, N, E, j, v, ß, ö. 146 gap-fill entries in
  `tools/quizgen/corpus.py` (495 → 641 words), reconciled with the
  Eigenhand Wortvorrat in both directions: its rare-join words (Quelle,
  Hexe, Yacht, Übung, Klavier …) are taken over so one curation serves
  the reading quiz and the own-hand capture, and the pool's own gap
  report (`tools.eigenhand.gaps` over the locally built Übergangsraum)
  named the everyday German carriers of its unreached joins — Mädchen,
  möchte, Küche, Stück, Lösung, schützen ↔ schätzen, gewöhnt ↔ gewohnt,
  öffnen, Geburtsort … — which now flow back into the pool's `quizbank`
  layer for the next wave; on top the names and old spellings
  genealogists meet (Carl, Conrad, Caspar, Xaver, Quirin, Cäcilie —
  historic, glossed) and pairs whose pinned misread fills the gap itself
  (Bayern ↔ Bauern, Onkel ↔ Enkel, Jugend ↔ Tugend, Fuß ↔ Fluß,
  möchte ↔ mochte, ändern ↔ andern). Migration `0027` inserts
  exactly these rows into an already-seeded database (idempotent) and its
  downgrade removes exactly them (quiz-wortbank.md §1 „Lückenschluss").
  The Eigenhand Streifenplan got its wave 2 from the reconciled pool in
  the same breath (`core/eigenhand/streifen.json`, strips 121–180,
  append-never): 198 words, 189 planned for the first time, 80 of the 146
  gap-fill words on the strips, every glyph still at or above its floor,
  743 distinct joins planned (eigenhand-erfassung.md §3).
- **The reading quiz explains a miss.** A wrong letter pick now shows,
  under „Das ist ein f.", the feature that tells the shown form from the
  guessed letter — „Das lange ſ und das f unterscheidet nur der
  Querstrich — hier fehlt er …" — the sentence vision goal 4 promised
  and the quiz never said. `sections/quiz/lesefallen.ts` pairs the shown
  glyph key with the guessed answer and reads the sentences from
  `locales/de/quiz.ts` (`play.rules`): the ſ/f Querstrich, the u-Bogen,
  e ≈ n, m/n, i/j, t/l, h/f, f/t, v/w, the round-s position rule, ß as
  the ſz ligature, the umlaut marks, and the capital confusion clusters
  of `docs/schriftkunde/orthographie-regeln.md` §3 — direction-aware
  (the sentence describes the form on the card) and deliberately
  partial: a pair without a documented feature gets no sentence rather
  than an invented one. Read out in the same live region as the verdict.
  First of the eight website proposals from the 2026-08-29 audit.
- **The Laufform head gate (LF9): a running form must land where its
  ductus prior lands — and Korb #7's t-hook is located on the row, not
  in the join grammar.** Two pre-registered join arms for the hook after
  n were measured on the frozen Sütterlin ruler and rejected: J2 (a
  straight line high onto the t's Anstrich at the fork arrival, with a
  solved placement) at +0.0041 with the dissected joins refuting the
  premise — the hand arrives at foot height, the rule wrote twice the
  plates' join length — and J3 (the same line to the lowest flank sample,
  placement untouched) at +0.0001 but with the dissection-shape column
  rising 7/7 and the ink lens showing the line cutting the corner the
  plate rounds. The autopsy found the hook itself: the stored t row's
  first anchor sits right of its second, so the rendered head starts
  up-left (104° against the chart's 37°) and the join's arrival is read
  off that flick — a row defect the spike gate cannot see (t 2.11 < 2.95).
  The third check of the row gate now catches it on BOTH write paths:
  `head_deviation` (the first stroke's landing direction over the
  grammar's own `TANGENT_WINDOW_UNITS` window on the RENDERED centerline,
  row against chart; the anchor polyline misreads the curling capital
  heads by up to 33° and was rejected by its own kill clause) may not
  exceed `LAUFFORM_HEAD_DEVIATION_MAX` = 15°, half the grammar's ALIGN
  band — doctrine-derived, no override (PUT 422 with the angle; apply
  skips with `reason: head_deviation`, `head_deviation` / `head_max`,
  shown on the dialog chip). On the 2026-08-29 root exactly one trusted
  row is over it — the t at 46° — with E 48°, K 41°, f 28°, v 27°, k 17°
  among the thin rows; `tools/laufform/inventory.py` gained the `head°`
  column and the gate flag. Report arms (`--laufform` maps, never the
  headline): t back to its chart form −0.0003, the prod state (K/ue/F/ae/b
  already deleted) +0.0011, both +0.0008, all head-flagged rows +0.0013;
  the ink lens shows the hook gone in unter, mit and „Kurrentschrift" with
  the chart t. On the owner's call the five flagged rows (t, E, f, v, k)
  were deleted in prod after per-row backups and an archive snapshot; the
  frozen 2026-08-29 root now carries ten rows prod no longer has, and its
  re-export is a declared re-baseline (qualitaetsmetrik.md §14 „Übergänge
  J2"/„J3", „Laufform LF9"; tintenfolger.md §7.9; glossary „Kopf-Gate
  (Laufform)").
- **The Laufform row gate: a running-form row must earn its way into the
  writing path.** The Sütterlin K's n = 1 row (Korb #7) entered through
  the manual `PUT …/templates/{key}/laufform`, which checked nothing but
  the anchor count — the evidence floor `LAUFFORM_MIN_OCCURRENCES` lived
  only in `apply-laufform` — and its admission argument was a word-ruler
  gain, which measures ink coverage and cannot see a jagged letter. Both
  write paths now share two gates: the floor (a thinner draft is refused
  unless the request lowers it itself with `?min_occurrences=N`, the
  explicit author statement; `harvest.py --apply` passes
  `--min-occurrences` through) and the **spike gate** — the row's anchor
  spike ratio („Anker im leeren Papier", the harvest's own detector
  `anchor_spike_ratio`, moved into `core/laufform.py` as the ONE
  detector and now measured on the ROW) may not exceed
  `LAUFFORM_SPIKE_RATIO_MAX` = 2.95, no override (PUT 422 with the
  numbers; apply skips with `reason: anchor_spike`, `spike_ratio` /
  `spike_max`, shown on the dialog chip). τ is data-derived: the worst
  ratio among the 21 rows the doctrine trusts (n ≥ 3) on the frozen
  root, rounded up; over it on that root sit exactly the n = 1 rows
  ue · F · ae · b · K. A naturalness-gap gate (the geometry-only §5
  terms, chart vs row) was pre-registered first and rejected — it
  misses the K — and stays a report column of the new inventory tool
  `tools/laufform/inventory.py` (table, JSON, and the picture of each
  row over its chart form). Doctrine sentence in
  `optimierungs-werkbank.md` §6, glossary „Zeilen-Gate (Laufform)",
  pre-registrations and numbers in `qualitaetsmetrik.md` §14 („Laufform
  LF7"/„LF8"). Data action of the same round (owner's go, after a staged
  `dbsnapshot` and per-row backups): the four rows over τ — ue, F, ae, b —
  were deleted like the K, so those letters write chart-true again; v, E,
  P, k stay in place as the reference cases for the pre-registered
  shape-distance arm.
- **The Laufform end blend — measured, rejected, and kept reproducible
  (Korb #7).** The admin's complaint about „Kurrentschrift" (a wavy K,
  a steep K→u, a hooked t lead-in after n) traced to the free ends of
  the fitted running forms: the fit pulls a stroke's first/last anchors
  toward neighbouring ink (the t's anchor 0 toward its Kringel in all
  four occurrences, the K's last anchor onto the u's Anstrich), and the
  join grammar reads its landing/departure tangents exactly there
  (t: 86.8° instead of the chart's 40.4°, outside the 25–55° coupling
  window). `core/laufform.py::blend_stroke_ends` fades those ends back to
  the chart shape over an arc-length window, rigidly attached at the
  Laufform's placement — in a `full` mode (LF5) and a `transverse`-only
  mode (LF6). Both rungs of both modes FAILED the frozen word ruler
  (+0.011/+0.022 and +0.013/+0.029 against 0.106720): for the well
  attested letters (e n=34, n n=31) the Laufform ends are the hand, not
  drift. The builder therefore ships with the blend OFF
  (`LAUFFORM_END_WINDOW` 0, stamped as `trace_meta.laufform.end_window`/
  `end_mode`), and the arms stay reproducible: `tools/laufform/endblend.py`
  builds candidate maps from a fixture root (`--window`, `--full-blend`,
  `--chart-fallback KEY` for the K-on-chart arm), `wordlab` gained
  `--fixtures`/`--laufform` (the same overlay `wordbench.run --laufform`
  measures). Pre-registrations, numbers and the localised negatives:
  `qualitaetsmetrik.md` §14 („Laufform LF5"/„LF6", „Übergänge J1" — the
  prior landing direction, (a) −0.0010 but the t unreached, not adopted —
  and the open J2 „Anstrich-Verlängerung in den Schaft"),
  `tintenfolger.md` §7.9, glossary „Endblende (Laufform)" /
  „Prior-Landerichtung". Data action of the same round (owner's go, after
  a staged `dbsnapshot`): the Sütterlin K's n=1 running-form row was
  deleted, so „Kurrentschrift" writes the K chart-true and takes the u's
  slant straight from the baseline; the frozen fixture root stays as it
  is until the next declared re-baseline.

### Changed

- **The ESLint parking lot is empty, and the gate now holds it there.** Issue
  #227 parked 45 warnings; by the audit of 2026-09-02 the lot had grown to 69,
  and it stood at 68 when this work began — 35
  `react-hooks/set-state-in-effect`, 25
  `react-refresh/only-export-components`, 4 `react-hooks/refs` and 4
  `react-hooks/exhaustive-deps`. All 68 are gone, rule by rule, and no new
  suppression was written for any of them; the seven
  `eslint-disable-next-line react-hooks/exhaustive-deps` directives already in
  the tree (five files, each with its reason beside it) are untouched. The
  three `warn` downgrades in `eslint.config.js` are deleted, so those rules sit
  at `error` from the react-hooks preset, and `npm run lint` runs with
  `--max-warnings 0`: the next warning of any rule fails CI instead of joining
  a list.
- **State that belongs to a prop is now adjusted during render, not after
  it.** Every "reset when the input changes" effect became React's documented
  render-phase guard (`if (shownFor !== key) { setShownFor(key); …reset… }`).
  This is not only quieter but more correct: the reset lands in the SAME paint
  as the change, so a reused instance no longer shows one frame of the previous
  glyph's error line, the previous word's ink, or the previous source's
  workbench rows.
- **Contexts, route tables and shared constants are their own modules.** A file
  that exports a provider next to its hook — or a route table next to the
  components it names — takes no Fast-Refresh update, so editing the workbench
  provider reloaded the whole admin. `adminState.ts`, `korbState.ts`,
  `workbenchState.ts`, `publicPages.tsx`, `adminPages.tsx`, `RootBoundary.tsx`,
  `PageContainer/widths.ts` and `inkReveal/inkGroupSx.ts` split those apart; no
  behaviour moved with them.
- **The `/tafel` layout shift is measured, and it is not the font.** The
  website audit read the jump as the late GLKurrent section initial and left a
  `font-display` question open behind it. Six production runs (real Chrome over
  CDP, Slow 4G + 4× CPU) put it at 0.095 mobile and 0.112 desktop — and in
  every one of them the show font is already loaded when the shift happens.
  The whole value is the page growing from 844 px to 3132 px in one step when
  `/sources` answers, which pushes the footer out of the viewport; the three
  chart scans contribute nothing, having carried their `chart_size` aspect
  ratio since #476. `frontend-stack.md` records the numbers, the method and
  what follows: reserving the sections' height would move this number, the
  font setting would not.
- **Declared re-baseline of the glyph-bench fixture roots, which were nearly
  three months old.** They still held the June export, from before migration
  `0017` and before any Laufform existed. Re-exported, both scripts measured one
  per run with BLAS pinned: Sütterlin 0.182809 → 0.212277 and Kurrent 0.125104 →
  0.121916. Neither move is a pipeline change — every glyph present in both the
  old and the new root scores bit-identically, and the whole difference is the
  population: 28 glyphs authored since June joined the Sütterlin set (mean loss
  0.246530 against the old set's 0.184069), and one Kurrent glyph swapped out
  for another. The word bench was re-exported in the same pass and reproduces
  0.109218 / 0.148198 exactly, so only its root digests moved. Numbers either
  side of this line are not comparable; `qualitaetsmetrik.md` §3, §5 and the
  headline ledger carry the entries (#516).
- **§14 is a closed section again.** Five `sep02` rounds had appended their
  sections at the end of the file, which by then landed after the `## 15.`
  heading, and the register gate had been widened to read to the end of the
  file so their entries stayed indexed. On the author's decision the sections
  moved in front of §15 instead — not one word changed inside them, the anchors
  the docs cite about 350 times are untouched — and the gate reads a section
  again. Whoever writes the next round places it before §15, and the gate looks
  past the section boundary to say so: a `###` heading behind §14 is reported as
  a misplaced entry rather than quietly falling outside the window. It does not
  guess from the heading's shape — the file already carries 26 dated headings
  outside §14 — so a later section that earns its own subheading declares it in
  one reviewed line (#512).
- **The follower arms ②③④⑦⑧ are formally written off.** Five of the eight arms
  pre-registered on `aug14` were never measured, and on the author's decision
  they will not be: all five are weight arms of the formulation that ①⑤⑥⑥b⑨
  answered exhaustively in the negative, and everything that has moved the
  route since was formulation and evidence, not weights. The write-off had
  lived only on the process page; it now stands in the journal itself as a
  dated Nachtrag, in the register row, in the rescue-path table with the one
  route back (a new formulation in which a weight can do something else), and
  as the status in §7.11 (#512).
- **The Schreibtafel's narrow cells are a decided exception to the 44px touch
  rule, not an open question.** Fourteen of the sheet's 62 cells — i, l, ſ, t, z,
  the capitals I, J, O, Ö, P, S, T, Z and the digit 0 — stay under the floor in
  width, because a cell is as wide as its letter's ink plus half a gap on each
  side (`cellW = glyphW + gap`), which is what makes the row read as a written
  line rather than a type case. The author decided to leave them (audit finding 21):
  the cells are not a primary target, the same letter is reachable at full size
  through the letter detail, and both remedies cost more than they buy — an
  invisible hit area would reach into the neighbouring letter and steal its tap,
  and widening reflows the very lookup grid the page exists for. §9.3 now records
  which cells, why they are narrow, why that is accepted, and the condition that
  ends the exception: the next time the sheet is re-laid out, the 44px width is
  part of that design rather than something to buy back afterwards (#514).
- **The Cloudflare location claim now says only what is known.** „Alle Dienste
  laufen in EU-Rechenzentren" was not defensible for a worldwide Anycast
  network — the promise holds only with Regional Services, which are not
  available on the plan in use. The site's own stack is named with its region,
  Plausible is named as the separate EU-hosted service it is, and for Cloudflare
  the text says European locations are used as a rule and stops there (#507).
- **A locked glyph can be overwritten from the wizard, deliberately.** The lock
  used to send the author to the Tafel to unlock, back into the wizard to draw,
  and back again to re-lock — four steps for one decision, and the glyph was
  left unlocked in between. It now stays fully offered and visibly marked (chip
  in the title, hint on the Weg step, and the save button says „gesperrt"), and
  overwriting costs one confirmation. The gate is unchanged where it matters:
  the server still refuses without `force` (423), and within the wizard only
  that dialog sends it — the two deliberate re-derive surfaces in the
  diagnostics keep the force they always had
  (`docs/proposals/optimierungs-werkbank.md` §6) (#513).
- **The coverage deduction is called „Deckungslücke".** The diagnosis panel
  printed „Deckung (IoU): 0.105", „Deckungs-Gate: 0.01" and „Deckung 0.99"
  within three lines — the same quantity once as a result and once as a
  deduction, under one word, so the 0.99 read as excellent coverage while being
  the largest possible penalty. Only the deduction is renamed — `1 − gate`, the
  composite gate deduction over overlap, boundary distance and centerline
  position; the two positive readings keep their word.
  The one-line breakdown on the letter cards also gained the „Abzüge:" prefix
  that the bar chart states under its bars, so a bare number can no longer be
  read as a score (#513).
- **The sitemap `<lastmod>` guard measures the rendered page, not a list of
  its ingredients.** `scripts/check-sitemap-lastmod.mjs` held each route's
  date against the git history of a hand-kept `PageSpec.sources` list, which
  drifted in both directions — a shared file such as `seo.ts` marked pages
  stale whose text had not moved, while a body reaching for an unlisted module
  changed the page unseen. It now reads the history of
  `app/prerender/<page>.html`, which is the literal answer to "when did this
  page change" and needs no bookkeeping to stay true. The comparison itself
  moved into `staleLastmods()` beside the renderer, where a unit test drives
  its four cases (committed, uncommitted, no history, the route-less 404).
- **`/open-pr` retires the "add the PR number to the fragment" step.**
  `tools.changelog` never required a `(#NNN)`, and the number is unknowable
  until the PR exists, so the step meant a follow-up commit carrying one token
  — which three agents in one day did with `sed -i`, against the rule that
  repo files are edited with Edit/Write only. The fragment may now be written
  without a number, and the skill and `changelog.d/README.md` say so. The
  skill's merge section also states the wait that #504 taught: the
  `copilot-pull-request-reviewer` check must be `completed` on the current
  head SHA and all review threads resolved, and a draft is made ready first —
  a draft is never reviewed at all.
- **A control wrapped in a `<label>` is measured at the label.** That is where
  the tap lands, and it is what makes MUI's transparent Switch and Checkbox
  inputs measurable at all instead of reporting the geometry of an invisible
  overlay. `MuiFormControlLabel` carries the floor as `minHeight`, so the
  control's own drawing stays untouched (#505).
- **The guardrail rationale moved out of the file every session loads.**
  `CLAUDE.md` is read on every turn, so its cost is paid on every turn — and
  its guardrail section had grown into retro narratives: the incident, the
  recipe, the numbers, inline. Each rule is now one binding line with its
  shortest reason and its date, and the stories moved to
  `.claude/guardrails.md`, which a session reads when it actually hits the
  situation. Condensing did quietly drop two triggers on the first pass — the
  snapshot owed AFTER an authoring session, and the re-read owed after a
  formatter or codegen rewrites a tracked file — and review caught both; they
  are back in their one-liners, which is what the correspondence test now
  exists to enforce. Otherwise no rule was dropped, softened or merged;
  `CLAUDE.md` shrank from
  34,546 to 29,132 bytes (−16 %). `.github/copilot-instructions.md` keeps its
  guardrails spelled out in full on purpose — Copilot Code Review reads that
  file and does not follow links — and now says so (#506).
- **`tests/test_agent_instructions.py` pins the split mechanically.** The new
  file joins the path and section checks, and every `##` section of the
  companion file must map to a phrase that actually appears in `CLAUDE.md` —
  both directions, so an unregistered section fails and a registration
  covering nothing fails too. That is what stops a rule from coming to rest
  where no session loads it; a disclaimer sentence alone would not have
  caught it. The mirrored-rule list also gained the two shared rules it was
  missing, the Copilot re-review and Todoist ones (#506).
- **The running forms of the 1922 hand are smooth now.** All 22 Laufform rows
  of `suetterlin-1922` were rewritten as spline-basis medians (LF11, knot
  spacing 0.16 x-heights) on the author's decision, informed by the first
  humanbench word round, which came out 40 judgements to 1 for the candidate and
  reliable on its repeat pairs. The round carries no formal verdict — the
  "no difference" share is 34.9 % against a pre-registered ceiling of 25 % — so
  the journal records an author decision rather than an instrument verdict.
  The rows had been reversing their curvature a
  median of 6.9 times per x-height against their chart rows' 0.2 — the worst of
  them, the `c`, 21.8 times — and every bound word rendered one, which made it
  the single largest difference between "written" and "computed" in the product.
  Across the 22 rows production serves, the mean rate falls from 8.570 to 0.627.
  The frozen word bench moves from
  0.109255 to 0.109218 and the pairs from 0.148433 to 0.148198, which is exactly
  what the dry measurement predicted, down to every component and diagnostic
  line. Public `/write/word` responses carry up to 24 h of edge cache, so the
  change appears there as that expires; no purge (#501).
- **The journal records a decision no number could have made, and says whose it
  was.** `docs/reference/qualitaetsmetrik.md` §14 carries the entry — the round,
  all three tallies side by side under the binding analysis plan, why none of
  them clears the tie bar, the unresolved question of whether a display fault
  reached any of the judgements, and the write with its snapshot timestamp and
  read-back — plus the re-baseline row in the headline ledger with the new root
  digests. `tintenfolger.md` marks LF11 adopted on the author's decision and
  opens the repeat round that would replace it with a real verdict (#501).
- **The judging method learned two rules from its first real round.**
  `menschliche-bewertung.md` gains construction rule 3.6b beside the loop-fill
  fault that #492 fixed: check a form with an interior before the first round,
  because filling a loop erases exactly the features the question asks about and
  pulls answers toward "no difference" rather than adding noise in both
  directions. And the part this PR's own first draft got wrong: a split round is
  a weaker round, its cleaned half is counted under the same plan (mirrored
  repeats never vote), and below six complete repeat pairs it is diagnostic
  rather than adoption-carrying (#501).
- **The 44px touch rule is binding, not a proposal.** design-system.md §9.3 went
  in as a suggestion because it goes beyond WCAG — SC 2.5.8 asks for 24×24 and
  the site already met it through the spacing exception. The author decided on
  2026-09-03 to hold the platform recommendation (Apple HIG 44 pt, Material
  48 dp) instead, so the section and the glossary entry now read as a rule. The
  companion decision, that links in running prose stay underlined, needed no
  change: §9.2 was already binding.
- **The reserved blob in the public history is accepted, not purged**
  (author's decision, 2026-09-02). `.design-sync/previews/_writtenGlyphData.ts`
  — added 2026-06-20, untracked again 2026-07-31, never removed from history —
  stays. Rewriting a public `main` would not unmake the copies that clones and
  forks already hold, so a purge lowers findability at the cost of breaking
  every existing clone; the README reservation remains the legal boundary
  either way, and what is actually prevented is the repetition. The reasoning,
  the blob's identity and the net that enforces it are in
  `docs/reference/quellen-und-rechte.md` §5, and `/audit-licenses` now reports
  it as settled instead of re-raising it (#500).
- **The prototype canonicals surfaced too, and were accepted** (author's
  decision, 2026-09-03, same reasoning): the three `mvp/canonical/*_v0.json`
  files and all four revisions of each, twelve blobs. The 2026-09-02 audit had
  set them aside as "0.9–1.1 KB hand seeds"; measured, they run past 50 KB
  carrying 50 `pixel_anchors` plus `half_widths_px` — the same class of
  authored geometry as the first blob, not stubs. That only showed once the
  net checked content instead of trusting a size, and the extra revisions only
  once it looked for numbers next to the key instead of anywhere in the
  file (#500).
- **The landing lead now says who this is for.** „Für wen" was only implicit in
  „unsere Vorfahren", while family research is the audience the site is built
  around. The Kirchenbucheintrag joins the letters and deeds, and the reasons —
  Familienforschung, Archiv, Neugier — sit as an aside between dashes, so the
  sentence keeps the tone of a preface around 1900 rather than turning into a
  pitch (#503).
- **`LICENSE` now states its own scope** (author's decision, 2026-09-03). A
  short paragraph above the untouched MIT text says what MIT covers: the code.
  Data under `/data/` is licensed per source, and the learned dataset —
  authored ductus templates, Laufformen, occurrence statistics, trained
  reading models — is reserved outside the grant. Until now that reservation
  lived only in README prose while `LICENSE` and `CITATION.cff` reported
  "MIT" machine-readably for the whole repository, and those are exactly the
  files that get read automatically: GitHub's licence detection, SPDX
  scanners, citation tooling. The MIT text itself is unchanged so GitHub
  still detects "MIT License", `CITATION.cff` gains a `license-url` pointing
  at the file (still valid against schema 1.2.0), and the README and
  `quellen-und-rechte.md` §5 both point at it (#502).
- **The API image ships bytecode, which is ~2.2 s off every cold start.**
  `uv sync` ran without `--compile-bytecode` and `.dockerignore` excludes
  `__pycache__`, so every start compiled ~1,550 modules from source.
  `UV_COMPILE_BYTECODE=1` covers the venv and a `compileall` pass in the
  runtime stage covers `api/`, `core/` and `alembic/`. Measured with
  `-X importtime` on CPython 3.13, three runs each: 3,081–3,230 ms to import
  `api.main` without a bytecode cache against 909–1,038 ms with one. The
  builder now also pins uv itself and names its interpreter (`UV_PYTHON`,
  `UV_PYTHON_DOWNLOADS=never`) — the resolver was the last unpinned input of
  an otherwise fully pinned image. The cold-start comment in
  `api/cloudbuild.yaml` says what `min=1` did and did not fix, instead of
  implying the cold start is gone (#497).
- **The README shows coverage per flag instead of one blended number.** The
  single Codecov badge reported a repo total that mixed a well-tested backend
  with a barely-tested SPA; since the frontend re-baseline it would have read
  as one uninformative middle figure. Two flag badges — backend (`core/` +
  `api/`) and frontend (`app/src/`) — say which half is which, so the strong
  number is not diluted and the gap is named rather than averaged away
  (audit question F8, author's decision).
- **The deploy smoke carries the origin header, and checks that it is the right
  one.** `api/cloudbuild.yaml` reads `ORIGIN_SECRET` from Secret Manager inside
  the step rather than through `availableSecrets`, which resolves at build start
  and would fail every build until the secret exists. A missing secret or a
  missing `secretAccessor` leaves the probes bare — correct while the gate is
  off, and loud at the first `/styles` once it is on. The smoke additionally
  asserts that the secret the BUILD can read is the one the SERVICE was given,
  so a rotation applied to only one side surfaces there instead of as a
  mysterious 403 after the promote. The deploy also switched from
  `--set-secrets` to `--update-secrets`: the former replaces the whole binding
  set and would have stripped the hand-attached `ORIGIN_SECRET` from every
  revision the pipeline creates, silently disarming the gate on the next deploy
  (#493).
- **The LF11 arm is pre-registered, measured and left unwritten.**
  `docs/reference/qualitaetsmetrik.md` §14 carries the pre-registration
  written before the first number and the result of the ladder that
  followed: at a knot spacing of 0.16 x-heights the candidate closes 96.7 %
  of the smoothness gap to the chart, moves the frozen word and pair rulers
  by −0.000037 and −0.000235, loses no crossing in any of the 63 words, and
  repairs all five row gates the fresh per-anchor median breaks. It is a
  candidate and nothing more: adoption waits on the humanbench word round
  and the author's go, because a ruler that cannot see the defect cannot
  approve its removal either (#486).
- **The workbench is reachable by heading and by name.** The three detail views
  had no `h1` at all (their visible head is a ReactNode), nine of ten sliders and
  both chart-zoom buttons had no accessible name, 63 buttons were called „Öffnen"
  with no subject, and the Korb toggle was named after the heading beside it
  rather than its own effect. `ViewHeader` takes a `titleText`, the controls carry
  their labels, and the toggle reports `aria-expanded` (#487).
- **Eigenhand's terminal commands can be copied.** The three shell lines sat
  inside running sentences in a proportional antiqua, where `--`, `-m` and `.`
  are exactly what slips while typing; each is now a monospace block with a copy
  button (#487).
- **A stale chunk after a deploy now recovers by itself.** `RouteError` existed
  for exactly that failure but asked the visitor to press a reload button for
  something they neither caused nor can understand. It now recognises the four
  browser wordings for a failed dynamic import and reloads once, guarded by a
  `sessionStorage` flag so a genuinely broken `index.html` cannot loop the tab;
  a thrown 404 renders the real 404 page. The guard fails toward the manual
  button: where `sessionStorage` throws, no automatic reload happens at all,
  because an unguarded one is the case that could spin the tab. Pattern taken
  from the sibling repo (#485).
- **The paired page carries its question into the result file's header.** A
  round on the accuracy question is tagged `VERGLEICH/n`, one on the
  authenticity question `ECHTHEIT/n`. The two measure different properties and
  their rounds are not comparable, so a text whose analysis plan is lost can
  still be filed under the right question.
- **`/health` reports the running version, and the deploy asserts it.** The
  pre-traffic smoke in `api/cloudbuild.yaml` now compares it against the version
  in the build's own checkout — without it a smoke passes just as happily
  against an image this build did not produce. The same smoke stopped probing
  `n-medial`, a glyph key gone since migration 0017 that only ever passed
  because the admin gate answers 401 before the 404 (#481).
- **HEAD is answered everywhere, not only on `/seo-proxy`.** FastAPI's
  `@router.get` is GET-only, so link checkers and the assistants that preflight
  the two SVG assets `llms.txt` advertises got a 405 from the origin; they only
  looked healthy because the edge answers HEAD from a cached GET. anyplot's
  `HeadAsGetMiddleware` now does it app-wide, wrapped innermost so the crawler
  counter above it still sees the real method and does not book a probe as a
  read (#481).
- **`app/.nvmrc` and `engine-strict` name the Node version the build needs.**
  `package.json` has declared `engines.node >= 22` all along and nothing
  enforced it, so a Node 20 machine installed happily and then failed deep
  inside the build with `node: bad option: --experimental-strip-types` and no
  mention of a version (#481).
- **`/work-basket` states what a second round after a rejection costs.**
  The skill said only "re-read the row before you close it", which no
  longer describes the API: closing now reads `stage` and `resolution`
  from the PATCH itself, never from the stored row, so a bare
  `{"status":"done"}` answers 422 instead of quietly reinstating the
  restatement the author had just rejected (#484).
- **`/verify-frontend` now judges against the binding spec, and measures
  a11y the only way that works.** Style checks pointed at
  `style-guide.md`, which says itself that tokens are no longer maintained
  there, while the binding `design-system.md` appeared in no skill at all;
  the skill also never named the three static gates CI runs. It now carries
  both, plus two measurement gotchas that each produced a false negative:
  a scripted `element.focus()` does not trigger `:focus-visible`, so focus
  rings must be driven with real key events (a Tab walk), and a type-floor
  sweep must count only elements with their own visible text — an invisible
  MUI switch input measures ~13.33 px and is not a legibility problem
  (#484).
- **The rules now reach both audiences.** Five rules lived only in
  `copilot-instructions.md` (never merge a PR yourself, `core/` PRs quote
  bench numbers, the code standards, never silently diverge, Codecov as
  reviewer) and four author directives lived only in a machine-local memory
  that no cloud session and no Copilot ever sees (`Fixes #N` in the PR body,
  the sibling-repo transfer rule, using asymmetric findings instead of
  discarding them, and that the author authors in the PROD admin so admin-UI
  reports are against `origin/main`). All nine are now in both files, the
  pre-commit section states what is actually configured, and rotting file
  lists became pointers. `prime.md` shed the repository map it duplicated out
  of date (#484).
- **Two licence nets that had stopped working.** The hidden-payload sweep
  matched a bare `;base64,` and needed an exclusion list that had fallen five
  files behind, so its OK branch could never fire; it now matches the payload
  class itself — a long literal blob — and reports nothing repo-wide while
  still catching a synthetic embedding. The history sweep only ever saw binary
  extensions, so the reserved-data blob committed in June as a `.ts` file was
  invisible to it; a content pickaxe over the payload keys now names it
  (#484).
- **Data provenance closed at four gaps.** `igerman98` — the one source with
  real copyleft obligations — was missing from the provenance index and its
  server-data-only rule from both agent guides; the specimen actually shipped
  on /schriftkunde had no provenance while a documented 900 px variant is
  referenced by nothing; `chart.svg` and `words.json` carried no SHA256; and
  §5 described the compose golden as "no templates" when it holds the full
  render payloads of 27 glyph keys. All corrected against measurement, and the
  audit battery now also sweeps `data/corpora`, `data/samples` and the shipped
  specimens (#484).
- **Meta descriptions are capped at 155 characters, not 200.** Google
  truncates a longer one mid-sentence and the clause it drops is usually the
  promise; five descriptions had grown to 190 under the old gate. Shortened
  and pinned in `seoCoverage.test.ts` (#483).
- **One name per thing in the public copy.** „langes ſ / rundes s“ instead of
  „Lang-s, Schluss-s“, „die Feder“ in prose with „Synthese“ kept for the
  provenance captions, one spelling of the 1922 source, the spaced ratio
  „2 : 1 : 2“ everywhere, „Lese-Quiz“ in llms.txt and its two straight quotes
  closed. The Impressum's source list now names all four public-domain plates
  the site actually writes from, not two (#483).
- **The bot-serving watcher derives its expectations from the repo.** It checks
  out the repo and reads route and expected `<title>` per page out of the
  committed `app/prerender/*.html` instead of carrying hard-coded literals. All
  11 prerendered pages are covered instead of 4, and a copy change can never
  drift the watcher again. A failure now opens one fixed-title issue (or
  comments on it) and the next green run closes it — the job had
  `permissions: contents: read` and no alarm path at all.
- **Frontend coverage measures the whole SPA source.** `app/vite.config.ts`
  gains a `test.coverage` block (provider v8, `include: ['src/**/*.{ts,tsx}']`
  — Vitest 4's replacement for `all: true`). The reported figure drops from
  82.7 % to the honest 19.2 %, because Vitest was measuring only the modules a
  test happened to import. `codecov.yml` swaps `project: auto` for fixed floors
  per flag so the one-time re-baselining does not red every open PR.
- **Every CI job has a `timeout-minutes` and every action is pinned to a commit
  SHA.** GitHub's 360-minute default let a hung job burn six hours and report
  nothing; the caps sit generously over the measured maximum of 491 s. The
  movable action tags were a write handle into runners that hand
  `CODECOV_TOKEN` to the environment.
- **`:latest` moves only after the promote step** in both cloudbuild files.
  Pushed before the rollout, the tag named an image that a failing migrate or
  smoke may have stopped from ever serving a request.
- **Project metadata says what the project is.** `app/package.json` no longer
  describes the SPA as an admin UI for stylus input, and `pyproject.toml` gains
  trove classifiers and the Documentation/Changelog/Issues URLs.
- **The Schreibtafel reserves each plate's box before its bytes arrive.**
  The three scans carried no dimensions while their sizes were known all
  along, so the page jumped by up to 1145 px per plate as they landed
  (desktop CLS 0.47, the route's only Lighthouse failure). The ratio comes
  from the source's own `chart_size` rather than a copied constant, so it
  cannot drift from the file the API serves (#476).
- **The quiz results lead somewhere.** „Häufig verwechselt" and „Machte
  Mühe" showed the forms and stopped there — the whole results screen held
  not one link. Each letter card is now a link to that letter on the
  Schreibtafel (`/tafel?g=<key>`), which writes it stroke by stroke beside
  its look-alikes; word tallies stay plain, having no single letter to look
  at. Quiz → Tafel → Federprobe is one loop instead of three tools standing
  next to each other (#476).
- **The Lesen hub and `llms.txt` no longer promise readings unconditionally.**
  Both described the list of look-alike words as a given; they now name what
  the page always does and make the readings conditional on a loaded
  dictionary, and `llms.txt` says what the API answers while there is none
  (#476).
- **The API image is built in two stages and drops two thirds of its weight.**
  `api/Dockerfile` now installs into a builder stage and copies only the
  finished venv into a clean runtime stage, mirroring the shape `app/Dockerfile`
  has always used. Two layers carried the bulk: an apt layer of 638 MB unpacked
  holding `build-essential`, which never compiled anything because all 88
  packages in `uv.lock` ship wheels, and `libgl1`, installed for an OpenCV this
  project deliberately does not depend on; and a second copy of the whole venv
  made by a `chown -R` that ran after the venv was already in place, where
  `COPY --chown` sets the ownership while the layer is written. Measured in
  Cloud Build with the same tool for both images, the old one pulled from the
  registry rather than estimated: 1.61 GB unpacked before, 531 MB after. That
  is less Artifact Registry growth per deploy and a shorter deploy rollout; the
  user-visible cold start was already bought away by the min-instance, so this
  is a cost and rollout change, not a latency one (#473).
- **Word bench re-baselined after the repaired specimen rects: 0.106400 →
  0.109255.** Seven of the 63 word references now show ink their crop used
  to cut off, so the composition has more to hit and the headline rises —
  the predicted direction, and the point of the repair: until now those
  words were measured against a letter that was not fully on the reference.
  Numbers do not compare across this line (`qualitaetsmetrik.md` §2). Pairs
  are unmoved at 0.148433, as expected — no rect on the pairs plate was
  touched. The dated entry with the per-word losses and the order the three
  steps had to run in is `qualitaetsmetrik.md` §15.
- **A clipped specimen is repaired first and flagged `incomplete` second.**
  The flag stays for ink that ends on the plate itself, where no rect can
  enclose it. The frozen fixture is a reason for a declared re-baseline,
  not a reason to leave the defect standing — `qualitaetsmetrik.md` §15
  carries the dated entry and the re-export the repair falls due for.
- **`propose_boxes.py` imports its mask helpers from `core.word_metric`
  again.** They moved there and the tool had been failing on import ever
  since.
- **The share card is written by the engine, not set in the show font.** The
  1200×630 Open-Graph card (`app/public/og.png`) used to spell the brand word in
  GL-GermanCursive — which contradicted the page it advertises, where the hero
  writes "Kurrentſchrift" with the synthesis engine and touches that font only
  when the backend fails. It now takes the hero's own route,
  `GET /sources/{id}/write/word.svg`, and quotes the rest of the identity from
  where it lives: the viridian swash is `HeroWritten`'s `Flourish` path, the
  corner mark is the header `Wordmark` (minus its dot — the swash and the ".ink"
  already carry the accent), the lead is the landing page's own H1. `og:image:alt`
  and `twitter:image:alt` now say what the card shows and that it is written in
  Sütterlin, the same honesty the hero caption keeps.
- **The changelog merges by union — a sibling merge no longer costs a
  hand-resolved rebase.** Every merge of one open PR used to turn the
  others `DIRTY` on `CHANGELOG.md` (four rebases with hand-resolved
  conflicts on 2026-08-30 alone), and a DIRTY PR gets no CI run.
  `.gitattributes` now declares `CHANGELOG.md merge=union`: a local merge or
  rebase keeps both sides' bullets instead of stopping on a conflict, so
  the rebase onto `main` is one command (verified on #458 and #459).
  Whether GitHub's own mergeability check honours the driver is open — it
  may keep flagging the PR until the rebase lands. What union cannot judge
  is a line changed on both sides (it appears twice), hence the rule in
  the file's header, `CLAUDE.md` and `.github/copilot-instructions.md`:
  add on top of your category, never rewrite existing lines in passing.
- **Audit leftovers.** `frontend-stack.md` and `animation-rendering.md`
  describe the hero as it is — engine-first since 2026-08-27
  (`WrittenWord`; the GL-GermanCursive wipe only on a genuine failure), no
  longer font-first; the dead `common.nav.tafel` key is gone; the
  Federprobe's „noch nicht nachgeschrieben" note is set in body size, and
  its 48-character cap is explained in place (legibility: the line scales
  into its frame, and on a phone 48 letters already end near an 8 px
  x-height — the API's 160 serves the Übungsblatt's lines). Left as they
  are, on purpose: `tafel.pendingNote` (a data state — a script without a
  chart source — not dead code) and the mixed path shapes
  (`/schreiben/uebungsblatt` beside `/tafel` and `/federprobe`), which is a
  decision for the owner. Website audit 2026-08-29, Kleinkram (1)(2)(3)(4)(6).
- **The API keeps a warm instance, so the first visitor after a quiet hour no
  longer waits nine seconds.** `_MIN_INSTANCES` 0 → 1, `_MEMORY` 1Gi → 512Mi,
  `_MAX_INSTANCES` 1 → 3 in `api/cloudbuild.yaml`. The old comment estimated the
  cold start at ~3 s; measured over 30 days it is **p50 9,447 ms / p95
  12,245 ms**, and since 60 % of all hours see no request at all, roughly 279 of
  the 344 container starts were user-facing — about nine visitors a day paid the
  full wait. 98 % of it is container start plus Python import; the database
  contributes 0.13 s, because `create_async_engine` is lazy and opens no socket
  at startup. Halving the memory is what makes it affordable: idle CPU bills at
  ~10 % of the active rate but idle memory bills at the full rate, and measured
  use is 15 % mean / 25 % p99 of 1 GiB, so 512Mi keeps 2x headroom over p99 and
  removes a quarter of the standing cost. Funded by dropping the min-instance on
  `anyplot-app` (anyplot#10812), which was 99.56 % idle on a service that boots
  in 0.26 s — net cost of the pair is ~0 €/month. `_MAX_INSTANCES` goes to 3 not
  for throughput (3 requests hit HTTP 429 in 30 days) but because min=1 with
  max=1 forces a deploy to replace the only instance rather than warm the new
  one beside it, which is where the ~73 deploy-rollout cold starts came from.
- **The quiz setup shows only real choices.** Two of three scripts and two
  of three difficulty levels were greyed-out „bald" chips — with one script
  and one hand in the DB, most of a learner's first screen was promises. A
  setup row now renders only when it offers a choice (`offersChoice`: two
  or more available options) and shows only those options; today that
  leaves „Buchstaben | Wörter", the summary names the rows on screen, and
  the intro no longer counts „drei Handgriffe". The script and difficulty
  rows return by themselves once a second option is flagged available
  (the `Difficulty` state stays threaded through the quiz for that day).
  Second of the eight website proposals from the 2026-08-29 audit; the
  owner's call that letters-or-words is the right amount of setup — no
  case filter, no word-type axis.
- **The Laufform Prüfstein compares what the apply step WOULD write.** The
  `list`/`rebuild`/`apply-laufform` distance (`laufform_dev_xh`) now runs
  the median through `build_laufform_canonical` before comparing it with
  the stored row, so it reads 0 exactly when the stored row is what this
  aggregate would produce — with any end blend included — instead of
  against the raw median (Korb #7 round).
- **GitHub releases are the CHANGELOG section condensed, never copied.**
  A release body keeps the section's headings and one bullet per NOTABLE
  entry (chores, dependency bumps and small fixes are left out; no fixed
  count), each at most two lines — bold title, one clause, PR reference —
  under an intro line (merge count, PR range, link to this file) and over
  a compare link; the full text stays in this file. The existing releases
  v0.13.0–v0.26.0 were rewritten to that shape (the earlier ones were
  already that short); the rule lives in this file's header, `CLAUDE.md`
  and `.github/copilot-instructions.md`.

### Fixed

- **The API build context carried 451 MB it never used.** A `.dockerignore`
  pattern without a separator is matched against the path relative to the
  CONTEXT ROOT — Go's `filepath.Match`, not gitignore semantics — so the bare
  `node_modules` in the repo-root list covered only a top-level one, of which
  there is none. The 451 MB in `app/node_modules` travelled with every API
  build, and so did 216 `__pycache__` directories, `app/dist`, and the
  InkSight venv and weights under `tools/` (3.4 GB on a machine that has run
  route B). Every generated directory now carries `**/`: measured 339 MiB of
  context before, 44 MiB after, in a checkout without those weights. Beside
  them, the local-only payloads none of which the API Dockerfile copies — the
  corpora (up to 7.8 GB), the reserved own-hand strips, the NC-SA derivatives,
  the human-bench rounds and both benches' fixture and run trees. The same
  block goes into `.gcloudignore`, which runs BEFORE Docker sees anything: a
  manual `gcloud builds submit` would otherwise upload them regardless. Its
  syntax needed no `**/` — it is gitignore-shaped, where a bare name already
  matches at any depth.
- **The CSP hash extractor reads HTML with a tokenizer now, not a regex.** It
  decides which sha256 hashes the shipped policy must carry, and it was wrong
  in four ways that each put a wrong hash in: `</script>` as a literal misses
  the legal `</script >` and hashes two scripts as one (CodeQL's
  `py/bad-tag-filter`); `<script([^>]*)>` ends the start tag at a `>` inside a
  quoted attribute value; `"src=" in attrs` calls `data-src=` external and
  `SRC = "…"` inline; and a commented-out `<script>` earned a hash for code
  that never runs. `html.parser` settles all four, and a test pins them. The
  two hashes `app/index.html` actually produces are unchanged, so the shipped
  policy is untouched.
- **The latest-ref writes moved out of the render phase.** Four hooks kept a
  callback or a snapshot current with `ref.current = value` during render,
  which is unsound under concurrent rendering. Each now writes in an effect —
  safe in every case, because the only readers are async continuations and DOM
  event handlers, which cannot run between render and commit.
- **`useElementSize` no longer measures twice.** The explicit first
  `setSize` beside `observe()` duplicated the initial callback a
  ResizeObserver delivers on its own for a rendered element, still before
  paint.
- **Two memoised lists stopped invalidating themselves every render.** The
  letter and join views built their `occurrences` array with `?? []`, handing
  the dependent `useMemo`s a fresh identity on each pass; the workbench context
  value omitted two callbacks it reads.
- **The replay button no longer sits on the writing.** A line that hits its
  width cap collapses the box to the aspect of the ink — at 390 px a
  29-character sentence is 25 px tall — and the ↺ hanging bottom-right inside
  that box landed on the last letters, on the Federprobe and on the Lesart
  check alike. The box now reserves the height its caller asked for wherever
  the button exists, so the writing keeps its ground and the button gets its
  own; measured on the live page, the button sits 39 px (Federprobe) and 28 px
  (Lesart) below the ink instead of inside it. Nothing else moves: a surface
  without the button still hugs the writing exactly as before.
- **The glyph bench's fixture export let a Laufform overwrite the chart row it
  was supposed to sit beside.** Every variant of a key was written into the same
  `<glyph_key>/` directory, and because the rows come back ordered by
  `(glyph_key, variant)` the Laufform (variant 100) ran last and won. A Laufform
  is a median over word occurrences — no chart cell, no stylus path — so the
  bench could not re-derive it: the first re-export after the LF11 write came
  back with 44 crashes out of 84 index entries. The export now takes only rows
  that carry a stylus path, which is the property the bench actually needs and
  catches an untraced form variant too, and it names each row it left behind
  instead of shrinking quietly (#516).
- **The same export merged into its output directory instead of replacing it.**
  Glyph keys changed shape when migration `0017` dropped the position suffixes,
  so the June root's `A-final` directories had been sitting beside current ones
  ever since, indistinguishable from live fixtures — 136 directories serving 84
  index entries. The root is replaced on every export — built in a staging
  sibling and swapped in at the end, so a failure partway through costs neither
  the old baseline nor a usable new one — and the index now records each row's
  `variant` so a second row on one key is visible (#516).
- **Two glyphlab tests were asserting against glyph keys that no longer exist.**
  They loaded `i-initial` and `longs-final`, suffixes migration `0017` dropped,
  and passed only because the June fixture root still carried them — in CI they
  never ran at all, since the fixtures are gitignored and the module skips
  without them. They now use `i` and `longs` and name their source, because
  those keys live in both roots since `0017` and a bare lookup was resolving to
  the wrong script (#516).
- **The bench run directory is ignored where the benches actually write it.**
  Both bench READMEs are invoked from the repo root and write to `runs/dev/…`,
  which resolves to `<root>/runs/` — a path neither of the two package-scoped
  ignore rules (`tools/wordbench/runs/`, `tools/glyphbench/runs/`) ever
  covered, so a full run left its whole output tree sitting in `git status`.
- **The InkSight and route-G development split is reproducible again.**
  `dev_ids()` turned the frozen `TRACEBENCH_DEV_IDS` frozenset into a tuple
  without sorting on the InkSight side, so the key order of `frames.json` and
  the run log differed between two runs over identical inputs — a measurement
  artifact that was not byte-reproducible. Both routes now sort, and both are
  pinned to the same order by a test, because the two are compared word by
  word. The guarded import that silently fell back to a ten-id literal (the
  split has nineteen) is gone with it: it dated from before `tools/tracebench`
  existed and could only ever fire as a run that measured half the words
  without saying so.
- **Jumped-to headings hid under the taller mobile header.** #504 grew the phone
  bar from 82 to 121px when its two nav rows took the 44px touch floor, but the
  fragment targets kept a 100px scroll margin — so a jump-list entry on
  /schriftkunde, or a `?g=` deep link into the Tafel, could land its heading
  behind the sticky bar. The margins now clear the real bar and switch at `sm`,
  where the nav collapses to one row, instead of at `md` (#505).
- **The touch sweep claimed more coverage than it had.** Four holes, each of
  which let a real violation pass unseen: it skipped every `opacity: 0` element,
  which is exactly how MUI lays a native input over a Switch; it measured the
  quiz only mid-round, so the setup chips and the whole results screen were
  never seen; it excused any interactive SVG group as the known Schreibtafel
  shortfall rather than the tiled letter cells alone; and it treated every
  underlined link as running prose, which silently exempted the Schriftkunde
  jump list — navigation, not prose. Closing them raised the swept population
  from 217 to 255 and turned up 18 controls under the floor (#505).
- **Eighteen more controls were under the 44px floor**, found once the sweep
  stopped lying to itself: the fourteen jump-list entries on /schriftkunde, the
  two quiz setup chips, the worksheet's switch rows and the results screen's
  confusion pills. The jump list and the switch rows grew real height — an
  invisible target would have overlapped the row above in a wrapping list, and a
  switch is tapped by its label; the rest keep their drawing and take the floor
  from `hitArea()` (#505).
- **Three ways the sweep could still report green while blind.** The results
  screen was reached by answering at random, so a lucky correct pick left the
  confusion pills unrendered and unmeasured — it now forces a wrong answer
  first. The Schreibtafel exception covered every failed probe on a matching
  cell, so a cell that lost its height would have stayed "known"; it is now
  scoped to the shortfall §9.3 actually excuses (narrow width, full height,
  above the 24px WCAG baseline). And a declared screen state that could not be
  reached was logged and skipped while the run still exited 0; it now fails
  (#505).
- **The run could contradict itself in its last two lines**, printing the count
  of known shortfalls and then „all reach the floor". It now says all *other*
  targets do (#505).
- **Twelve controls were under the binding 44px floor.** The sweep found them
  once it stopped consulting a list: the four Lesart example chips, the Tafel
  step buttons, „Lesetafel als PDF", „Als PDF herunterladen", „Zur Startseite",
  the landing hero's „Schreiben →" and its replay line, the wordmark and the two
  footer links. All fixed without moving a pixel of the drawing, except the
  header area links, which take the floor from real padding — on phones the bar
  stacks into two rows whose centres sit 28px apart, and an invisible overlay
  there would have made adjacent targets overlap by 16px. Wrapped chip rows
  needed their `rowGap` raised for the same reason: 28px chip plus 12px gap is a
  40px pitch, so the lower row reached over the upper one and won its taps
  (#504).
- **The quiz setup hint sat at 13px, under the binding 14px floor.** It renders
  only for settings that actually offer a choice, which is why the measuring pass
  of the previous round walked past it and reported the site clear; the run that
  makes the sibling rule binding caught it. Now `variant="caption"` like every
  other hint (#504).
- **`npm run build` was failing on `main`.** The sitemap `lastmod` for
  `/schreiben/uebungsblatt` still read 2026-09-02 while its copy changed on
  2026-09-03, and the guard that holds those two together is part of `prebuild` —
  so every branch cut from `main` inherited a red frontend build. Bumped, with
  the prerendered „Stand" line that follows from it (#504).
- **The Übungsblatt page's sitemap date was left behind by its own change.**
  #499 rewrote `worksheet.ts` but not the `<lastmod>` that the prerender prints
  as that page's visible „Stand" line. The guard added in #483 caught it on the
  next build, which is what it is for (#503).
- **A deploy no longer hands returning visitors a white page.** The SPA shell
  carried no `Cache-Control` at all, only `Last-Modified`, so browsers cached
  it heuristically at ~10 % of its age; after a deploy that stale shell asked
  for `/assets/` hashes which `try_files … =404` no longer knows.
  `location = /index.html` now sets `no-cache` — deliberately not the sister
  project's `no-store`, so the measured 304-with-zero-bytes path survives; the
  reason stands as a comment, because the next sync will want to "fix" it back
  (#497).
- **`npm ci || npm install` in the app image is gone.** The fallback turned the
  one thing `npm ci` exists to catch — a missing or out-of-step lockfile — into
  a silent re-resolve, so the image could ship dependency versions no checkout
  and no CI run had ever seen (#497).
- **A Vorschrift line the ruling is too narrow for no longer vanishes without a
  word.** An ordinary German sentence — „heute schreibe ich Dir aus
  Straßburg.“, 37 characters — produced a completely blank A4 sheet at the
  Sütterlin preset, and the only hint sat in a closed „Mehr dazu“ popover that
  named a different number (website audit 2026-09-02). Now the line keeps its
  row, the row is marked in the preview with its number, and the field says
  „Zeile 1 ist mit 37 Zeichen zu breit für 6 mm Mittellänge — es passen etwa
  23.“ The Lineatur itself stays untouched: no scaling, no re-wrapping at a
  word boundary (author's decision 2026-09-02) — a Vorschrift that no longer
  sits exactly between its lines has stopped being a Vorschrift. The counts are
  measured, not guessed: how many characters fit comes from that line's own
  composition, and the help text's estimate from `AVG_ADVANCE_UNITS`, the
  composer's own average over a–z. Both stay honest about being estimates —
  a line of m holds fewer than one of i (#499).
- **The text field's own two caps stop taking their share in silence.** A row
  longer than 60 characters was cut and rows past the twelfth were dropped, both
  without a word — the same defect the too-wide line had, one layer up. Now
  „Zeile 1 ist auf 60 Zeichen gekürzt — eingegeben waren 68.“ and the rows past
  the cap are named with the ones the sheet has no space for, in the order of
  the field and with consecutive runs collapsed to „Zeile 4 bis 15“ (#499).
- **The help text promises what the sheet can keep.** „Höchstens 12 Zeilen mit
  je 60 Zeichen“ quoted the text field's cap while 20 characters already ran off
  the row; it now computes from the chosen Mittellänge and page margin — 18
  characters at 6 mm, 44 at the Kurrent preset's 2,5 mm — and the prerendered
  crawler page states the same figure instead of a placeholder (#499).
- **An empty sheet says why, and cannot be downloaded.** 99 parts of Oberlänge
  fit no row on A4 and produced a blank but eagerly downloadable page. The three
  ratio fields now carry a `max` of 6 and clamp on blur (typing past a number
  input's `max` is accepted by every browser), and a page without a single row
  explains itself over the preview and holds the PDF button (#499).
- **A printed sheet explains its own mixed script.** With Kurrent or Offenbacher
  chosen, the Vorschrift is still set in Sütterlin — the only script written out
  so far. A line under the text field says so, and the sheet's footer prints
  „Kurrent · 2 : 1 : 2 · Vorschrift in Sütterlin“, so a printout on the table
  needs no popover to be understood (#499).
- **The ratio heading stops breaking after its first colon.** „Verhältnis ·
  Oberlänge : Mittellänge : Unterlänge“ wrapped mid-ratio in the 340 px panel
  and left a dangling colon at 360 px; it is now an overline plus its own
  caption line, the colons bound with non-breaking spaces (#499).
- **The origin gate's documentation said the admin route was covered by the
  Transform Rule. It was not.** A Worker subrequest to a host in the SAME zone
  skips that zone's Transform Rules, so the rule that stamps `X-Origin-Secret`
  for `api.kurrentschrift.ink` never reached the `fetch()` inside the Worker —
  `/api/health` still answered `off` after the rule went live. The Worker now
  stamps the header itself from a secret binding (`off-seen`, then `ok` once
  armed), and `frontend-stack.md` §5 records the finding instead of the
  assumption. This is what the `off-seen` verdict was built for: the measurement
  caught it before arming the gate could have taken the admin down (#495).
- **The IndexNow workflow survives its first run.** Three findings from the
  rollout in both repos: IndexNow verifies a new key file asynchronously and
  answers `403 SiteVerificationNotCompleted` for a while — the submission is
  now retried for up to ten minutes before the run fails visibly; the
  submission body goes through a file instead of a command-line argument (ten
  URLs fit either way, but anyplot's full sitemap did not: ~260 KB against
  Linux's 128 KB cap per argument, and curl never ran); and the key-file
  readiness probe records the real HTTP status — curl already prints `000` on
  a transport failure, so the previous `|| echo 000` logged `000000` (#494).
- **The word round drew every loop interior solid.** A pen stroke's silhouette
  is an exterior ring plus the counters it encloses — the `Z` of "Zorn" ships
  155 + 36 + 16 points — and the arm file flattened them into independent
  shapes, so the page filled each one and the writing came out a blob wherever
  it has a loop. The rings now stay grouped per pen stroke and are drawn as one
  `fill-rule="evenodd"` path, the same contract the SPA has always used
  (`app/src/lib/svg.ts::ringsToPathD`). Caught by the author on the first page
  he opened, before any round was judged.
- **A flat ring list is refused rather than read as a single-ring shape.** That
  is the shape of the bug above, and it parses perfectly — it would have failed
  silently on every screen with a loop, which is the one thing a judging
  session cannot afford. The arm format is now 2 and names the old one in the
  error, so an arm gets re-produced instead of judged.
- **The process pages were two adoptions and up to twelve days behind.**
  `verfahren.md` carried the chain as v3 and the index tree as v4 while the
  page itself said v5; the Lotse ledger knew neither the L-U ruler
  re-baseline nor the written Laufform map, and InkSight and Nullprobe had
  no row for either. All four pages now say what they measured and on which
  ruler cap, and the overview gains a „seit" column (#489).
- **Two headline pairs whose base nobody could name.** The root behind the
  `aug30` numbers was never declared a re-baseline, so it is marked as one:
  numbers from `aug30` on compare only with each other until the author can
  say where that export came from. A second dated note records that the
  roots lying in a working tree are the `aug14` export and do not reproduce
  the standing headline. From now on every headline names its `exported_at`
  and root digest (#489).
- **Five adopted mechanisms had no glossary entry.** Zonal rejection and
  the ratchet have been the chain's default since v5, the tail runout is
  the Lotse's first adopted constant, and the advance calibration carried
  the largest single drop of the word ruler — none of them was looked up
  anywhere. The Klassenregel entry listed six classes where
  `core/compose.py` carries fourteen; it now indexes the constants and
  names them as the source (#489).
- **Stale status headers and index rows.** `tintenfolger.md` still claimed
  no `FOLLOW_*` default had been adopted, two chain versions after the whole
  guard stack became the default; two docs used status words outside the
  small vocabulary; `eigenhand-erfassung.md` was missing from the structure
  tree and `tools/routeg`, `tools/inkpilot` from the tool inventory (#489).
- **An unsaved Weg no longer vanishes without a word.** Escape, a backdrop
  click and „Schließen" all went straight through the Einrichten wizard and
  dropped whatever was drawn — the one step in the whole project where manual
  work creates ground truth and nobody else can repeat it. All three now ask
  first, naming what is lost and what is not (everything but the Weg
  live-commits), and even a deliberate discard tucks the strokes into
  sessionStorage so the next opening offers them back (#487).
- **A locked glyph says so before the work, not after it.** Tracing on a locked
  glyph ran to completion and then failed with a literal
  `Error: 423 Locked: glyph 'longs' is locked; pass force=true to overwrite`
  in a blue-grey `info` box. The lock is now a chip in the wizard title and a
  warning on the Weg step, and the failure is red (#487).
- **The workbench answers in German, keeping the server's own line.** All 18
  admin surfaces rendered `String(err)` verbatim; `apiErrorText` turns a status
  into one sentence that names the next step, with the raw English detail folded
  into a „Technische Meldung" `<details>` underneath — the sentence answers, the
  detail proves. The 404 branches read the typed status instead of sniffing the
  message for "404" (#487).
- **„Keine Hand an den Vorkommen hinterlegt" no longer greets a fresh Vorlage.**
  With zero occurrences there is nothing that could name a hand, so the sentence
  blamed an impossible cause on every card; `no-occurrences` is now its own state
  naming the next step (harvest) (#487).
- **A join with no authored letters explains itself.** `/admin/uebergaenge?l=x&r=y`
  showed a mute white box although the API reports `missing` — the panel now
  carries the same „fehlend:" chip the word cards have, and a full sentence when
  neither letter exists (#487).
- **„Weg gespeichert." stopped announcing itself on every visit.** The green
  alert stood whenever a canonical existed and nothing was drawn, so opening a
  glyph traced months ago replayed it as fresh news through an assertive live
  region — and stood just as green on a locked glyph. The standing state is a
  quiet present-tense caption now; the event keeps the alert bar (#487).
- **„Tafel öffnen" scrolls the plate into view.** It added ~650px below the fold
  and changed nothing on screen but its own label — on a letter without a crop,
  that button is the only way in (#487).
- **Step 4 no longer sits under a horizontal scrollbar.** A fractional cell width
  rounded up over the edge and clipped „Überlagert", the one cell that answers
  the step's question (#487).
- **Eigenhand: `semicolon` was printed as a word.** The view kept its own copy of
  the key-to-character map and had drifted by two entries; it is derived from the
  glyph registry now, so the class of bug is gone rather than patched. The
  „Quoten" panel also printed its own title as its caption (#487).
- **The Auftragskorb protocol can no longer be re-enacted after a rejection.**
  `check_transition` fell back to the stored fields, so a rejected row — which
  keeps its old `understanding`/`stage`/`resolution` on purpose — accepted a bare
  `{"status":"done"}` and put the just-rejected restatement back in force. Every
  required field is now read from the PATCH alone
  (`docs/proposals/optimierungs-werkbank.md` §5.1) (#487).
- **Every focusable control on the public site now shows where the keyboard
  is.** MUI's `ButtonBase` sets `outline: 0`, so quiz answers, chips and icon
  buttons were pixel-identical focused and unfocused — the quiz simply could
  not be played from a keyboard, and Lighthouse cannot see it (`focusable-controls`
  is a manual audit). One theme rule on `MuiButtonBase`, `MuiChip` and `MuiLink`
  draws the 2px viridian ring that `PaperCardLink` and the header nav already
  had, instead of twelve per-component fixes. Measured over a real Tab walk of
  /quiz, /federprobe, /schreiben/uebungsblatt and /tafel?g=n: 4 of 38 stops
  showed a ring before, 30 of 38 after — the rest carry MUI's own focused field
  border or the Schreibtafel's cell-fill rule (#485).
- **Links in running prose are recognisable as links again.** They differed
  from the surrounding text by colour alone, and by 1.35:1 at that, with the
  underline appearing on hover — i.e. never for keyboard or touch (WCAG 1.4.1).
  `MuiLink` now underlines always and runs in the contrast-derived
  `viridianText` (5.15:1 on the paper ground); the three prose pages gave up
  their private `proseLink` constants so the rule cannot drift again. Header and
  footer keep their own undecorated chrome (#485).
- **Seventeen places under the binding 14px type floor.** Specimen captions
  rendered at 12.16px, the landing status marks at 13.6px, and every MUI
  `size="small"` chip, button and toggle at 13px. Lifted centrally in the theme
  plus two ad-hoc `fontSize` values turned into `variant="caption"`; the
  sanctioned 13px overline stays. The landing's „Lesen" CTA — the only
  Lighthouse contrast failure of the start page at 3.72:1 — now sets its label
  in 600, which makes 19.2px count as large text and clears AA without leaving
  the period tone #40826d (#485).
- **The 404 page had no footer and reported nothing.** A dead end is exactly
  where a visitor needs the Impressum link and the three areas, so the footer is
  back; and the page now sends a `page_not_found` event with its path, the only
  way to notice that something on the web links here wrongly (#485).
- **`/write/word` keeps the 4-decimal contract it documents.** The pipeline
  rounds what it stores, but composition multiplies those inputs apart again, so
  1,363 of the 3,777 numbers in `?text=lesen` shipped as
  `0.015600000000000001` — noise below the contract's own resolution, paid for
  in wire bytes on the API's most-requested origin route. A recursive walk at
  the serialisation boundary (`core/rounding.py`, called where the Cache-Control
  header is already set) puts it back: identity 46,440 → 30,570 bytes (−34.2 %),
  gzip-6 13,864 → 10,840 (−21.8 %), for 0.96 ms median over that payload against
  a ~52 ms compose. `core/compose.py`, the stored rows and the golden parity
  fixture are untouched, and the fixture rebuild's bit-exact gate rounds through
  the same function so it measures the row, never the serialisation (#481).
- **`apiFetch` gives up on a request that never answers.** It retried a
  502/503/504 and a thrown `TypeError` and nothing else, so a stalled connection
  or a Cloud Run boot past a minute produced neither — the spinner in
  `BootStatus` and `WrittenWord` span forever and the retry button never
  appeared. Every attempt now carries its own `AbortSignal.timeout` (20 s, 30 s
  for `/write/word`, overridable); an abort retries like a network error and,
  once the attempts are spent, surfaces as `ApiError(408)` instead of a raw
  `TimeoutError` (#481).
- **Five status constants Starlette renamed, and the warning filter that should
  have caught them.** Four `HTTP_422_UNPROCESSABLE_ENTITY` and one
  `HTTP_413_REQUEST_ENTITY_TOO_LARGE` sat in error paths although
  `filterwarnings` turns our own deprecations into errors: Starlette warns with
  `stacklevel=3`, so the warning is attributed to `fastapi.routing` and every
  module-anchored rule looks past it. A fourth rule matches on the message and
  pins neither module nor category — starlette 1.6 promptly moved the warning
  off `DeprecationWarning` onto its own class, which a category-pinned rule
  would have gone blind to. The 413 branch also gained the test it never had
  (#481).
- **Four skills that were unusable as written.** `/verify-api` swept `/hands`
  and `/diagnostic` as public reads (both answer 401 since they were placed
  behind the open-core gate) and drove five lines with the positional
  `n-medial` key that migration `0017` removed; `/verify-migrations` offered
  only Docker and a web-container path, neither of which exists on the
  author's machine, so the gate CLAUDE.md calls mandatory before every
  Alembic push could not actually be run; `/optimize-glyphs` crashed on its
  own spot-check command (`KeyError: no fixture 't-medial'`) and invited a
  silent re-export of the frozen fixture root; `/start` recommended
  `alembic upgrade head` against what is the shared production DB. Each fix
  was verified by running it (#484).
- **A raw NUL byte made a TypeScript file binary to git and grep.**
  `SpecimenStrip/payloads.ts` joined its cache signature on a literal NUL, so
  `file` reported the source as `application/octet-stream`, every diff on it
  read `Bin 0 -> 2722 bytes`, and the licence audit's payload sweep skipped
  it entirely. The separator is now a comma — same job, and the file is text
  again (#484).
- **The crawler's quiz page no longer offers scripts and difficulty levels
  the site does not have.** Its option list advertised Kurrent, Offenbacher
  and three handwriting levels that the setup panel has hidden since #447,
  so bots and AI answers read a Kurrent quiz with three levels — against the
  page's own title. The option tables moved into `sections/quiz/
  quizOptions.ts`, which the React-free prerender now reads too: one
  `offersChoice` rule, one set of facts, for the SPA and the crawler alike
  (#483).
- **Erlass and Rundschreiben of 1941 were swapped on the Schriftkunde page.**
  The Normalschrifterlass of 3 January was Bormann's circular ending the
  broken PRINT types; the school ban on Kurrent came as a decree of the
  education ministry to 1 September. The page claims every statement is
  sourced and its own timeline said it correctly three paragraphs down. Two
  further claims now follow `docs/schriftkunde/` as well: groundwood paper
  from the MIDDLE of the 19th century, and the Sütterlin as a simplified
  Ausgangsschrift — same look-alikes, not the same proportions (#483).
- **The Lesen hub promised an explanation for every miss.** The quiz explains
  the documented look-alike pairs and never a whole word („no explanation is
  better than an invented one“), so the paragraph now names the pairs it
  really covers (#483).
- **The README described a data model that migration 0017 removed.** It called
  the library unit `(glyph, position, variant)`; the key is `(style, glyph,
  variant)` and the word position has been pure render context since the R2
  position removal. It was the only document saying otherwise.
- **The Lesart vocabulary can be loaded at all.** The batch endpoint read
  before it wrote — a `SELECT … WHERE gen = ? AND (key, word) IN (<batch>)`
  over the generation as it grew — so the load got slower the more of it was
  done: 0.42 s for the first 5 000 words, 16.2 s once 80 000 were in, which
  extrapolates to minutes per batch and hours in total against Cloudflare's
  100 s origin cut. It is now one `INSERT … ON CONFLICT DO NOTHING` per chunk,
  dialect-aware and paged under asyncpg's 32 767 bind parameters, and the
  reported `inserted` count is what the statement actually added. The whole
  718 665-word vocabulary now loads in 144 flat batches — 0.21 s the first,
  0.27 s the last, 0.18–0.41 s across the run, 34 s in total (#477).
- **A 67-character compound no longer kills the run.** Two words the igerman98
  expansion produces are longer than the `lesart_forms.word` column, and the
  API refuses the entire batch that carries one — batch 17 of the first
  production attempt died on it. The bound now lives once, as
  `core.lesarten.WORD_MAX`, the loader drops what exceeds it and says how
  many, and the server keeps its 400 as the defence for every other client
  (#477).
- **The loader prints the seconds each batch took.** The number that grew is
  the one the first two attempts had no way to see (#477).
- **The Lesart page called a reading „wohl eindeutig" while it had no
  dictionary to look in.** Live, `GET /lesarten?text=Muhme` answers
  `{"readings": [], "dictionary": null}`, and the page printed „Kein Wort im
  Wörterbuch sieht dieser Lesart zum Verwechseln ähnlich — sie ist wohl
  eindeutig" with the note that the dictionary was not loaded right
  underneath it — a conclusion drawn from an empty shelf, and worse than a
  visible outage because a genealogist would have believed it. The two
  states are exclusive now: without a dictionary the page says so once and
  points at what it can still do (write the guess, show the confusable
  pairs), and the provenance line appears only where words actually came
  from. The decision is a pure function with its own test over all five
  states, so „no dictionary" can never fall back into „nothing looks like
  it" again. Loading the vocabulary itself remains the author's step
  (`tools.lesarten.sync` against the shared database) (#476).
- **„Lesetafel als PDF" produced no PDF at all.** The page showed each chart
  as a plain `<img>` while `useLesetafelPdf` rasterised the same URL with
  `crossOrigin='anonymous'`. A browser keys its HTTP cache by CORS mode, so
  the display image filed a no-CORS entry, the PDF's CORS-mode request was
  answered from it, found no `Access-Control-Allow-Origin` and was blocked —
  the printable sheet to lay beside an old letter, which is what most
  visitors come for, ended in „Das PDF konnte gerade nicht erstellt werden."
  The display image now loads in CORS mode itself, so both share one cache
  entry. A test pins the attribute on the rendered image, and the comment in
  the PDF hook names why it has to live over there (#476).
- **More than half the letters had no „im Wort sehen" link.** The example
  word came from the modern layer of the quiz word bank alone, which left j
  k p q v x y z ä ö ü ß and 19 capitals without the bridge into the
  Federprobe. It is a ladder now: modern bank word, else a historic one
  (marked as such in the link, so „Magd" is not passed off as everyday
  German), else a checked constant. Whether a word shows the letter is asked
  of the shaper instead of the spelling, which is what makes „sein" a ſ-word
  but „Fenster" an ſt-word, and „Buch" no h-word at all — the h there is
  written inside the ch ligature, where nobody can point at it. A test holds
  every letter, capital and ligature to having an example (#476).
- **`shift_registrations` could not reach the deployed API.** It built its
  own HTTP client, and the edge answers a bare `Python-urllib` User-Agent
  with a 403. Reads now go through `fetch_fixtures.ApiClient` — the
  read-only client the archive tool already shares for exactly this reason
  — and the one write borrows its redirect and TLS handling rather than
  restating it. `ApiClient` keeps having no write verb: that is what makes
  it safe to share.
- **The batch write would have renamed the writer.** Its `hand` is a
  get-or-create that overwrites `label`/`era`/`note` with whatever the body
  carries, and `label` is required — so the tool now reads the stored hand
  back and echoes it instead of inventing one.
- **`shift_registrations --api` defaults to the deployed host.** Its old
  `http://localhost:8000` default became unusable the moment the tool
  adopted the https-only shared client, which is right: the admin token
  travels in a header. Same default and `API_BASE_URL` override as
  `fetch_fixtures` and `dbsnapshot`, and nothing is lost — the dev server
  writes the same shared database anyway (#472).
- **Seven word specimens whose rect sat too tight around their word, four of
  them cutting it.** The i-Strich of `einer` and the u-Bogen of `zum` were
  sliced by the top edge of their crop, the last `n` of `regieren` was cut
  by 37 px on the right, and `das` lost the d's entry stroke; `und`, `Wer`
  and `zwei` merely sat below the plate's own clearance. The rects now
  enclose that ink with air, and the comma
  that came in beside `regieren`'s exit stroke is covered by an `exclude` —
  the sidecar's own answer to punctuation at a box edge.
- **`zum`'s crop showed a white block.** Its `exclude` was anchored to the
  old top edge, where it hid the stub of the u-Bogen the rect cut through.
  Over the repaired crop it painted clean paper white and clipped the mark
  the repair had just rescued. An exclude that hides only the word's own
  ink is now dropped with the repair; one that still covers foreign ink
  always stays, even where it grazes the word.
  The cause was the standard itself: `propose_boxes` cuts with a 3 px pad
  measured on the DESPECKLED mask, and a thin Sütterlin diacritic falls
  under the despeckle floor or lands on the border.
- **The changelog gate no longer sits red on every Dependabot batch.** Since the
  fragment rule landed, the CI job „Changelog (fragment)" failed on each of
  Monday's bumps (#468: `no changelog fragment`) — a bot can neither write
  `changelog.d/<slug>.md` nor reach for the `skip-changelog` label, so the one
  way out of the gate was closed to exactly the PRs that have nothing to say.
  The job now skips by PR author (`dependabot[bot]`) the same way it skips a
  labelled PR, because a routine version bump is precisely what the release
  notes leave out anyway; a bump that DOES deserve a line (the peer-dep override
  of #235) still reaches the changelog through the human PR carrying the fix.
- **B writes on instead of restarting at the baseline.** The capital B sat
  in the composer's restart class (`CAP_RESTART_BASES`), so its join
  retraced the bowl and set down again at the Grundlinie — but B closes
  its lower bowl in a b-like Kringel and the plate writes straight on
  from there (Korb #8 plus the author's same-day follow-up: no wave). B
  leaves the restart class and joins `KRINGEL_EXIT_BASES` instead: the
  chart's ~49° coupling stub is cut at the knot as table form, and the
  join runs level from the Kringel into the next letter's upper point.
  Word bench unchanged; the chart-near `Bi` drill pays on the measured
  stub it still writes — the same drill-vs-word tension the b/o Kringel
  round documented (#463).
- **The landing page's scroll-reveal no longer hides sections in print or in
  a browser without IntersectionObserver.** `Reveal` shows its content at
  once where the observer is missing and under `@media print`, so a printed
  landing page carries every section instead of blank space. Website audit
  2026-08-29, Kleinkram (5).
- **The ſ/f reading trap names the right feature.** The Schriftkunde, the
  „Einen alten Brief entziffern" steps, the quiz's two rule sentences and
  the glossary said the long ſ and the f differ „nur im Querstrich". They
  do not: the f carries a loop at the top (and the Querstrich in the
  middle), the long ſ runs to a point — the loop is what the eye sees
  first (owner, 2026-08-29). All four places now say so; `mvp-roadmap.md`
  and the lesefallen catalogue's comment follow.
- **A bare `Grok` or `xAI-Bot` user agent is counted on the bot site,
  not only prerendered.** The nginx `$is_bot` map has served `~*grok`
  and `~*xai` since the prerender path landed, but `AI_AGENTS` — the
  taxonomy behind `bot_fetch` and `asset_fetch` — knew only
  `grok-deepsearch`, `grokbot` and `xai-grok`, so xAI's fetcher sending
  plain `Grok/1.0` (seen on anyplot, 2026-08-19) or `xAI-Bot` (seen here,
  2026-08-28) got the page and left no event. Two bare entries close the
  gap, last among the xAI patterns so the specific ones keep winning;
  mirrored verbatim from anyplot #10808, as the shared taxonomy requires
  (#442).

### Security

- **The site answers with security headers again — starting with a
  report-only CSP.** `kurrentschrift.ink` served none of the six usual headers
  (measured live: no `strict-transport-security`, no
  `content-security-policy`, no `x-content-type-options`, no
  `x-frame-options`, no `referrer-policy`), while the sister project carried
  all of them. `app/security-headers.conf` now holds them, written against the
  sources this site actually has — every one of them justified in the file.
  `script-src` gets by **without** `'unsafe-inline'`: the two inline scripts in
  `index.html` (the hero preload warmer and the Plausible stub) are allowed by
  sha256, and `tests/test_csp_policy.py` recomputes those hashes from
  `index.html` so the policy cannot silently drift from the page it protects.
  `style-src` keeps `'unsafe-inline'` because Emotion has no other path. HSTS
  is 180 days without `includeSubDomains` and without `preload`. The policy
  ships as `Content-Security-Policy-Report-Only` for one week and is switched
  by shortening the header name (#497).
- **The API host stamps `nosniff`, a `Referrer-Policy` and HSTS on everything
  it answers.** `api.kurrentschrift.ink` is a second public host — SVG renders,
  crop images, JSON — and it carried none of them. A lean ASGI middleware
  (`api/security_headers.py`) sits outside both gates, so the origin gate's 403
  and the rate limiter's 429 get them too, and an `Exception` handler covers
  the one response Starlette writes outside every user middleware: the
  unhandled 500. HSTS has to be repeated here precisely *because* the apex
  policy leaves `includeSubDomains` off — the header is keyed to the hostname
  of the response that carried it, so the apex says nothing about this host.
  Deliberately no CSP there: `/docs` and `/redoc` load their bundles from a CDN
  and run inline scripts, so a policy worth setting would break the API's own
  documentation (#497).
- **A CSP report never carries a visitor's text into the log.** The public
  pages put what was typed into the URL — `/federprobe?text=…` is shareable by
  design — and a violation report quotes `document-uri` verbatim. Query and
  fragment are cut off before anything is logged or memoised, so a security
  measure does not become a transcript of what strangers wrote (#497).
- **Nothing named `.env` can reach a build context or a source upload any
  more.** `.dockerignore` listed `.env`, `.env.local` and `.env.*.local` — a
  `.env.staging` or `.env.production` fell straight through, and `app/` had no
  `.dockerignore` at all, so `COPY . .` carried the app's `.env` (which holds
  `VITE_ADMIN_TOKEN`) into an image layer. All three ignore files now say
  `.env*` (#497).
- **The apex Worker no longer forwards a caller's own `X-Origin-Secret`.** Its
  headers are cloned from the incoming request, so while the secret binding was
  unset a client could supply that header and have it passed to the API — which
  made the documented "unset binding stamps nothing" untrue and, worse, would
  have let an unarmed `/health` probe report a spurious `off-seen`, corrupting
  the one measurement the whole rollout hangs on. The header is deleted before
  the binding is applied. **The Worker needs a redeploy for this line to take
  effect**; the repo copy is otherwise the deployed bytes (#495).
- **The direct `*.run.app` address no longer bypasses the edge.** Both Cloud Run
  services stand with `ingress=all` — there is no load balancer, and one would
  cost more per month than the project — so the API answered on two addresses,
  and everything Cloudflare enforces (the rate-limiting rule, the WAF, the
  cache) was one URL away from being skipped; the 2026-09-02 audit measured a
  `run.app` response without a single `cf-` header. A Cloudflare Transform Rule
  now stamps `X-Origin-Secret` onto every request it proxies for
  `api.kurrentschrift.ink`, and `api/origin_gate.py` answers everything else
  with 403 — before the rate limiter, before `require_admin`, before any
  database query. It is not authentication: the header says "you came through
  the front door", nothing about who you are, and `api/auth.py` still decides
  what a caller may do. **Unset means off**: without `ORIGIN_SECRET` in the
  Cloud Run environment the check is inert, which is what lets the code ship
  before the rule and the secret exist and is also the rollback — take the
  variable off the service, then promote the resulting revision, because
  traffic is pinned to a named one: no new build, but two commands, and
  `api/origin_gate.py` and `frontend-stack.md` §5 carry them. `/health`
  stays exempt because the deploy's
  pre-traffic smoke probes the candidate revision on its `run.app` tag URL,
  which by definition never passes the edge, and `/seo-proxy/…` stays exempt as
  belt and braces on the crawler path. `/health` also reports `origin_gate`
  (`off` · `off-seen` · `ok` · `missing` · `mismatch`, never the value), so
  every route into the service — the `api.` host, the apex `/api/*` behind
  Cloudflare Access, the site's nginx, the raw `run.app` — can be checked
  BEFORE the gate is armed: with the Transform Rule live but the gate still
  off, each path that must keep working has to answer `off-seen` first.
  Break-glass over the direct URL now needs both `X-Admin-Token` and the origin
  header; both live in Secret Manager (#493).
- **The rate limit now covers every route, not only the compose path.** A
  second, much wider token bucket per client (600 requests per minute, burst
  120, `PUBLIC_RATE_LIMIT_PER_MIN`) sits in front of the whole API — GET and
  HEAD included — beside the narrow one that guards `/write/word*` (60/min,
  burst 20). The narrow bucket left the rest of the surface open: `/write/glyphs`
  batches up to 80 keys, every catalogue read hits the DB, and nothing stopped a
  script from walking the API in a loop and running up the bill or saturating
  the three instances (owner decision, 2026-09-02). Both are checked by one
  middleware, narrow first, so a request the narrow bucket refuses does not also
  spend a wide token, and the 429 names the limit the caller actually broke.
  A middleware rather than route dependencies because a dependency reaches only
  the routes it is written on, runs after routing (so a flood of 404s would cost
  nothing to produce), and never sees HEAD — which must spend a token exactly
  like the GET it stands for, or the limit is one header away from being evaded.
  `/health` stays exempt so throttling a busy client can never turn into a
  failing uptime probe, and `/seo-proxy/…` stays exempt because every
  prerendered crawler page arrives through the site's nginx and therefore shares
  ONE key — a bucket there would throttle the entire crawler funnel and the
  daily bot-serving guard as if they were a single abusive client. Measured
  against a local server: 40 parallel reads of a cached route stay 200; 700
  requests fired in 2 s give 130 × 200 and 570 × 429, the first refusal on
  request 121, exactly the burst. Nothing about a 200 changes — the limiter
  counts at the origin, so edge-cached responses never reach it and only cache
  misses spend a token, and no header, `Vary` or cache class of a response it
  lets through is touched (#490).
- **Four runtime packages of the API image were lifted out of 29 advisories.**
  `pip-audit` over `uv export --no-dev` — exactly the set `uv sync --frozen`
  installs in the image — reported starlette 1.0.0 (7, among them an
  unvalidated Host header before `request.url` and `request.form()` without
  `max_fields`/`max_part_size`), cryptography 48.0.0 (4, including exponential
  blowup on certificate chains, on the path that verifies the Access JWT),
  aiohttp 3.13.5 (14, among them an SNI bypass) and pyasn1 0.6.3 (4). Now
  starlette 1.6.0, cryptography 50.0.1, aiohttp 3.14.3, pyasn1 0.6.4;
  `pip-audit` after: 0. Exploitability here was limited — no `UploadFile`,
  `request.url` only ever `.path` — but a web framework six minor versions
  behind its fix is not something to argue case by case (#481).
- **`/write/word` is rate limited per client.** It is the one public read whose
  cost the caller sets: a unique text misses every cache by construction, and a
  unique 155-character request was measured at 0.80 s TTFB and 1,653,798 bytes,
  which with `--concurrency=15` saturates an instance and scales the service. An
  in-process token bucket (60 per minute, burst 20, `WRITE_RATE_LIMIT_PER_MIN`)
  answers 429 with `Retry-After` and `no-store`; `/write/glyphs` and the single
  glyph reads are bounded by the authored inventory and stay exempt. Keyed on
  the rightmost forwarded entry, because the leftmost is client-controlled and
  would let a caller both evade its own limit and poison a victim's bucket. In
  the process rather than at the edge on purpose: both Cloud Run services stand
  with `ingress=all`, so a Cloudflare rule is one `run.app` URL away from being
  bypassed while this one is not (#481).
- **The admin gate is pinned on every write operation, not on a sample.**
  `tests/test_api_public_surface.py` walked GET routes only, so a new POST, PUT,
  PATCH or DELETE that forgot `require_admin` fell through no net — the
  hand-kept list covered 11 of the 33. All 33 are now held against an explicitly
  EMPTY list of public write paths, so opening one has to be argued and named
  rather than forgotten (#481).

## [0.27.0] — 2026-08-28 — Lotse + chain v5 in the tracing duel, the Eigenhand capture chain, the site opened to machines

### Added

- **The SPA shell speaks to unmapped agents, and guessed llms.txt paths
  resolve.** A second assistant protocol (Grok, 2026-08-28) showed the
  remaining discoverability gap: an agent whose user agent is not in the
  nginx `$is_bot` map gets the empty app shell ("insufficient relevant
  content"), so even the prerendered full text stays invisible to it.
  Now the shell itself (`app/index.html`) carries, on every route, a
  `<link rel="alternate" type="text/plain" href="/llms.txt">` in the
  head and a `<noscript>` block with the full llms.txt URL, the complete
  word-render example URL (`text` free, ≤ 160 characters) and the API
  doc links — invisible in the rendered app. Guessed paths redirect to
  the canonical file instead of 404: `/.well-known/llms.txt` on the site
  (nginx, 302) and `/llms.txt` on the API host (`api/routers/seo.py`,
  302, classified public). `robots.txt` additionally names llms.txt and
  the OpenAPI spec in two terse lines at the very top. Doctrine:
  `crawler-richtlinie.md` §3 "Auffindbarkeit"; pinned by
  `seoCoverage.test.ts` (shell), `test_api_http.py` and
  `test_api_public_surface.py` (redirect) (#440).

- **The Write API is now findable from the site itself.** A session
  protocol of an external assistant (2026-08-28) showed the render
  endpoints failing on discoverability, not on technique: no fetched
  page named the API host, and assistants' fetch tools typically allow
  only URLs that already appeared in a fetched page — so a URL read
  from source code, an elided path in the README, or the bare
  `/llms.txt` convention never cleared the gate. Now the full example
  URL `…/write/word.svg?text=lesen` — with the note that `text` is a
  free parameter (≤ 160 characters) — stands in the prerendered prose
  of `/federprobe` and `/schriftkunde` (`apiExampleLine` in
  `prerender.ts`), the Tafel recipes and `llms.txt` say `text` is free,
  `llms.txt` is linked by full URL from every prerendered page's footer
  (crawler-facing only — deliberately not in the SPA footer humans see),
  and both `robots.txt` files (site and API host) point to it beside
  the `Sitemap:` line.
  Doctrine: `crawler-richtlinie.md` §3 "Auffindbarkeit"; pinned by
  `prerender.test.ts`, `seoCoverage.test.ts` and `test_api_http.py` (#439).

- **A whole word as an image, and a count of what assistants fetch.**
  `GET /sources/{id}/write/word.svg?text=…` draws the composed word the
  way `WrittenWord` does in the browser — letter silhouettes filled,
  the generated joins stroked at their width with round caps — on the
  script's ruling (`api/glyph_svg.py::word_svg`); same input contract as
  `/word`, letters without a canonical stay gaps, a text with nothing to
  draw is a 404 that names the missing keys. The Tafel recipes and
  `llms.txt` list it. And a second bot-site event, `asset_fetch`: the
  analytics middleware now reports every single-asset read by a
  recognised assistant or crawler — a letter as SVG or JSON, a word as
  SVG or JSON, a chart crop — with `asset`, `source` and `key`
  (glyph_key or the requested text, capped at 80 characters) beside
  `assistant`, `kind` and `status`, so the dashboard answers which
  letters and words assistants asked to see. Batch reads and the
  inventory are not counted, and a browser never is, so the site's own
  visitors (Federprobe, quiz crops) cannot inflate it. Plausible needs
  the goal `asset_fetch` and the properties `asset`/`source`/`key`
  registered (dashboard step, Todoist). Tests: word.svg (glyphs +
  connector, 404, 422, the pure renderer), the route classifier table,
  the event payload, the SPA/curl exclusion, the middleware mapping
  including a 404 read (#437).

- **The Schriftkunde speaks to machines: key figures as data, and the
  letters themselves as images.** An assistant that fetched the
  prerendered pages rated them well and named what was missing — the
  angle convention lived only under Grundbegriffe (a chunk of the
  Offenbacher card alone read "75–80°" next to "Kante 15–20°" and could
  take one for the other), no machine-readable figures, and no way to
  see a letter. Three answers. (1) Every angle in the script cards and
  the worksheet presets now names its reference itself ("75–80° zur
  Grundlinie (90° = senkrecht)", "Federkante 15–20° zur Schreiblinie —
  der Federwinkel, nicht die Schräglage"). (2) Each script carries a
  typed `data` block in the locale (`slantDeg`, `lineature`, `pen`,
  `stroke`, `penAngleDeg`, `lineatureAlt`), rendered on the Schriftkunde
  prerender as JSON-LD (`ItemList` of `DefinedTerm`s with
  `PropertyValue`s carrying two distinct units — slants in "Grad zur
  Grundlinie (90 = senkrecht)", the pen angle in "Grad zur Schreiblinie
  (Federkante, nicht die Schräglage)") AND as a visible
  JSON code block — HTML→Markdown converters drop `<script>` and keep
  `<pre>`, which is why the head alone was invisible to the reviewer;
  a test holds numbers and prose together and requires "zur Grundlinie"
  on every slant. (3) New `GET /sources/{id}/write/glyphs/{glyph_key}.svg`
  draws the written form of one letter server-side from the same
  silhouette rings the JSON carries, on the script's ruling (baseline
  solid, midband dashed), as `image/svg+xml` with the public cache class
  (`api/glyph_svg.py`; declared before the JSON route so `e.svg` is not
  swallowed as a key). The Tafel prerender and `llms.txt` carry the
  retrieval recipes — inventory, public-domain chart crop (PNG), written
  form (SVG), geometry and whole word (JSON) — with the `e` as the
  worked example. `write-api.md` documents the route (#436).

- **Crawler page reads are counted on a second Plausible site,
  `bots.kurrentschrift.ink` — never on the visitor site.** The
  prerender path is the one place a crawler's read is visible (no
  JavaScript, no Plausible script), so a middleware in `api/main.py`
  reports every `/seo-proxy` request to `api/analytics.py`, which holds
  the user agent against anyplot's `AI_AGENTS` taxonomy (kept identical
  by decision) and sends a `bot_fetch` event with `assistant`, `kind`
  (`user_directed` = a person asked their assistant to open the page, a
  reader; `index`/`search`/`training`/`inspection` = corpus building),
  `path` and `status` to Plausible's Events API — fire-and-forget, never
  in the response path, a middleware rather than a dependency so a 404
  is recorded as a 404. Two traps anyplot found by watching events
  vanish are built in: events travel under the neutral
  `kurrentschrift-server/1.0` (Plausible drops every crawler UA) and
  carry the FIRST valid forwarded address (`api/request_context.py`,
  `visitor_ip` — Plausible drops events carrying the server's own IP).
  Active only in production (`BOT_ANALYTICS` overrides), so a dev run
  never writes to the live bot site. Twenty tests pin taxonomy order,
  payload, sender agent, visitor IP, status, the disabled state and the
  middleware's public-path mapping. `httpx` joins the runtime
  dependencies. The Plausible site itself (goal `bot_fetch`, properties
  `assistant`/`kind`/`path`/`status`) and Cloudflare's AI Crawl Control
  are dashboard steps — documented in `frontend-stack.md` §6 and
  `crawler-richtlinie.md` §3/§4 (#434).

- **Crawlers get prerendered pages — every public route, the anyplot
  way.** Search engines, AI assistants and their user-directed fetchers,
  link previews: none execute JavaScript, and the SPA handed each of
  them the empty shell with the home title on every URL. Now
  `app/nginx.conf` carries anyplot's `$is_bot` map VERBATIM (owner
  decision 2026-08-28 — one list for both sites, changed in the same
  breath) and proxies a mapped user agent to the API's
  `/seo-proxy/{route}`, which serves the page
  `app/src/lib/seo/prerender.ts` rendered at build time from the locale
  catalogue: head (title/description from `seo.ts`, canonical, OG/Twitter,
  JSON-LD — `WebSite` on the home page, `BreadcrumbList` below), the
  body in the page's DOM order (Schriftkunde in full, the landing with
  the honest per-script status, both hubs, the Impressum; the four tools
  as a described selection plus a note that the tool itself runs in the
  browser), a site nav on every page, a footer with the Stand date (the
  sitemap's `lastmod` for the route) and the in-band rights note, and a
  `noindex` 404 that answers with status 404 (the shell answered 200 —
  a soft-404). The files are committed under `app/prerender/` and
  shipped in the API image, so serving is a file lookup — no DB, no
  template, nothing a crawler can make expensive. Humans keep the SPA at
  the same URL. Guards: `prerender.test.ts` (every route has a page; the
  content pages mirror every locale leaf or name it in a SKIP; the
  committed files byte-match a fresh render with nothing extra; head,
  marker, nav and rights note on each page), `tests/test_api_seo_proxy.py`
  (route → file, 404, no path tricks reach the disk), and — because the
  path is invisible to humans — a daily `bot-serving-check` workflow
  against the Cloud Run origin (prerender per route for Googlebot, a
  preview bot, ClaudeBot/ChatGPT-User and twelve user-directed fetchers;
  the machine files and `og.png` served directly; the trailing-slash
  redirect relative and clean; the 404 status; the SPA control), adopted
  from anyplot where it ended four silent weeks of 502s for every
  crawler. nginx also gains `charset utf-8`, exact-match bypasses for
  `robots.txt`/`llms.txt`/`sitemap.xml`, a static-file regex location
  (the site card must be the file for a preview bot, never the proxy),
  the trailing-slash rewrite with `absolute_redirect off`, and the
  upstream TLS verify depth that caused anyplot's incident (#433).

- **The Schriftkunde gets a Markdown mirror for clients without
  JavaScript.** `/schriftkunde.md` is the full, citable text of the
  page as a static file — generated at build time
  (`npm run schriftkunde:md`, wired as `prebuild`) from the same locale
  catalogue the page renders, in the page's DOM order; images and the
  live-written specimens appear as per-script description lines with
  the Koch plate's public-domain source linked. The head carries the
  canonical link, a deterministic Stand date (the sitemap's `lastmod`
  for `/schriftkunde` — no `new Date()`) and the `ai-train=no`
  reservation in-band, since a raw file circulates without its
  robots.txt context. Three Vitest guards pin it: every locale string
  leaf must be mirrored or named in `SKIP_PATHS`, the committed file
  must byte-match a fresh render, and the head must keep canonical +
  Stand + reservation. nginx serves it as `text/markdown;
  charset=utf-8` with a `Link: rel="canonical"` header (deliberately
  no noindex, and deliberately NOT in sitemap.xml — it is an alternate
  representation, not a page); `llms.txt` links it in both sections,
  and the seoCoverage route check is hardened to word-boundary matches
  so the `.md` line cannot stand in for the page link. The Dockerfile
  builder moves to `node:22-alpine` (the prebuild imports the `.ts`
  renderer via Node's native type stripping; Node 20 is EOL and
  `engines` demanded ≥ 22 anyway) (#430).

- **The landing hero is written by the engine.** The brand word
  „Kurrentſchrift" is no longer a font specimen: `HeroWritten` renders it via
  `WrittenWord` (GET `/write/word`, the same Sütterlin ductus as `/federprobe`),
  closing the engine-swap seam the design system had documented as „Font jetzt,
  Engine später". Honest fallback per the Schriftkunde pattern: a cold backend
  (2.5 s), a fetch error or any missing glyph brings back the GLKurrent
  show-font with the travelling nib, and the caption switches with the mode so
  the page never claims a live synthesis over a static font. The word area
  reserves its aspect ratio before the payload arrives (no layout shift either
  way — an inline-block baseline strut that silently stretched the fallback box
  is fixed alongside), the viridian flourish now starts at the actual write end
  (`onResolved.writeEndMs`, a new additive field), and `index.html` warms the
  composition via a landing-only, production-only fetch preload. Verified in
  the browser against a mock of the deployed payload: engine, error, missing
  and slow paths, desktop + mobile, reduced motion (#426).

- **The three scripts state their status outright.** Hero caption (engine
  mode), scripts intro, a status tag on each card („in aktiver Optimierung" ·
  „noch nicht begonnen") and the roadmap note now say plainly that Sütterlin is
  written and under active optimization while Kurrent and Offenbacher have not
  started yet (#426).

- **A drift guard couples the SEO surfaces.** `app/src/routes/seoCoverage.test.ts`
  pins paths.ts ↔ `seo.ts` ↔ `sitemap.xml` ↔ `llms.txt` ↔ `robots.txt`: one seo
  entry per public route (+404), unique titles/descriptions, sitemap locs equal
  to the route set with well-formed `lastmod`, every content route linked from
  `llms.txt`, robots announcing the sitemap (#426).

- **Own-hand strips keep their colour; the rulings are dropped on request.**
  Author's decision 2026-08-27 after the first phone capture showed the
  blue-plane trick alone does not hold (rulings at 0.72 against 0.90 paper in
  the stored plane; the test sheet had come out of a monochrome printer, and
  only the colour difference still separated them). `ingest` now files an
  RGB strip for a colour capture (`scan.mode: rgb`), keeps the blue plane as
  the working plane for fiducials, QC and previews (`estimate_warp` +
  `warp`: one transform for plane and colour), and the strip image route
  gains `?lineatur=ohne` — a DERIVED view (`crop.without_rulings`: blue plane,
  every still-cyan pixel lifted to paper), computed on request; greyscale
  strips come back unchanged. The Eigenhand view shows that view by default
  („Lineatur ausblenden", switchable). Stored bytes are never touched.
  Doctrine in `eigenhand-erfassung.md` §6/§7.2 (#425).

- **Eigenhand view: from the Bestand to the evidence.** Author's request
  2026-08-26 after the first strips went online: the strip panel gets a
  word search (substring, case-insensitive), and the coverage grid becomes
  the way in — a written glyph cell or join chip is clickable and turns
  the panel into a gallery of the written words holding that item (word
  crops, paged by 24). The listing (`GET /eigenhand/strips/{hand}`) now
  states every box's coverage items — the same `coverage.word_items` the
  Bestand counts — and takes `?wort=` / `?item=` filters; `item` accepts a
  join, a positioned glyph, or the bare glyph key of a grid cell, which
  stands for every position (`coverage.matches_item`, `is_item_filter`).
  Every image takes a shared zoom (¼ · ½ · 1:1 · 2× per stored pixel) and
  opens in a Lupe with a free scale on click. Doctrine in
  `eigenhand-erfassung.md` §7.2, phase 4e in §11 (#424).

- **The Übergangsraum weight table lives in the shared DB — the Werkbank shows
  the Erstbeleg- and Ausbau-Quote and prints the weighted queue, like the
  terminal.** Author's decision of 2026-08-25: the DERIVED table (coverage
  item → summed corpus weight) may leave the machine that built it; the
  consult-only corpus bytes stay gitignored and out of the DB. Migration
  `0026` adds `eigenhand_uebergangsraum` — ONE hand-independent row holding
  the complete Soll universe (corpus items ∪ the curated pool's items at 0,
  exactly the set `pool.soll_model` computes locally, so the server needs no
  pool) plus provenance (list checksums, `en_weight`, filter constants,
  `pool_sha256`). `tools.eigenhand.universe --push` (or `--push-only`,
  `--dry-run`) sends it to `PUT /eigenhand/uebergangsraum`, idempotent on a
  content hash; a different build replaces the row whole — the one eigenhand
  write that overwrites, because the table is one indivisible build and the
  previous one is derivable and archived (`tools.dbsnapshot.fetch` now
  carries it as `eigenhand/uebergangsraum.json`). `GET
  /eigenhand/uebergangsraum` serves it with provenance; `GET
  /eigenhand/bestand/{hand}` and `POST /eigenhand/sheets` read the same row,
  so the displayed queue and the printed Bogen agree. Targets come from the
  one derivation on both surfaces, `coverage.soll_from_weights`. Doctrine
  rewritten in `eigenhand-erfassung.md` §4/§7.1/§8.1/§11, the glossary, the
  tool reference and — as the author asked — an addendum in the corpus
  `SOURCE.md` (repo ≠ storage location; the aggregate is admin-gated, never
  public, excluded from any open-data release) (#420).

- **A cut strip says which hand, which sheet and which day it is from.**
  `S0001` alone did not identify one: a single plan serves all three scripts,
  so that id exists for every hand, and a redo prints it again on a later
  sheet — the attempt suffix only counts within one sheet. A drawer of cut
  slips was therefore resolvable only through the Kartei and the DB, which is
  exactly what the drawer case has lost. The same line now carries hand, sheet
  and print date right-aligned at the other end of the Schnittband. Two short
  runs at opposite ends rather than one long one, so the middle of the top pad
  stays clear of an overshooting ascender; and it costs the import nothing,
  because `_printed_mask` already blanks everything above the ascender line,
  which is where the line sits. Tests pin that both ends stay inside the cut
  band, never overlap even for a long hand id, and stay in the masked zone (#413).

- **The written strips themselves, in the DB and in the workbench.** The
  bookkeeping made the admin view possible; this makes it show the actual
  writing (owner, 2026-08-24: the strips should be visible in the admin
  area like a chart crop, without landing in the repository). Migration
  `0025` adds `eigenhand_strips` — its own table, PNG column deferred
  everywhere, so a Bestand query never drags ~350 KB per Fassung along —
  plus `eigenhand_hands` for a hand's STANDING setup (nib, ink, paper,
  device) and the effective per-row copy of it on `eigenhand_fassungen`.
  The chart's model could not be followed: `sources.chart_path` points at
  committed bytes on disk, which the reserved own-hand dataset can never
  be, so the bytes travel the other way — admin-gated, `private,
  no-store`, never public, never in the repo. Word crops need no storage
  of their own: the strip remembers where its crop started in millimetres,
  the sheet's layout says where each word box sits, and `core/eigenhand/
  crop.py` cuts it out on demand (full strip height, on purpose — the
  ascenders and descenders are the point). `/admin/eigenhand` gained the
  standing setup and a Streifen panel that loads a Fassung on click and
  any word of it with one more (#410).

- **Repo plus archive restore the own-hand tables — as a check, not a
  hope.** The owner's requirement (2026-08-24) after the strips moved into
  the DB: a lost database must be recoverable from the public repo and the
  private archive alone, table contents and strip images. The archive
  stays the master, and `sync --from <archive snapshot>` replays it —
  the SAME push code as the everyday sync, so the restore path cannot rot
  unnoticed. `sync --mit-streifen` (opt-in) carries the images, skipping
  by sha256 what the server already holds, refusing a filed strip whose
  bytes no longer match its Kartei record, and — after pushing everything
  that is there — failing loudly when an accepted Fassung has no filed
  strip at all: on the restore path a silent skip would report success
  while leaving strips out of the DB (Copilot review). `--from` reads the
  archive as one LAYERED tree — the named snapshot plus its siblings,
  newest first — because `snapshot.py` files incrementally and only the
  first snapshot is ever self-contained; reading one directory restored
  one increment and called it done. The standing setup rides along in
  every snapshot now and is pushed when the server has none, so all four
  `eigenhand_*` tables really do come back. `tools/dbsnapshot` takes the
  `eigenhand_*` tables along WITHOUT the blobs plus a `strip_hashes`
  manifest — the mechanical check that DB and archive have not drifted
  apart. Drilled 2026-08-25 against a throwaway PostgreSQL with the
  working copy deleted in between (1 Bogen, 3 Fassungen, 3 strips back;
  hashes identical; a word crop cut from a restored strip; the second run
  wrote nothing), and pinned as a test that runs the whole chain against
  the real API (#410).

- **`tools.eigenhand.setup` — the standing nib/ink/paper, typed once.**
  Ink, paper and nib are photometric parameters of a whole campaign, not
  details of one import: change them mid-campaign and the corpus splits
  into cohorts that cannot be compared on stroke width or darkness. The
  tool writes the server record and caches it next to the local data root,
  so `ingest` defaults to it at a desk with a scanner and no reason to be
  online, and only a deviation has to be typed. Every Fassung still
  records the effective values it was written with — a real change should
  be a visible break in the data, not something to reconstruct (#410).

- **The own-hand Bestand in the workbench, and the Bogen printer with
  it.** The capture chain's bookkeeping moves into the shared DB (owner,
  2026-08-23: the DB may hold which Streifen exist how often — the crop
  is not needed for that), which is what makes an admin view possible at
  all: the counts need no pixels at all, because a strip id plus the
  committed plan already names the words. (The strips themselves followed
  a day later, admin-gated — see the strip entry above; when this landed
  they were still local-only.) Two tables (`eigenhand_sheets`, `eigenhand_fassungen`,
  migration `0024`) hold printed Bögen with their layout and one verdict
  per printed row — no pixels, `png_sha256` names a local file without
  containing it. `/admin/eigenhand` shows what a hand holds: strips
  belegt/unterwegs/geplant, Fassungen, Bögen, and which glyphs and joins
  are written out of how many the plan can produce — capitals, digits and
  signs each in their own class — plus a printer that composes the next
  Bögen and hands back their PDFs. Six admin-gated endpoints under
  `/eigenhand/*`; uploading a scan deliberately stays a local step. What
  the API is handed, it re-checks: an uploaded layout must name the Bogen
  its route names (the PDF is re-rendered from it and a scan registered
  against it — the same check `apply.py` makes locally), its hash is
  derived rather than believed, and every verdict must name a row that was
  actually printed. A Fassung is a Beleg: without that last check a
  verdict for a Bogen nobody printed would have inflated the counts
  (Copilot review) (#407).

- **One compute layer for the capture chain, two persistences.** The pure
  half moved from `tools/eigenhand` to `core/eigenhand` — the frozen strip
  plan, the page geometry, the PDF writer, the coverage bookkeeping, the
  Bestand and the Bogen composition — because the API serves it now. The
  seam between server and terminal is the KARTEI SHAPE: `tools/eigenhand`
  reads it as `kartei.json`, `EigenhandRepository.kartei` builds the same
  dict from the two tables, and everything behind it cannot tell them
  apart. So `python -m tools.eigenhand.report` and the admin view cannot
  disagree about one hand, and both print Bögen through the same
  `compose_sheet`. `streifen.json` gained format 2: it now carries the
  shaping form of every planned word whose spelling differs
  (`Amtszeit` → `Amts|zeit`), append-never like the strips, so the plan is
  readable without the curation source. Two new local tools close the
  loop: `sync` pushes the counts up over the admin API (never a DB
  connection, never an image), `pull` fetches a Bogen printed in the
  workbench down to disk so `ingest` can register a scan against it (#407).

- **One guarded helper for every Bogen path, and guards that mean what
  they say.** `--sheet` reaches four Eigenhand CLIs and is interpolated
  into a path in each of them, so it now passes `store.check_sheet_id`
  (plain `B<nnnn>`) and every `<hand>/blaetter/<sheet>/` is built by
  `store.sheet_dir` — the hand id and the sheet id are checked in one
  place instead of four. All three guards in the module match with
  `fullmatch` rather than `match`, because `$` also matches BEFORE a
  trailing newline: `mn-suetterlin\n` passed the hand-id guard until now.
  The sheet id spells its digits `[0-9]` instead of `\d`, which takes
  non-ASCII digits (Copilot review, PR #407) (#407).

- **Cyan rulings that a colour scan can drop, and more air for the flat
  scripts.** The guide lines print in pale cyan instead of grey: cyan's
  blue component sits at paper level, so `ingest --channel auto` reads a
  colour capture through its blue channel and the lines are gone rather
  than merely faint (baseline 0.91 in the blue channel, 0.75 as greyscale
  — better than the grey in both capture modes). Black and iron-gall ink
  come through at 0.10/0.14; blue ink lands on the 0.55 threshold, so the
  operator README asks for black or brown. Strips are never shorter than
  28 mm, the surplus split above and below the row block, which gives
  Kurrent 6.2/5.2 mm of padding instead of 4/3 — and the row pitch now
  derives from the strip height plus a fixed 5 mm gap, so the paper
  between two strips is the same for every script. The printed strip id
  and word label moved further from the writing band without the strip
  growing: the three vertical zones were shifted against each other, their
  sum unchanged (#406).

- **Buffer in every box, faint rulings, a printed legend, and stacks of
  sheets.** Five corrections from writing practice (owner, 2026-08-23):
  the packing filled rows to 180.0 of 180 mm, so a word could run out of
  room mid-stroke — it now keeps 15 mm in reserve and `boxes_for_row`
  hands that reserve back to the boxes in proportion to word length, so
  every word gets 10–44 % over its estimate rather than only the last one
  on the line. The advance model was raised with it (a Sütterlin lowercase
  is a full x-height, not 0.85), which re-baked the strip plan — nothing
  had been written yet, so this was the last moment for it. The sheet now
  prints its own faint `CAPTURE_STYLES` ruling theme instead of the app's
  reading theme, every value well above the importer's ink threshold, so a
  printed line can never count as ink; the page is marked identically at
  both ends (a vertical tick above the first strip, mirroring the one
  below the last); the verdict caption moved above the first cut line
  instead of sitting level with the first strip; the label hints `|` and
  `*` are spelled out in a footer legend; and `sheet.py --sheets N` prints
  a whole session's stack in one call, with no strip on two sheets (#406).

- **A cut format for the strips: wider row gaps plus cut marks in the
  margins ("Schnittband" · "Schnittmarken").** Every row now carries a cut
  rectangle of fixed columns and fixed paddings, so the strips of a style
  all come out at one height and one width (Sütterlin 185 × 29 mm) no
  matter how many words a row holds. The row gap grows from 5 mm to 12 mm
  — it has to carry two cut lines now — which puts 5 mm of free paper
  between neighbouring strips and 7 rows on a Sütterlin sheet instead of 9.
  Marks are printed in the page margins only: ink inside the cut rectangle
  would end up in the training data. The vertical cuts are marked in the
  gaps between strips rather than at the page head, where a hairline
  blurring into a Passmarke on a scan would drag its centroid and with it
  every millimetre the importer computes; for the same reason the first row
  starts at y = 22 mm. The strip id moved into the cut rectangle's top pad
  so a cut strip stays attributable on its own, while the verdict box stays
  outside it. `ingest` crops exactly at the cut rectangle, so the paper
  strip and the filed `streifen.png` are the same object (#406).

- **A per-row verdict box on the sheet ("Stiftmarke"), read back at
  import.** Every printed row now carries one 5 mm box in the right
  margin, captioned "ok" once above the first row, so a row can be judged
  with the pen the moment it is written instead of from memory at the
  screen: a cross or check means accepted, an empty box means rejected.
  The column sits at x = 199 mm, clear of the writing area (the frozen
  strips fill its full 180 mm) and clear of the corner fiducials, which
  only occupy the page corners. `ingest` reads the box off the rectified
  page (ink fraction of the inner area, printed outline excluded, a stray
  speck stays below the threshold) and the Siebung page pre-selects the
  verdict, marked with a "Stift auf dem Blatt" chip and overridable at any
  time; a stored click always wins over the seed. One box rather than two
  keeps the sheet to a single pen movement, and a forgotten tick fails
  towards re-writing the strip rather than filing an unreviewed row. This
  is the only input allowed to pre-fill a verdict — it is a human
  judgement, unlike the QC flags, which stay warnings. The mark rides
  along in each Fassung's `meta.json` for the audit trail (#406).

- **Eigenhand coverage progression, a digits-and-punctuation pool layer,
  and strip-plan wave 1.** `tools/eigenhand/progression.py` answers "after
  10, 20, … strips, how often has every glyph and join been planned?" with
  cumulative per-checkpoint counts (bucketed klein · gross · ligatur ·
  ziffer · zeichen), quotas against the shared Soll model and a `--json`
  export for repeatable optimisation loops. Coverage now counts detached
  glyphs (digits, punctuation) as glyph-position items, and the pool gains
  a `zeichen` layer of real-text carriers (years, a date, a price, signs
  at words) plus capital-C and bare-q carriers the progression run
  surfaced as gaps. A hard per-glyph floor (`pool.GLYPH_MIN_PLANNED = 3`,
  phase A2) now guarantees that EVERY glyph — letter, ligature, digit,
  sign — is planned at least three times regardless of its text frequency,
  before the frequency-driven build-out starts; a wave too small to satisfy
  it names the leftovers instead of failing silently, and every
  `progression` run closes with the check line. Wave 1 of the strip plan
  (strips 61–120) ships committed: after 120 planned strips every registry
  glyph — all capitals, all ten digits, all thirteen signs — carries at
  least three planned recordings (666 distinct joins, 99.5 % weighted
  Erstbeleg quota). The PDF writer's
  literal-string escape is now WinAnsi-aware so German quotes, dashes and
  the typographic apostrophe survive onto printed labels (#406).

- **Eigenhand-Erfassung: the complete tool chain for collecting the
  author's own hand as training data** (`tools/eigenhand/`, proposal
  `docs/proposals/eigenhand-erfassung.md`, glossary section
  „Eigenhand-Erfassung"). A curated, wave-growing word pool of real
  words (`corpus.py`, seeded from the §9 MVP words, the 63 Abb.-19
  bench words, the full quiz bank plus hunted rare-join, high-frequency
  German and tagged English layers) is partitioned deterministically
  and append-never into row-sized strips (`pool.py`: weighted set-cover
  start coverage, deficit-driven even build-out, repetition damping —
  breadth before repetition), weighted against the local Übergangsraum
  built from consult-only frequency corpora
  (`data/corpora/frequencywords-2018/`, bytes gitignored, SHA256-pinned
  fetch script; `universe.py`, `gaps.py` for curation candidates).
  `sheet.py` prints A4 Bogen PDFs (dependency-free PDF writer twin of
  `app/src/lib/pdf.ts`; lineature presets pinned against
  `app/src/lib/lineatur.ts`; corner fiducials with an orientation
  donut; per-row strip ids; multi-attempt rows via `--repeat`) plus a
  `layout.json` sidecar as the importer's sole geometry contract.
  `ingest.py` rectifies scanner or phone captures (scikit-image-only
  fiducial detection and homography, 300 DPI working space, QC flags as
  warnings only), `page.py` renders the offline Siebung review page
  (humanbench pattern: data URIs, resume state, uid-keyed result), and
  `apply.py` files ONLY accepted rows as self-attributing strip
  recordings (printed strip id and word labels inside the crop,
  `meta.json` with words, geometry, session and checksums; rejections
  are recorded pixel-free in the Kartei). `kartei.py` keeps the local
  manifest with derived strip states, `report.py` reports Soll/Ist
  (weighted Erstbeleg/Ausbau quotas, print queue by weighted repetition
  gain), `redo.py` queues re-recordings (`--retire` withdraws), and
  `snapshot.py` backs everything up incrementally and create-only into
  the private archive clone (dbsnapshot discipline, shrink refusal).
  Wave 0 of the strip plan (60 strips, 253 distinct words) ships
  committed; five new test files pin the preset port, the PDF bytes,
  the shaped-coverage facts, a synthetic render→distort→rectify round
  trip (±0.5 mm) and the Kartei state machine. Own-hand bytes stay out
  of git by owner decision (open-core reservation) — documented in
  `data/samples/own-hand/SOURCE.md` and reconciled across
  `datenablage.md`, `mvp-roadmap.md` (M1/M2 superseded) and
  `handmodell-stufenplan.md` §H5 (#406).

- **The campaign's measurement liturgy becomes documentation and a
  standing tool: werkzeuge.md learns the tracebench/follow loop, and
  the k0-protocol evaluation ships as `tools/tracebench/k0eval.py`**
  (session retro 2026-08-21, points 2+3). `werkzeuge.md`'s bench
  section — which still called `tools/tracebench` "geplant" — gains
  the standing five-step round liturgy the §14 entries have been
  running since `aug19`: extras + bit-exact fixture fetch first, the
  pinned follower run on the soll-stack convention with
  `--candidate-out`, the dev-19 file-provider scoring with
  `--compare`, the reference-free 63-word k0 protocol, and the
  sensors/Augenschein tools. The k0 evaluation itself — per word the
  soll distance against the composition soll through `ductus_soll`
  (the one soll pipeline since K0-S), `aiou` against the frozen mask,
  paired totals, the standing −0.003 aiou-loser gate and the
  stroke-identity classes every identity gate reads — had been
  re-written as a scratchpad script every round and died with each
  container; `k0eval.py` is the durable form, with the paired
  classification factored into a pure `pair_rows` and pinned by unit
  tests over a `tmp_path` fixture tree. Glossary: the `aug20`-coined
  „k0-Protokoll“ finally gets its entry (themed section +
  Schnellindex) (#404).

- **Chain K-D, the ink corridor: closed as objectless after v4 by its
  own pre-registered object test — no implementation, a positive
  finding about the route's state** (§14 `aug21` „Kette K-D"; the
  final item of the author's campaign sequence). The corridor idea
  (a keep-out zone around the extended ink the path may not pierce)
  predates the K-C measurement, and rung 0 — an excursion inventory
  over the existing v4-base and v5-contender candidates, no solve —
  shows the target class is gone: not a single word of the 63 reaches
  0.35 xh of paper excursion on either candidate (set maximum: zum at
  0.33 xh), while the autopsied aug20 needle class sat at 0.5–0.83 xh.
  The root treatment (K-C dropping the foreign-ink magnets from the
  evidence) outran the symptom ban. The decision rule was declared
  before the number; the inventory ships as a standing repo sensor
  (`tools/tracebench/excursions.py` — per word, the candidate path
  resampled at the ruler's step against the K-C-cleaned evidence ink;
  no DB, no solve), and the revival trigger (a future inventory or arm
  showing a new paper-needle class → the barrier with a fresh
  pre-registration and the author's named unter lock-in risk) is
  registered in §7.9 (#402).

- **Chain K0-S: the soll-source autopsy vindicates the metric, ONE
  soll pipeline is built, and the K0-Z-R resubmission passes every
  gate — with the old zwei trade inverted** (§14 `aug21` „Kette
  K0-S"; the campaign step after K-E). The daß autopsy settles the
  aug20 two-soll-sources find: both pipelines always shared the bench
  counters, and the divergence was input geometry alone — the guard's
  aug19 soll read the chain INIT (chart anchors + generated
  connectors), which squeezes the d-head loop closure into a
  flattened sliver that the 0.15-xh detector correctly counts as
  retrace + touch, while the canonical composition crosses cleanly
  there. The divergence map (ladder rung 0, no solve) shows it was a
  pattern, not an outlier: 40 of 63 runs diverge, and EVERY d word
  (die, das, der×3, laden, daß, die-2, Feinde) carries the daß
  signature. The measure, one knob (`FollowWeights.soll_source`,
  `--soll-source`, default `init` = byte-identical): `composition`
  feeds the structure guard's soll from `composition_strokes` — the
  item→strokes builder factored out of `ductus_soll` (the metric's
  counting is byte-identical through it), run-restricted so a
  deferred mark can never drag a foreign letter's body into the run.
  Budget stays the init count, round counts stay the candidate count,
  the target comes from the canonical source. Measured on the ladder
  (identity spot 4/4 byte-equal incl. daß): the atomic soll guard on
  the new source reaches soll distance 85 → 80 with zero worse words
  and a near-byte-neutral dev-19; **ratchet + zone 0.55 on the new
  source — the K0-Z-R resubmission — reaches 85 → 77 (7 better, 0
  worse), a moved-words aiou median of +0.059, a dev-19 aiou median
  gain of +0.0216 (the campaign's largest), worst per-word dtw loss
  +0.0014, net crossing defects 22 → 19, marks/retrace unchanged —
  and zwei's aug20 trade (+0.0142 dtw for ink) inverts to −0.0100
  dtw WITH ink gains: its magnets were the foreign ink v4 has been
  dropping since.** Both aug20 tears are thereby measured as
  resolved, not waived; adoption of the winning rung as the Kette v5
  stack awaits the author's go (everything stays declared-off until
  then). Ledger row on the Verfahrensseite, §7.9 rows updated (#401).

- **Chain K-E, per-stroke ink assignment stage 1 (the mark-claim
  separation): implemented, pre-registered, and measured to two honest
  negatives that heal the named target and refute the width hypothesis
  by byte identity** (§14 `aug21` „Kette K-E"/„Kette K-E2"; the
  author's follow-up to K-C — after the foreign ink, the remaining
  magnet is the word's OWN dark mark, die-2's i-dot pulling the d-loop
  into the V needle, and the same effect flattened is the suspect
  behind the 7 remaining spurious retrace zones at small loops). The
  mechanism, one intervention point in `fit_word_chain`'s field build:
  a composed mark stroke (the assembler's own diacritic criterion)
  claims its dark non-main component within the ruler's 0.6-xh mark
  radius (`MARK_CLAIM_RADIUS_UNITS`, mirrored and test-pinned), and a
  claim moves the component out of the body's distance field and
  coverage pot while the claiming stroke's samples read exclusively
  their component (`_ChainProblem.field_of_sample`/`mark_fields`,
  carried through every re-linearised round; exact analytic gradient
  pinned by finite differences; claim list in the run meta so a silent
  claim cannot happen). One knob `mark_claim` (`--mark-claim`,
  `FollowWeights` + `HarvestOptions`), declared-off. Measured on the
  63-word soll stack in one pinned environment: identity and the
  construction prediction hold exactly (26 claim-free words
  byte-identical; 37 firing claims — i-dots, u-bows, umlaut pairs);
  **die-2 heals on every axis (soll distance 4 → 1, dtw −0.0281, the
  V needle visibly gone)**, die −0.016, net crossing defects 22 → 18,
  spurious retraces 7 → 6, the dev-19 median exactly held — but the
  aiou gate tears at four diffuse losers (auch, schießen, Einen,
  muß-2; −0.013 to −0.027), whose per-pixel autopsy shows BODY
  coverage lost across the whole word width: a basin redistribution,
  not a mark effect. The one-factor conversion **K-E2** (width fields
  stay unsplit — width is a measurement target, not an attractor)
  refutes the width suspicion cleanly: 55/63 candidates byte-identical
  to K-E1, among them two of the four losers, so the driver is the
  distance-field/coverage redistribution itself — gain and loss of
  this formulation are inseparable, the arm-⑨ pattern one layer down.
  Family closed per its own pre-registration; stage 2 (the loops)
  stays unopened per the author's condition; standing rescue paths in
  `tintenfolger.md` §7.9 (the pre-registered humanbench tie-breaker
  case in pure form · a distance-field-only claim · bow-claim
  sharpening). Glossary: „Tinten-Zuweisung per Strecke",
  „Marken-Claim-Trennung"; ledger rows on the Verfahrensseite (#400).

- **Chain K-C: the ink-evidence mask — pre-registered from the author's
  "Flecken" find and measured to a pass on all six gates** (§14 `aug20`
  evening/night; soll distance 107 → **86** over 63 words with 11 better
  and 0 worse, ZERO aiou losers and gains up to +0.099, dev-19 dtw
  median 0.0494 → **0.0453** and aiou median 0.717 → 0.747, worst
  per-word dtw loss +0.0002, Galoppieren 0.233 → 0.038, zwei 0.073 →
  0.056, spurious retrace zones 13 → 7, the 40 words without foreign
  ink byte-identical as predicted, hand-claim check 0 hits; stays
  declared-off until the author's go). The author read the K0-Z-R
  duel page and asked whether paper specks pull the follower off the
  letters; a four-word autopsy plus a code map confirmed it for three of
  the four complaints with numbers (zwei: both w needles terminate
  inside a faint 27/36-px blob, the ratchet's tip INSIDE it;
  Galoppieren: show-through of the sheet's reverse, three of four
  excursions end on a fragment and one point of the i-dot stroke costs
  75 % of the word's dtw and the mark gate; die-2: the attractor is the
  word's OWN i-dot) and found something else for the fourth (unter: no
  foreign ink — the composed e is twice the hand's width, the seed error
  exceeds the anchor budget, and 81 % of the headline is u-bow stroke
  ORDER bookkeeping). The fit sees every component of the frozen mask
  as attractor and coverage target; over all 63 fixtures AREA does not
  separate real marks from foreign ink, DARKNESS does completely (gap
  0.38–0.74). New `tools/pairlab/ink_evidence.py` drops paper-grey
  non-main components from the case's `skel`/`width_map` at ONE point
  per route (after `derive_word`, before the grid fits), identity when
  off or when nothing is foreign; `FollowWeights.ink_evidence`
  (`--ink-evidence`) and `HarvestOptions.ink_evidence`, both
  declared-off; the bench's own mask stays frozen. Glossary:
  „Fremdtinte", „Tinten-Evidenz-Maske"; plan rows A7/K-C and the
  author's corridor idea A8/K-D in `tintenfolger.md` §7.3. The zwei
  fixture's hand trace was refilled (`--only word-instances`) after the
  author added the forgotten i-dot (#398).

- **Chain K0-Z and K0-Z-R: the zonal rejection and the ratchet budget,
  measured to two honest negatives that carry the route's strongest
  numbers — and a two-soll-sources find** (§14 `aug20` night,
  pre-registered arms). The zonal rejection localises a structure-guard
  violation (one-to-one position diff of the class points through the
  same assembler and counters as the budget), pins the free anchors
  around it to the previous geometry, and re-solves the round once —
  saving a bundled repair instead of rejecting it whole. Zone 0 is
  byte-identical to the aug19 run; zone 1.0 rescues 59 of 79 previously
  discarded rounds with the largest ink gain the chain has seen (aiou
  up to +0.154, soll distance 107 → 102, dev dtw median 0.0494 →
  0.0472, dev-19 fully green). The ratchet (budget snaps to every
  accepted round's counts) plus zone 0.55 reaches soll 107 → **99**
  with ZERO per-word aiou losers — and still fails one gate: daß 2 → 3,
  whose autopsy finds the real root one layer down: the guard's soll
  (`structure_zones` on the composed init: 2 retrace zones) and the
  metric's soll (`ductus_soll`: 1) DIVERGE on the same composition —
  the day's "two rulers" pattern again, now on the chain. Both arms
  stay declared-off (`--structure-guard-zone`,
  `--structure-guard-ratchet`); standing rescue: the soll-source
  autopsy, then re-submission with ONE pipeline for budget, guard soll,
  round counts and metric. The evaluation also re-hit the documented
  aug19 gotcha (follow rows carry registration at top level) — caught
  and corrected before any verdict (#397).

- **The operating-point smoothing candidate falls to the window fine
  ladder — the map/sampling family is exhausted** (§14 `aug20` night,
  second Nachtrag). The fine window ladder {0.02, 0.03, 0.04, 0.06} at
  the adopted 0.12 step shows the sub-0.06 windows kernel-quantized to
  one identical rung (a 3-point box kernel on the 0.02-xh grid), and NO
  window without a loser: the 3-point-kernel rung wins Wer
  and makes unter's t-stem X appear but pays at Galoppieren (+1
  spurious, new retrace defects) and mit; 0.06 wins mit (aiou +0.0967)
  but flips Wer (+0.0309). The effects jump non-linearly between rungs —
  Viterbi decision tipping points, not systematics; per-word optima
  would be fishing. Day verdict closed: the route sits in a sensitive
  optimum at its operating point, and the remaining campaign arms move
  to other layers (chain K0 zonal rejection, InkSight, the zone stage's
  p-osculation mechanics) (#396).

- **The smoothing probes close the resolution family: the final coupling
  is the Viterbi's decision granularity** (§14 `aug20` night). The
  announced rescue — an along-path box smoother at counter scale before
  sampling (`smooth_map_strokes`, endpoint-exact, declared off) — was
  built and probed with the full ruler on five words: the fine-step
  drift persists unchanged on the smoothed map (Wer +0.033, window width
  irrelevant), so the coupling is neither economy (v0.19 made it
  invariant) nor emission nor map geometry but the decision granularity
  itself — more samples mean more switching points and different paths.
  The resolution family (v0.18, v0.19, smoothing) is measured out and
  closed: 0.12 stays the operating point, unter's second t-stem crossing
  the standing resolution limit, with no further ladder attempt without
  a fundamentally different solver. Side finding, recorded as its own
  future candidate: smoothing AT the operating point shows mixed, partly
  large effects (mit aiou +0.0967 and dtw −0.0275, muß-2's retrace
  defects heal, unter's t-stem X appears · Wer +0.0309 dtw, Galoppieren
  trades one crossing) — its own pre-registration with a window ladder
  if taken up. §7.9 row updated (#395).

- **Lotse v0.19: the ride economy becomes step-invariant (proven
  byte-neutral), and the resolution ladder's second rejection names the
  final coupling** (§14 `aug20`, pre-registered). The re-denomination —
  per-sample emissions scaled by `step/0.12`, `MAX_RIDE_UNITS` = 0.96
  and `RIDE_DOUBLE_MIN_GAP_UNITS` = 0.48 in xh instead of steps/samples
  — reproduces the v0.17 candidate rows byte-identically on both roots
  (rung 0), so it stays as a neutral foundation that makes future step
  arms measurable at all. The re-submitted ladder rungs {0.06, 0.04}
  fail their geometry gates again with the drift redistributed, not
  removed (Wer +0.031, muß-2 +0.022, new retrace defects): the remaining
  step dependence is the EMISSION fineness itself — finer bridge runs
  emit the map's composition micro-structure along with the wanted
  topology, so structure gain and geometry loss hang on the same
  resolution. 0.12 stays the operating point, unter's second t-stem
  crossing the documented resolution limit. Standing rescue: smooth the
  map at counter scale BEFORE fine sampling (an along-path smoother
  keeps pass offsets like the 0.06-xh t double but eats intra-pass
  wiggle); §7.9 row updated (#394).

- **The t-stem ride autopsy dissolves the completeness gap into a
  RESOLUTION limit, and the v0.18 resolution ladder closes as an honest
  negative with the route's best structure number in hand** (§14 `aug20`,
  pre-registered). The raw composition carries unter's t-stem double
  everywhere — the placement map on the RAW map matches **41 of 41** hand
  crossings (median 0.159 xh), so the composer is innocent: the "gap" is
  `SAMPLE_STEP_UNITS` = 0.12 being coarser than a 0.06-xh crossing pair,
  in the budget's soll and the ride path alike. The pre-registered ladder
  {0.06, 0.04} confirmed the structure thesis exactly (net 5 → **3**,
  unter's last missing heals, a Galoppieren weave falls) but failed its
  geometry gates: the ride economy is sample-denominated
  (`RIDE_DOUBLE_MIN_GAP` counts samples, `BRIDGE_EMIT_FACTOR` prices per
  sample), so halving the step re-prices every bridge and the muß family
  drifts up to +0.035 dtw; 0.04 drifts further — economy, not
  convergence. The fine-emission rescue (decide at 0.12, emit the raw
  map) died in probes: the raw map carries composition micro-structure
  the 0.12 smoothing silently hid (32 spurious on Galoppieren) — the
  smoothing is part of the filter. Standing rescue: step-invariant
  rescaling of the ride economy, then re-submit the ladder; §7.9 rows
  updated, the Karten-Soll-Vollständigkeit glossary entry corrected (#393).

- **The map-soll autopsy dissolves the placement ceiling into a soll
  COMPLETENESS gap, and Lotse v0.17 adopts the reservation veto** (§14
  `aug20`, pre-registered). The placement map over dev-19 matches 40 of
  41 hand crossings against the composed map's ruler soll (median error
  0.150 xh; map-blind only the second X of unter's t-stem double) — the
  evening's "p crosses at v 0.85" turns out to be artifacts of the raw
  double-count enumeration, and the p osculation is a map near-touch,
  not a placement error. The 0.8-window kill at unter dissolves into a commons problem
  of every per-pair COUNT veto (12 events over 1 soll: each single
  removal finds a substitute matcher, the cascade still empties the
  site); the viable semantics is RESERVATION — the ruler soll matched
  one-to-one to the events once per pass, matched events unpairable
  (unit-test pinned). v0.17 measured on both roots: counter-identical
  per word, every gate PASS → adopted per the pre-declared parity rule
  (`UNTWIST_SOLL_MATCHING="reserve"`); the untwist now needs fewer
  mirrors (Galoppieren 15 → 11). Even with reservation the 0.8 window
  stays dead: the second X of unter's t-stem double is a crossing the
  map does not carry (the hand crosses the stem with the descent AND
  the 0.07-xh offset repass — the K1b finding — while the composed bar
  crosses once) — the common denominator of every remaining blocker,
  converted into the named composer arm "Karten-Soll-Vollständigkeit"
  (glossary entry; §7.9 row updated) (#392).

- **The G head ride autopsy resolves the v0.14 tear, and Lotse v0.16
  adopts the "bridges" pin stage with the ruler-soll budget** (§14
  `aug20`, pre-registered before the first dev-19 number). The autopsy
  found the tear one layer lower than every prior hypothesis: BEFORE the
  untwist, the "all" stage keeps the Galoppieren G head crossing and
  rides visibly cleanest — the parity-blind pairwise untwist then
  removes the real X together with its weave duplicate (2 → 0 where the
  hand writes 1; "windows" survived only by parity luck, 3 → 1). The
  v0.15 budget failure dissolves the same way: the raw segment
  enumeration lists every map crossing ~twice (will: 10 raw vs 4
  counted), which is exactly will's false veto — with the frozen
  crossing detector itself as the soll source (pierce filter, arc
  floor, merge) the veto arithmetic comes out right at every probed
  site. The pre-registered four-rung ladder then adopted
  `MAP_RUN_PIN_KNOTS="bridges"` + `UNTWIST_SOLL_BUDGET=True`:
  structure counter-identical to the v0.13 base at every site on both
  the LF3b candidate map and the frozen root, no losing word, p90
  0.1129 → 0.1122, chamfer 0.0410 → 0.0404, four words gain
  −0.0035..−0.0059 dtw and up to +0.0117 aiou, mit's retrace zone
  heals. The zones/all rungs fail their net gate by exactly the one
  Galoppieren p osculation (+1 spurious, placement family) while the
  budget keeps the G head X — their re-submission waits behind the
  K1 p placement arm; the 0.8 untwist window stays rejected with
  mechanism (unter loses all three X because the map does not know
  its crossing places — fourth confirmation of the placement
  ceiling). New glossary entry: Lineal-Soll-Budget (#391).

- **The Laufform night: all three owner-flagged map-form sites (G, W, p)
  resolve into ONE layer, and the topology repair becomes the first
  adopted Laufform arm** (pre-registered §14 `aug19` arms LF1/LF2/LF3/
  LF3b, all measured dry — no DB writes). Two code autopsies first
  overturned both late-evening mechanisms: the W→e join does not balloon
  (the composed W simply sits ~0.4 xh left of the hand's apexes — the W
  Laufform gap), and p is no composer class case — the STORED p Laufform
  lost its pierce to the anchor median (the chart form keeps it; the
  v2.1 retrace filter then rightly drops the tangential X). The ruler
  sweep found exactly two stored rows that delete counted chart
  crossings (h: 2→0 in every slot, p: 1→0) and the LF1 run added a
  fresh third instance (the n=3 G draft) — the plain per-anchor median
  systematically flattens loop closures. LF1 (gap-filling drafts for
  the 15 glyphs without a running form, one knob: evidence floor
  min-n {3,1}) and LF2 (guard = compose the chart form instead of a
  topology-losing row) were honestly rejected on their own gates; LF3b
  repairs the topology instead: anchors blend locally back to chart in
  a 0.5-xh window around the lost crossing, with the smallest t (found
  by bisection) that restores the COMPOSITION-level counted crossing.
  LF3b passed every gate: Galoppieren's composition soll reaches 8 =
  hand agreement (p repaired at t=0.578), marks unchanged, Lotse aiou
  0.7398 → 0.7484, dtw median 0.0585 → 0.0573, net defects 5,
  wordbench 0.108091 → 0.107105 with pair_loss byte-identical — the
  candidate map for the standing v0.14 re-submission. Glossary gains
  Laufform-Lücke, Laufform-Topologie-Wächter and Topologie-Reparatur;
  werkzeuge.md documents the wordbench `--laufform`/`--no-laufform`
  overlay flags. Any DB write of the candidate rows stays behind
  dbsnapshot + an explicit owner go (#390).

- **The v0.14 "all" re-submission on the repaired map refutes the
  map-form hypothesis for that rung** (pre-registered §14 `aug19`,
  redeeming the standing §7.9 rescue rows). On the topology-clean
  candidate map the "all" pinning again wins ink (aiou 0.7484 → 0.7521,
  p90 −0.001, five words' dtw −0.004..−0.009, not a single dtw loser)
  and again breaks structure at the SAME Galoppieren site (net 7 > 5) —
  so the G-head break is a property of the ride through the dense
  G junction complex, not of the map form. Named rescue paths: an
  instrumented G-head ride autopsy under "all", then a selective
  pinning rung (bridges and zone rides separated) as its own
  pre-registered mechanism (#390).

- **Lotse v0.15 (soll-budgeted untwisting): built, measured, honest
  negative — the third independent confirmation of the map-form
  ceiling** (pre-registered §14 "Lotse v0.15 aug19"). The budget
  rule (never untwist a neighbourhood below the map's own
  self-intersection count, fixed 0.55-xh matcher-radius snapshot)
  inherits exactly the map placement errors v0.14 measured: at
  unter's displaced e→r map the real pair dies despite the budget,
  and the radius count lumps will's neighbouring REAL crossing into
  the weave's neighbourhood and falsely vetoes its healed fix. Both
  rungs rejected by their gates; v0.13 (geometry-only, 0.5) stays
  the adopted state, the declared knob and its unit test remain.
  The remaining three duplicates and the "all" rung now explicitly
  wait for the map-form author steps, after which v0.14 and a
  position-matched soll guidance are to be re-measured together (#389).

- **Lotse v0.13 "Entdrillung" adopted; v0.14 (the "all" rung)
  measured with the round's strongest visual proof and rejected by
  its gate** (pre-registered §14 "Lotse v0.13/v0.14 aug19", owner go
  "weiter mit lotse neben ink"). The duplicate autopsy shows every
  duplicate site is a WEAVE (3/5/6 raw intersection events where the
  hand crosses 1/1/0 times), so removal must be pairwise — the
  untwist mirrors the wiggle arc (larger chord deviation; precision
  pinned by a unit test) across the pair's chord, direction
  preserved. Adopted at 0.5: net crossing defects 7 → 6, will's
  duplicate heals; 0.8 killed by its own gate — geometry alone
  cannot tell a weave from a genuinely close REAL pair (mit's t
  double at 0.07 xh), naming the soll-budgeted discriminator as the
  next mechanism. v0.14 (zones and bridges pinned, plus untwist)
  delivers the ink gains (aiou +0.012, 8:1 words better, the
  capital G ridden almost hand-like for the first time — the air
  boxes gone) but flips structure in exactly the two worst map-form
  regions (the G head crossing dies on the form-alien composed G,
  the p invents one): rejected as pre-registered, to be re-measured
  after the map-form author steps, which now pay double. New
  glossary term: Entdrillung (#389).

- **Werkbank word cards: an Abstandsprofil under each word — where the
  composition sits beside the author's line**
  (`app/src/sections/admin/words/distanceProfile.ts` +
  `DistanceProfileChart.tsx`, wired into `WordSpineCard`). For every
  point along the stored trace the curve plots the nearest distance to
  the engine composition's centerlines, in x-heights over the trace's
  ink arc — flat near zero reads congruent, a mountain reads
  off-track, pen lifts appear as dashed markers, and hovering the
  curve pins a probe onto the matching spot of the specimen face. A
  display measure by design, not the duel page's DTW residual: trace
  and composition segment their strokes differently (generated
  connectors, deferred diacritics), so a writing-order pairing would
  report segmentation as error — the caption says so outright, and
  the extra-engine-ink direction stays the overlay's job. Pure
  computation module with vitest coverage; new term "Abstandsprofil
  (Werkbank)" added to the glossary (#388).

- **Duel page: a residual profile per word — where the headline number
  comes from** (`tools/tracebench/view.py`). Below each word's numbers
  table the page now plots, per candidate method, the distance to the
  hand re-tracing along the hand's body arc (in x-heights) — flat near
  zero reads clean, a mountain reads off-track. The profile follows
  the optimal DTW pairing the headline `dtw_xh` averages over — never
  a same-point-count subtraction, which would turn everything after
  the first extra loop into a phantom error — so the curve's mean over
  the pairing IS `dtw_xh` and the chart can never disagree with the
  number it explains. Pen lifts of the hand appear as dashed markers,
  marks stay held out exactly as in the headline, the legend
  checkboxes toggle curve and trace together, display decimation
  keeps each window's WORST sample so a spike cannot be smoothed
  away, and hovering the chart pins an orange probe onto the
  matching spot of the hand's trace in the word image. To feed the
  chart, `metric.DtwResult` now also carries the optimal warping
  path (`pairs`) — display-grade access to the alignment in the
  `classified_pass_points` tradition; every measured value is
  untouched (pinned by the existing metric tests). New term
  "Residualprofil" added to the glossary (#388).

- **Lotse v0.10/v0.11: junction-anchored pinning of the map runs —
  v0.11 "windows" adopted, the k curl is finally traced** (pre-registered
  §14 `aug19`, arms L1d/L1e; owner's visual find: the k's lower curl
  untraced, the capital W riding air, angular runs at r/e). The autopsy
  localized the excursions in MERGED crossing windows (up to 4.3 xh in
  one run at linken's k) whose v0.9 end-only pinning passes the raw,
  locally offset map form through their middle, plus the still-raw
  double-zone rides and bridges. v0.10 (anchors as point knots: offset =
  nearest skeleton branch node minus map self-intersection) was
  measured-and-rejected — a point field shears at exactly the crossings
  it anchors (merge/osculation in dense clusters). v0.11 makes each
  anchor a rigid PLATEAU (0.35 xh) with GLOBAL cluster fusion
  (union-find across passes), so dense clusters translate as a whole
  and every X survives. Adopted "windows" on dev-19: net crossing
  defects 7 (= v0.9) with `cross_missing` healed 3 → 1 — Galoppieren's
  two p-loop crossings return although the composition itself lacks
  them —, crossing position error median 0.116 → 0.066 xh (−43 %),
  aiou +0.008, p90 0.118 → 0.113; honest costs: own dtw median
  0.0578 → 0.0596, paired-vs-chain −24 % → −18 %, and the residual
  spurious class is now dominated by double-drawn X duplicates (4 of
  6, named next mechanism). The "all" rung (zone rides + bridges
  pinned too) failed its gate by exactly one duplicate X and stays a
  named rescue path. New glossary terms: Plateau-Anker,
  Doppel-X-Duplikat (#387).

- **Lotse v0.12 "Plateau-Sehne" measured and rejected — the wiggle WAS
  the crossing** (pre-registered §14 `aug19`, arm L1f). Replacing each
  pass's sub-path inside a fused plateau by its chord was meant to make
  the double-X duplicate constructively impossible; instead it killed
  the missing class (1 → 8) and the retrace zones, because at loop
  closures both passes run tangentially and their chords are parallel —
  only the map's wiggle carries the transversality. Both rungs rejected
  by their own kill criterion; rescue paths (untwisting the smaller
  wiggle arc, asymmetric chord) named in the standing §7.9 table (#387).

- **A1 mark refit re-measured on the 19-row dev set: mark position
  error −73 %** (§7.7 recalibration protocol; no new knob, the same
  opt-in `--mark-refit` variant). Median 0.111 → 0.030 xh, all six
  mark-carrying dev words improve, body and structure byte-neutral —
  the wave-1 win (−55 % on 10 words) generalizes to the 9 new
  tracings. Adoption into the stored chain stays gated on the
  confirmation set, now with 6 instead of 4 paired words (#387).

- **Kette v3: the trace-level spike repair, adopted with a dated
  re-baseline** (pre-registered §14 "Kette K-B aug19"). The §11
  outlier class the owner spotted (the V into the i-dot, the needle
  on the first p — single points jumping 3×+ the stroke's median
  step and back) is repaired on the assembled trace strokes with the
  very detector the statistics layer has used since §11e
  (`tools.pairlab.anchors`; scale-free, runs chorded between
  unflagged neighbours, never snapped to ink, logged) — the A1
  pattern: changes what the trace shows, never what the harvest
  measures. Measured: Galoppieren 0.233 → 0.040 (the spikes carried
  almost its whole residual), the missing i-mark heals (the repaired
  dot falls back under the 0.8-xh mark threshold), retrace-spurious
  13 → 6, touch 25 → 21, no word beyond +0.0016; the one lost
  retrace match is autopsied as a coincidental correspondence inside
  unter's tangle. Chain v3 baseline: dev median 0.0491, p90 0.0894,
  worst muß 0.110, marks 0 — after two pure candidate-layer fixes
  the chain leads the Lotse on median and p90 without a single
  solver parameter moving; the old needle-and-all inspection view
  stays reachable via `trace_repair=False` (#387).

- **Kette v2: the marks-last assembly, adopted with a dated
  re-baseline** (pre-registered §14 "Kette K-A aug19", owner go
  "weiter optimieren"). `HarvestOptions.marks_last` (default True)
  emits a word's diacritic strokes after all body strokes in the
  composed engine order the hand shares; the v1 per-run assembly
  interleaved them between the runs. Measured exactly as
  pre-registered: the four collapse words fall (unter 0.4503 →
  0.0854, muß family −0.12 to −0.14), every other word and every
  geometry column byte-identical — a pure order change. The chain's
  dev p90 drops 0.236 → 0.099 and its worst word is now Galoppieren;
  paired against v2 the Lotse's −18 % advantage disappears entirely
  (Δ-median +0.0007, sign 10:9) — the routes now tie on median, the
  chain leads on p90, the Lotse keeps structure, marks, aiou and
  crossing position. The production re-harvest of the stored traced
  rows stays behind owner go + dbsnapshot. New glossary term:
  Marken-endständige Assembly (#387).

- **The chain's collapse class (unter 0.450, muß ×3 ~0.22) is an
  ORDER artifact of the candidate assembly — proven by permutation**
  (§14 "L2-Rest-Autopsie", corrected same-day after an owner
  question exposed a wrong first attribution). The lifted u/ü top
  bow sits above the 0.8-xh mark threshold and stays in the body;
  the hand (and the engine's composed order, which the Lotse rides)
  writes it LAST, while the chain assembly emits it BETWEEN the
  slot runs. Re-ordering only that stroke — geometry byte-identical
  — drops unter 0.4503 → 0.0854 and the muß family 0.21–0.24 →
  0.088–0.110; a permutation sweep over all 19 dev words finds no
  other order gain. Named top candidate for the Kette:
  marks-last assembly (own pre-registration; changes the frozen
  baseline, hence a declared re-baseline — the Lotse's wins on
  those words partly beat this artifact). The references are clean;
  the earlier "re-trace muß" decision task is withdrawn (#387).

- **The soll-aware K0 guard (`--structure-guard-soll`): built,
  pre-registered and measured over all 63 words** — the named rescue
  path (c) of the production-chain question. Acceptance becomes an
  interval per structure class between the chain optimum's count and
  the composed init's count (x0 through the same assembler and
  counters): movement only toward the soll. Measured against the raw
  chain in one pinned environment: four of five gates pass — seven
  dev words strictly ink-closer (das −0.012, und −0.007, muß-2
  −0.007; dev median 0.0576 → 0.0494), aiou never negative (up to
  +0.11), marks byte-equal, 63/63 ok at ~10 s/word — but the
  structure axis freezes again (soll distance 107 = 107), and the
  round protocol proves why: the round-ATOMIC rejection discards a
  bundled soll-ward repair together with its violation (unter:
  overlap 3 → 2 allowed, touch 3 → 6 forbidden, one solve). Formally
  not adopted; as a production candidate it dominates the two-sided
  guard on every measured axis. Named next mechanism: zonal
  rejection (freeze only the violating zone's anchors), own
  pre-registration (#387).

- **Duel view: a "Feinschliff (nur Anzeige)" toggle** smooths the
  CANDIDATE traces for the eye ((1, 2, 1)/4, endpoints fixed, three
  iterations) — the display-stage consequence of the v0.6 verdict (the
  ruler never sees the pixel zigzag, so smoothing belongs to the
  consumer, never into the measured candidate). The hand reference,
  the mark dots and every number stay raw; the toggle is off by
  default and the page bytes stay deterministic (#387).

- **English style anchored: the Google developer documentation style
  guide becomes the reference fallback for the repository's English
  artifacts** (`sprachregelung.md` §4, owner decision 2026-08-18;
  repository only — the public site is out of scope). The adopted
  core: second person and imperative in instructions, active voice,
  present tense, sentence-case headings, serial comma, descriptive
  link text, timeless wording, inclusive language, alt text, and
  "for example"/"that is" over `e.g.`/`i.e.` in running prose (short
  forms stay fine in parentheses, tables and code comments). Named
  house rules win over the guide: ISO dates, spaced dashes ( — ), the
  narrative rationale style of READMEs and why-comments, untranslated
  German domain terms. Language-neutral mechanics apply to new German
  docs too. Forward-only — no retroactive restyle sweep (measured:
  1,174 spaced dashes and 28 Latin abbreviations in the English
  artifacts alone), and the changelog history is never rewritten.
  Anchored in the `/write-docs` and `/open-pr` skills, in `CLAUDE.md`
  and in `.github/copilot-instructions.md` (#386).

- **Method pages: one register page per tracing-duel route, with a
  shared versioning convention** (`docs/reference/verfahren.md` plus
  `verfahren-kette.md` · `verfahren-lotse.md` · `verfahren-inksight.md`
  · `verfahren-nullprobe.md`; owner request 2026-08-18). Each page carries the method's profile (display
  name, code home, currently adopted constants) and a dated
  version/arm ledger with verdicts and §14 anchors — a register, never
  a second source of truth: every number is a dated quote, the
  evidence lives in qualitaetsmetrik.md §14. The convention: one
  version number per pre-registered arm (the Lotse practice,
  v0.1–v0.9); a method's state is the set of its adopted mechanisms;
  no retroactive renumbering — the chain keeps its historical arm
  names (①–⑨, A1 …), starts at v1 today and only bumps on an adopted
  formulation change; the Nullprobe is deliberately unversioned (a
  control that learns is no control). Indexed in `docs/index.md`
  (tree, quick links, Dokument-Status trigger), new glossary entry
  "Verfahrensseite", pointer in tintenfolger.md §7.8; the stale
  `tintenfolger.md` line missing from the index tree was added along
  the way (#385).

- **The 19-row dev split is live, with a dated re-baseline of every
  standing route** (tintenfolger.md §2.5 activation addendum, owner go
  2026-08-17). The author traced the complete dev assignment (all 19
  occurrences, Galoppieren and das included), so `TRACEBENCH_DEV_IDS`
  now carries the pre-registered §2.5 dev side; the confirmation seal
  on sets A and B is untouched. §14 "Re-Baseline aug17" records the
  new state: identity gate PASS 19/19, chain dtw median 0.0579 (worst
  unter 0.450; the muß class now weighs three-fold at 0.21–0.24, and
  Galoppieren arrives at 0.235 with 5 lost crossings), Lotse 0.0850,
  Nullprobe +1092 % (what the ductus prior buys, re-measured), fusion
  oracle ceiling 0.0491. The wordbench headlines are byte-identical
  (0.108091 / 0.146602), so the ruler change is purely the split
  extension. Findings and the measure plan: tintenfolger.md §7.10;
  the p-descender question (the plate crosses where the template
  retraces) went to the author as a Todoist task (#384).

- **Lotse v0.7 and v0.9 adopted, v0.8 honestly rejected — the
  junction-pinch campaign** (`tools/inkpilot/pilot.py`, all three §14
  pre-registered before their first numbers). v0.7 widens the adopted
  ride-double trigger's effect into a zone
  (`RIDE_DOUBLE_ZONE_MARGIN_UNITS` = 0.35): crossing defects 35 → 32,
  retrace-arc gap 0.285 → 0.044 — and the honest miss that the loop
  class is unreachable by ANY occupancy trigger (the up-pass boards
  the merged rail at crossing height). v0.8 (map right-of-way around
  the map's own self-intersections) proves the topology completely —
  net crossing defects 32 → 4, dtw median under the chain for the
  first time — but rides the raw composed map and pays with ink
  coverage: both rungs rejected by the pre-registered aiou kill,
  rescue path named (§7.9). v0.9 keeps the windows and PINS them onto
  the ink's boarding points (topology and angle from the map, position
  from the ink): all gates pass at window 0.35 — dev-19 dtw median
  0.0578 (level with the chain, paired Δ-median −24 % — the first
  route ever to meet the §14 primary criterion), p90 halved, net
  crossing defects down to 7, and those 7 are mapped to soll-vs-hand
  disagreements rather than ride failures. The confirmation sets
  remain the keystone before any adoption beyond route constants.
  New glossary entry: Junction-Pinch (#384).

- **The dev/confirmation split re-draw, pre-registered before any number
  exists** (`docs/proposals/tintenfolger.md` §2.5, owner decision
  2026-08-16). Once all 63 words are hand-traced, the trace bench's
  split moves from "the ten first-traced words" to a stratified,
  performance-blind key over letter classes: dev stays minimal (the ten
  burned words + Galoppieren + das — the only two additions needed for
  every writing-mechanics class to appear at least twice), and the
  held-out material is split into an open confirmation half (A, 19
  words) and a SEALED half (B, 19 words) that only opens for the major
  adoption decisions — staged reveal against confirmation wear-out.
  The seal is in force immediately; the dev extension and the
  `TRACEBENCH_DEV_IDS` change take effect at 63/63 as a declared ruler
  change with a dated re-baseline of every standing route. Repeats of
  one word never cross the split boundary; movement is only ever blind
  and pre-registered toward dev, never back. The 33 Abb.-20 pair
  drills stay outside the word split (the K3 word/drill lesson) and
  get their own blind two-way split drawn now, while no drill was ever
  traced or benched: 18 open (for pre-registered word/drill diagnoses
  and future drill tuning) and 15 sealed, keyed by the left letter's
  exit class; the glossary entry "Referenzsatz" carries the revised
  invariant (#379).

- **The word editor gets an adjust mode, and the Wörter view a review
  stack of the hand-authored traces** (Werkbank W3). „Anpassen" — the
  wizard's Weg mechanism ported to the word editor — drags the drawn
  line locally with a smoothstep falloff (radius slider in x-heights,
  falloff ring under the pointer), so one tablet wobble no longer costs
  a whole redraw; strokes are never split, merged, reordered or
  reversed and points only move (the trace bench measures pen-lift
  structure and writing order — pinned by unit tests on
  `warpTraceStrokes`). Saving one of the ten frozen dev-split words now
  asks once explicitly („Trotzdem speichern") — that save changes the
  frozen ruler's reference and owes a dated §14 re-baseline. The new
  „Nachgefahren" tab stacks every `authored` trace over its specimen
  crop (or bare on white — wobbles read best on the naked line), badges
  dev-split membership and client-side frame staleness (the fixture
  exporter's own gate tolerances), and jumps straight into the editor;
  a save now refetches the trace list (`refreshWordTraces`), so the
  evidence views show the stored state instead of the load-time
  snapshot. A `frame_stale` row heals on open: the editor re-expresses
  the strokes through the stale frame into the sample's current one
  (same place on the crop pixels) and the save stores the fresh
  registration — so the badge's remedy really is re-tracing, instead
  of the save echoing the stale frame back forever. Gesture handling
  is hardened against mid-drag mode flips (a stray toolbar graze can
  no longer weld pen samples onto a stored stroke — the move handler
  branches on the live gesture, never on the mode) (#378).

- **Durable working rules lifted from machine-local session memory into
  the repo instructions** (`CLAUDE.md` guardrails + the
  `.github/copilot-instructions.md` mirror), so cloud/web sessions — which never
  see the local memory directory — inherit them: the rescue-path duty for
  rejected measures, the squash-merge race recovery (fresh branch +
  cherry-pick, wait for "green and review-clean"), Opus for delegated
  agents (Claude-side only), BLAS thread pinning for solver measurement
  runs, no AI-development disclosure on the public site, and legibility
  over period authenticity in UI (#376).

- **The O2-trim jitter, pre-registered with both outcomes valid — and
  the bug turns out to be an accidental class rule** (`core/compose.py`
  `ENTRY_FLANK_DIP_TOL`, kept at 0.0; §14 „O2-Trim-Jitter"). The K3
  side find made testable: a tolerance of 0.02 xh on the rising-flank
  walk restores the intended 0.78 trim for arcade heads whose spline
  lead-ins jitter in the first step. Measured: word_loss +4e−6 (a
  wash), pair_loss byte-identical, and exactly THREE words move —
  splitting precisely along K3's arrival ladder: von (o→n) −0.0126
  (the restored trim is a clear win there), Zorn/Sporn (o→r) +0.0112
  and +0.0017 (o→r wants to arrive lower, as K3 measured). Today's
  strict guard accidentally implements exactly that class split
  (n lead-ins jitter, r lead-ins do not), and the frozen ruler prefers
  it by micrometres — so per the pre-registered criterion the bug
  stays, documented instead of silent, and the real finding is that
  the UNIFORM O2 target height for arcade heads is wrong: a proper
  class rule (n high, r lower) goes on the table as its own
  pre-registration once the confirmation set exists (#374).

- **Lotse v0.5 adopted: map geometry in ride-side double zones — the
  first crossings return, and the fusion ceiling gets its number**
  (`tools/inkpilot`, §14 „Route Lotse v0.5"). The combination of the
  two parked arms — A5's detection (which rail pixels does the word
  ride twice) with v0.4's geometry (ride the composed map there, it
  carries the crossing): the first pass keeps the ink's mid-line,
  every later pass takes the map. All pre-registered gates pass: dev
  dtw median 0.101 → 0.085, `und` 0.087 → 0.043 (now beating the
  chain there), 5 of 23 missing crossings return (+1 spurious, within
  bounds), retrace arc ratio 2.48 → 1.66, aiou −0.002. Route standing
  0.085 vs the chain's 0.062 (gap 1.4×) with sharp complementarity —
  the Lotse wins exactly the structure-heavy words (unter −0.387,
  muß −0.129), the chain the smooth ones. The per-word oracle fusion
  („Vier Augen" ceiling, not a result) now measures 0.056 — better
  than either route alone; the honest reference-free selector remains
  the open question, with B1's order-blind-ranker lesson applying
  verbatim (#372).

- **Lotse arms round two: the rail run-out (owner find) adopted, three
  others honestly parked** (`tools/inkpilot`, §14 arms). The owner's
  review find — "the d line stops at the crossing" — turned into the
  pre-registered rail run-out: a ride ending on a rail that runs
  unbranched into a degree-1 skeleton endpoint within 1 xh continues
  to the rail's end (the composed map undershoots inked tips via the
  loop-exit trim and the +7–10% reach gap; the ink does not). Adopted
  at 1.0: dev dtw median 0.119 → 0.101, the `und` outlier 0.343 →
  0.087, aiou up, spurious marks halved, structure untouched by
  construction. The junction chord (v0.3) and the map right-of-way
  (v0.4) measured and rejected by their own gates — the missing
  crossings live on LONG shared rails the skeleton merges over the
  whole overlap, which neither node surgery nor map-side retrace
  zones reach; named successors: sub-stroke separation from width
  evidence, and map geometry in ride-side double zones. Route
  standing: dev dtw 0.101 vs the chain's 0.062 (gap 2.0× → 1.6×),
  aiou clearly above the chain (#371).

- **The Lotse route (owner idea): ride the skeleton mid-ink, ask the
  ductus like a map — built, pre-registered, first honest numbers**
  (`tools/inkpilot` + §14 „Route Lotse" + a pinned viewer colour).
  Geometry comes entirely from the measured skeleton (the routeg
  graph), order and every junction decision from the composed word
  acting as the map: a global Viterbi assignment of map samples to
  ridge points (graph ride cost + map deviation + a bridge state),
  connected by shortest pixel-chain walks; leading/trailing bridges
  over blank paper are trimmed. ~0.1 s per word, six unit tests on a
  synthetic cross. First measurement (dev split): the gate is missed
  (dtw median 0.119 vs the chain's 0.062; hand crossings collapse to
  zero because double passes share the same skeleton rails through a
  junction and never intersect transversally) — but `unter`, the
  chain's catastrophe word, falls 0.450 → 0.064 and aiou rises almost
  everywhere. Named rescue paths: the width-evidence offset double
  pass (plan measure A5, the fixture's `width_map`), the smoothing
  stage, and the `und` autopsy; the route stays open (#370).

- **The guarded chain measured as the production trace — pre-registered
  over all 63 words, with a two-sided guard built as the executed
  rescue path** (`tools/pairlab/follow.py` `--structure-guard-two-sided`
  + `qualitaetsmetrik.md` §14 „Wächter als Produktions-Kette"). The
  released one-sided guard passes three gates outright (never worse on
  the 10 authored references and better on three of them, ink coverage
  never falls, marks byte-identical) but loses one soll-required
  crossing on three words — it caps structure INVENTIONS while the ink
  pull may collapse a small loop unpunished. The two-sided guard
  (init counts binding in BOTH directions per the K0 invariant) then
  measured as a clean Pareto picture: structure frozen at the chain's
  level on all 63 words, dtw never worse and better on two, aiou up to
  +0.12 — formally NOT auto-adopted because a both-ways veto can never
  satisfy the „strictly better somewhere" leg; the adoption is now an
  owner decision, with the soll-aware K0 guard named as the next
  rescue path. Two standing findings en route: the chain solve is not
  bit-reproducible across BLAS thread environments (solve comparisons
  and any production wiring must pin `OPENBLAS_NUM_THREADS`), and
  pinning the threads collapsed the runtime gate entirely (raw chain
  63 words: 87 min → 2.7 min; two-sided guard: ≈17 s/word) (#369).

- **The rescue-path register: every honest negative names its way back
  into the game** (owner directive 2026-08-16, after the P3 0/3 round):
  `docs/proposals/tintenfolger.md` §7.9 collects, per rejected measure, the finding or
  measured ceiling, the named conversion path and its trigger (B1's
  proven −0.0124 oracle → the order-aware „Chor" selector; K1's real
  +126° arrival error → the connector-FORM hypothesis; K3's jitter
  side-find → the O2-trim bugfix candidate; arm 9 → the „Lotse" route;
  the cross-cutting one: kills decided by net deltas the ruler barely
  registers get a pre-registered humanbench word round as tie-breaker).
  Standing rule recorded there and in the new glossary entry
  „Rettungsweg": every rejected §14 entry closes with its rescue paths
  (or an explicit „none named"), and a rescue path is always a NEW
  mechanism, new evidence or new sensor with a fresh pre-registration —
  never the same knob re-run with softer gates (#368).

- **Wave 2, P3: head coarticulation as entry class rules — all three
  measured, all three honest negatives** (`core/compose.py` +
  `qualitaetsmetrik.md` §14 „Welle 2 · P3"; owner priority). The
  pre-study (248 dissected occurrences, Laufform-relative) proved the
  asymmetry — tails are per-class constants, heads are real
  coarticulation after high exits (p < 0.0001) — and three
  pre-registered entry rules mapped it into the composer: K1 the low
  bar→round couple (`BAR_ENTRY_COUPLE_Y`, shared placement/connector
  index), K3 the unified cover-bow→arcade couple lift
  (`COVER_ARCADE_ENTRY_LIFT`, replacing today's inconsistent
  foot-vs-0.78 coupling), K2 the rotated d→round departure on the
  rescued chord (`LOOP_ROUND_EXIT_ROT_DEG`, never the twice-rejected
  stub trim). Every ladder was measured and killed by its own
  pre-registered gate: K1's class words vote in opposite directions,
  K3 wins the words but loses the drills of the SAME joins (von
  −0.009 vs. drill `on` +0.017 — the word/drill split is the find),
  K2 loses both rulers monotonically. All three knobs ship
  DECLARED-BUT-NEUTRAL for the confirmation-set re-calibration;
  rendering stays byte-identical. Side find: a 0.0004-xh spline
  resampling jitter silently disables the generic 0.78 entry trim
  for arcade heads (own bugfix candidate) (#366).

### Changed

- **The crawler policy opens: search, AI retrieval, citation AND model
  training are permitted for every operator** (owner decision
  2026-08-28, replacing the retrieval-yes / training-no split of
  2026-07-25). The reasoning, recorded in
  `docs/reference/crawler-richtlinie.md` §2: the open-core moat is the
  database, not the website — the reserved dataset is unreachable
  without the admin credential (see the next entry), so a training
  reservation on HTML text protected nothing the auth gate does not
  already protect, while costing reach: Google's single `Google-Extended`
  token governs Gemini grounding and training together, and declining it
  kept the site out of Gemini's answers entirely. `app/public/robots.txt`
  now has the same shape as anyplot's (one `Bytespider` group declined on
  bandwidth grounds, then `User-agent: *` with `Disallow: /admin`,
  `Content-Signal: search=yes,ai-input=yes,ai-train=yes` in every group)
  so a change on one site copies to the other verbatim. The API host
  gains its own `robots.txt` (`api/routers/seo.py`): nothing disallowed —
  reserved data is gated by authentication, and a robots line would only
  keep compliant assistants away from `/docs` and `/openapi.json` — but
  `ai-train=no`, because the composed `/write` renders derive from the
  reserved dataset. The Markdown mirror's in-band rights note, `llms.txt`,
  the README "License" paragraph, `CLAUDE.md`/`copilot-instructions.md`
  and the docs index follow the new wording; the former policy stays
  recorded under the doc's *Verworfen* with its own rescue condition.
  Cloudflare's AI Crawl Control has to be brought in line by hand (steps
  in §4; filed as a Todoist task) (#432).

- **Every API read that carries the reserved dataset is now admin-gated,
  and the public/reserved split is pinned by a test.** Nine reads used to
  answer without credentials: the bbox rows (`GET /sources/{id}/bboxes`,
  `…/bboxes/{glyph_key}` — the wizard's crop work), the occurrences
  (`…/instances`, `…/pair-instances`, `…/word-instances` — measured fits
  over the authored templates, the Tintenfolger reference set), the pair
  overrides (`…/pairs`, `…/pairs/{l}/{r}` — authored join geometry; the
  approved-only public view and the conditional `?all=true` gate are
  gone, the read is simply admin) and the writer registry (`/hands`,
  `/hands/{id}`). All nine require `require_admin` now — and the gate
  itself stamps `Cache-Control: private, no-store` on every admin-gated
  response, so no reserved read (the ~30 gated GETs across templates,
  aggregates, work items, eigenhand and these nine) can be cached by an
  intermediary, and no route can forget the header.
  No public page ever consumed them (verified against every non-admin
  call site); the readers are the workbench, the harvests and the
  fixture/snapshot tools, which carry the token already —
  `tools/dbsnapshot` and `tools/wordbench/fetch_fixtures` flip their
  admin flags accordingly. What the public pages need stays open, by
  name: styles, sources, the template summaries, `/bboxes/status`, the
  PD chart and its crops, the word specimens (sidecar in the public
  repo), the quiz bank and the `/write` renders. New
  `tests/test_api_public_surface.py` classifies EVERY GET route of the
  app as PUBLIC or RESERVED — a route in neither set fails the test —
  and asserts the reserved ones answer 401 without the credential, so
  the split can never drift silently. `quellen-und-rechte.md` §5 lists
  the gate in full (#432).

- **An eslint guard pins the public/admin locale split, and the
  Schriftkunde namespace goes route-local.** The split itself has
  shipped since 2026-08-16, but nothing failed when a public file
  imported the admin barrel — the app renders identically, only every
  visitor pays ~66 kB of admin/wizard source (~23 kB gzipped) in the
  eager bundle. A `no-restricted-imports` rule now rejects
  `@/locales/admin` (and the relative `de/admin`/`de/wizard` bypasses)
  outside the admin directories, with the size cost in the message;
  the stale "~24 kB" comment in `locales/index.ts` is corrected to the
  measured numbers. The `schriftkunde` namespace also leaves the
  public barrel: its only consumer is the lazy Schriftkunde route
  chunk, which now imports it directly — a measured 7.1 kB gzip off
  the eager `locales` chunk (44.6 → 37.5 kB) for every public route,
  verified in the built output (the locale's strings appear only in
  the `SchriftkundePage` chunk) (#431).

- **Fonts ship ahead of the JS bundle.** Every `@font-face` is now
  declared early in `index.html` against self-hosted files in
  `public/fonts/` — 16 verbatim woff2 copies from `@fontsource` v5.3.0
  (EB Garamond 400/400i/600, Playfair Display 400/500/500i/600/600i;
  subsets latin + latin-ext with their unicode-ranges carried over
  literally) plus the two show fonts moved out of `src/assets/fonts/`.
  Two faces are preloaded (Playfair 600 + Garamond 400, latin) — the
  one layout-independent start signal, since `#root` stays empty until
  the entry chunk has run and `@font-face` alone fetches nothing before
  first layout; the count is measured, not guessed (a Fast-3G A/B showed
  each further preload costs the entry chunk more than it buys).
  Measured effect: the critical faces start at ~175 ms instead of
  ~1.9 s (after the bundle), throttled CLS halves (0.0046 → 0.0018) and
  the render-blocking CSS file disappears entirely (the remaining
  non-font CSS falls under Vite's inline threshold). The eight
  `@fontsource` imports leave `main.tsx` (the packages become
  devDependencies as source + update channel; `npm run fonts:sync`
  re-copies and verifies byte identity — an OFL/RFN condition), the
  `GlobalStyles` font block leaves `PaperBackground`, and the build
  stops shipping 41 legacy .woff files plus 25 never-fetched
  cyrillic/greek/vietnamese subsets (~1.06 MB image dead freight).
  nginx gains cache headers: `immutable`/1 year for hashed `/assets/`,
  30 days for the unhashed `/fonts/` (a real font update versions the
  filename). Notices, `audit-licenses` skill baseline,
  `design-system.md` and `frontend-stack.md` §6 updated (#429).

- **The hero waits for the written word instead of swapping in a font**
  (owner decision 2026-08-27, replacing the 2.5 s cold-start timer from
  the engine-hero change). A written brand word is the hero's whole
  point: on a cold backend the reserved word area now simply waits —
  after ~3 s a quiet patience line („die Feder setzt an — einen Moment
  …", pure CSS delay) appears under the spinner — and the composition
  writes whenever it arrives. The GLKurrent show-font wipe remains only
  for genuine failure: a fetch error after the cold-start retries, or a
  composition with missing glyphs. Doctrine updated in
  `docs/concepts/design-system.md` (#428).

- **SEO/LLM sweep of the public site** (audit 2026-08-27): the 404 is now a
  real `noindex,follow` without a self-canonical (nginx serves unknown URLs as
  200, so every stale link was an indexable soft-404); canonicals strip
  trailing slashes; `/lehrbuch` gets a real nginx 301 beside the client-side
  redirect; `sitemap.xml` `lastmod` reflect the actual content dates again;
  `llms.txt` names the Schriftkunde's decipher guide and the 1941
  Normalschrifterlass chapter and points agents at `openapi.json` (Swagger-UI
  is JS-only); `index.html` declares `color-scheme: light` (forced-dark
  browsers no longer invert form fields against the paper) and preconnects to
  the open API subdomain; the compose spinners in `WrittenGlyph`/`WrittenWord`
  carry an accessible name (#426).

- **The Haken rule: a tick accepts a row, an empty box says nothing.** Author's
  decision 2026-08-26 after the first real photo: `ingest` reads only ticks
  (an empty box is no verdict — the row stays unjudged and its strip returns
  to the queue, whether it was skipped, spoiled or forgotten), the Siebung
  page pre-fills only ticks, and `apply --haken` files the ticks straight
  from the import without a Siebung result — the page remains for an
  explicit `verworfen` with a reason or a note — the page now names
  `--haken` as the normal path and the result file as the exception. A
  payload from the older `ingest` (empty box = `verworfen`) is normalised
  on load, so the retired value never reaches a filed `meta.json`. The
  sheet's printed rule now reads „ohne Haken zählt sie nicht" (golden PDF
  re-baselined for the text), doctrine in `eigenhand-erfassung.md` §5/§6,
  glossary „Stiftmarke", the own-hand README (#423).

- **The `d` exit: the hand shortens it, the chain's cut does not — §12's last
  open limit is closed.** The `pairlab` counter-check that the autopsy asked for,
  over all 14 `d` occurrences of the frozen Abb.-19 words plus the eight
  Abb.-20 `d` drills of the same hand. The decisive reading has no
  letter/connector cut at all: the chart row placed RIGIDLY at its best
  bounded translation and read as distance to the nearest ink over the last
  0.40 xh of arc — joined `d` 0.166 xh (words) / 0.160 (drills) vs word-final
  0.025, 18 of 18 above 0.084 and 4 of 4 below 0.052 (p = 0.00014), while
  the letter body does not separate (0.073 vs 0.088). Pure truncation, not
  rotation; the real connecting stroke leaves the `d` at y = 0.82–1.12 xh
  (median 0.96, invariant over eleven followers) against the chart tip at
  1.36. The deformable fit alone cannot separate the readings (a window
  sweep drives the exit anchors to +114 %), which is said plainly. The model
  decision (a) variant split vs (b) exit in the transition generator stays
  the author's; the evidence leans (b). `qualitaetsmetrik.md` §12 „Nachtrag
  aug26" (#421).

- **Bogen printing: a job always starts at the front of the plan, and a stack
  is ONE PDF.** Author's decision 2026-08-26: the queue is the plan order
  minus the strips that are already belegt — a Bogen that was printed but
  never written holds nothing back (a new print is asked for because the old
  sheet is gone), so `unterwegs` becomes a display state and stops being a
  queue criterion. A stack of N Bögen is one selection for the whole job
  (`core/eigenhand/bogen.py::compose_stack`: the pages continue the queue, no
  strip on two sheets, attempt groups stay on one page, ids minted
  consecutively against a working copy of the Kartei) and comes out as one
  multi-page document (`pdfgen.build_pdf_pages`; the single-page file stays
  byte-identical). `POST /eigenhand/sheets` composes the stack in one go and
  still records every Bogen as its own row; new `GET
  /eigenhand/stacks/{hand}/pdf?sheets=B0007,B0008` re-renders several recorded
  Bögen into one PDF; the Werkbank opens the job as one document (per-Bogen
  buttons stay for reprinting a page); `tools.eigenhand.sheet --sheets N`
  writes `stapel-<first>-<last>.pdf` beside the per-Bogen folders. Doctrine:
  `eigenhand-erfassung.md` §7 (#419).

- **Laufform LF3b-W: the write map re-derived and measured as it would be
  written — the 14-row map fails one gate by one crossing, the 13-row map
  without p passes every gate and now waits for the author's go.** The
  aug19 candidate map was gone from disk and its build script never
  committed; the recipe was reconstructed from the session log and rerun
  under the current harvest (ink-evidence mask) and ruler (cap 1.5). All
  seven repair parameters reproduce aug19 to three decimals (p t=0.578).
  Gates re-anchored to fresh bases in one pinned environment: wordbench
  0.108091 → 0.105607 (pair byte-identical, 16 words better / 5 worse, only
  write-glyph words move), Galoppieren's composition soll 6 → 8 = hand,
  Lotse aiou 0.7398 → 0.7484 with spurious 5 → 4 and no losing word — but
  the Kette v5 route loses ONE hand crossing in Galoppieren (missing 13 →
  14) while gaining aiou +0.071 there. The autopsy (with a second opinion)
  puts it in the fit/init layer and the counter's ring rule, not in the
  map: the composition prescribes the lost crossing identically on both
  roots, the chain init draws it at the same place, and the v2.1 ring rule
  drops it on the write root by partner hits (2/11 vs the base's 2/1) —
  and the base for that word is the guard's reverted init. The gate stands
  as pre-registered: no write of the 14-row map. The pre-registered
  rescue — the author's glyph selection — was measured in the same round:
  the 13-row map (E F K P S Z ae b f k s ue v) passes (a)–(d) with the
  Kette stroke-identical to its base; p goes to its own arm with three
  named rescue paths (init guard against the composition soll, stem
  release at the bowl return, ring-rule sensor). `k0eval` gains
  `--fixtures` so a candidate solved on a patched root is scored against
  that root's own soll. **Written on the author's go of 2026-08-26:** archive
  snapshot `2026-08-26T11-13-38Z` first, DB base checked anchor-equal to
  the frozen root, then the 13 rows via `PUT …/templates/{key}/laufform`
  and verified by GET — the Sütterlin-1922 Laufform gap shrinks from 15 to
  2 glyphs (G unrepairable, W excluded); the frozen fixture root stays
  frozen. Details: `qualitaetsmetrik.md` §14 „Laufform LF3b-W",
  `tintenfolger.md` §7.9, glossary „Schreib-Karte" (#417).

- **Kette v5: the K0-S stack — composition soll, ratchet, zone 0.55 — is the
  follower's default.** Author's go of 2026-08-25, measured against the
  pre-registered Soll-Stack base in one pinned environment: 63-word soll
  distance 86 → 79 (7 better, 0 worse), aiou over the 31 moved words min
  −0.0004 / median +0.073, zero losers; on the dev-19 ruler dtw median 0.0453
  → 0.0446, p90 0.0896 → 0.0861, aiou 0.7468 → 0.7608, worst per-word dtw
  delta +0.0016. Every K0-S gate holds. The mechanism is visible per word for
  the first time: the round-atomic soll guard reverts 26 of the 31 moved words
  to the chain init in round 1 — they were never followed — and the zonal
  re-solve rescues exactly those. A run with no flags is now the Kette;
  `--no-structure-guard-ratchet --structure-guard-zone 0 --soll-source init`
  reproduces the old Soll-Stack base stroke-identically and
  `--no-structure-guard` the unguarded follower, which is a diagnostic arm and
  never the duel candidate. Thirteen words v5 still reverts to the init are
  named with their rescue paths — preventive terms in the descent, never
  acceptance rules; "fall back to the unguarded result" was examined and
  rejected as the abolition of the guard. Details: `qualitaetsmetrik.md` §14
  „Kette v5" (#416).

- **`k0eval` refuses to let a base and an arm from different stacks pass as a
  pair unnoticed.** The first v5 measurement paired the arm against the
  follower WITHOUT the structure guard and read three gates as violated — 36
  aiou losers that were the base's own structure destruction (init 86 → free
  125 soll points), not the arm's cost; the L-U "Kette" row of the day before
  carried the same base. `k0eval` now reads the follower flags off both files,
  prints both stacks before the first number, warns loudly with the differing
  flags, and names each word's guard outcome (`clean / halved / zonal /
  revert-r1 / revert-init`) so the tier autopsy that took an hour by hand is
  one column. The L-U row is corrected in place; its finding is unchanged (#416).

- **The frozen ruler's arc cap moves 0.8 → 1.5 xh: the u-Bogen is a mark
  (L-U, measured, adopted).** All six pre-registered gates hold. Identity: the
  pre-change code and the new one at the default produce all 19 dev rows
  byte-identical. Class: exactly the enumerated strokes change — 9 on the
  reference, 5 on the candidate side, every one a u-Bogen. Defect: the
  defective `Zaum` arc (1.966 xh) stays in the body and is still paid for.
  `marks_uncertain` falls 8 → 0 on every route, `marks_ambiguous` and
  `marks_missing` stay 0, and 16 columns that read the full stroke list are
  byte-identical between the two caps — so `aiou`, both chamfer halves,
  crossings, retraces, touch/overlap and the soll columns keep their standing
  numbers comparable.

  The win lands on exactly one route, and the entry says so: **Kette** (the
  duel stack, `--structure-guard-soll`) drops its p90 from 0.2355 to 0.0896
  and its worst word from `unter` 0.4503 to `muß` 0.1108 — `unter` alone goes
  0.4503 → 0.0877, confirming the hand-computed 0.084 of the `aug20` autopsy.
  (The entry's first version measured this row on the follower WITHOUT the
  structure guard; corrected on `aug26`, the finding is unchanged, and the
  unguarded follower stays in the table as a diagnostic arm.) On Lotse, the
  raw chain fit and the Nullprobe
  the change costs a little instead, because only the Kette ever had the
  ordering fault: the others emit diacritics last, drive the skeleton directly,
  or have no stroke order at all, so pulling the u-Bogen out only removes a
  stroke that was aligning fine. What those routes gain is not a better number
  but an honest one — `mark_pos_err_xh` now reports 0.015–0.134 xh that stood
  in no column before. `--mark-arc-cap` reproduces any earlier value, and the
  cap was raised rather than dropped precisely so a defective arc cannot escape
  the primary measure into the mark column. **InkSight is not re-measured** —
  its inference needs an isolated Python-3.11 TF venv — so its numbers stay
  valid, archived and not comparable until that run is caught up (#415).

- **Pre-registered: the u-Bogen becomes a mark in the frozen ruler (L-U).**
  The `aug20` chain autopsy found that 81 % of the `unter` distance is pure
  stroke ORDER — the hand writes the u-Bogen last, the chain in the middle —
  and that the ruler forces it into the body DTW because its arc (1.10 xh)
  exceeds `MARK_MAX_ARC_UNITS` = 0.8. It left the consequence to the author,
  who decided on 2026-08-25 to change the ruler, and after the class census
  refined that to raising the cap rather than dropping it. A descriptive census
  over the frozen root, taken before any route number: exactly nine reference
  strokes change class, all of them u-Bögen, one per word — no capital
  ornament, no ascender loop, no umlaut. The current cap sits INSIDE the mark
  population rather than between mark and body, and on the candidate side it
  misses misclassifying a real umlaut by eleven thousandths (`Sprünge`,
  0.789 xh). The measure raises it to 1.5 xh, derived from the width model — a
  standard lowercase is one x-height wide, so a floating stroke longer than one
  and a half letter widths is no accent — rather than from the observed
  distribution, which keeps a defective candidate arc (`Zaum`, 1.966 xh) in the
  body where it is paid for instead of letting it escape into the mark column.
  Written and committed BEFORE the first number, with six gates, the kill
  criteria, the expected pen-lift side effect and the circularity antidote (the
  ruler's own expectation table has said `"u": 1` all along). Details:
  `docs/reference/qualitaetsmetrik.md` §14 „Lineal L-U" (#414).

- **Four durable working rules lifted from the 2026-08-21 campaign
  session's friction into the agent instructions and the PR skill**
  (`CLAUDE.md` + the `.github/copilot-instructions.md` mirror where the
  rule is shared, `.claude/skills/open-pr/SKILL.md`): the recipe for
  restarting a mandated branch after its squash-merge when force-push is
  blocked by the cloud classifier (content-neutral merge of the stale
  remote tip, every conflicted file resolved with `--ours`, marker grep
  and an EMPTY diff against the pre-merge head required before the
  commit — `git add -A` during an unresolved merge committed conflict
  markers once); the heredoc ban now names appending with `>>`
  explicitly (a §14 entry slipped in via `cat >>`); the cloud
  fixture-rebuild note gains the `uv sync --all-extras` prerequisite
  (the verify path imports matplotlib from the `viz` extra and fails on
  a fresh cloud venv); and the open-pr skill documents that a cancelled
  Copilot review run may never deliver — one re-request, then green plus
  zero threads counts as review-clean by absence (#403).

- **Chain v4: the ink-evidence mask is now the default on the follower,
  the harvest and the tracebench chain provider — the author's go on the
  measured K-C pass, with a dated re-baseline** (§14 „Kette v4 `aug21`").
  `FollowWeights.ink_evidence` and `HarvestOptions.ink_evidence` flip to
  True; the CLI grows `--no-ink-evidence` (the `retrace_guard` negation
  pattern) and `chain_provider` an `ink_evidence` kwarg, both as the
  byte-identical pre-v4 archaeology path — no algorithm code moves, and
  the frozen bench mask still grades against ALL ink. Re-measured from
  scratch in a second pinned environment (fixtures re-fetched bit-exact,
  BLAS pinned, both arms paired): the pre-flip chain provider reproduces
  the declared v3 baseline exactly (dtw median 0.049135, p90 0.0891,
  worst muß 0.1097); the full-63 archaeology run is byte-identical to
  the pre-flip default; 23 words drop 44 components — exactly the aug20
  count — with all 40 drop-free words byte-identical. The flip itself:
  soll distance 103 → **85** (11 better / 1 worse), dev-19 dtw median
  0.0491 → **0.0448**, aiou median 0.7161 → **0.7481**, spurious
  retrace zones 13 → 7, the Galoppieren i-dot heals (marks missing
  1 → 0), worst per-word dev loss +0.0004 (die-2, whose magnet is the
  word's OWN mark — the named successor is the mark-claim separation).
  Honestly named environment variance vs aug20: base soll 103 vs 107,
  die-2 soll −1 there / +1 here, streiten aiou −0.0075 here. Declared
  re-baseline v4: chain provider dev-19 dtw median 0.0491 · p90 0.0891
  · worst muß 0.1097 · aiou 0.7021; follower soll-stack dtw median
  0.0448 · aiou 0.7481 · 63-word soll distance 85. Route pairings
  (Lotse, InkSight, Nullprobe) re-quantify against v4 at their next
  measurement; the production re-harvest of stored `traced` rows stays
  behind owner-go + dbsnapshot. Docs: §14 entry, verfahren-kette.md
  (v4 + ledger row), glossary „Tinten-Evidenz-Maske" updated,
  tintenfolger.md §7.3 K-C marked adopted (#399).

- **The agent instructions went on a diet — details moved into the docs
  they belong to** (`CLAUDE.md` 82 → ~24 KB, `.github/copilot-instructions.md`
  mirrored): the "Repository state" prose dump became a compact per-directory
  map with invariants + doc pointers, the self-verification section became a
  routing table, and the 23 facts that lived ONLY in the instructions
  (frontend routes/deploy details, glossary-grade idioms, write-API
  semantics, licensing footnotes …) were moved into their owning docs
  (`frontend-stack.md`, `glossar.md`, `werkzeuge.md`, `write-api.md`,
  `qualitaetsmetrik.md`, `quellen-und-rechte.md`, `architektur.md`,
  `datenablage.md`) so nothing was dropped — the instructions now say where
  things live and which rules bind, the docs say what is true (#376).

### Removed

- **The Schriftkunde Markdown mirror (`/schriftkunde.md`, added above
  on 2026-08-27) is gone — superseded by the prerendered pages before it
  ever shipped in a release.** It covered one page as a second, raw
  representation with its own nginx location, `Link` canonical header
  and rights note; the prerender covers every route as the page itself.
  The renderer's locale walk, the completeness/drift/head guards and the
  Stand-from-sitemap rule live on in `prerender.ts`; `llms.txt` no
  longer links a `.md` and instead tells unmapped clients where the text
  lives (the locale sources in the public repo). The post-deploy
  header check filed for the mirror is replaced by a manual first run
  of the bot-serving workflow (#433).

### Fixed

- **Assistant fetches of the SVG assets are counted every time, not
  only on a cache miss.** Verified live after #437: three of four
  Claude-User fetches (`e.svg`, `word.svg?text=Glück`, the crop) were
  Cloudflare edge HITs — the URLs had been requested minutes earlier —
  and never reached the `asset_fetch` middleware; only the fresh
  `x.svg` counted. The two SVG routes now answer `private, max-age=300`
  (`api/http.py` `BROWSER_ONLY_CACHE`): browser cache, no edge cache.
  Nothing human-facing loses the edge cache — the SPA never requests
  the SVGs. The JSON reads and the crop keep `CACHE_CONTROL` on purpose
  (the Tafel, the hero word and the quiz ride on the edge), so their
  assistant counts are cache misses, first fetch per asset per edge
  TTL — documented in `write-api.md` and `frontend-stack.md` §6 (#438).

- **Crawler reads actually reach the bot site — two silent drops found
  by probing the live pipeline (2026-08-28).** Of twenty crawler
  requests through the deployed path, one `bot_fetch` arrived. First:
  Plausible discards events whose forwarded IP is a hosting-provider
  address — probe events with Google Cloud addresses (`34.90.1.1`,
  `35.204.1.1`) never appeared, the same events with a home or GitHub
  IP did — and on the crawler path (Cloud Run app → Cloudflare → API)
  `cf-connecting-ip` is exactly the app container's Google egress. nginx
  now forwards the crawler in `X-Forwarded-For`
  (`$proxy_add_x_forwarded_for` in `@seo_proxy`) and
  `api/request_context.py::visitor_ip` takes the first valid forwarded
  address BEFORE `cf-connecting-ip` (the reverse of anyplot's order; for
  a direct client behind Cloudflare both are the same address). Second:
  Cloudflare caches the API host's responses by rule, and `/seo-proxy`
  answered `s-maxage=86400` — `cf-cache-status: HIT`, so a cached page
  never reached the counting middleware. `/seo-proxy` (and its 404) now
  answer `private, no-store`; the page is an 8 KB file lookup, and a
  crawler paying the round trip is the price of the count. Findings and
  the probe method recorded in `frontend-stack.md` §6 and the glossary (#435).

- **The crawler-page prebuild runs on every Node 22.** The prebuild
  imports the `.ts` renderer through Node's type stripping, which is
  unflagged only from 22.18 — on 22.15 (`ERR_UNKNOWN_FILE_EXTENSION`)
  the build died before Vite started. The script (`npm run prerender`,
  formerly `schriftkunde:md`) now passes `--experimental-strip-types`,
  a no-op where the feature is already on (#433).

- **`robots.txt` drops the invalid `use=reference` token from every
  `Content-Signal` line.** Verified against the Content Signals
  specification's own site (contentsignals.org, checked 2026-08-27): the
  vocabulary is exactly `search`, `ai-input`, `ai-train` with yes/no
  values — `use` is not a signal, and a strict parser could discard the
  whole line and with it the legally load-bearing `ai-train=no`
  reservation (`docs/reference/crawler-richtlinie.md`; the doc itself
  never mentioned the token, it existed only in `robots.txt`) (#428).

- **The concept docs no longer contradict the shipped reality** (doc
  audit 2026-08-27). `mvp-roadmap.md`: the milestone bodies stay as the
  recorded 2026-05 plan, but every spot that read as a wrong instruction
  now carries a dated in-place note — M1's "commit the scans" (they stay
  gitignored, the private archive is master), M2's position-tagged file
  schema and M3's 11-template position keying (both superseded by R2,
  migration `0017`), the critical path and verification table (M5/M6 ran
  over the same-hand PD word samples instead), the "one to two weekends"
  estimate, and the 2026-06-10 status block's "milestones remain valid"
  sentence. `vision.md`: the BINDING scripts principle claimed the MVP
  validates the kernel "an Kurrent allein" — aligned to the recorded
  Sütterlin-first pivot of 2026-06-12; the open-data principle now
  carries the Ziel-7 open-core reservation itself; Ziel 3 names the
  actually trained hand; Ziel 6 names the Eigenhand capture chain as the
  first real feeder. `eigenhand-erfassung.md`: status header and §11
  phase table caught up (4a–4f, new 4f row for the 2026-08-27 colour
  decision). `docs/index.md`: head paragraph and status tags note the
  pulled-forward H5 capture path. `orthographie-regeln.md`: cites the
  post-R2 `(style, glyph, variant)` key instead of the retired
  position-keyed triple (#427).

- **A Bogen printed in the Werkbank, pulled and pushed back by `sync` was
  refused as „a different layout" — the documented Admin-Druck → `pull` →
  `ingest` → `sync` loop could not close.** Found on the first real photo
  (2026-08-26, B0006): the layout digest ran over the JSON text in insertion
  order, and JSONB hands the stored layout back with its keys reordered, so
  `pull` hashed the same geometry to a different SHA256 and `PUT
  /eigenhand/sheets/{hand}/{sheet}` answered 409. `bogen.layout_text` is now
  canonical (sorted keys; `bogen.layout_digest` is the one identity of a
  Bogen's geometry), and the import compares against the digest of the
  STORED layout re-serialised the same way — not against the
  `layout_sha256` column, which older rows carry in the old spelling. Pinned
  by a test that pushes a server-printed Bogen back with every key reordered
  and with a stale column value (#422).

- **The sheet's legend printed a "?" where the long s belonged.** It read
  "rundes s statt langem ſ" and came off the printer as "statt langem ?":
  WinAnsi has no ſ, and the note saying exactly that sat four lines above the
  legend in the same file, written about the word labels and never applied to
  the legend added later. The one character the sentence exists to explain was
  the one the font cannot draw. Reworded so it needs no special glyph, and the
  substitution can no longer reach paper: the writer still maps an
  unencodable character to "?" — right for a general PDF writer — but
  `render_pdf` now refuses the page instead, checked over the composed sheet so
  it covers the strip ids and word labels from the plan as well as the
  constants. Both halves of the legend are imperative now; the "|" half was a
  gloss that never said the mark is not to be written (#412).

- **The `cfg` stamp is a geometry fingerprint again, not a promise.** It hashed
  a hand-kept list of constants under a comment claiming it covered "EVERY
  constant that moves a printed box" — and it failed the way such lists always
  do: the printable-area pass moved all four Passmarken by 3 mm, pushed every
  row down and shifted the verdict column, and the printed stamp stayed
  `aa9f6a5566` throughout. Two sheets whose registration frame differs by 3 mm
  were indistinguishable by the mark that exists to distinguish them. It now
  hashes the layout minus its provenance block: the layout already carries the
  fiducial centres, every `cut_mm`, `band_mm` and `mark_mm` and every box edge,
  so it can forget nothing — and it no longer reacts to things the sheet does
  not print, such as an advance for a glyph that is not on it (#412).

- **The Bogen prints the rules that cannot be undone, and its own ruler
  check.** Ink colour, colour scan, scan-before-cut and the verdict-box rule
  lived only in `data/samples/own-hand/README.md` — a file nobody has open when
  the pen goes into the ink, and each of them costs a sheet that cannot be
  reprinted. They are two lines above the legend now. The ruler check
  ("Markenmitten 190,0 × 277,0 mm — ohne Skalierung drucken", derived from
  `FIDUCIAL_CENTERS` rather than spelled out) took the place of the machine id,
  which stood in the footer as a second verbatim copy of the header and was
  read by nobody: `ingest` crops the top 14 mm for the misfiling guard, never
  the foot. The footer also stops printing "no-commit" — every sheet printed
  through the deployed API said that, since `.git` is in `.dockerignore` and
  the image has no `git` (#412).

- **The Bogen now fits the printer it is printed on.** Its Passmarken sat
  3 mm from the page edge — closer than any office laser can print: HP
  LaserJets refuse the outer 4.23 mm, consumer devices run 3.4 to 5. The
  cost would not have been an error but a silent skew, because a clipped
  mark is still square and still solid and passes every shape test the
  detector has; only its centroid moves inward. On an HP the four 8 mm
  squares come out at 6.77 mm, each centroid pulled 0.615 mm toward the
  page centre, and the rectification — which maps exactly those centroids
  onto their nominal millimetres — then stretches the sheet by +0.63 % in x
  and +0.44 % in y. Anisotropic, systematic and campaign-wide. The sheet now
  declares the printable area it needs (`PRINT_SAFE_MM` = 6.0) and nothing
  is drawn closer, checked on the composed sheet for all three scripts
  rather than on the constants. The marks go as far out as that allows
  (centres at 10 mm, spans 190 × 277 instead of 196 × 283) because a larger
  registered quad means less angular error per pixel of centroid noise; the
  header, footer and legend move to their own `META_MARGIN_MM` so they keep
  the 4 mm they had off the marks; `TOP_MARGIN_MM` follows the marks down by
  the same 3 mm so the top cut ticks keep their 6.4 mm; and the verdict box
  moves into the right cut-tick lane, which it never meets because the ticks
  mark the Schnittband's corners and it sits in the middle of the row. Seven
  rows still fit, the writing width is still 180 mm, and the golden PDF is
  re-baselined. No sheet had been printed yet, so nothing splits into
  cohorts — and a per-sheet layout means an already-printed one would keep
  its own geometry anyway, which is now pinned by a test (#412).

- **A clipped print is reported instead of quietly absorbed.** Mark size and
  mark spacing come off the same printer, so their ratio is fixed by the
  layout and survives any uniform scaling: `fiducial.check_mark_size` reads
  the size the measured spacing implies and `ingest` names every mark that
  falls materially short. The other failure — a driver's "fit to printable
  area" — is invisible to any measurement taken from the scan, since marks
  and spacing shrink together; that one is a ruler on the paper, and both
  the proposal and the operating README now say so instead of implying the
  import would catch it (#412).

- **The three blockers between the eigenhand chain and the first real
  Bogen.** All of them were invisible to the synthetic smoke test, because
  that test neither crosses Cloudflare nor runs inside the deploy image.
  (1) `tools/eigenhand/apiclient.py` sent no `User-Agent`, so Cloudflare
  answered urllib's default with a 403 (error 1010) in front of the API
  and `setup`, `sync` and `pull` could not reach production at all —
  measured as 403 against 401 with nothing changed but the header; the
  archive client has carried a name since it was written. (2) Neither
  `tools/eigenhand` nor `tools/dbsnapshot` read `.env`, so the archive
  snapshot refused with "no archive" and every admin call with "no admin
  token" unless the environment had been sourced by hand (author,
  2026-08-25: the tools should take it from `.env`, that is where it is);
  both packages now load it on import, and an already-set variable still
  wins. (3) `core/eigenhand/geometry.py` imported the fugen-form table
  from `tools`, which the API image does not ship — every Bogen printed
  from `/admin/eigenhand` ended in a `ModuleNotFoundError` 500, since
  `_guard` only catches `SystemExit`. The table already lives in the
  committed plan's `forms` block, put there for exactly this reason, so it
  is passed in from the caller now; boxes stay byte-identical across all
  120 strips, 13 of which carry a fugen word. `tests/test_imports.py`
  keeps `core/`, `api/` and `alembic/` free of `tools` imports from here
  on, deferred ones included (#411).

- **`redo --retire` no longer bricks a hand's `sync`.** It wrote the
  status as `zurückgezogen` while `core/eigenhand/ids.py`, the Bestand
  count and the API's `Literal` all use ASCII `zurueckgezogen`. Since
  `sync` posts every Fassung of a hand in one request, a single retired
  Fassung turned each later run into a 422 abort — and the Kartei is not
  meant to be edited by hand. The three status values are named constants
  now, the test that pinned the German spelling pins the ASCII one, and
  the glossary and the proposal agree with the code. Also documented, in
  both places a reader looks: `--retire` only touches ACCEPTED Fassungen,
  so a row rejected by mistake cannot be accepted later — that strip has
  to be printed and written again (#411).

- **`k0eval` refuses an empty scoring set instead of quietly reporting
  0 words.** When `ductus_soll` yields no targets (missing wordlab
  deps, broken fixture cases), the run would have continued into a
  meaningless evaluation — the soll distance is the core metric. The
  guard `scoring_ids` now fails fast with a clear error, pinned by a
  unit test (#405).

- **The fluent body widening is alive on `/write` again — production now
  renders what the bench has been measuring all along** (#289). The
  round-letter body widening (`core/pipeline.py` `FLUENT_BODY_PITCH`,
  the deliberate jul08 overlay decision) keys on the template row's
  `glyph` field, and both production row builders — the write router's
  and the labs' live-DB mirror — hand-rolled that dict without it, so
  every `/write/glyphs` + `/write/word` render composed with pinched
  e/a/u/o bodies while the wordbench fixtures (whose rows carry
  `glyph`) measured with the widening on. One shared builder
  (`core.database.models.template_render_row`) now feeds both paths, a
  parity test pins the fixture exporter's row to that exact shape plus
  bookkeeping (`tests/test_render_row.py`), an HTTP regression test
  holds the widening on the Gleichzug path, and the fixture-rebuild
  gate (`tools/wordbench/fetch_fixtures.py`) compares full rows
  instead of stripping `glyph` — its `--verify` therefore needs a
  deployed API at or after this fix. Bench numbers are untouched by
  construction (the fixtures already carried the field); only the
  served geometry moves, toward what the frozen rulers measured (#377).

## [0.26.0] — 2026-08-15 — Optimization plan + wave 1 + advance round + viewer polish

### Added

- **Wave 1, B1: best-of-N InkSight ensembling — rejected by its own
  gate; the selection signal is the finding**
  (`tools/inksight/{augment,ensemble}.py` + a back-compatible
  `--manifest` decode mode; pre-registered and measured in
  `qualitaetsmetrik.md` §14 „Welle 1 · B1"). Ten deterministic
  augmentation variants per word (InkSight's own training
  augmentations), decoded on CPU (100 decodes), ranked exclusively
  against the MEASURED ink (symmetric skeleton chamfer — never the
  authored reference), every variant additionally benched against
  the hand per the owner's oracle directive. The determinism gate
  passed token-identically on all ten identity decodes. The primary
  gate FIRES: the ink-ranked winner ties the plain decode exactly
  (paired median +0.000, p = 1.0) — but the ORACLE column proves a
  paired −0.0124 median (better on 7 of 9 words) sits inside the
  same N answers: the coverage-based ranker is blind to traversal
  ORDER (on `unter` two variants sit 10 % apart in the selection
  metric and factor 4.9 apart in dtw). Side results: `Wer` is
  healed (T0's contract failure), structure is net cleaner
  like-for-like, and augmentation costs contract conformance
  (median 4 of 10 variants survive per word). The infrastructure
  stays; the named successor is an order-aware selection signal
  with the measured +0.0067 gap as target and −0.0124 as ceiling (#364).

- **Wave 2, P2: the align floor becomes the bounded touch; the
  arcade air is closed as hand variance** (`core/compose.py`,
  continuing the owner's directive that the x-drift is still real
  and the work must continue). The measured align-class error (+0.072 median over 36
  dissected joins) is rise-INDEPENDENT, so the two registered knobs
  were an additive diagonal trim and the align/nested clearance
  floor. The single-knob sweep adopted the FLOOR
  (`ALIGN_MIN_CLEARANCE` 0.06 → 0.0 — columns may touch, never
  overlap, the bowl-tuck semantics): `word_loss` 0.108446 →
  **0.108091**, `fechten` 0.173 → **0.144** (its f→e align_floor
  was the +0.31 outlier; cumulative 0.222 → 0.144 over the advance
  round), `pair_loss` and soll agreement unchanged. The diagonal
  TRIM is declared-but-neutral (rejected by the ruler at every
  dose) — and the §14 entry closes the ARCADE AIR with a mechanism
  exhibit instead of a constant: under air the same word votes both
  ways per specimen (wenn −0.030 vs wenn-2 +0.089; dissected spread
  MAD 0.096), so the hand's own arcade variance, not a calibration
  error, carries that class; revisit only with the confirmation
  set. compose-golden regenerated as the declared re-baseline (#363).

- **Wave 2, P1b: the backward-clearance class gets its named longs
  exception** (`core/compose.py`, owner find on the streiten
  overlay: the word's FIRST letter sat beside the ink). The P1
  per-join re-measurement on streiten itself acquitted the t-exits
  (−0.07/−0.04 after calibration) and convicted `longs→t`: the
  longs descender exits BACKWARD and fell into the uniformly
  reduced backward clearance (−0.156 per dissection; the global
  registration then pushed the whole word off the ink). Re-split by
  left letter: w/v (n=12) and capital W want the re-calibrated
  0.11; `longs` keeps `LONGS_BACKWARD_CLEARANCE` = 0.30 as the
  named exception (its dissected row sides with 0.30; the two bench
  longs-words split their ruler vote — confirmation-set item).
  `word_loss` 0.108991 → **0.108446**, `pair_loss` unchanged,
  exactly ONE word moves vs. merged P1 (streiten 0.189 → 0.154),
  soll agreement unchanged; the in-between attempt (restoring ALL
  non-w/v backward exits to 0.30) was measured and rejected — a
  correction class can be cut too wide, too. compose-golden
  regenerated as the declared re-baseline; §14 records the
  corrected attribution in a dated addendum (#362).

- **Wave 2, P1: the advance calibration from the measured joins —
  the red now sits on the ink** (`core/compose.py`; owner find on
  the K1b overlays: the composition drifted progressively right of
  the specimen ink on long words). Diagnosis chain, all
  pre-registered in `qualitaetsmetrik.md` §14 („Welle 2 · P1"): a
  per-slot drift profile over the 63 bench words (median −0.0375 xh
  per letter too wide), then the SIGNED per-join advance error over
  the 218 dissected joins of the hand (median +0.05, two class
  errors in opposite directions), then report-only placement-rule
  provenance on every generated connector — the one uniform
  ink-clearance floor carried both classes. Adopted after a
  single-knob decomposition sweep: the BOUNDED bowl-exit tuck
  (b/c/d/o clearance 0.0 — columns may touch, never overlap; the
  full measured tuck collided in word context and was rejected),
  the backward w/v clearance 0.30 → 0.11 (the jul-11 value was
  calibrated against the pre-registration-fix overlay), and the
  bar rise slope 0.55 → 0.69. Honest negative kept on record: the
  measured arcade-entry air (n/m, −0.18 per dissection) regresses
  the word bench and is not adopted; the r→e arm-fuse deficit is
  real but entangled with the r-arm template length. Results:
  `word_loss` 0.110983 → **0.108991**, `pair_loss` 0.165725 →
  **0.146602** (the largest pair improvement in the bench's
  history), `meas_doff` median 0.195 → **0.131**, signed overall
  median +0.050 → +0.010, and `zwei` gains its second retrace zone
  (`soll_zones_agree` 8/10 → 9/10). compose-golden regenerated as
  the declared re-baseline. Glossary gains „Bowl-Exit-Tuck" (#361).

- **Wave 1, A1: the opt-in mark refit halves the chain candidate's
  mark position error** (`tools/pairlab/marks.py`, wired as
  `HarvestOptions.mark_refit` → `tools.tracebench.run --mark-refit`,
  default off with a proven byte-identical baseline): after the body
  solve, each diacritic mark is rigidly translated onto the skeleton
  ink the body did not claim — assignment via the shared
  `nearest_unique_point` with refusal on ambiguity (search radius
  0.6 xh = the ruler's own match limit), contested clusters leave
  both marks untouched, and every verdict is reported in
  `meta.mark_refit`. Pre-registered and measured in
  `qualitaetsmetrik.md` §14 („Welle 1 · A1"): `mark_pos_err_xh`
  median 0.1285 → 0.0576 (−55 %, all four pairable words improve,
  closing ~86 % of the gap to the prior-free control), structure
  counters exactly unchanged across all ten words, zero refusals,
  `marks_spurious` unchanged — KEPT, opt-in; whether the refit ever
  enters STORED traces is a separate author decision gated on the
  confirmation set. Side find recorded as candidate A1b: the harvest
  and the ruler classify a long u-bow differently (no arc cap vs.
  0.8 xh), so four reference words carry no matchable mark at all (#360).

- **Wave 1, K1b: the t writes its crossbar without a pen lift — the
  offset stem-return pass** (`core/compose.py`,
  `BAR_RETRACE_BULGE_UNITS` = 0.06 xh measured from the hand's
  descent/ascent offset): the bar stroke is prefixed with a generated
  bridge from the previous stroke's foot up to the bar start —
  centerline only, no silhouette (the cap_retrace pattern), bulged
  right so the counters see a second pass — and loses its lift.
  Pre-registered and measured in `qualitaetsmetrik.md` §14 („Welle 1
  · K1b"): the expectation lands cell for cell — `unter` reaches
  3 crossings/3 retrace zones and `mit` 2/2 (both = the hand),
  `soll_cross_agree` 7/10 → 9/10, `soll_zones_agree` 6/10 → 8/10, and
  the four bar-against-stem `soll_overlap` entries disappear (the
  hand has none). Remaining disagreements are the known chart cases
  (linken-k, Wer-W, zwei-z). Gates: wordbench headlines within
  ±0.00004, only t-words moved, compose-golden regenerated as a
  declared re-baseline. The entry also declares the post-K1 chain
  baseline `r1` (cascade of K1 into the fit): only `unter` differs
  from `r0` (+0.0301 dtw at one invented crossing fewer) (#359).

- **Wave 1, K1: the bound t-bar keeps a measured overrun past its stem
  crossing** (`core/compose.py`, `BAR_CROSS_OVERRUN_UNITS` = 0.2 xh,
  measured on the authored references of `mit` and `unter`; the join
  launches from the bar tip while the next letter's placement stays
  anchored to the STEM). Pre-registered and measured in
  `qualitaetsmetrik.md` §14 „Welle 1 · K1": the registered expectation
  was REFUTED and the refutation is the find — at word level the
  composed pen path always pierced the stem (the crossing was
  bookkept as a join contribution), so K1 moves the ductus-fixed
  crossing into the letter itself (the bound t's per-letter cell
  becomes 1/1, matching the hand) without changing word topology. The
  REAL t deficit sits in the stem retrace: the hand descends and
  re-ascends the stem as two offset passes, the composition bridges
  the return collinearly — invisible to the counters; K1b (an offset
  generated return pass) is named as the next candidate. Gates:
  `bench_loss` +0.0003 (kill threshold 0.002), `pair_loss`
  byte-identical, only t-words moved; the compose-golden fixture is
  regenerated as a declared re-baseline (#358).

- **The per-method optimization plan for the word-tracing campaign**
  (doc-only, `docs/proposals/tintenfolger.md` §7): built from a
  per-word × per-method defect matrix over all duel artifacts plus a
  source-verified research round (four parallel agents). Names the
  measured levers — two words carry 59.8 % of the chain fit's dtw,
  the touch class breaks 6 of 7 guard rejections, i-dots sit worse
  than the prior-free control's — and lays out candidate experiments
  per method in four waves: composition topology (cut-with-overrun,
  pass-through coupling; the W onset is a chart-ductus gap for the
  author, not a composer rule), route-A reformulations (separate
  mark refit, SDM/density-aware data term, explicit crossing
  variables, barrier-instead-of-veto, two-pass retrace evidence,
  GNC schedule), raw-InkSight levers (best-of-N ensembling, tiling
  to aspect ≤ 2, cheap A/Bs, learned-init + classical refine,
  prior-driven retrace recovery), the own small trajectory model,
  and fusion. Every measure requires its own pre-registered §14
  entry before the first number. §14 (Arm ⑨) gains a dated
  correction: the "9 invented touches" belong to the chain fit, not
  the composition (measured: the composition prescribes 2 touches,
  both w-internal, and 4 t-bar overlaps) (#357).

### Changed

- **Duel-method display names decided and propagated** (owner decision
  2026-08-16): the readable method family is Hand · Kette · InkSight ·
  Nullprobe (planned: Zögling · Vier Augen · Feinschliff · Chor ·
  Lotse as working title). The structure-guarded chain run is THE
  „Kette" (fit-invented crossings are never right — join-formed ones
  live in the Soll budget, hand-vs-composition gaps are composer
  defects to fix at the source), the duel page carries ONE InkSight
  (the text-prompt variant was diagnosis and leaves the page), and
  the prior-free control is the „Nullprobe". The translation table
  lives in the new glossary entry „Duell-Namen"
  (+ `tintenfolger.md` §7.8 incl. the new owner-proposed „Lotse"
  route sketch: ride the skeleton mid-ink, ask the ductus like a map
  at junctions); technical names (Kettenfit, Route G, `routeg-graph`)
  stay unchanged in code and dated §14 entries, with display-name
  pointers added to `tools/routeg` and `tools/pairlab/follow.py` (#365).

### Fixed

- **Duel viewer: the writing animation, the control's visibility, and
  two lay legends** (`tools/tracebench/view.py`, all from the owner's
  page review): the write-on animation now dashes in REAL geometric
  units via `getTotalLength` instead of the normalised unit
  pathLength — the old combination with `non-scaling-stroke`
  mis-rendered in some engines as ink writing on the left while
  erasing on the right until the final state snapped in; the
  prior-free control gets a pinned high-chroma cyan (the order-based
  palette had handed it the brown that vanished against the sepia
  plate); a „Die Verfahren in einem Satz" explainer names per layer
  what each method uses (human hand · ductus library + ink · learned
  open model without ductus · pure image processing), and a column
  legend explains dtw_xh/aiou/cross/retrace in lay terms — including
  the honest note that none of today's columns punishes micro-wobble
  smoothness. The regenerated page is republished to the same
  artifact URL (#365).

## [0.25.0] — 2026-08-15 — Trace editor rebuild + the tracing duel: tracebench stages, routes A/B/G, arms, structure counters

### Added

- **Route G: the prior-free control of the Tintenfolger duel**
  (`tools/routeg`, `docs/proposals/tintenfolger.md` §4b) — a third
  candidate that recovers a writing order from the ink ALONE: frozen
  skeleton → segment graph (adjacent branch pixels merged into one node,
  the paper's crossing „cluster") → greedy traversal by good
  continuation, converted into a `tools/tracebench` candidate through the
  harvest's own `_px_to_word_units`. Its role is control, not
  competitor: the distance between it and the chain fit on the same ten
  words is the first measured number for what the ductus prior buys.
  Measurement only — no DB, no API, no `core/`, no rendering.

  **The reference implementation is not what runs here, and the reason is
  documented rather than papered over.**
  <https://github.com/gioelecrispo/wor> (Diaz et al. 2022) carries a real
  MIT licence, so the licence is not the blocker — the runtime is: 234
  MATLAB `.m` files needing MATLAB 2016a+ with the Image Processing
  Toolbox, no PyPI package, no Octave path, an unlicensed
  `SalernoSkeletonization.jar` in the tree, and no commit since
  2022-10-06. Neither MATLAB nor Octave exists here or in CI, so a
  `wor()` number would be reproducible by nobody running this repo's
  gates. The control is therefore a deliberate MINIMAL own reduction —
  three decisions, each named beside the reference's richer one it
  replaces — and it explicitly declines the reference's learned
  start-point prior (a 2-D Gaussian fitted on SigComp2009 SIGNATURES),
  because a control that borrows a learned table is not prior-free.
  `prepare.py` still writes exactly `wor()`'s documented input format, so
  only stage 2 would have to be swapped by anyone holding a MATLAB
  licence.

  Measured on the frozen dev split: `aiou_median` 0.833 — *higher* than
  the hand references score against themselves — while `dtw_xh_median`
  is 0.820 and the structure gates collapse (15 crossings missing, 15
  retraces missing, +90 pen lifts). Riding the ink is not writing it,
  which is exactly what a control is for (#354).

- **The duel page shows the DETECTED structures, so the eye can audit the
  detector against the ink** (`tools/tracebench/view.py::structure_marks`,
  owner request after the t carried three „retrace" zones): every layer
  gains rings at the frozen crossing detector's points and translucent
  bands along its retrace passes — dashed when the pass is an OVERLAP of
  two pen strokes (the Sütterlin t crossbar riding the entry connector
  and the exit stroke, which is what those extra zones turned out to be)
  rather than an out-and-back retrace of one stroke. The distinction is
  drawn from the stroke indices the frozen `detect_retrace_pairs`
  already returns; the counters themselves are untouched, no reported
  number changes, and a „Struktur" toggle hides the markers. The numbers
  table states every layer's OWN detected counts (crossings, merged
  retrace zones — the hand reference included) plus two muted
  ductus-target rows per word: the sum over the ISOLATED letters (hover
  shows the budget letter by letter) and the whole composition with its
  generated connectors, whose difference is the joins' contribution. The
  hint text explains the reading (#349).

- **Arm ⑥b: the class-aware landmark correspondence**
  (`tools/pairlab/follow.py::classed_targets`, target mode
  `extrapolated_classed`) — the pre-registered answer to the
  correspondence cap (12 of the dev words' 21 landmark correspondences
  aim at ink that carries NO crossing at all): a row whose refinement
  reason is a by-design non-crossing of the ink (`touch_point` ·
  `t_junction`, `LANDMARK_NONCROSSING_REASONS`) gets weight 0 through
  the existing pre-whitening — the row neither pulls nor costs anything
  — while the surviving rows' `1/σ²` weights re-normalise to mean 1 over
  the survivors; the walk failures keep their raw target, because there
  the ink CAN carry a crossing the refinement merely failed to find. The
  calibration pass now reads all three modes
  (`LANDMARK_CALIBRATION_MODES`), so the arm's rung comes from a parity
  measured with the class rule ON (§11c). `chain.py` and the frozen
  `landmarks.py` are untouched, and at `landmark == 0` every solve stays
  byte-identical. Pre-registration, measurement and verdict in
  `docs/reference/qualitaetsmetrik.md` §14 (Arm ⑥b); glossary gains
  „Korrespondenz-Kappe" and „klassenbewusste Korrespondenz" (#348).

- **Arm ⑥ groundwork: the ink follower's landmark term can aim at the
  EXTRAPOLATED junction crossing instead of the raw skeleton branch
  point** (`tools/pairlab/follow.py`, `docs/proposals/tintenfolger.md`
  §3). Thinning displaces a branch point by up to the local stroke width
  — more than the anchor spacing the term exists to correct — so
  `extrapolated_targets` walks the skeleton around each assigned branch
  point, drops the junction-distorted core (one stroke width), fits one
  straight line per „gute Fortsetzung" branch pair and intersects them;
  the local half-width rides along as an isotropic uncertainty and
  enters as a per-target `1/σ²` weight (mean 1, so the term keeps the
  scale a weight is calibrated at) by pre-whitening the chain operator's
  rows — no change to `chain.py`, gradient still exactly analytic. Every
  step refuses rather than guesses, a refusal keeps the raw point and the
  reason is reported next to the correspondence's own drop reasons, and
  the reasons separate what the INK cannot support (`touch_point` ·
  `t_junction` · `ill_conditioned`) from what this refinement failed to
  find (`no_junction` · `few_branches` · `no_continuation_pair` ·
  `far_from_branch`) — only the second kind is ever worth chasing.
  `--landmark-targets
  extrapolated|extrapolated_uniform|raw` selects the formulation (the
  raw arm is the A/B control, the uniform one separates target from
  weighting), and `--landmark-calibrate` reads `e_geo / e_landmark` at a
  follower optimum with the term forced INERT, so the arm's rungs come
  from measured ratios rather than by analogy (§11c). NO weight is
  adopted: the default stays 0.0, at which the whole block is skipped
  and every solve is byte-identical (pinned) (#346).
- **…and it now fires on real ink: the junction walk follows the
  SKELETON and swallows the junction cluster** (`tools/pairlab/follow.py`).
  Measured on the 10 hand-traced dev words, the first form of the walk
  refined nothing at all — 21 of 21 targets stayed raw (16
  `no_continuation_pair`, 5 `few_branches`), and a wider window made it
  worse rather than better. Two mechanisms, both measured on the real
  skeletons at xh ≈ 30 px: (1) the walk labelled connected components of
  a EUCLIDEAN annulus, and on cursive ink two limbs of one junction
  reconnect inside it — its components reached 19–49 px where a 1-px arc
  across the 6–9 px annulus is 13 px at most, so limbs were welded into
  one branch with a meaningless direction; (2) thinning splits one
  shallow crossing into TWO Y-junctions bridged by a short segment (the
  partner sits 9.4–13.2 px away where the ink is 6.4–8.4 px wide), and a
  core stopping before the bridge walks a real X as a T, which three
  limbs can never repair. The walk is now geodesic along the ink
  (`_arc_field`), limbs keep their identity from the core boundary
  outward and a confluence is blocked rather than merged, and the core
  grows into a junction cluster (`FOLLOW_LANDMARK_CLUSTER_WIDTHS = 4.0`
  half-widths, the measured bridge bound with headroom).
  `FOLLOW_LANDMARK_CONTINUATION_TOL_DEG` goes 30° → 35°, from a
  measurement rather than by loosening: a genuine continuation's chord
  deviation is the CURVATURE its limbs turn through over the walk span,
  `(s0+s1)/R`, which reproduces the observed deviations to a median 3.8°
  (n = 6 pairs whose limbs fit one circle to < 1 px) and bounds them at
  34° for this geometry — at 30° four of the eight resolvable crossings
  were refused by 0.8–1.5°, and the result is flat from 35° to 45°.
  Refinement rate on the dev words 0/21 → 8/21, which is 8 of the 9
  targets whose junction has four or more limbs at all; the other 12 are
  `touch_point` (5) or `t_junction` (7), i.e. ink with no crossing to
  extrapolate. Still no weight adopted — the default stays 0.0 (#346).

- **Route B T0 measured: raw InkSight Small-p on the dev words**
  (doc-only — the pipeline shipped in #340; results in
  `qualitaetsmetrik.md` §14 „Route B T0" and the tool README). Raw,
  unadapted, CPU: `derender` lands at dtw 0.0956 median — 1.5× the
  chain fit and 8.6× ahead of the prior-free control — with CLEANER
  crossings than the chain (1 invented ring) but most retraces lost
  (+20 pen lifts): exactly the class the ductus prior owns. Against
  the paper's ablation, the word-conditioned `text` prompt is WORSE
  than plain `derender` on this out-of-distribution script, and the
  `r+d` prompt (43 min/word on CPU) was cut after one diagnostic data
  point — it reads the Sütterlin „Wer" as „Olomi". T0 is the
  documented OOD baseline; the next route-B step remains an own small
  trajectory model on engine pairs (#356).

- **Arm ⑨: the topology guard — a round-level acceptance rule for the
  ink follower** (`tools/pairlab/follow.py`, pre-registered in
  `qualitaetsmetrik.md` §14 `aug16`): before the first round the
  initialisation's own v2.1 structure class counts (crossings, retrace
  zones, touches, overlaps — measured by the bench's own
  `tools.tracebench.counters` on the assembled trace) become the
  budget; a solved round that exceeds any class is re-solved with
  halved travel bounds (at most `STRUCTURE_GUARD_MAX_RETRIES` = 2
  times) and otherwise rejected back to the previous geometry
  (`structure_rejected`, ending the loop). No new objective term — the
  guard decides acceptance, the solver is untouched.
  `FollowWeights.structure_guard` defaults to False (byte-identical,
  pinned); `--structure-guard` enables it per arm, and every guarded
  round records budget, counts and retries. Glossary gains
  „Topologie-Wächter". Measured verdict in §14 (Arm ⑨): the guard's
  contract holds perfectly on every rung — the first released follower
  to pass the structure gate — but both pre-registered kill criteria
  fire: dtw against the chain is exactly null (6–8 of 10 words
  byte-identical, p = 1.0) because 13 of ~21 rounds exhaust their
  retries. The release's ink gains and its structure inventions are
  NOT separable — moving toward the ink IS the inventing. Route-A
  conclusion: the chain fit already sits at the structure-safe optimum
  of this formulation; the next levers are composer-side (placement,
  joins) and route B. The guard stays in the repo as the first tool
  that keeps a follower run guaranteed structure-clean (#355).

- **The bench report carries the ductus target beside every word**
  (`tools/tracebench/soll.py`, the owner's standing test as a report
  column family): `SollRow`/`ductus_soll` moved out of the duel viewer
  into a shared module, and `tools/tracebench/run.py` attaches per row
  the composition's expected structure (`soll_cross`, `soll_zones`,
  `soll_touch`, `soll_overlap` plus the letters-sum
  `soll_cross_letters`/`soll_zones_letters`) and prints the agreement
  lines `soll_cross_agree`/`soll_zones_agree` (hand == composition per
  word). Report-only — no scored number reads these fields, and a
  fixture root without composition data degrades to a warning. First
  reading on the dev words: crossings agree 7/10, zones 6/10, with the
  disagreements exactly the named composer findings (the t
  under-crossing, the W retrace, the join-formed loops) (#353).

- **The duel viewer and the round chronik (`tools/tracebench/view.py` +
  `chronik.py`) — the methods beside each other AND beside the author's
  own pen, kept per round.** The bench says which tracing is closer; it
  cannot show WHAT differs, and it says nothing at all about the half of
  the question the owner asked on 2026-08-14 — see the methods next to
  one another and next to the hand re-tracing, both as the finished
  trace over the plate and as HOW it is written. `view.py` builds one
  self-contained HTML page in the `tools/fitview` discipline (data:-URI
  crops, inline CSS/JS, no fonts, no CDN, no network, pinned by a test
  that refuses any `http(s)://` in the artifact): per word the crop at
  2×, an SVG overlay in crop-pixel coordinates with one `<g>` per method
  plus one for the hand reference (green — the Werkbank's own
  trace-over-ink colour; chain red, follower blue, everything else from
  a fixed palette), per-method toggles, and the per-word numbers of an
  attached `--json` report (`dtw_xh`, `aiou`, cross matched/spurious,
  retrace ratio) beside each. The writing-order animation follows the
  MVP doctrine of `docs/reference/animation-rendering.md` §1 —
  `stroke-dasharray`/`stroke-dashoffset` on `pathLength=1`, every
  visible method started in sync, each stroke's duration proportional to
  its arc length at a constant pen speed measured in x-heights per
  second, every pen lift a real pause and a real gap, marks (via
  `frames.classify_strokes`) drawn thinner. The geometry is never
  re-derived: both sides travel `BenchFrame.trace_to_bench` →
  `bench_to_crop_px`, exactly as the scorer reads them, and candidates
  arrive through the existing file-provider contract, so a file in
  another frame is refused rather than drawn. No clock is read inside
  the build (`--title` injects the stamp) and label order never comes
  from a set, so identical inputs produce identical bytes — asserted
  across two interpreters with different `PYTHONHASHSEED`.
  `chronik.py snapshot --label … --files …` then files a round's
  artifacts into `<root>/<UTC-stamp>-<label>/` with one `INDEX.md` line,
  under the `tools/dbsnapshot` discipline: create-only (an existing
  round is never opened, renamed or removed, and there is no delete
  path), every source verified to exist and carry bytes BEFORE the
  directory is created, and a root that must lie outside the working
  tree — `--root` / `KS_CHRONIK_ROOT`, else the `tracebench-chronik`
  sibling of the `KURRENTSCHRIFT_ARCHIVE` clone, never a silent
  `temp/` that the next `git clean -xfd` takes away. So the comparisons
  of every optimisation round persist, and the good ones can later seed
  a public method explainer. Measurement and display only: no DB, no
  API, no `core/`, no rendering, and nothing filed inside the
  repository (#344).
- **The ink follower (`tools/pairlab/follow.py`) — route A of the
  Tintenfolger plan, with every shipping weight declared PROVISIONAL.**
  A re-linearising restart on the chain fit, exactly as
  `docs/proposals/tintenfolger.md` §3 formulates it and nothing more:
  solve 1 is the harvest's own `fit_word_chain`, then each round rebuilds
  the problem from `respec_from_solution` and solves it again from zero,
  stopping as soon as a round moves no anchor by more than
  `FOLLOW_ROUND_EPS_UNITS`. What that buys is the three things the chain
  freezes at its INITIAL anchors — the chord parameterisation, the
  landmark correspondence, the overlap seam exemptions — re-frozen at the
  found optimum, where the fit worked hardest; what it CHANGES is the
  meaning of one term: with the chain optimum as the initial geometry the
  Tikhonov term prices displacement from THAT rather than from the chart
  form, i.e. a proximal/trust-region term instead of a form prior. That
  change of meaning is the whole of v1; the change of value is the §14
  arm ① ladder, and until it is measured `FOLLOW_PROX_WEIGHT` stays at
  the chain's own λ — no default here is calibrated, and
  `FollowWeights.provisional` stamps that into every artefact the tool
  writes. The retrace guard is realised as PER-ANCHOR Tikhonov weights
  (the objective already carried `reg_w`): anchors a retrace zone of the
  init path spans keep the full chain λ while everything else is released
  to λ_prox, with the scaling in `reg_w` rather than in `lambda_reg` so
  that λ_prox = 0 stays expressible with the guard standing. Zones are
  detected with `core.geometry.detect_retrace_pairs` at 0.15 xh, the
  trace bench's own rule, mirrored rather than imported — the ruler must
  not be imported into what it grades. `follow_case` mirrors
  `harvest.chain_word_strokes` by USING it: the per-slot grid windows,
  the chainable runs, the welded pen path, the wire caps and the stored
  record shape are the harvest's own (a test asserts the whole word trace
  is byte-identical to the harvest's at `rounds=0`), and the follower
  replaces exactly one thing in that pipeline — the fit each run uses.
  The CLI writes a `tools/tracebench` file-provider candidate
  (`--candidate-out`, the mandatory `"frame": "word_registration"`, a
  word without a pen path excluded AND counted rather than written as an
  empty candidate) and sweeps one weight per run (`--sweep prox=…`).
  Strictly additive: `KS_FOLLOW_*` never moves a `CHAIN_*` (pinned by a
  test), no chain solve changes, the harvest gets no follower path, and
  nothing here touches the DB, the API, `core/` or rendering (#343).
- **The tracebench harness (`tools/tracebench/run.py`) — stage C of the
  Tintenfolger plan, the ruler put to work.** `uv run python -m
  tools.tracebench.run [--candidate chain|authored|traced|file] [--split
  dev|confirm|all]` scores an automatic word tracing against the
  hand-made one and prints the columns
  `docs/reference/qualitaetsmetrik.md` §14 pre-registered — one stable
  line per word, then the block, then (with `--compare`) the paired
  deltas whose sign test is IMPORTED from `tools.pairlab.chainbench`
  rather than restated. `reference.py` turns the frozen
  `word_instances.json` plus each entry's `word.json` into bench frames,
  stored rows and lazily read ink masks, with the `pairmeas` doctrine on
  the losses: a `frame_stale` row and a row without a frozen entry are
  excluded AND counted by reason, never silently dropped. `candidates.py`
  makes a candidate literally a `word_instances` row — validated against
  the wire caps the write endpoint enforces, so a trace the product could
  never store is caught rather than praised — behind four providers:
  `chain` runs the HARVEST's own code path (the trace half of
  `_harvest_case_chain` was lifted into the public
  `harvest.chain_word_strokes` and is asserted byte-identical to what the
  harvest stores; a baseline that is a reimplementation stops being the
  baseline the moment the two drift), `authored` doubles as the identity
  gate, `traced` reads the stored harvest rows, and `file` demands the
  literal `"frame": "word_registration"` so a trace in an unstated frame
  is refused instead of measured as a catastrophic error. Three rules
  the CLI ENFORCES rather than trusts: the startup assertion that all ten
  frozen development words are present as `authored`, non-`frame_stale`
  rows (a ruler that lost a word reports a better number for the rest),
  the refusal of `--split confirm` under five words, and the identity
  gate — `authored` against itself must land on dtw = 0, chamfer = 0 and
  every counter matched, and a FAIL exits non-zero because from there on
  no candidate number means anything. Beside them a report-only
  direction audit of the reference set (per body stroke, endpoint
  concordance against the candidate) — a backwards human trace is a
  fixture-quality signal, not a model error, which a forward-only DTW
  could not otherwise tell apart. Measurement only: no DB, no API, no
  `core/` change, no rendering.

  **The identity gate earned its keep on its first real run**: it FAILED
  on unter/mit/linken because the crossing matcher's refusal margin
  refused two TRUE crossings closer than 0.20 xh even at distance zero —
  a trace against itself. Repaired inside §14's pre-registered
  free-fix window: structure populations (crossings, retrace zones) are
  now matched one-to-one by ascending distance under the radius cap
  (`frames.match_points_one_to_one`); the refusal margin stays with the
  marks, whose single-query frame it was built for. After the fix the
  gate passes exactly (dtw 0, chamfer 0, all counters matched,
  `direction_uncertain` 0 across all ten hand traces).

  **The first baseline is committed to §14 and freezes the ruler**: the
  chain fit against the hand scores `dtw_xh` median 0.062 xh (p90 0.262)
  — but the complaint sits in STRUCTURE, exactly as pre-registered: 19
  invented crossings, 21 invented retrace zones, retrace-arc ratio 1.51
  (the chain re-inks 51 % more than the author), with `unter` (0.439,
  max_absorption 132 — the known collapse case) and `muß` (0.242, two
  lost crossings) carrying the tail. A one-time step sweep
  (0.02/0.03/0.05) pins 0.02: `dtw_xh` moves only +5 % across it, the
  retrace-arc measure is genuinely step-bound. Four reference words are
  flagged `marks_uncertain` (the author drew the i-stroke/u-bow
  connected) — a fixture-quality note for the confirmation set, not a
  candidate error (#341).
- **`tools/inksight` — the isolated InkSight pipeline (Tintenfolger route
  B, T0).** Three stages split at a process boundary so no dependency
  crosses: `prepare.py` (repo env) turns frozen wordbench crops into
  224×224 white-padded model inputs plus a `frames.json` recording the
  affine per word, `run_inksight.py` (isolated Python-3.11 venv, the only
  file importing TensorFlow) asks the released Small-p checkpoint all
  three prompts per crop — `Derender the ink.` · `Recognize and
  derender.` · `Derender the ink: <word>`, the last one fed with the word
  we already know — and decodes its `<ink_token_N>` answer, and
  `to_candidate.py` (repo env) inverts the affine and converts to the
  stored `word_instances` trace frame through the SAME
  `_px_to_word_units` the harvest and the follower use, emitting one
  tracebench candidate file per prompt. Measurement only: the derendered
  geometry never reaches `core/`, the database or rendering, and is never
  a ductus source. Two honesty rules are wired in rather than documented
  away — the XLA flags InkSight's own `utils/tensorflow.py` sets are
  replicated before the first TensorFlow import (without them TF ≥ 2.18
  silently decodes DIFFERENT ink), and the 225-level token grid's
  resolution floor is reported per word (`grid_step_crop_px`, 1.00–1.38
  crop px on the dev set) beside the raw ink-token count that exposes a
  truncated decode. Strokes are emitted exactly as the model produced
  them: the only judgement applied is the wire contract, and a row that
  violates it is stamped `failed` with a reason instead of being cleaned
  up. Weights (Apache 2.0, 518 MB) are downloaded per the README recipe
  and stay untracked, like the venv and every run artefact (#340).
- **The tracebench ruler (`tools/tracebench`) — stage B of the
  Tintenfolger plan.** The measurement modules an automatic word tracing
  is graded with, defined by `docs/proposals/tintenfolger.md` §2 and
  built before any candidate exists, so the criteria cannot be chosen
  after seeing a result. `metric.py` carries the distances and imports
  NOTHING of this project (numpy and scipy only, pinned by parsing its
  own imports — a ruler must not be movable by the engine it grades):
  `dtw` is the `dtw_xh` headline, unconstrained, Euclidean, forward only
  (writing direction is ductus truth) and normalised by the length of
  the OPTIMAL warping path, so the number is a distance in x-heights
  that neither the word's length nor the sampling density moves;
  `aiou` is the paper-faithful Adaptive IoU against the ink MASK (1-px
  rasterisation, never bridging a pen lift, 3×3 dilation to the IoU
  peak), which keeps the width channel out of the geometry number and
  extends the column to specimens nobody traced; `chamfer` reports both
  directions unaveraged, because a missing i-dot inflates exactly one of
  them. `frames.py` builds the comparison frame from the frozen
  `word.json` alone (crop pixels re-expressed in x-heights) and sends
  every path through its OWN registration to get there — two rows whose
  stored labels share no digit land on identical bench points — and adds
  the stroke bookkeeping the distance cannot do: marks split off the
  body (`DIACRITIC_MIN_Y` + arc cap), lifts compared as positions rather
  than as cost, and one shared refusal contract
  (`ref/cand/matched/missing/spurious/ambiguous/pos_err_xh`) over
  `landmarks.nearest_unique_point`. `counters.py` puts that contract on
  the hard places — loop crossings and retrace zones, detected on BOTH
  sides at one common discretisation with the existing detectors at
  their own thresholds — so a lost structure is reported as a structure
  defect instead of dissolving into a small distance. `sets.py` freezes
  the ten hand-traced development words as an append-never constant.
  Measurement only: no DB, no API, no `core/` change, no rendering, and
  no numbers yet — harness, candidate providers and the first baseline
  table arrive with stage C (#339).
- **The frozen word-trace artifact (`word_instances.json`) — tracebench
  stage A.** The wordbench fixture exporter and its API twin freeze the
  stored word traces of each set alongside the measured joins: every
  `word_instances` row travels (the 10 hand-`authored` re-tracings that
  form the Tintenfolger reference set, plus the harvest's `traced` chain
  fits as context), lean-projected to the frame keys
  (`registration_px` + `xh_px` + `fit_path`) so both provenances keep
  the same shape. A machine **frame gate** generalises the #334/#336
  failure class: a row whose registration no longer matches the frozen
  rect/lineature it will be drawn over is stamped `frame_stale` with a
  readable reason — never dropped — and an `--only` refill gates against
  the root's own frozen `word.json` entries (its live debut stamped
  exactly the four rows re-registered by #334/#336 when refilled into
  the pre-#336 roots). `--only` grows `word-instances` and `instances`
  (both artifacts in one pass), shared verbatim between exporter and
  fetcher; the fetcher reads the already-public
  `GET /sources/{id}/word-instances`. The plan the artifact serves —
  reference set, tracebench ruler, the chain-fit-refinement route vs.
  the InkSight route, pre-registered criteria — lives in the new
  `docs/proposals/tintenfolger.md` (indexed in `docs/index.md`);
  `docs/research/bildsynthese-und-stiftbahn.md` gains the 2026-08-14
  addendum (reference set begun; the Small-p fine-tune assumption
  corrected: no training code exists or is coming, so route B re-scopes
  to a small own model on engine pairs) (#337).

- **`docs/research/` — a home for the idea-feeding literature.** New docs
  layer for external research notes that never follow the code, so the
  folder taxonomy answers "is this a plan, a protocol or a paper summary?"
  at a glance: `kurrent-writer-and-recognizer.md` moves there from
  `proposals/` (which is now purely implementation proposals and their
  protocols), joined by the new `graves-handschrift-synthese.md` — a
  54-source literature report on handwriting synthesis (Graves-2013
  mechanics, priming/biasing, the physical plotter pipeline, the
  GAN/Transformer/tokenisation successors), editorially cleaned from its
  deep-research export (25 base64 formula images replaced by text
  notation, flattened footnote digits turned into readable source
  references). The index, the write-docs skill, `sprachregelung.md` §1
  and the copilot docs tree all carry the new layer; two glossary §6
  entries (MDN, Priming/Biasing) anchor the terms the report brings in (#329).

### Changed

- **Structure counters v2 — a dated re-baseline of the trace bench's
  crossing and retrace counts** (`tools/tracebench/counters.py`,
  pre-registered in `qualitaetsmetrik.md` §14 `aug16` from the owner's
  manual audit of the dev words, every constant measured on the named
  examples). A crossing now exists only where one line PIERCES the
  other — clearly in on one side and out on the other, both ways
  (`_pierces`, window 0.25 xh, margin 0.05 xh ≈ half a stroke width) —
  which retires the 15-degree angle threshold: a retrace release is no
  crossing however sharp, a piercing loop closure is one however
  shallow. A retrace requires its partner ARC-NEAR (gap ≤ 1.0 xh) and a
  real pass (≥ 0.30 xh): anti-parallel proximity with a long way in
  between is a **touch** (writing past each other), a partner in
  another pen stroke an **overlap**, a diverging cusp nothing — touch
  and overlap are counted and reported (`touch_ref/cand`,
  `overlap_ref/cand`), never part of a loss. The owner's verdicts are
  pinned as tests, the identity gate still passes exactly, and
  dtw/aiou/chamfer/marks are untouched (the v2 baseline's dtw is
  byte-identical to v1). New v2 chain baseline: invented crossings
  19 → 13 (6 were tangential artifacts), invented retrace zones
  21 → 5 — the rest reclassifies into 9 invented touches (letters
  composed too close) and 6 overlaps; hand counts move onto the ductus
  budgets (Wer 5 → 3, muß 3 → 1). The duel page draws the three zone
  classes distinctly (solid/dashed/dotted); glossary gains
  „Durchstoß-Kriterium" and „Berührung (Struktur-Zähler)". v1 numbers
  of the aug14 baseline and arms 1/5/6/6b stay archived and are not
  comparable to v2. **v2.1 amendment** (the owner's second audit pass):
  a ring whose two chords are each other's anti-parallel partners is
  the incidental self-crossing of one out-and-back-with-release —
  retrace-internal, suppressed (`CROSS_PARTNER_NEAR_UNITS`); exactly
  the disputed rings fall (unter-t, mit-t, zwei-w, linken-k-exit)
  while a retrace through FOREIGN ink keeps its rings. Crossing SITES
  are counted, not events. The duel page's numbers table gains
  Berührungen/Überlagerungen columns for every layer and both Soll
  rows. v2.1 chain baseline: invented rings 4, invented zones 5,
  invented touches 9, overlaps 6 — most of the stack-word „inventions"
  were the chain's own overlapping strokes crossing incidentally (#351).

- **Follower arms 5 and 6 recorded in the quality-metric §14** (doc-only):
  the overlap term is acquitted of the §13 brake hypothesis (switching it
  off is mildly better, the structure veto vs the baseline remains), and
  the landmark arm — after the geodesic-walk repair made extrapolation
  fire on real ink — measures null at the middle rung and pointwise
  significantly worse at full parity. The finding that outranks both
  arms: 12 of 21 landmark correspondences point at ink with no crossing
  (touch points, T-junctions) — the correspondence cap; the next
  pre-registered hypothesis is class-aware correspondence, not more
  weight. No default adopted (#347).

- **Follower arm 1 result recorded in the quality-metric §14** (doc-only):
  the pre-registered lambda ladder ran paired against the frozen `aug14`
  baseline — every rung fails the co-primary structure gate, so the
  naked form-release formulation is rejected by its own veto while the
  ink pull itself is validated (AIoU +0.10 on every rung). One named
  protocol deviation (decade ladder with realized ratios instead of the
  ill-defined percent-of-e_geo dialing at a restart) is recorded in the
  entry. No default adopted; `FOLLOW_*` stays provisional; next
  pre-registered steps are the structural data-term arms (#345).

- **The word-trace assembly moved to `tools/pairlab/trace.py`, and the chain fit
  gained three additive handles for a re-linearising restart — all four changes
  proven inert.** `assemble_word_strokes` and its helpers left
  `tools/laufform/harvest.py` bodily unchanged (a pure move, asserted
  line-for-line) because the coming ink-follower
  (`tools/pairlab/follow.py`, `docs/proposals/tintenfolger.md` §3) needs the same
  assembler and `tools.pairlab` importing `tools.laufform` would be an import
  cycle — the harvest already imports `pairlab.chain`, `pairlab.anchors` and
  `pairlab.connector_qc`; the same one-shared-module resolution
  `tools/pairlab/anchors.py` took, with the harvest re-exporting every name so
  no caller or test changes. In `chain.py`: `respec_from_solution` rebuilds the
  segment specs with the SOLVED anchors as their initial ones (everything else
  verbatim), so a second `build_chain_problem` freezes the chord
  parameterisation, the landmark correspondence and the overlap exemptions at
  the first solve's optimum instead of at the composed start — measured on the
  synthetic ink pair, that staleness is ~0.06 xh of sample displacement after
  0.2 xh of injected placement error; `_ChainProblem.skel` carries the
  band-restricted skeleton the fields were built from, for consumers only and
  never read by the objective (pinned by a test that nulls it and re-evaluates);
  and `build_chain_problem` takes `max_anchor_delta` / `connector_max_delta`,
  which at their default None are exactly today's module constants. The slot
  BLOCK bounds stay unparameterised on purpose — they are an asymmetric x/y pair
  rather than one cap, and a restart's placement budget is its own decision. A
  chain solve is bit-identical to the pre-change module on both the toy and the
  rasterised-ink problem, so nothing here re-baselines the harvest (#338).

- **Declared wordbench re-baseline `aug14`** (full fixture re-export, the
  first since `jul31`): the frozen reference crops now carry the
  #334/#336 rect corrections (detached i-marks that lay fully outside
  their rects), and the roots catch up to the `aug07` write round.
  Headline against the documented `aug07` state: words 0.110392 →
  **0.110703**, pairs 0.165678 → **0.165688** — composition untouched;
  the movement sits in the corrected references (`haben`/`ein`/`einen`/
  `zwei` improve, `regieren` honestly worsens because its i-stroke is
  finally part of the reference the composition must cover). Documented
  as a dated section in `docs/reference/qualitaetsmetrik.md` §6 (#337).

- **Research note on the image-first parallel track: offline handwriting
  generation for Kurrent and the way back to a pen path.** New
  `docs/research/bildsynthese-und-stiftbahn.md` surveys the current
  offline-HTG landscape (GAN · transformer · diffusion families, with
  DiffusionPen/One-DM as fine-tuning favourites and Emuru's
  synthetic-font pretraining recipe adapted to the project's own engine
  as the data-scarcity answer), the licensing-triaged training-data
  situation for Kurrent word images (CC-BY line datasets, the
  Sütterlin-era gap, papers linked rather than committed), the
  offline-to-online trajectory-recovery state of the art (InkSight,
  TRACE, the geometric route — and the repo's own chain fit as the
  prior-guided competitor, with the traced `word_instances` as the only
  existing online Kurrent ground truth and hence the evaluation bench),
  and a cheap-to-expensive test ladder T0–T4 ending in a plotted
  postcard A/B against the current engine. Indexed in `docs/index.md`;
  the external umbrella term HTG gets its glossary entry in §6 (#330).
- **A zoom slider in the word trace editor, so a word can be re-traced at
  natural writing size on a tablet.** The W3 editor
  (`WordTraceEditorDialog`) gains a 1–8× size slider: the crop scales
  inside a scrollable container, fingers pan the zoomed view
  (`touch-action: pan-x pan-y`) while pen and mouse draw — touch
  pointers are ignored by the stroke handlers, which doubles as palm
  rejection — and the drawn trace keeps a constant on-screen thickness
  (stroke width divided by zoom), so zooming in reveals the ink instead
  of a fatter overlay. Groundwork for hand-tracing the `authored`
  reference set the research note's ink-follower benchmark needs (#330).
- **The word trace editor rebuilt around actually writing on a tablet.**
  First real S-Pen session feedback: the dialog is now fullscreen, every
  control (save/close, size slider, undo/clear/reset, stored-trace
  toggle, stroke count) moved into the header ABOVE the drawing surface
  — while writing, the hand rests exactly where footer controls used to
  sit and a graze there interrupted the stroke — the canvas owns the
  whole remaining viewport, the long intro text moved behind an
  `InfoHint`, and the size slider now also SHRINKS (0.25–8× in 0.25
  steps, shrunk words centred), because on a tablet the crop at dialog
  width can be larger than natural writing size (#331).
- **Trace editor: shrink floor lowered to 0.1× and the drawn line made a
  true 2-CSS-pixel hairline.** Fullscreen made the 1× baseline much
  larger than the old dialog width, so natural writing size on a tablet
  can sit below the former 0.25× floor (now 0.1–2× in 0.05 steps —
  capped at 2× because tablet use showed higher zoom unused while
  packing so many steps into the slider that it was hard to set
  precisely) — and
  the zoom-compensated stroke width, constant relative to the container,
  drew a line far fatter than the shrunk ink it traced; both overlay
  paths now use `vector-effect: non-scaling-stroke` with fixed pixel
  widths, so the trace stays a hairline at every zoom. The canvas also
  drops `touch-action: pan-x pan-y` for `none` with hand-rolled finger
  panning: Chromium treats the pen as a pannable pointer, so the browser
  recognised a short pen stroke as a scroll gesture, fired
  `pointercancel` and broke the drawn line off mid-stroke (#332).
- **Word-sample crops actually reach the browser after a sidecar fix.**
  The #334 rect corrections never arrived on the tablet: the sample
  metadata URL carried a hard-coded `?v=2` and the crop PNGs no version
  at all, so the edge cache kept serving the old data for days. Both
  URLs now share a bumped `WORD_SAMPLES_V` (v=3) and accept the
  admin-wide reload stamp (`t=`), the words overview re-fetches the
  metadata on „Neu laden", and stale-metadata/fresh-crop mismatches
  (which squashed the taller crops) are gone. Alongside, a second
  sidecar audit for DETACHED marks fully outside their rect — invisible
  to the #334 edge audit — widened three more rects (the i-Striche of
  `zwei` and `regieren`, the i-dot of the Abb.-22 `in`); the two stored
  rows were re-registered through the admin PUT in the same action, the
  hand-authored `zwei` trace with its strokes untouched (#336).
- **Trace editor: text selection and the context menu are suppressed.**
  An S-Pen long-press mid-stroke selected the hint text (native
  selection handles + copy toolbar) or opened the browser context menu.
  The fullscreen dialog's paper now carries `user-select: none` and
  swallows `contextmenu`; buttons and slider are unaffected, the
  `InfoHint` popover renders in a portal and stays selectable. A shrunk
  word is additionally centred in BOTH axes of the canvas area, so the
  writing zone sits mid-screen instead of directly under the header
  controls the pen hand kept grazing (#335).
- **Trace editor: panning is an explicit mode, fingers are fully inert
  while writing.** Even hand-rolled finger panning fought the writing
  hand — resting fingers and palm shoved the view around mid-stroke. A
  Schreiben/Verschieben toggle (the wizard's Zeichnen/Anpassen pattern)
  replaces the gesture: in draw mode touch input does nothing at all,
  in pan mode any pointer — pen, mouse or finger — drags the view (#333).
- **The words overview shows which specimens are already hand-traced.**
  Every card whose stored trace is provenance `authored` carries a
  filled "von Hand" chip and the toolbar counts the tab's progress
  ("0/63 von Hand nachgefahren") — the glanceable state for working
  through the manual reference set, fed from the shared workbench rows
  at no extra request (#331).

- **The crossing landmark as a DATA term in the chain fit — inert by default,
  with its energy scale calibrated before any weight is proposed.** New pure
  module `tools/pairlab/landmarks.py` finds a ductus polyline's proper
  self-intersections (chord pair plus both chord parameters, half-open so a
  crossing on an anchor is counted once, never bridging a pen lift) and
  classifies the well-conditioned ones as landmarks (≥ 15°, ≥ 0.35 xh arc
  separation, co-located duplicates merged — this reproduces
  `qualitaetsmetrik.md` §13a's census exactly: 43 landmarks over 26 of the 34
  frozen v0 rows). Beside it the ink side: skeleton branch points (≥ 3
  8-neighbours, adjacent ones collapsed to their centroid) and an explicit
  refusal to assign an ambiguous one. `tools/pairlab/chain.py` gains the
  correspondence term over those pairs — linearised the way every other
  operator of `_ChainProblem` is (chord pair and parameters frozen at the
  initial anchors, so the fitted crossing is the average of the two branch
  points and hence LINEAR in four plan anchors, with an exact gradient),
  weight `CHAIN_LANDMARK_WEIGHT` / `KS_CHAIN_LANDMARK_WEIGHT` **default 0.0**
  and byte-identical there (value and gradient bit-for-bit the term's absence,
  pinned by a test), `landmark` added to `GRADIENT_TERMS` so
  `gradient_decomposition`'s sum check covers it. Why this is not a fifth
  attempt after §7/§8/§10/§11d: those four priced a PROXY (curvature,
  distance, stiffness) on an assignment-blind objective, and this states a
  correspondence — *this point belongs on that point*. `tools/pairlab/landmarklab.py`
  is the probe: `--calibrate` reads `e_geo / e_landmark` at BASELINE optima
  only (§11c's lesson — a ladder chosen by analogy put the bind term at 0.2 %
  of this objective's energy scale and produced an empty experiment), then the
  effect run reports the fitted crossing height per occurrence against the ink
  target, pooled by joined vs. word-final, with its costs and with the
  structure-or-slide column that says whether a weight moved the structure or
  just translated the letter. Measurement only: no DB, no API, no `core/`, no
  rendering, and no default weight is proposed from a 14-occurrence
  single-glyph development set (#328).

- **Docs drift pass, with the layer taxonomy sharpened to match
  reality.** The index's layer shorthand no longer claims every
  `reference/` doc is lebend-or-bindend (HTR/animation/style-analysis
  carry the status of their planned build-out), `concepts/` is described
  as the design core it actually is, the proposals index is grouped by
  status word so plan and protocol separate at a glance, and
  `optimierungs-werkbank.md` is re-labelled `bindend` — its §3–§5
  doctrine is API-enforced and read before every basket run; „umgesetzt"
  was not in the closed status vocabulary. Stale claims fixed in the same
  pass: the last `position`-keyed tuples in `architektur.md` §3/§12 and
  `styleanalyse.md` (the schema key is `(glyph_key, variant)` since
  R2/migration `0021`), architektur §16's pre-redesign admin routes, the
  metric doc's stale `aug02` headline (actual: words 0,110392 · pairs
  0,165678, re-baseline `aug07`), style-guide §9's drifted token copy
  (now a pointer to design-system §2), `werkzeuge.md` missing
  `dbsnapshot`, `fitview` and the pairlab entry scripts,
  `datenablage.md` not knowing the committed `data/humanbench/` tree,
  `naming-und-setup.md` §3 missing `/data` + `/tools`, the
  `mvp-roadmap.md` head now declaring the retired `/mvp/` folder
  historical wholesale, and the audit-licenses skill's dead base64
  exclude (its target was deleted in #209) with the stale
  woff2-duplicate baseline note (#329).

### Fixed

- **The duel page's resting trace no longer loses its tail**
  (`tools/tracebench/view.py`, owner report: the hand trace of „unter"
  ended at the t on the page while the admin editor showed it complete —
  the trace DATA was complete, x 9..269 of a 274 px crop). Cause: the
  static `stroke-dasharray="1"` + `pathLength="1"` +
  `vector-effect="non-scaling-stroke"` combination mis-scales the dash in
  some engines and swallows the end of the longest paths. The resting
  markup now carries no dash at all; the dash is applied by the JS only
  while the writing animation runs and removed again in the final state (#350).

## [0.24.0] — 2026-08-11 — Class rules, floors, human judgement pass, stranded-anchor repair

### Added

- **The hold-out round is judged, and it retires the metric it was meant to
  confirm.** 95 occurrences the judge had never seen plus 10 blind repeats,
  all 105 rated with the corrected sheet against unchanged fits. `d_end` — the
  distance from a letter's chain end to the nearest ink — passed the criterion
  that was fixed before the number existed (AUC 0.764, exact one-sided
  p = 0.012) and is dropped anyway, on two checks nobody had pre-registered:
  it does not separate `E` from the other defect classes (0.539, chance), so
  it was never seam-specific and the name was the claim; and the plain `peak`
  we already compute beats it (0.888 for „any defect" against „good"). The
  development figure also picked the judged end from the human's click, which
  no acceptance criterion can use — the confirmed variant takes the worse of
  the two ends under one rule for every screen. `B` („a whole stretch beside
  the ink") turns out to be a `d` problem rather than a fit problem: a rigid
  shift removes 0 % of its residual, and 5 of the 7 `d` occurrences carry it
  while every other frequent glyph sits at 0–2. The prevalence shift
  (`E` 23.3 % → 7.4 %) is recorded as *consistent with* the instrument fix and
  explicitly not as proof — the judge knew the prediction and a drawing cannot
  be blinded — while the opposite artifact is measured and left open: the
  faint pen path may mask real seam defects (good-screen `d_end` p90
  0.047 → 0.067, p = 0.08). Findings in `qualitaetsmetrik.md` §10, judgements
  and slim key under `data/humanbench/runde-02-*`, `d_end` in the glossary as
  a rejected metric (#320).

- **The location question §9 left open is settled — against the hypothesis,
  and that closes the last repair path for the outlier class.** §9 withdrew
  „22 of 23 gate rejections sit at corner anchors" as circular (it came from
  the maximum of our own detector) and required a non-circular analysis before
  anything is built there. The 35 human markers of the hold-out round, scored
  against the landmarks the template itself carries, look like a hit: 42.9 %
  in a landmark neighbourhood against 23.0 % by chance, p = 0.007. The control
  removes it entirely — drop the chain ENDS from the landmark set, where `E`
  („kink only at the edge") sits by definition, and 12.9 % remain against
  18.4 % expected, p = 0.85. The only location structure in the markers is a
  tautology; nothing concentrates at corner anchors or internal pen lifts. The
  strong form of the §8 conjecture is therefore no longer merely unsupported
  but measured away at any size that would have justified an intervention, so
  the bending term, the hinge and now the corner-anchor sample support are all
  out, and the harvest gate stays a fallback that discards rather than repairs.
  A fourth attempt needs a new diagnosis, not a new objective term. `W`
  („wobble") is a different matter and remains untried: both rejected terms
  aimed at the single jump, not at the unsteady line (#320).

- **`tools/dbsnapshot` — an archive of the hand-made data, and a restore drill
  that proves it works.** Two tables in the database cannot be recomputed from
  anything: `bboxes` (the crop, eraser, ink and donor work) and
  `templates.raw_path` (the stylus-drawn ductus). Everything else falls back
  out of those plus the committed chart bytes. Cloud SQL's own backups are
  instance-wide, keep seven days and cannot be read without restoring an
  instance; this project's failure mode is slower — a bad apply or re-harvest
  noticed weeks later — so `fetch.py` files a readable, diffable snapshot into
  a private repository outside the GCP project. Append-only by construction: a
  new timestamped directory per run, no overwrite, no delete path at all, and a
  run that would file fewer rows than the previous one fails instead, because
  an archive that quietly shrinks looks exactly like a full one in a directory
  listing. Every call is a GET, through the existing GET-only client, so the
  tool cannot mutate the deployed system even by accident. `restore.py` is the
  half that makes the archive more than a guess — an archive nobody has ever
  restored is a hope — and it is built for drills: the target URL is required
  and never read from the environment, a URL equal to `DATABASE_URL` is
  refused, an occupied target needs `--replace` and nothing is written without
  `--apply`. Templates are archived per STYLE rather than per source, since the
  unique key is `(style_id, glyph_key, variant)` and reading them per source
  duplicates every row of a two-source style. The manifest states the gaps it
  knows rather than hiding them (#317).
- **`tools/humanbench` — the blind judgement pass over the fits, as a package
  rather than a scratchpad script.** The automated benches score what a metric
  can already see; this one produces the other half — the author works through
  a sample of stored fits by eye, so a metric can be checked against human
  judgement instead of against itself. `build.py` draws a round and writes its
  payload, key, held-out reserve and provenance stamp: the sample is stratified
  by severity WITH a seeded shuffle inside the bands (without it a prefix is
  not a sample), carries blind repeats as the reliability bound, pads crops
  proportionally and draws pen lifts as lifts — each safeguard sitting next to
  the failure it was added for, because a safeguard without its failure is the
  first thing a later edit removes as noise. `page.py` renders one
  self-contained HTML page from that payload — crops as `data:` URIs, style and
  script inline, no font, no CDN, no network — and the mode follows the payload
  rather than a flag: one panel per screen is the category pass, two are the
  paired before/after comparison, whose side assignment exists only in the key,
  so the fix's own author cannot read the answer off the page. Nothing in the
  package writes anywhere: `page.py` and `analyse.py` see neither DB nor API,
  and `build.py` reads occurrences from files or, absent those, GET-only over
  the deployed read API. The method — taxonomy, construction rules, the
  pre-registered analysis plan — is `docs/reference/menschliche-bewertung.md`
  (indexed in `docs/index.md` and `reference/werkzeuge.md`); the findings of a
  round belong to `qualitaetsmetrik.md`. Payload and key are occurrence
  geometry and stay under `temp/humanbench/runde-<n>/`
  (`quellen-und-rechte.md` §5); what is committed is the human half alone,
  under `data/humanbench/` — the round's judgement text plus its provenance
  stamp and a `SOURCE.md`, with the `.gitignore` boundary drawn as an allowlist
  (`*.md` and `*-urteile.txt`) so a later round's payload cannot follow them in (#317).
- **`tools/humanbench/analyse.py` — the labelling pass's evaluation, in the
  order the plan fixed before the labels existed.** `page.py` collects the
  judgement and `build.py` decides what is judged; the third piece parses the
  emitted result text (`<uid>:<codes>[#x,y][@Ns][ "note"]`, category codes read
  straight from `page.CATEGORIES` so parser and instrument cannot drift) and
  runs the six pre-registered steps: test-retest reliability from the blind
  repeats, occupancy, gate validation, the coverage matrix (AUC ± Hanley-McNeil
  SE per category × metric), the place check over the clicked markers and
  drift over the sequence. The point is the ORDER: an evaluation written after
  seeing the labels can always be reordered until it says something, so it is
  code rather than a scratchpad script, and the second round re-runs the same
  analysis instead of a new one. Three rules from the plan are enforced rather
  than trusted — an unset marker is dropped instead of counted as „nothing
  wrong there", a screen carrying two findings drops out of the per-category
  place check because its one point cannot be attributed, and „komplett
  daneben" is excluded from every other category's numbers. A category below
  `MIN_POSITIVES = 8` gets the words „too few" instead of a number, and a
  per-category test-retest agreement built on fewer than three positive pairs
  is flagged as agreement about the negatives — which is exactly what the first
  round's 12/12 for `A` and `B` were. Reproduces the published round-2 numbers
  exactly (79 of 150 flagged, gate precision 11/11 against „any finding" and
  8/11 against the `A` labels, `spike` AUC 0.86 ± 0.06 for `A`, `cov` 0.84 ±
  0.05 for `W`, 20 of 20 single-labelled `E` markers at a stroke boundary). No
  DB, no API: the per-occurrence metrics arrive as a file the caller supplies,
  which is what keeps the learned geometry out of the repo
  (`quellen-und-rechte.md` §5) (#317).
- **`docs/reference/menschliche-bewertung.md` — the method behind the blind
  judgement pass, so a repetition is a rebuild rather than a replanning.** The
  project's numbers measure geometry; the pass measures which kind of defect
  any of them can see at all, and it deliberately yields no thresholds and no
  training set. The doc carries the six-category defect taxonomy with an
  operative definition, a recognition cue and a demarcation against its
  neighbour for each — three rounds of sharpening, and the most durable result
  of the exercise — plus every construction rule of the instrument next to the
  failure it was added for: the stratified sample WITH the shuffle inside the
  bands (without it a prefix is not a sample and the cleanest cases, where the
  false positives live, are unreachable), the blind repeats as the reliability
  bound (without them a low AUC cannot be told from label noise and „our metric
  is blind to this" is unfalsifiable), the held-out reserve, the proportional
  crop pad, the cartographic casing, pen lifts drawn as lifts, and one marker
  per screen with the rule that a missing marker is not a datum. Then the
  pre-registration (why the analysis plan is written before the labels, what it
  must fix, and that later additions are marked as such), a round as a
  step-by-step command sequence, what is kept and what is not and why (the
  judgements are committed — the author's own statement, unreproducible; key
  and per-occurrence metrics are not, and are rebuildable from seed and
  snapshot like the bench fixtures), the provenance stamp and why it is
  mandatory, why a second category pass cannot prove an improvement, and the
  known limits. Indexed in `docs/index.md` (quick links, tree, Reference
  section and the living-document table); the findings themselves belong to
  `qualitaetsmetrik.md` (#317).
- **`qualitaetsmetrik.md` §9 — the first round's findings: which defect any of
  our numbers actually sees.** 162 screens, 150 occurrences plus 12 blind
  repeats, judged against an analysis plan written before the labels existed.
  Roughly half the stored fits are clean. The largest defect class is not the
  one the shipped gate was built for: 23 % is a truncated stroke END —
  overwhelmingly a stroke start, the entry stroke the fit never reaches — and
  no metric sees it, because `cov_rmse_local` measures coverage in a window
  derived from the fit itself, so a fit that starts too late defines its own
  error away (AUC 0.54 against that class, and 0.26 among the flawed
  occurrences, where those cases look BETTER than the rest). The shipped
  `anchor_spike_ratio ≥ 8.0` gate rejected 11 occurrences and not one of them
  had been called good. The pre-registered prediction that „wobble" would be
  invisible to every metric is falsified — `cov_rmse` reaches 0.84 for it, and
  survives every artefact check — which narrows the standing claim „our metrics
  do not see what bothers a reader" to the outlier class alone. Two earlier
  statements are withdrawn: „22 of 23 gate rejections sit at corner anchors"
  was circular (it came from the detector's own maximum), and the human markers
  refute it no better than they support it at n = 6. Also settles the
  aggregation question the occurrence floor left open: local defect and
  globally failed fit are two populations, not one scale (1.7 % of anchors
  flagged for a good occurrence against 58–68 % for an unusable one, with a
  clean gap), which is what justifies treating them with different instruments (#317).

- **What a second judgement round would otherwise have had to rediscover.** A
  completeness pass over the retired scratchpad scripts, asking not „is this
  good" but „what is missing before a repetition is genuinely cheaper than the
  first time". Four gaps closed in the instrument itself: `build.py` now writes
  the **slim key** (`vorkommen.json`) that gets archived beside the judgements,
  so the archive is a copy of the key that was judged against rather than a
  second artefact hand-cut months later — and it carries the `slot`, without
  which two occurrences of one letter in one word cannot be told apart (round 1
  had three such words, and its hand-cut key dropped the field). `--only`
  restricts a round to the occurrences a reserve or key file names, applied
  BEFORE the severity ranking, which is what the pre-registered rule „develop on
  the labelled set, confirm on the reserve" needs in order to be runnable at
  all. The builder now warns, by name, about glyphs whose pen lifts it could not
  resolve: that read is admin-gated, so an unauthenticated round silently draws
  every multi-stroke letter bridged and manufactures its own findings. And the
  stamp records the two repeat rules that are constants rather than flags
  (`repeat_min_glyph_count`, `repeat_jitter`), the glyph and specimen coverage
  the first round's stamp had to count by hand, the instance rows that were not
  eligible BROKEN DOWN BY REASON (a filter nobody counted looks exactly like no
  filter, and only the tally tells „the harvest changed" from „the filter did")
  and `code_dirty` — a commit only says which code built a round if the tree
  was clean. `analyse.py` gains
  `--union W,B`, the one pre-registered analysis step that had no
  implementation: two categories the round shows to be inseparable are scored as
  one column, so confusability costs resolution instead of destroying the
  statement. Asked for, never default. Documented alongside: the contract of the
  `--rows`/`--spots` files (what each default metric column meant in round 1) —
  with the honest note that NOTHING in the repo produces them yet, so the
  coverage matrix, the gate validation and the place check of a category round
  still need that fourth module written; that the category-stratified repeats
  the method doc calls for are watched by the analyser but not yet buildable;
  and that the per-judgement seconds changed meaning after round 1 and are not
  comparable across rounds. First tests for `build.py`'s sampling half
  (`tests/test_humanbench_build.py`), two of which grade a safeguard against the
  failure it was added for rather than against a snapshot (#317).

- **The pair focus shows its drill plate like a word: green trace, red engine
  ink, one registration.** Every Abb.-20 drill is auto-traced into
  `word_instances` since the harvest, but the Übergänge view only offered the
  plain crop tile — the traced line and the system's answer met the specimen
  only two clicks away, in the Wörter detail. `/admin/uebergaenge?l=&r=` now
  carries a full-width „Platten-Beleg (nachgefahren)" panel wherever a traced
  drill of exactly that pair exists (matched by shaping the sample's word, the
  same rule the pair cards use): the same `WordSpineCard` the Wörter view
  draws — the green Nachfahrung and the translucent engine ink both on the
  row's measured registration, the engine's own face beside at the same scale
  — with both layers ON by default and the Wörter detail's layer toggles
  (`LayerDot` extracted to `shell/` for both views), a „Bewerten" score
  action, and a jump into the word detail. An override save resets the card
  through the existing `pairTick` (fresh composition via the render cache's
  `bust`, stale score dropped); a pair without a drill plate shows no panel (#307).

- **The Übergänge view shows the measured joins as ink, not as chips.** The
  occurrence panel of `/admin/uebergaenge` listed every dissected join by
  specimen id and `gen_chamfer` — it said where a join was measured and never
  what it looks like, which is the one thing a join is judged on. A
  `pair_instance` carries no pixel box (its geometry lives in the glyph_pairs
  frame, relative to the left glyph's exit), but it names the specimen and the
  left glyph's slot, and the letter occurrences of the same plate carry those
  slots as page-pixel boxes: the new pure `model.ts::joinCropBoxOf` unions the
  two into the join's own crop box, and the tile from the Buchstaben view
  (extracted as the generic `CropThumb`) draws it. Slot and glyph key must
  both match — where the two harvests disagree about a word's slotting, the
  chip row stays rather than showing the wrong ink (#306).

### Changed

- **The stranded anchor is now REPAIRED at harvest — the accepted alternative
  to the four rejected objective terms.** `tools/pairlab/anchors.py` holds the
  shared detector (both neighbouring steps ≥ 3× the median step of the own
  pen-stroke — the shape of the author-marked defect, 16/17 hit rate) and the
  repair: a flagged anchor is replaced by the linear interpolation of its
  nearest unflagged stroke neighbours, never snapping to ink (§8 showed why: at
  a crossing the nearest ink is the wrong stroke) and never crossing a pen
  lift. Both harvest storage paths apply it AFTER the gate, only to ACCEPTED
  occurrences: the gate keeps judging the unrepaired geometry (a repair is a
  near-rejection, never a pass), the stored `anchor_spike_ratio` stays the
  unrepaired number, and `measurements.repaired_anchors` lists what was
  touched — absence means untouched, pinned byte-identical by the golden
  test. The word trace deliberately stays unrepaired (the inspection layer
  shows what the fit actually did). The owner's explicit trade (2026-08-10)
  is recorded at the module: an interpolated anchor slightly off the ink is
  the lesser defect; the peak that poisons the per-anchor Laufform median is
  the one that must go. This removes exactly the judged defects — every
  author-marked peak sat in an accepted fit, so no yield or threshold moves (#327).

- **`tools/fitview` — the before/after page for the judged occurrences.**
  Re-runs the live chain fit on precisely the humanbench screens the owner
  marked (default: category `A`, both rounds, blind repeats merged), and
  renders each occurrence in the SAME frame the judgement used (window pad and
  4× zoom replicated from `humanbench/build.py`): left the unrepaired anchor
  polyline, right the repaired one, repaired indices circled, the owner's
  clicked marker as a cross. One self-contained HTML file, minutes per round
  instead of hours — the small-subset human loop the owner asked for (#327).

- **`tools/pairlab/peaklab.py` — the same loop over a NAMED working set.** The
  sibling of `tools/fitview`: instead of the judged screens it fits a small
  named set of words (default the five whose outliers the author marked plus
  three he passed as clean, so a round can tell „the peaks are gone" from
  „everything got flattened"), reports the lone excursions per letter
  occurrence with the spike ratio before and after, and with `--png` draws the
  fitted anchor chain over the specimen ink with every excursion circled —
  `--compare` puts the fitted and the repaired chain side by side in one
  window, so a shift is never a zoom. Four minutes per round instead of three
  hours; detector and repair are the shared ones from `tools/pairlab/anchors.py`,
  so what it shows is what the harvest does. Measurement only: no DB, no API,
  nothing renders (#327).

- **Per-term, per-anchor gradient decomposition of the chain fit — the
  diagnosis that has to come before the term.** An optimum is a point where
  the forces cancel, so „what holds the stranded anchor out there" is a
  measurement, not a guess, and until it is made a new term is a hopeful
  edit. `_ChainProblem.gradient_terms` splits the objective into its seven
  weighted forces (`geo` · `crop` · `width` · `coverage` · `overlap` ·
  `smooth` · `reg`) and reads each one per free anchor. `crop` is split off
  `e_geo` because the out-of-crop pull is a different statement about a
  sample than the distance field is.
  The build rule of the method is wired in as an assertion rather than
  trusted: every term is folded through the SAME chain rule and the SAME
  parameter packing the objective uses (`_fold_samples`/`_fold_plan`/`_pack`,
  now one code path instead of two), and `gradient_decomposition` re-adds the
  split and raises unless it reproduces the gradient L-BFGS-B actually
  followed. Measured on a real solve, the split misses it by 2.7e-14
  relative. A decomposition that does not reproduce the gradient describes a
  different objective, which is precisely the failure mode that would make
  the diagnostic drift away from the thing it diagnoses.
  `sample_slice_of_anchor` supplies the reading the earlier measurement got
  wrong: the field at the SAMPLES between an anchor's two neighbours. The
  objective never queries an anchor's own position, so a restoring force
  measured there quantifies something the optimiser cannot feel.
  `fit_word_chain(keep_solve=True)` hands back the solved problem and its
  argmin — off by default, because the problem holds the whole field stack (#322).

- **`tools/pairlab/gradlab.py` — the sweep that runs it over the harvest's own
  solves.** Same cases, same grid windows, same chain fits as
  `tools.laufform.harvest`, so the optimum it inspects is the optimum the
  stored occurrences came from. Per anchor it reports every term's force, the
  field at that anchor's sample window, and its displacement against its
  neighbours; the stranding detector is the shape the author's markings
  actually have (both neighbouring steps at least 3x the median step of their
  own pen-stroke, never across a lift). Every other letter anchor of the same
  solves is carried as a CONTROL population — a term that pulls as hard at a
  healthy anchor as at a stranded one explains nothing, and without that
  column the numbers would invite exactly that conclusion. Measurement only:
  no DB, no API, no rendering, nothing in `core/` (#322).

- **The neighbour-binding term: measured and REJECTED (`qualitaetsmetrik.md`
  §11b–§11d).** The pre-registered A/B, its criteria committed before any of
  its numbers existed. Run 1 failed on a ladder that turned out never to have
  switched the term on — at its top rung the weighted binding contributed
  4.9e-6 against a geometry term of 2.2e-3, 450× smaller, because the ladder
  was taken by analogy to `core.fit`'s constant and the operator being the same
  does not make the objective's energy scale the same. Named as the
  pre-registration's flaw rather than quietly patched, and re-registered with a
  ladder calibrated on baseline-only solves.
  Run 2, calibrated: **the term works and is still wrong.** Stranded anchors
  98 → 41, spike ratio 2.90 → 1.59 — and the share of stored anchors sitting
  off the ink RISES 18 %, where a 25 % fall was required. Smoothing the second
  difference of the displacements stops one anchor from making its excursion
  alone, so it takes its neighbours along: one anchor in blank paper becomes
  three, which is the worse failure for a per-anchor median. Cost bounds break
  on the lowest rung too.
  The apparent yield gain is fully circular and is the reason the criterion was
  chosen: accepted occurrences rise 209 → 218 with McNemar significant in the
  term's favour (p = 0.021), and **every** flip up to weight 1.0 was an
  occurrence the harvest had rejected for `anchor_spike` — the statistic the
  term suppresses by construction — while genuine convergence got worse
  (`not_converged_local` 21 → 31). Measured on §11's original criteria the term
  would have passed brilliantly on every rung.
  That closes the fourth repair path for the single-anchor outlier, after the
  bending term (§7), the hinge (§8) and the corner-anchor diagnosis (§10). What
  is left is not a fifth term but the cause §11a named: the coverage term's
  blindness to which segment owns a skeleton point. The hold-out (Abb. 20) was
  deliberately NOT spent — the protocol confirms only a weight that passed
  development, and spending a reserve on a refuted hypothesis burns it for the
  next one (#326).

- **The answer the decomposition was built for, and the term moved to where
  the defect lives (`qualitaetsmetrik.md` §11a).** 96 chain solves, 41 280
  letter anchors, at the optima the stored occurrences came from; 128 stranded
  anchors in 82 of 344 occurrences across 27 glyphs, so this is a property of
  the model and not of a glyph. The sum check held everywhere (worst 1.7e-13).
  **The coverage term is the driver**: 32.4× its control strength at a
  stranded anchor, aligned with the displacement to a cosine of −0.996, and
  decoupled from the distance field (`coverage` vs `geo` 0.912 → 0.554). Two
  of §11's four candidates die here. The width term is *weaker* at stranded
  anchors (0.9×). And the Tikhonov pull, which looked like a finding at 8.5×,
  is force/displacement 4.167e-3 stranded against 4.166e-3 control — the same
  spring stretched further, identical to four figures. Without the control
  population that number would have been read as an explanation.
  §11 had asked which counter-force *holds* the anchor out; measured, the
  question is the wrong way round. Nothing holds it — the data terms push it
  there and Tikhonov is the only restraint. The field reading at the samples
  (the one §11 marked as owed, because no anchor is ever queried) says why
  that is cheap: 0.1849 xh of anchor travel — ~5.7 px — costs 0.6 px of extra
  distance to ink at the samples. The spline absorbs the excursion.
  `CHAIN_LETTER_BIND_WEIGHT` now carries the term on the chain path's LETTER
  blocks, in the displacement form: second difference of the per-anchor
  deltas inside a letter's own pen-stroke, never across a lift, never across
  a segment, never on the anchors (which would be §7's rejected bending
  term). Default 0.0 and verified byte-identical on a real solve — every
  number of the pre-term run reproduces exactly — so the A/B's baseline arm
  is an identity rather than a re-derivation.
  Stated in the same place rather than left implicit: this term is a
  stiffness answer to an attribution problem. The measurement says the driver
  is the coverage term's blindness to which segment owns a skeleton point —
  the same blindness the overlap term was introduced for, one level down. The
  A/B measures a brake, not a cause, and a passing criterion must not be read
  as „the stranding is understood" (#322).

- **The autopsy of the `d` chart form (`qualitaetsmetrik.md` §12).** §10 had
  narrowed the human „Bereich daneben" verdict to one glyph and named the
  autopsy as the next step; this is it, over all 18 `d` screens, the 14
  stored occurrences they map onto 1:1, and the chart row itself. The
  deviation is neither a translation (the best one removes 0.6 %, an
  independent confirmation of §10's 0 % measured against the ink instead of
  the chart form) nor affine (a full scale+rotation+shear map reaches 10.6 %,
  and explains as much in the clean rows as in the flagged ones): ~89 % is
  non-affine, and it sits in ONE stretch of ductus — the ascender loop's
  closing run and the exit, anchors ≈ 90–119. The bowl is untouched. The
  human's own markers, projected back onto the drawn line, land at anchors
  92–118 in 8 of 10 flagged screens — the same stretch, from an unrelated
  measurement.
  The sharp part is geometric and label-free: **all 10 `d`s with a following
  letter shorten the exit run (−17 % to −33 %), all 4 word-final ones leave
  it alone.** So the exit defect is join-conditional, and the fix is NOT
  „move the Laufform's exit left" — variant 100 already carries the median
  correction, but as one averaged form over two populations that differ
  systematically, which no single Laufform can be. That is a model question
  (variant split, or the run-out belongs to the join generator) and is left
  open rather than guessed. The chart row scores 85.82, rank 46 of 62: the
  authoring metric is faithful to the chart cell, and the chart cell is not
  the running form (#322).

- **A neighbour-binding term in the fit objective — shipped inert, for a
  pre-registered A/B.** The single anchor that runs into blank paper is not
  stuck in a dead spot: measured at the 49 detected cases, the smoothed
  distance field pulls at `|∇d|` 0.898 of full strength and none of them sits
  on a ridge where the gradient would vanish. The anchor was driven there and
  nothing held it back — it is displaced 0.208 template units from the chart
  form while its own four neighbours sit at 0.047. The objective had no term
  for that: geometry, width, coverage and an ABSOLUTE Tikhonov pull per
  anchor, but nothing on the difference between neighbours.
  `_second_difference_operator` prices exactly that — the second difference of
  the DISPLACEMENTS, per pen-stroke, never spanning a lift. Which is neither
  the bending term of §7 (second difference of the ANCHORS, so it prices the
  real curvature a script lives on) nor the hinge of §8 (which prices
  distance, and „a jump onto nearby ink is still a jump"): an affine
  deformation of a stroke — what fitting a template to a hand IS — costs
  exactly zero, a lone anchor leaving its neighbours costs quadratically.
  `smooth_weight` defaults to **0.0**, so the objective is byte-identical
  until the A/B fixes a weight; a test pins that. The analytic gradient is
  checked against finite differences, because a wrong jacobian would not
  raise — L-BFGS-B would just converge elsewhere and the A/B would measure the
  bug instead of the idea. Corrected on a second reading: a **translation** is
  exactly free, a stretch or shear is NOT — the residual is
  `(A − I)·(second difference of the anchors)`, so it costs wherever the chart
  form is curved, which is where a genuine slant adaptation lives. The first
  test asserted „affine is free" by displacing the anchors linearly in the
  INDEX, a weaker statement that hid the gap; both halves are pinned now, and
  the docstring states the prior's real cost instead of overselling it (#321).

- **The three kinds of point are written down** (`vom-scan-zum-schreiben.md`
  step 4, glossary): **anchors** are the spline's control points and the fit's
  degrees of freedom (120), **samples** lie between them and are the ONLY
  place the objective reads the ink (~180), **steps** are anchor-to-anchor
  distances and what `anchor_spike_ratio` measures (119). An anchor therefore
  acts only indirectly, through the one or two samples around it — measuring a
  restoring force AT an anchor quantifies a force the optimiser never sees,
  which is exactly the mistake that produced a wrong dead-spot diagnosis. Also
  noted: `fitted_polyline_px` is the SAMPLE row, not the anchor row (#321).

- **`analyse.py` reads the page's tally block instead of choking on it, and
  uses it as a completeness probe.** The judgement sheet prints its own
  per-category count under the verdict lines, so the natural copy-paste
  carries them — and the parser rejected the whole file at the first one. It
  now parses those lines and checks each against the verdicts: a truncated or
  reassembled paste fails with the mismatch named, rather than quietly
  producing a prevalence table over whatever survived the clipboard (#320).

- **„Which codes are modifiers" is derived from the category table instead of
  naming `U` by hand** (`analyse.py`), so a verdict's size counts the findings a
  judge actually ticked and a later modifier cannot silently inflate it. The
  generalisation outlived what prompted it: a „could be better" tick, added so
  that `G` — „nothing I can name is wrong", which is not „as good as it gets" —
  could carry the author's reservation instead of swallowing it, and removed
  again before any round was judged with it. On every screen that already
  carries a defect the answer is foregone (the harvest holds such fits out
  anyway), so the tick would only have said something on the `G` screens, and
  next to each companion category it would have meant something else — a label
  set is worth less with an ambiguous column than without it. The ceiling
  question goes back to the one instrument that has a reference point, the
  paired comparison; `menschliche-bewertung.md` §2 records the attempt and why
  it was dropped (#319).

- **Recorded a rejected experiment: a curvature regulariser on the M4 fit
  (`qualitaetsmetrik.md` §7).** Chasing the capital S's spike one layer down
  found its real cause — the two `S` occurrences are written almost
  identically, and the difference is a single anchor the FIT parked in blank
  paper, 12 px from the nearest ink and 9.3× the median step off its neighbour,
  while 119 of 120 anchors sit on the line. Nothing in the objective can see a
  lone outlier (`e_geo` is a mean over samples, the Tikhonov energy a mean over
  anchors, `MAX_ANCHOR_DELTA` far too loose). A second-difference penalty on
  the deformation field fixed the defect convincingly on every SHAPE measure —
  spike median 3.29 → 1.25, occurrences above 8× 39 → 0, better in 245/245 and
  worse in none, the aggregate median 41 % less faceted — but on ground truth,
  the fitted centerline's distance to the measured ink, the mean got WORSE in
  241 of 245 occurrences. A global tax to stop a local crime: it does remove
  the needle (worst-case distance 0.61 → 0.45 xh) but drags the whole chain off
  the stroke to do it. Reverted, with the lesson written down — shape-regularity
  measures (spike, cross-occurrence agreement) all improve for any term that
  pulls toward the prior, so they can never adjudicate alone; the next attempt
  should be a targeted one-sided hinge on an anchor's ink distance, which costs
  exactly zero for anchors that sit on ink (#315).

- **Pre-approved the Claude Code Remote scheduling tools for repo sessions**
  (new committed `.claude/settings.json`): `send_later` and the trigger
  CRUD/list/fire tools no longer raise a permission prompt — cloud sessions
  schedule their own PR check-ins constantly, and the container is ephemeral,
  so the committed project settings are the only place the grant persists.
  Only the scheduling family is allowed; every other Remote tool (session
  creation, archiving) still prompts (#314).
- **Documented the `aug07` write round and its new wordbench baseline**
  (`qualitaetsmetrik.md`): 23 letter resamples under the sharpened
  verticalisation tolerance (`oe` and `U` deliberately held back),
  `apply-laufform` on all 20 stored variant-100 keys, 96 word traces re-harvested with the
  restart-capital pen lift. Headline words 0.110392 / pairs 0.165678 — the
  pair regression sits in the dz/dk drills, whose resampled d now carries its
  chart cell's gently curved back (chart truth over drill similarity). The
  open verification finding — the fixture Laufform layer is rebuilt locally
  and one run sits on the tolerance knife edge — is issue #311 (#312).
- **Sharpened the verticalisation pair: gently curved capital flanks stay
  round (Korb #5, the S bowl).** The derivation's downstroke straightening
  and the Sütterlin metric's vertical-run detector share one new constant
  `core.geometry.VERTICAL_STRAIGHT_TOL = 0.035` (was three silent copies of
  0.10): a run must bow at most 3.5 % of its chord to count as a Gleichzug
  downstroke — calibrated over all 61 authored letters (real stems ≤ 3.0 %,
  oval capital flanks ≥ 3.6 %). The S bowl (and O/A/M/… flanks) keeps its
  even curvature instead of being pressed flat with fillet corners; a
  deliberate metric re-baseline documented in `qualitaetsmetrik.md` §6
  (`aug07`): glyph bench 0.183765 → 0.175550, every ink-anchored component
  better, honest loser Y (+0.115, collinearity on its de-straightened
  crossing). Stored templates change only via re-derive (`resample`) (#310).
- **Word-trace harvest lifts the pen after a restart capital (Korb #5,
  „Säbel" S→ä).** `assemble_word_strokes` no longer welds the composed
  connector's retrace prefix into the pen run after an S/O/B/K/P capital:
  the run ends at the capital's ductus end and the trace's next stroke
  starts at the connector's Grundlinie turn — the fresh Ansatz the plates
  show. New `restart_slots` parameter fed from `CAP_RESTART_BASES`; stored
  traces change only on a re-harvest (#310).

- **Kringel-exit class rule: b and o depart for the join at the bow's
  closing loop, not at the chart cell's rising coupling stub (Korb #5,
  „Säbel").** In bound context the stub after the Kringel's self-crossing
  is cut — centerline and silhouette, like the t-bar — so the join leaves
  the knot near-level instead of cresting a second time above the bow; a
  knot departure is excluded from arm fusion (it is no covering arm), and
  word-final b/o keep the full chart form. As a fallback for bow exits
  without a detectable knot, a closing bow coupling a round body's top now
  departs on the falling chord (the arm grammar's shallow-join precedent)
  instead of the level clamp. Wordbench words 0.114448 → 0.110605, pairs
  0.164343 → 0.162783 (same fixtures, A/B); biggest movers Zorn −0.113,
  von −0.048, Soldaten −0.034, Säbel −0.008. Golden compose fixture
  re-baselined; new unit tests pin the cut, the word-final keep, the
  low-crossing guard and the base gate (#309).

- **The rule work's duplicated computations now agree by construction — a
  byte-exact structural cleanup of `core/compose.py` and its neighbours.**
  The placement stage and the connector drawer used to re-derive the same
  anchors independently and only agreed as long as two code sites stayed in
  sync: the fork/bar coupling index, the fork height clamp, the sawtooth
  pass-through slope, the arm-fusion apex gate and B's landing tangent are
  now computed ONCE (shared helpers `_fork_height`/`_align_slope`/
  `_arm_fuse_apex`, plus `fork_couple_idx`/`land_deg` passed into
  `_connector_centerline`), so the solved distance and the drawn join can no
  longer diverge. The untyped 12-key `prev` dict — the whole inter-slot
  interface — became the `_PrevGlyph` dataclass with the three exit→join
  handshakes (`exit_line`/`stem_launch`/`cap_retrace`) as named fields. Silent
  numeric ties turned into imports or named constants: the composer's
  `TANGENT_WINDOW` and the derivation's `CORNER_WINDOW_UNITS` now both read
  `geometry.TANGENT_WINDOW_UNITS` (the comment-only "matches the
  corner-detection window" tie, shared via the core-import-free tangent
  module so composition stays clear of the pipeline stack; the frozen
  metric's same-named constant deliberately remains a mirror by value — the
  ruler must not follow an experiment), the silhouette simplify tolerance is
  `template.SILHOUETTE_SIMPLIFY_TOL` (was `0.002` restated in three places),
  the medial-axis snap cap is `extract.medial_snap_cap_px` (was
  `max(3.0, 0.25·unit_px)` inline in both fit and pipeline), and the
  erase-corridor/broad-nib-mask/Bézier-handle-floor factors got names. Three
  inline quadratic Bézier evaluators collapsed into `_sample_quad_bezier`.
  Deliberately NOT unified: `CONNECT_SAMPLES` vs.
  `aggregate.PAIR_CONNECTOR_POINTS` (a segment count and a resample point
  count that merely share the value 24 — an import would fake a coupling),
  the arm classification's two predicates (they differ in a float round-trip;
  unifying would change edge behaviour) and `_key_base` (identity since R2,
  but its removal rests on registry reasoning, not mechanical proof — own
  follow-up). Verified byte-exact end to end: regenerated golden fixture
  decompressed byte-identical, a full-precision compose dump over all pen
  kinds/provenance/laufform/override variants byte-identical, the wordbench
  words+pairs report identical to the last digit, glyphbench unchanged on
  both scripts, 780 tests green (#308).

- **Deleting a task in the Auftragskorb asks first.** The bin icon on a
  work-item row was a single click on a hard DELETE with no undo anywhere in
  the basket. That is the wrong bargain for a CLOSED item in particular: its
  handling protocol — the session's restatement, the diagnosed stage, the
  resolution — is precisely the symptom → diagnosis → change archive the §5
  protocol exists to accumulate, and one stray tap on a phone emptied it. The
  icon now opens a confirmation naming the row, and an erledigter Auftrag adds
  the warning that its record is history plus the pointer to the „erledigte
  anzeigen" toggle, which hides rather than destroys (#306).

- **ESLint 9 → 10, with the one plugin that blocks it pinned rather than
  dropped.** Dependabot's bump (#235) could not land on its own: `npm ci` died
  in the ERESOLVE check because `eslint-plugin-jsx-a11y` still declares a peer
  range that stops at ESLint 9, and 6.10.2 is its newest release — there is no
  version to bump to. An `overrides` entry in `app/package.json` pins that peer
  to ours instead; the plugin runs fine on 10, verified by its rules still
  firing (`jsx-a11y/no-autofocus` on a canary), and `eslint.config.js` carries
  the note plus the condition for removing the override again. `@eslint/js`
  moves to 10 with it. The new recommended set brought exactly one finding:
  `no-useless-assignment` on a `let caption = null` in `SchriftkundeView` whose
  every branch assigns before use — the dead initialiser is gone, which also
  drops a `| null` the type never needed. Lint is back to 0 errors and the same
  59 known warnings (#304).

### Removed

- **„Kopplung Anfang/Ende" is gone from the wizard — the field was read by
  nothing.** The Weg step let a letter's entry/exit coupling height be
  authored per glyph (Grundlinie · Mittellinie · Oberlinie · Unterlinie); it
  travelled from `bboxes.guides` through `canonical_from_path` into
  `templates.entry.coupling` / `exit_pt.coupling` and was carried onto every
  M4 fit — and there the trail ended. `core/compose.py` decides the coupling
  height by class rule (`HIGH_COUPLE_BASES`: round bodies e/a/o/c/d/g/q couple
  high at the apex, arcade letters n/m/i/u low through the baseline garland,
  measured on Abb. 19/20/22) and never once read the stored label, so the
  control promised an effect it did not have. Removed end to end: the two
  dropdowns and their locale strings, the wizard state, the `GuideConfig`
  fields, the pipeline stamp, the fit carry-over, and `CouplingPointOut` →
  `EndPointOut` (point + tangent). No migration and no data rewrite — stored
  `guides` JSON keeps its keys (`extra="ignore"` makes an older client's
  payload valid, and one of the 77 authored bboxes carries a non-default value
  nothing ever consumed), and rows authored earlier keep their `coupling` key,
  which is now simply ignored on read. `architektur.md` §3 and the glossary
  said the coupling height lives in the template; both now record that the
  class rule owns it (#306).

### Fixed

- **The judgement sheet showed a letter without the pen path it was fitted
  inside — and that cost the first round its headline finding.** The harvest
  fits a whole word as ONE chain, so the connectors belong to the chain's
  connector segments and are absent from a letter's own anchors. Round 1 drew
  only those anchors, every joined letter ended in mid-air on screen, and 23 %
  of the round was filed as „the entry stroke is missing" — correctly, for what
  was on screen. Re-measured: the ink beyond the letter sits 0.25 xh from the
  drawn line but **0.02 xh from the stored pen path** (24 of 26 covered), so
  the fit had it all along. `build.py` now fetches the word traces and draws
  them faintly beneath the judged line, and warns when they are missing.
  The tempting conclusion — „then the labels were an artefact" — is refuted by
  its own control group: the GOOD screens carry the same undrawn connector ink
  and MORE of it (0.50 xh vs 0.25), and the same judge did not flag it there.
  What the labels actually caught is the SEAM between letter and connector,
  where the stored pen path itself deviates from the ink (0.105 xh against
  0.047 on good screens, AUC 0.84) — so „a kink at the edge" was literally
  right, and no per-letter metric can see it because every such window ends at
  the letter. `qualitaetsmetrik.md` §9 carries the correction, the withdrawn
  reading and the two failed metric attempts that followed from it; prevalence
  without `E` is 39 % rather than 53 % (#318).

- **Three self-checks and a persistence asymmetry in `tools/humanbench`.** The
  realised repeat gaps were measured at insertion time, but a repeat spliced in
  between an earlier pair pushes it further apart — so „gaps 40-65 positions"
  described a sequence nobody was shown; they are now read off the finished
  order. In the paired mode the severity band a repeat was drawn from came from
  the full old snapshot's rank while the bands were cut over the MATCHED rows
  only, so every occurrence the new snapshot lost pushed repeats towards the
  last band; the ranks are re-stamped after matching, and the prefix check is
  graded against the population that was actually banded. And the round-1 page
  stored `{at, seen, notes, stamps, picks}` while its `restore()` read `spots` —
  a field nothing ever wrote, so one reload would have dropped every marker
  placed so far, silently, and the markers are the only part of the judgement
  independent of our own numbers. The current page persists them; the symmetry
  is now pinned by a test in both directions, and round 1's stamp says the
  markers are plausible but not proven complete (#317).
- **The harvest rejects the „Anker im leeren Papier" occurrence
  (`qualitaetsmetrik.md` §8).** A fit that parks one anchor in blank paper — the
  Sütterlin capital S in „Sprünge" sits 12 px from the nearest ink at 9.3× the
  median step, while 119 of its 120 anchors lie on the line — is not a
  measurement of the hand, so the occurrence is now declined rather than
  medianed into a Laufform. New `anchor_spike_ratio`: the largest step between
  neighbouring anchors against the median step OF ITS OWN stroke, maximised
  over the strokes. Per stroke rather than pooled because a long body stroke
  otherwise inflates the denominator and hides a needle in a short umlaut one
  (`ue` in „Zügel" scores 7.21 pooled, 10.61 against its own stroke); pen lifts
  never count, or every multi-stroke glyph would be rejected for writing its own
  ductus. Gate `anchor_spike` at `MAX_ANCHOR_SPIKE_RATIO = 8.0` on **both**
  harvest paths, calibrated on the 245 stored occurrences (median 2.68, p90
  7.28, max 32.9): 23 rejected (9.4 %), and not one glyph drops below
  `LAUFFORM_MIN_OCCURRENCES` — though `S`, `s` and `ue` each go 2 → 1, all three
  already below that floor. On the accepted set the worst distance of a fitted
  centerline to the measured ink falls from 0.613 to 0.258 x-heights and its p90
  from 0.194 to 0.149. It catches DISCONTINUITIES and only those: a smooth
  deviation spread over many anchors passes untouched, and the 0.258 xh that
  remains says such residuals exist (#316).
- **…and it sits on the path that actually produced the data.** The first
  version of the gate lived only in `_harvest_case_slots`, while all 245 stored
  occurrences come from `_harvest_case_chain` (`fit_path == "chain"`, 245 of
  245) — it would have rejected exactly nothing in production, with a green test
  suite, because every new test pinned the slot path. Found by adversarially
  injecting the needle into the chain path and getting `['ok','ok','ok']` back.
  The check is now a step in the chain path's `letter_gate` cascade, after
  `anchor_count` (the ratio of a mis-shaped array says nothing) and before the
  connector reason (this is the letter's own chain, not a neighbour's damage),
  and it excludes the letter from the STATISTICS layer only — the trace keeps
  it, so a gated letter stays visible to the admin.
  `test_the_chain_path_rejects_an_anchor_in_blank_paper` holds the hole shut (#316).
- **Where the spikes sit — a claim since withdrawn as circular.** Reviewing the
  gate put 22 of the 23 rejected occurrences (96 %) at a corner anchor or a
  stroke boundary, with five of the seven rejected `e` occurrences spiking at
  the *same* anchor 43, and read that as one instrument defect rather than 23
  broken measurements. The location, however, came from the detector's own
  maximum, so it could not have said anything else. §9's human markers are the
  independent test and they do not reproduce it: not one of the six
  single-labelled outlier markers sits at a stroke boundary, and the click
  matches the measured maximum in only 45 % of cases overall. The finding is
  therefore **unsupported rather than disproven** (at n = 6 the markers refute
  nothing either), and any repair aimed at that anchor class needs a
  non-circular location analysis first. Recorded in §8 with the per-glyph
  table and corrected in §9; the gate stays as the backstop either way (#317).

- **`apply-laufform` enforces the occurrence floor the dialog alone could not
  hold — the capital S's spike.** The Sütterlin `S` is written from a
  variant-100 row derived from exactly TWO occurrences (`trace_meta.laufform.
  n_occurrences = 2`), and at n = 2 `np.median` returns the mean of the two: a
  fit blow-up in the `Sprünge` occurrence — anchor 113 sitting 0.357 units from
  its twin where the neighbours sit 0.01–0.03 apart, at an unremarkable 1.261 px
  per-glyph RMSE — landed in the written form at half amplitude as a visible
  spike off the top right, with the whole bowl 3.3× more faceted than the chart
  row (mean turn 13.0° vs. 4.0°). The caution lived only in the SPA dialog's
  proposed selection (`LOW_N = 3`), and a re-apply names the keys that ALREADY
  have a Laufform row — so a key that once earned one from a word harvest kept
  being re-derived from however thin an aggregate it had since acquired.
  `POST …/aggregates/apply-laufform` now carries the floor itself
  (`core.aggregate.LAUFFORM_MIN_OCCURRENCES = 3`, where the median starts being
  able to outvote one bad anchor): a thinner aggregate is reported as
  `below_min_occurrences` with its count and left alone, however it was named,
  and `?min_occurrences=` lowers it for the human who means it — the same
  enforce-don't-trust doctrine as the `work_items` protocol. The dialog keeps
  proposing and keeps every row tickable; a deliberate tick now travels as the
  lowered floor instead of as a check nobody ran (#315).
- **Wordbench fixture Laufform layer is byte-true to the stored rows (issue
  #311).** The admin single-template GET takes a `variant` query parameter, so
  the stored variant-100 (Laufform) rows are readable at all — and
  `fetch_fixtures` now freezes them VERBATIM (manifest `laufform_precision:
  "stored"`) instead of reconstructing them locally from the hand's aggregates,
  where a chart resample between apply and fetch (or a run on the
  `VERTICAL_STRAIGHT_TOL` knife edge) turned wire-level noise into a discrete
  render flip. Same transported-not-recomputed philosophy as the
  `render-context` nib read; a deployment predating the parameter is detected
  per response (it serves the variant-0 row, which says so) and falls back to
  the reconstruction (`"reconstructed"`). The `--verify` gate also cache-busts
  every one of its own `/write` reads now — the `aug04` CDN gotcha could make
  it "verify" the edge cache's pre-write-round state. Knife-edge caution
  documented at the shared constant in `core/geometry.py` (#313).

- **The d→i join stops digging a valley, and the d's crossing keeps its ink**
  (Korb #4, the „die" complaint). Two class rules in the composer, no
  overrides: (1) a HIGH reversal exit — the trimmed loop exit of d/round-s
  falling from its crossing (~1.15 xh) onto the next letter's rising flank —
  no longer takes the baseline garland; the rescue had already declared its
  chord truthful, and the garland dug a valley to ~0.5 xh below it followed
  by a long level run into the entry (the complaint's „waagrechter
  Verbindungsstrich" — the near-horizontal connector stroke). The taut cubic
  now falls straight onto the flank, as
  the two measured d→i dissections show. (2) `erase_silhouette_piece` gained
  a `keep` parameter — the centerline the stroke STILL writes — and cuts the
  eraser capsule back around it: the d's loop-return stub crosses its own
  stem, and erasing the stub used to bite the stem's ink at the crossing (the
  reported white gap). All three trim sites (loop stub, t-bar, entry stub)
  pass their kept line; ink is only ever spared, never added. Wordbench:
  words 0.114563 → 0.114448, pairs 0.164880 → 0.164343 (both sets improve;
  `die` 0.077 → 0.068, its d→i transition 0.096 → 0.070), report columns
  `meas_dconn_median` 0.127 → 0.124 / 0.217 → 0.206, pair Gleichzug
  doublings 8 → 6. Golden compose fixture deliberately re-baselined (#305).

## [0.23.0] — 2026-08-05 — The word-scale chain fit era

### Added

- **The chain objective learned the one thing a pen always knew: a stroke is
  not written twice.** The grid-seed A/B's follow-up (the basin probe) proved
  the placement collapse is a property of the objective — on all five probed
  collapsing cases the stacked solution scores lower on EVERY term, coverage
  included, because the objective checks the union of the segments against the
  union of the ink and is blind to attribution, and the collapse converts
  Tikhonov-taxed anchor deformation into free block translation. The new
  `e_overlap` term prices that physics directly: sample pairs of different
  segments within 0.15 xh (inside one drawn hairline) pay a quadratic hinge,
  with the measured 0.2–0.4 xh seam stub zone exempt for adjacent segments
  (init-geometry mask, so the analytic gradient stays exact) and letter-letter
  stacking never exempt. Calibrated by a pre-registered sweep and a
  three-config A/B over the frozen fixtures: at the chosen weight **0.2** the
  term heals exactly the four joins the ink adjudication had named as the
  guard's marginal fires — mechanically, the seam retrace disappears from the
  solve itself (`streiten|0` seam share 1.178 → 0.136 xh), so
  `connector_degenerate` stops firing without any threshold moving. Accepted
  occurrences 241 → 245 (`longs` 3 → 6), zero new flags, `at_bound` 1 → 0,
  geo_rmse p50 +0.003 px; weight 1.0 is the measured over-strong regime and
  was rejected. The interleaved pair-drill stacks stay knowingly open — their
  centerlines sit beyond the radius, and whether that interleaving is
  legitimate tucking (the hand demonstrably tucks `k` under a `d` crossbar) or
  collapse needs ground truth, not a bigger radius. The FD gradient test runs
  on an overlapping, paying configuration; weight 0 is regression-tested
  byte-identical to the old objective. Findings in
  `docs/proposals/uebergaenge-befund.md` §5c, the term in the glossary
  (Überlappungsterm) (#300).

- **The chain can start its letters where their own ink says they are — and
  measuring that settled what the placement collapse actually is.**
  `fit_word_chain` gained an optional `slot_shift_init` (harvest flag
  `--chain-seed grid`): each letter's translation block starts at the grid
  placement the harvest has always computed for its coverage window, instead
  of at the composed layout. The objective is untouched — only the basin the
  descent enters changes — and the A/B over the frozen fixtures ran with
  pre-registered criteria. Outcome, reported straight: **8 flagged joins are
  genuinely healed** (collapsed gaps reopen, backward connectors run forward
  again — e.g. `Silber|4` gap 0 → 0.060 xh, forward −0.919 → +0.323) and 7
  more letters converge, but 4 other joins derail, the gate cascade reshuffles
  and the net yield is **exactly zero**, so the default stays `composed`. The
  decisive follow-up measurement: letters beside still-flagged connectors
  travel 1.8× further beyond their seed than clean ones, and **all 11**
  still-collapsed joins started from a healthy seed — the solves walk from the
  right start INTO the collapse. The placement collapse is therefore a
  property of the objective (overlapping letters both earn coverage credit for
  the same ink, so stacking is cheap), not of the initialisation — which
  redirects the next round at the objective itself. Knob, seed columns in the
  diag CSV, and three unit tests stay as measurement infrastructure; details
  in `docs/proposals/uebergaenge-befund.md` §5c (#300).

- **The Auftragskorb takes general notes — a fourth, target-less kind.** Not
  every small thing is a letter, a join or a word: an admin-UI wrinkle or a
  wording slip belongs to no glyph and does not earn a GitHub issue, so until
  now it had nowhere to go while the admin was on the move. `work_items` gained
  `kind: "note"`, whose whole content is the note text (the one field it
  requires, no target columns, no `specimen_ref`), and the Korb drawer gained a
  „Notiz anlegen" field above the list — the drawer is the surface that is
  already open, and ⚑ by definition always marks something specific. In the
  basket a note leads with its own first line instead of the word „Notiz", so a
  column of them reads as what was noticed. The handling protocol is unchanged
  except for one field: a note closes on its `resolution` alone, because every
  stage in the §3 vocabulary names a stage of the *writing* path and has
  nothing true to say about a UI wrinkle (`stage` stays allowed where it
  applies). No migration — `work_items.kind` was always a plain string (#301).

- **The word overlays are switchable one layer at a time, and the words
  overview reloads like the letters grid.** Three inks over one crop — plate,
  trace, engine — is a lot, and which pair actually answers the question
  (ink↔trace, ink↔engine, trace↔engine) changes with the question. Two toggle
  buttons above the cards, each carrying the swatch its layer draws with, turn
  the trace and the engine on and off independently, and the face caption names
  exactly what is drawn. The overview now opens on the plain side-by-side
  (crop | wie geschrieben) instead of the overlay, with the Überlagern switch
  one click away, and the two faces shrink together rather than wrapping the
  written word under the crop. It also gained the letters grid's „Neu laden":
  because `/write/word` answers with `s-maxage=86400`, the button moves the
  admin-wide bust stamp through `fetchRenderWord` into the request itself, so
  the words really recompose after a template, Laufform or override change
  instead of being served the old composition by the CDN (#298).

- **The word harvest can fit whole words as one pen chain (`--path chain`,
  report-only).** `tools/laufform/harvest.py` gained the Stage-B integration
  of issue #278: after the existing per-slot grid fits (which keep supplying
  each letter's local window and the fallback diagnosis), every maximal run of
  joined slots is fitted as ONE `fit_word_chain` chain, letters pass a
  five-gate cascade (like-for-like coverage · geo RMSE · placement bound ·
  anchor count · a degenerate adjacent connector rejects the letter too —
  seam parameters are shared), and the word records are welded WITH their
  connectors for the first time — a `traced` row is finally "the word as
  written", closing the dead `authored` branch. Plus `--jobs` (ProcessPool
  over cases, order-independent medians), `--sets words,pairs` (the pair
  drills flow through the same code path), `--diag-csv` (34 columns incl.
  per-join connector signals), `--max-cases`. The old path stays the default
  and byte-identical (`--path slot`, pinned by a golden test); `--apply` is
  refused outside `--path slot --sets words` so the chain path stays
  report-only until its measurement round passes. 24 new unit tests (#294).
- **Four faces per letter in the Buchstaben overview, and a grid that can sort
  itself worst-first.** Original (the chart crop) · Tafel-Form (the authored
  chart ductus, variant 0) · Laufform (the derived running form, variant 100) ·
  „Median & Vorkommen" (the H1 aggregate: the per-anchor median with the
  occurrence chains thin behind it, the MAD circles, and the Laufform actually
  in use drawn dashed against it) — the source, the two forms the engine can
  write from it and the statistics they came from, in one row per letter,
  where the overview used to show chart against written and nothing else. Every
  face has an honest empty state instead of a blank box: „noch keine Laufform"
  where none was derived, and for the sketch a hint that distinguishes loading
  from no hand, from an unavailable admin read, from genuinely no aggregate.
  Overlay mode still collapses the first two faces into the red silhouette
  overlay, and the faces are `flex: 1 1 150px`, so they break to 2 × 2 on a
  phone. The new sort toggle (Alphabet · „Schlechteste zuerst") turns the
  alphabet into a work list. The sketch itself moved out of
  `shell/LensStats.tsx` into `shell/AggregateSketch.tsx` plus the pure
  `shell/sketchGeometry.ts`, so the miniature in the grid is the same drawing
  as the one in the statistics block, only shorter (#293).
- **The key numbers under each of them — occurrences, mean fit residual, the
  stored score and where its points went — and the whole alphabet's scores in
  one read.** New `GET /sources/{id}/templates/quality` (admin-gated like the
  raw template row per quellen-und-rechte.md §5, uncached, and declared above
  `GET /{glyph_key}` so FastAPI cannot swallow the literal path as a glyph key)
  serves `templates.trace_meta["quality"]` for every row of the style, extracted
  in SQL by the new `TemplateRepository.list_quality` rather than dragging the
  dense `pixel_anchors`/`half_widths_px` arrays along with it: 0.145 s for all
  80 rows, against 0.44 s for a SINGLE glyph through the recomputing per-glyph
  `/quality`. What it serves is the score at AUTHORING time — the number the
  derivation stamped onto the row, not a re-score with today's metric code —
  which the chip tooltip says, and only variant 0 is read, because a Laufform
  row inherits the chart row's `trace_meta` and its stamped score is therefore
  a copy, never a verdict on the median geometry. The rest of the grid is as
  cheap: the render payloads come from two batch requests (`renderCache`'s
  `fetchRenderGlyphs` gained `variant` and `bust`, which is what makes a
  Laufform batch possible at all), the statistics from the shared workbench
  context, and the expensive per-glyph `/diagnostic` is now fetched only for
  the overlay mode that needs its outline geometry — the grid used to fire one
  per card, some thirty per visit. Score colour, the score chip and the
  per-category breakdown moved out of the wizard into
  `sections/admin/quality/scoreParts.tsx` and are now shared by the wizard
  preview, the overview and the Diagnose modal, which gained the breakdown it
  had never shown although its payload always carried it (#293).
- **A connector degeneracy guard (`tools/pairlab/connector_qc.py`) — the QC
  the loop-exit fix showed was missing.** On the Abb.-20 pair drills the chain
  connector silently degenerates in 11 of 23 occurrences (a long straight
  diagonal through both letters, every convergence gate green). Four pure
  geometry signals behind a minimum-chord gate — seam share, forward ratio
  (`net_dx / arc`), arc-vs-gap, straightness×length — calibrated in-sample
  against the 11 known-bad rows: 11/11 flagged, one demonstrable false
  positive across 179 labelable word rows (raw flag rate 4.2%, chosen for
  recall since the guard's job is keeping contaminated joins out of the
  `gen_chamfer` audit; the stricter setting is one `dataclasses.replace`
  away and documented). Reported as a `chain_conn_degenerate` column and a
  worst-first block in the chainbench; the precondition before any chain
  connector may feed `pair_aggregates`, and gate 5 of the coming word
  harvest (a flagged connector rejects its adjacent letters too — seam
  parameters are shared) (#292).
- **`GET /sources/{id}/render-context` — the resolved render context of a
  source at full precision, admin-gated.** Everything a render resolves before
  it draws (lineature, width resolver, the source-pooled Gleichzug nib and the
  pooled pen), unrounded, where the public `/write` payloads carry the same
  numbers rounded to the four decimals the renderer draws at. It exists for the
  one job that needs to reproduce a served payload bit-for-bit offline: the
  fixture rebuild without Cloud SQL access (`tools/wordbench/fetch_fixtures.py`)
  used to recover the pooled nib by reading a rounded half width back off
  `/write/glyphs`, and that ≤5e-5 xh error flipped knife-edge ink-clearance
  decisions into up to ~0.02 xh of glyph-placement jitter. The fetcher now asks
  for the exact value first and falls back to the readback on an API that
  predates the endpoint, records which it got as the manifest's
  `nib_precision`, and tightens its own acceptance gate accordingly — a root
  frozen with the exact nib must compose bit-for-bit against `/write/word`
  instead of within the old jitter allowance. Admin-gated like the raw template
  read (quellen-und-rechte.md §5): the pool spans every authored template of
  the source, including variant rows no endpoint serves. The payload rounding
  itself stays at four decimals — it is part of the frozen render contract, and
  a fifth decimal would cost ~7 % payload size for nothing the exact scalar
  does not already fix (#288).
- **A glossary of the project's own vocabulary — `docs/reference/glossar.md`.**
  The docs, issues and admin UI have grown a private language across the
  optimisation rounds: palaeography (Duktus, Schwellzug, Anstrich/Auslauf),
  architecture (Bibliothekseinheit, Laufform, Prüfstein, open-core moat),
  measurement (Kettenfit, Naht, like-for-like Gate, matched arc,
  Bézier-Handle-Floor, Cusp-Connector, degenerierte Solves) and house metrics
  (`gen_chamfer`, `doff`, `dconn`, `bench_loss`/`pair_loss`, MAD hull) — none of
  it explained where a newcomer meets it. Around 115 entries in six themed sections
  with an alphabetical quick index: each one a plain-language explanation that
  assumes nothing, plus, where it helps, the formula name and the module or
  constant it lives in (`core/fit.py::CONVERGED_GEO_RMSE_UNITS`), deliberately
  enough anchor vocabulary that pasting an entry into any AI chat lets the
  reader dig further. Includes the four Stage-A chain metrics **M1–M4** with
  what each asks, how it is computed and where it stands — plus an explicit
  warning that M1–M4 (chain), M0–M7 (MVP milestones, hence "M4-Fit") and H/R/W
  numbering are four independent schemes — and a research section (AIoU, LDTW,
  DTW, HWD, Sigma-Lognormal, G1/G2 continuity) that places the house metrics
  against the published state of the art (#286).
- **A standing upkeep rule so the vocabulary cannot outrun the glossary.** Any
  doc or PR that coins a new Fachbegriff, metric, named failure mode or repo
  idiom adds its entry in the same change — recorded in `CLAUDE.md` §
  „Working guardrails", mirrored into `.github/copilot-instructions.md`, spelled
  out with the entry format in the `/write-docs` skill and enforced at PR time
  as a gate in `/open-pr` (#286).
- **The two preconditions Stage A put in front of issue #278's Stage B are
  measured, and they do not both fall the same way.** Stage A compared the chain
  fit against the independent one under two silently different rules, and said
  so; `chainbench` now removes both differences and re-measures. **M1** grades a
  chain letter in its own letter-local coverage window — the window the
  independent M4 trace was always graded in — while the fit keeps seeing the
  whole pair window, since owning the connector's ink is the chain's entire
  point; the report carries the union gate, the like-for-like gate and, as the
  symmetric alternative, the baseline re-graded on the union window. **M3**
  clips generated, chained and ink-read connector to one common arc (the
  specimen's ink gap intersected with each curve's own x-span) before applying
  the unchanged pairmeas formula, because the chain connector owns the two stub
  zones the ink-read one does not have. The verdict changes accordingly:
  three quarters of M3's Stage-A gap was definitional (chain 0.086 → 0.040 xh
  against a bar of 0.034 → 0.028) and what remains sits in a single exit class,
  while M1's shortfall survives the like-for-like comparison (0.665 → 0.690
  against an unmoved 0.746) and is therefore a real property of the coupled
  problem rather than a grading artifact. Written up in
  `docs/proposals/uebergaenge-befund.md` §5c: the conditional go becomes a go,
  with the M1 deficit carried into Stage B as a named floor and the
  `pair_aggregates` ban kept for the loop-exit class. The fit itself is
  untouched — M2, M4 and all three kill criteria reproduce number for number (#284).
- **`pairlab` can fit a letter join the way it was written — as one continuous
  pen path — and Stage A of issue #278 measured whether that is worth doing.**
  `tools/pairlab/chain.py` fits `letter → connector → letter` as ONE problem:
  both chart rows (never the composed Laufform geometry) plus the generated
  connector, whose interior points are free anchors with no form
  regularisation, with the two seams tied by *shared anchor indices* rather
  than a continuity penalty — so the letter/connector boundary stops depending
  on whether the letters happen to touch on this specimen, which is exactly
  where today's ink-gap dissection returns nothing. Placement stays a separate
  unregularised per-slot translation block, the coverage window closes the hole
  between the letters, and the coverage distance is Huber-capped so foreign ink
  has bounded leverage. `tools/pairlab/chainbench.py` runs the chain and
  today's independent fit over the same 248 frozen occurrences and reports the
  four Stage-A metrics plus the kill-criterion signals. The verdict is mixed
  and written up honestly in `docs/proposals/uebergaenge-befund.md` §5c: no
  kill criterion fires, 87 % of the joins that are unmeasurable today become
  measurable, and the chain deforms letters less than the independent fit — but
  convergence and connector shape do not pass as specified, so Stage B is a
  *conditional* go with two named preconditions. Measurement only: nothing here
  touches the DB, the API, `core/` or rendering (#283).
- **The word-bench fixtures can be rebuilt from the deployed API, not only from
  Cloud SQL.** `tools/wordbench/fetch_fixtures.py` is a read-only sibling of
  `export_fixtures.py` that produces byte-compatible fixture roots over HTTP,
  reusing the exporter's pure pieces and replacing only the DB block — so a
  session without Cloud SQL egress (a cloud session, a fresh checkout) can
  still run the word bench, pairlab and chainbench. GETs only, `ADMIN_TOKEN`
  from the environment and never echoed, with a `--verify` gate that composes
  the rebuilt cases locally and compares them against `/write/word` (#283).
- **The Laufform can be adopted from the admin — deliberately, with the
  difference visible first and a confirmation in front of it.** `apply-laufform`
  is the one step of the whole hand model that changes what the engine writes,
  and until now it existed only as a curl call (#270). It gets a surface that
  matches that weight rather than hiding it: at the foot of the Buchstaben view,
  in its own set-apart block, a dialog that warns this leaves the measuring half
  of the system, previews per glyph what would change (occurrences, distance to
  the Laufform in use, „neu" for a first write, „unverändert" at distance 0),
  requires an explicit confirmation, and afterwards reports what was written and
  what was skipped and why. It stays hand-wide because the endpoint is — a UI
  implying per-glyph choice would lie about what the button does (#277).
- **Every letter says whether the form the engine writes is still the form the
  statistics say.** A chip („Laufform aktuell" · „Laufform veraltet · Abstand
  0,05" · „noch keine Laufform"), and in the median sketch the currently
  rendered running form drawn dashed against the median that would replace it —
  the difference is there to look at before anything is overwritten (#277).
- **`GET /hands/{hand_id}/aggregates` carries the freshness pair per row:**
  `laufform_anchors` (the rendered variant-100 form) and `laufform_dev_xh` (its
  distance to the median). The Prüfstein used to exist only as a by-product of
  a rebuild or an apply, so answering "is this stale?" required doing something
  first. Null wherever the comparison is meaningless: a non-base variant, no
  stored running form, a differing anchor count (#277).
- **The letter statistics draw every occurrence behind the median.** The MAD
  circles gave the spread as a number; the bundle of thin occurrence chains
  gives it as a shape — ten forms hugging the median and one outlier read very
  differently from an evenly scattered set, and that is the question ("are the
  occurrences alike at all?") the layer exists to answer. Same reading as the
  pair sketch already had, in the same frame (occurrence anchors are stored
  centered, exactly like the median) (#276).
- **`GET /write/glyphs` takes a `variant` parameter.** Default 0 is the
  authored chart ductus every public surface writes with; `100` renders the
  derived Laufform, which is what lets the Buchstaben view show the two side by
  side. A glyph without a row for the asked variant lands in `missing` exactly
  like an unknown key, so asking for the Laufform of a letter that never got
  one is an empty answer rather than a silent fallback to the chart form (#276).

- **End-to-end overview doc `docs/concepts/vom-scan-zum-schreiben.md`: how the
  writing system emerges from a chart, the specimen plates and the author's
  tracing.** The pipeline was documented stage by stage — schema in
  `architektur.md`, ruler in `qualitaetsmetrik.md`, occurrence and statistics
  layers in the Handmodell plan, doctrine in the Werkbank proposal — but
  nowhere as one narrative, so the shape of the whole (what is input, what is
  derived, what actually renders) had to be reassembled from six documents
  every time. The new doc walks the six steps once in plain German prose, each
  with a tight `Fachlich:` / `Im Admin:` / `Wer macht was:` triple, and then
  answers the three questions the stage-by-stage docs leave implicit: which
  artefacts are on the writing path at all (`templates` + approved
  `glyph_pairs` as data, shaping/compose/pen models as rules — everything else
  measures and never writes), why there is no context-forked `a`-before-`b`
  template (occurrence anchors are stored centered, so the letter median is the
  context-free body while transitions are their own per-pair measurement
  objects — with the honest limit named: body reshaping smears into the letter
  median, visible as fat exit-side MAD circles), and what goes stale (the
  Laufform is a materialised snapshot behind explicit manual steps; generated
  transitions read the current form's exit/entry at every compose and follow
  automatically, approved overrides deliberately do not). Closes with the six
  known gaps as of 2026-08-02 and a mapping list into the detail docs. Every
  route, endpoint, table and constant it names is verified against the repo (#275).
- **Lifecycle status headers on every doc under `docs/`, a living-docs table
  with named update triggers, and a `write-docs` duty that keeps them true.**
  The docs tree had grown past thirty files in which a settled decision, an
  already-shipped proposal and a pure sketch looked exactly alike — a reader
  (human or agent) had to reconstruct from PR archaeology whether
  `htr-integration.md` describes running code (it does not) or whether the
  Handmodell stages were still ahead (H0–H2 shipped in v0.22.0). Each doc now
  opens with one blockquote directly under its H1, dated absolutely and drawn
  from a deliberately small vocabulary — `bindend`, `lebend`,
  `teil-umgesetzt`, `umgesetzt-historisch`, `offen`, `Befund-Journal`,
  `statisch` — that states what is built, with PR and migration evidence, and
  what is still future. `docs/index.md` gains a "Dokument-Status" section
  explaining the vocabulary plus a table of the living documents with the
  concrete files whose change obliges an update (for example: `write-api.md`
  follows every `/write/*` route, `core/shaping.py` and `core/compose.py`;
  `werkzeuge.md` follows every entry script under `tools/`), and three
  section-wise obligations for docs that are only partly implemented
  (`animation-rendering.md` §1/§3, `styleanalyse.md` layers 1–2,
  `quellen-und-rechte.md` §5). The proposals list carries each stage's status
  as a short tag, so a shipped stage can no longer read as open work. The
  `write-docs` skill gets the matching duty: implementing part of a proposal
  updates its header and its index tag in the SAME PR as the code, a new
  proposal starts at `offen`, and a doc that turns `lebend` is added to the
  trigger table. The audit that produced the headers also found stale claims,
  all fixed in this pass rather than merely flagged: the Laufform rows live on
  `variant=100` (not `1`), `werkzeuge.md` was missing both harvest tools and
  the wordbench report modules, the `sprachregelung.md` schema example still
  carried the `position` key removed by migration `0017`,
  `qualitaetsmetrik.md` still headlined a July run, `quellen-und-rechte.md` §5
  did not name the admin-gated aggregate reads, `offenbacher.md` claimed the
  Koch 1928 chart was unseeded (it has rendered on the public Tafel since
  migration `0008`), `architektur.md` §4 still called the pair-override layer
  a staging proposal, `design-system.md` was missing `PaperCardLink`, and the
  animation width-resolver table listed no `broad_nib` (#275).

### Changed

- **The connector guard was suspected of eating the chain's yield; it turns out
  to be reporting a real defect, and the defect is the chain's.** 46 of the
  chain harvest's rejections failed only `connector_degenerate` — a gate the
  per-letter path does not have — which looked like an over-strict guard on a
  population (the Abb. 20 pair drills) it was never calibrated for. Two
  independent studies of those 46 rows say otherwise, and the decision came
  from an external label nobody had used: the MEASURED ink connectors already
  in the fixtures' `pair_instances.json` (232 of 248 joins have a twin,
  including all 38 flagged). Chain-vs-ink `dconn` is **0.403** on flagged joins
  against **0.093** on clean ones, AUC 0.900. The decisive evidence uses no
  shape distance at all: on flagged rows the ink's own join travels +0.280 xh
  forward against +0.283 on clean rows — identical — while the chain's fitted
  ink gap collapses from 0.229 to 0.012 xh, 17 of 38 at exactly zero. The
  specimen says those letters do not touch; the chain stacked them and the
  connector had to run backwards to arrive. Mechanism, measured two ways: by
  join it is the left glyph's exit height (high-exit classes flag at 40 % on
  word plates and 16/16 on the pair drills, everything else at 8–10 %, and the
  drills simply over-represent that class), by solve it is run length (2.6 % at
  run ≤ 4 against 14.0 % at run ≥ 5, p = 0.0074, flat across the whole
  iteration-budget ladder so not solver noise). No threshold was moved: every
  relaxation was costed against the ink and each one admits genuinely derailed
  joins, while the guard's measurable weakness is **recall**, not precision (16
  stub connectors with a negative forward ratio deliver 25 accepted slots today
  purely because their chord is short). `connector_qc.py`'s docstring is
  corrected instead: its "two signals never fire" claim holds for the
  chainbench corpus but **not** for the harvest, because the two harnesses feed
  the same connectors against different ink edges — every number in that
  docstring is a chainbench-frame statement and is now labelled as one. Two
  known measurement defects (the overlap double-count, the seam height-band
  mismatch) are recorded with their measured effect of **zero freed slots**, so
  the next round does not re-derive them. Full finding in
  `docs/proposals/uebergaenge-befund.md` §5c (#299).

- **The word chain has its own iteration budget, and it is no longer the thing
  that stops the solve.** The chain borrowed `core.fit.DEFAULT_MAX_ITER` — a
  per-GLYPH budget on a per-glyph problem, while a three-slot word chain
  carries roughly 820 free parameters. Measured over the frozen words+pairs
  fixtures (96 solves, 344 slot rows), **300 iterations was the binding stop in
  91 % of solves**: not tight but far below the median a converging chain
  actually needs (1211 iterations, p25 680, p90 2518). A capped solve is still
  descending, so it fails the convergence gate and its occurrence is dropped —
  and where the truncation lands moves with the initialisation, which is why
  the harvest was not reproducible across the exact-nib change.
  `tools/pairlab/chain.py` now owns `CHAIN_MAX_ITER`, default **8100**, at
  which **no solve is truncated at all** (longest observed: 4215 iterations).
  A budget that binds is the wrong kind of knob — L-BFGS-B stops at its own
  criteria, so a high ceiling costs nothing for solves that already converged
  and only the hard tail pays: 2700 → 8100 buys "nothing is cut off" for
  **+5 % CPU**. It is also demonstrably harmless rather than presumed so —
  305 of the 344 slot rows are bit-identical to the 2700 run, the 39 that move
  belong exclusively to the ten formerly-capped specimens, that movement is
  settling noise (median +0.0010 px, 22 rows worse against 17 better), and all
  344 gate verdicts are unchanged. `core.fit` is deliberately untouched, so
  measuring the chain can never re-tune the production M4 fit behind the
  wizard, `/fit` and `/diagnostic`; `KS_CHAIN_MAX_ITER` re-runs the sweep.
  Effect against the old 300: accepted occurrences 232 → 241,
  `not_converged_local` 47 → 35, `geo_rmse` median 1.063 → 1.027 px.
  `fit_meta` and the harvest's `--diag-csv` gained `iterations`, `max_iter`
  and `hit_iteration_cap` so that state is read rather than inferred.
  Measurement only: no DB, no rendering, no request path. Details in
  `docs/proposals/uebergaenge-befund.md` §5c (#299).

- **A word card is two faces now, like a letter tile.** One frame held the
  plate crop, the green trace and — overlapping both — the red engine ink, which
  is three answers to two different questions in one picture. Left is now the
  MEASUREMENT (plate ink + the traced pen path + the clickable letter boxes and
  join dots; the engine joins it translucently only when the Überlagern switch
  is on), right is what the engine writes on its own. Both faces are drawn at
  the same px-per-unit on the same baseline row, so „trifft der Fit das Wort?"
  and „was macht das System daraus?" are two glances instead of one untangling,
  and a width or slant difference is a difference rather than a rendering
  artefact (#297).

- **The first Stage-B chain harvest is written, and the running forms are now
  derived from whole-word pen paths.** Until now every occurrence in the
  statistics layer came from fitting one letter at a time; the chain fit
  (`tools/pairlab/chain.py`) solves letter–connector–letter as a single pen
  path, and its first full harvest replaced the layer wholesale: **232
  occurrences** (up from 218, and for the first time including letters read off
  the Abb. 20 pair drills) and **77 word traces** (up from 58) that carry their
  connector strokes instead of the letters alone. Rebuilding the hand's
  aggregates over them yields 35 keys, of which **15 running forms were
  applied** — `a d e g h i l m n r u w` refreshed, and `S`, `sz` (ß) and `z`
  given a running form for the very first time. `t`, `o`, `c` and `b` were deliberately
  withheld and are reported as excluded; `t`'s stored running form is
  consequently, and correctly, stale until its sample recovers. The wordbench
  headline moves from **0.116886 to 0.115623** on the words (the pairs give up
  0.001013, the same trade the July running-form round documented: the pair
  drills are written close to the chart). Documented as a dated re-baseline in
  `docs/reference/qualitaetsmetrik.md` §6, together with the second effect that
  fell in the same window — fixtures built from the exact pooled nib rather
  than the four-decimal readback, which confirms the previously documented
  headline was right and the export was what had drifted (#295).
- **The admin header is the public header.** The workbench sat under a 48 px
  strip of Garamond-13 buttons while every public page carried the 67 px bar
  with the wordmark and the Playfair nav — two houses in one product, and the
  shabbier one was where the actual work happens. The shared chrome now lives
  in `components/HeaderBar/HeaderBar.tsx`: the sticky, blurred, hairlined bar
  with an optional content-width cap, the `•kurrentschrift.ink` wordmark with
  its viridian dot and italic TLD, and the Playfair nav link with the animated
  viridian underline and `aria-current`. `components/PublicHeader` and
  `sections/admin/shell/AdminHeader` are both written on top of it; the public
  bar is visually unchanged, and the admin bar keeps exactly the differences it
  has reasons for — full-bleed instead of capped, because the workbench needs
  the width; `zIndex` 1100, so the Korb drawer (1200) and the LetterPicker
  popover (1300) still sit above it; and its two extra slots, the Vorlage chip
  (now a link back to the Vorlagen-Auswahl) and the Korb ⚑ badge. Its nav lost
  the `overflowX: auto` that grew a scrollbar around the hover underline
  sitting four pixels below the links (#293).
- **The admin follows the public type system instead of its own hard-coded
  sizes.** `/admin` opens with `PageContainer` + `PageHeader` (eyebrow
  „Werkbank", Playfair title, `Prose` intro) over a three-column card grid
  whose cards name the plate and not only the script; `shell/Panel.tsx`'s
  `ViewHeader` gained an `eyebrow` (the three views pass their area) and
  replaced its hard-coded `fontFamily: display, fontSize: 24` with
  `variant="h4"` plus the design-system heading rule — size from the ladder,
  face and weight in `sx`; panel titles became `h2` elements; the occurrence
  caption left 10 px for the 14 px caption floor. The workbench is the surface
  this project is used from most and should not read as the draft version of
  its own design system (#293).
- **The Petzendorfer 1889 chart is hidden from the Vorlagen-Auswahl — hidden,
  not removed.** Two cards both labelled „Kurrent" make the one choice the
  whole admin hangs off ambiguous, and the second cannot be authored against
  yet: it was seeded ahead of time for the digits row Loth 1866 lacks, written
  by a different hand at ~57° against Loth's ~50°. The new
  `CONFIG.hiddenSourceIds` filters it out in the two places in
  `context/AdminContext.tsx` that can produce a selection — the source list
  itself and the persisted choice read back from localStorage, because a stored
  hidden id would strand the admin on a Vorlage with no card to switch away
  from. Nothing is deleted: no migration, no DB change, the row, its chart
  bytes and every API route stay exactly as they are, and taking the id out of
  the list brings the card back (#293).
- **The admin is one workbench in three views instead of five pages with tabs
  and a permanent letter sidebar.** Entering `/admin` now asks the one question
  everything below depends on — which Vorlage — because every letter, join and
  word belongs to exactly one source and its hand; the chosen script is named
  in the header and one click goes back to switch it. Under it sit exactly
  three views, each following the same overview ⇄ detail pattern:
  **`/admin/buchstaben`** carries a letter's whole life in one column (the
  chart cell with the Einrichtungs-Wizard, the Diagnose modal and the
  collapsible chart editor, the Tafel-Form beside the derived Laufform, every
  harvested occurrence as a crop cut-out, the H1 statistics with its median
  sketch, and chips onward to the letter's joins and words);
  **`/admin/uebergaenge`** puts the generated join first, the H2 „Gemessen vs.
  komponiert" measurement beside it and the pair editor last, in the order the
  stage doctrine triages; **`/admin/woerter`** writes any text, breaks it into
  the letters and joins it consists of (each a jump into the other two views)
  and shows the traced specimen with its clickable occurrence overlay wherever
  a plate of this hand wrote the same word. This completes the absorption of
  `/admin/vergleich`, `/admin/paare` and `/admin/belege` into the Werkbank that
  `optimierungs-werkbank.md` §2/§6 announced — the tools themselves are
  unchanged and simply lost their own routes; the old paths stay as redirects
  so bookmarks and work-item links keep working (#276).
- **Every level of the admin now accepts freely typed targets, not only what a
  plate happens to contain.** Any two-letter combination and any word can be
  typed, written by the engine and complained about — most combinations were
  never written by hand anywhere, they still have to look right, and until now
  there was nowhere in the admin to look at one. A filed `work_item` for such a
  target carries no specimen reference and says so, rather than inventing one (#276).
- **One shared data layer and one header above the three views.** The
  occurrence reads and the per-hand statistics load once for the whole
  workbench (`sections/admin/shell/WorkbenchData.tsx`), so walking letter →
  join → word costs no refetch; the Auftragskorb moved into a header drawer, so
  ⚑ works from wherever the complaint arose. The subject of each view lives in
  the query string (`shell/focus.ts`, pure and unit-tested), which makes every
  cross-jump a plain link, the back button an inspection history and a reload
  land where the work was. The desktop/mobile split is gone with the sidebar:
  one layout serves both, and the letter grid became an on-demand picker (#276).

### Fixed

- **Deleting an item in the Auftragskorb only took effect after a reload.** The
  panel removed the row optimistically and announced the change to the shell in
  the same breath — but that announcement bumps the shared `refreshKey` the
  panel itself re-reads on, so the re-read raced the `DELETE` and usually won:
  the server's pre-delete rows came back and put the row on screen again, where
  it sat until the next reload. The basket now reports a mutation only after
  the server confirmed it, for the delete and for the „missverstanden" rejection
  alike; a failed call still restores exactly the one row locally and announces
  nothing, because the server state never moved (#301).

- **Generated Übergänge were drawn mirrored below the baseline.** The two SVG
  path helpers disagreed on the y sign — `ringsToPathD` keeps y by default,
  `polylineToPathD` always negated it — so any surface drawing both kinds of
  item under one y-flipping `<g>` got the letters (rings) right side up and the
  generated connectors (polylines) flipped a second time. They left the word
  and reappeared as loose strokes under it, in the word cards, the specimen
  comparison overlay and the pair editor's live preview and its own
  pointer-drawn connector. Verified in the browser before and after: the
  connectors of `muß` sat at y [−0.73, −0.48] and [−0.70, −0.40] against a
  payload of [+0.48, +0.73] and [+0.40, +0.70], an exact sign flip, and the pair
  editor showed letters at y [0, 1.01] beside a connector at [−0.74, −0.49].
  `polylineToPathD` now takes the same explicit `flipY` its ring twin has; the
  asymmetric defaults stay (the public "as written" surfaces rely on them) and a
  unit test states the rule so the trap cannot be re-entered silently (#297).

- **The engine ink was drawn in the wrong place on every word card.** The
  overlay that projects a composed word onto its specimen pixels pinned the
  composition's left edge to the crop's left edge — a convention, not a
  measurement. Over the 63 Sütterlin word rows that put the engine a median
  **8.9 px (~0.3 xh) left** of the ink it was supposed to be compared against,
  so every composition read worse than it is and the deviation an admin saw was
  mostly registration error. The trace and the composition live in the identical
  frame (baseline = 0, 1 unit = x-height), so the row's own measured
  registration places both: the median left-edge error drops to **1.1 px**, and
  what remains at the right edge is the real width difference — the thing worth
  looking at. Extracted as the shared, unit-tested
  `shell/model.ts::traceFrameOf`/`traceMatrix` and applied to the word cards
  AND the specimen overview list; the left-edge pin survives only as the
  fallback for a sample no harvest ever traced (#297).

- **The gate decides what becomes a measurement, not what the trace shows.** The
  chain harvest wrote word traces that broke into disconnected fragments:
  `tools/laufform/harvest.py` assembled the pen path out of the letters its gate
  cascade had ACCEPTED, so a letter that merely wobbled took itself and the
  connectors on either side out of the drawing — `Einen` (E-i-n-e-n) was one
  chain solve over all five slots and came out as three pieces because slots 2
  and 4 failed `not_converged_local`. Two layers, two questions: `instances` is
  the statistics layer and stays gated exactly as before (a wobbly letter must
  not pollute a Laufform median), while `word_instances` is the inspection layer
  and now carries the WHOLE solved run — every letter segment and every
  connector the chain produced. Only a slot the chain could not fit at all (no
  template, no window, `chain_failed`) stays out, because it has no geometry;
  a trace that splits for that reason is honest. The per-slot verdicts stay
  readable beside the geometry, and the two sets are two explicit fields rather
  than one overloaded key: `measurements.traced_slots` is what is drawn,
  `fitted_slots`/`unfitted_slots` keep meaning "accepted as an occurrence", with
  `gates`, `converged_local` and `geo_rmse_px_by_slot` unchanged. Measured over
  the frozen words + pairs fixtures: 27 of the 77 previously written records
  still hold more than one body stroke, down from 32, and every remaining split
  is a genuine pen lift (the `E`/`P` ornaments, the u-Bogen, `t`'s crossbar,
  `ß`, the ä/ü umlauts) or a chain that really did stop — no split is caused by
  a gate any more. 19 further specimens gain a trace at all, having had every
  letter rejected and therefore been dropped whole. The occurrence layer is
  byte-identical across the change (232 rows, the same Laufform drafts), and the
  longer welded runs stay inside the wire caps (longest stroke 2277 of 4096
  points, `Galoppieren`; at most 4 of 128 strokes), with the downsampling guard
  in `cap_word_strokes` reporting rather than 422-ing if they ever do not (#296).
- **A glyph with two coincident anchors returned a 500 — and took the whole
  batch with it.** `core/template.py::sample_polyline` builds its spline
  parameter from the cumulative chord length, and a zero-length chord leaves
  that parameter flat, on which `CubicSpline` raises "`x` must be strictly
  increasing sequence". Not a theoretical input: anchors are stored rounded to
  four decimals, so the apex of a short out-and-back stroke can round its two
  samples onto the same point — the Sütterlin `period` does exactly that — and
  that one key failed the whole 60-key render batch the new letter overview
  asks for. The repeat is dropped before splining (a zero-length chord carries
  no geometry, only the same position twice); a path without one keeps every
  anchor and every sample byte-identical, which the compose golden fixture
  confirms. Two unit tests in `tests/test_template.py` (#293).
- **Occurrence thumbnails cut into the letter.** The crop left a fixed 4 crop px
  of air around the stored occurrence box, but that box comes from the M4 fit
  and hugs the centerline, so the ink runs past it on every side. The margin
  scales with the box now (`max(7, 0.18 · √(w·h))`) and the thumbnail row grew
  from 64 to 80 px (#293).
- **pairlab measured the loop-exit join class against a reference that was not
  there, and on an arc that was not matched.** `analyze._real_join` read the
  specimen's own joining stroke only inside `JOIN_BAND_Y`'s 0.8 xh ceiling — the
  composer's clearance band, not a statement about where joins live — while a
  loop exit departs at y ≈ 1.04–1.13 xh and runs level at ≈ 0.9–1.0 xh: the
  tracker saw 4 of 18 gap columns, every `d→*` occurrence fell back to the
  straight exit→entry chord, and the clipped seed latched onto the ink below the
  join (a following descender in `b→p`, empty space in `o→r`). The band ceiling
  now follows the exit, which needs no new constant and leaves every pair whose
  exit sits inside the band bit-identical. On top of that
  `chainbench.dconn_matched_arc` clipped all three curves to one x-interval,
  which is an arc match only while a curve is single-valued in x — a loop-exit
  chain connector owns the near-vertical descent off the loop and the plunge
  into the next letter, so its clipped piece carried 1.69× the reference's arc
  at the same x-span and `dconn` compared physically different positions; the
  reference now defines the stretch and the other curves are trimmed to it.
  Together this turns M3's last open class from `gen 0.058 → chain 0.228` into
  `0.074 → 0.050` (on the word plates alone `0.081 → 0.034`) and the pooled
  paired delta from +0.008 (p 3e-5) into +0.002 (p 0.48); M1, M4 and the kill
  criteria come out field-for-field identical because `chain.py` never reads
  `_real_join`. See `docs/proposals/uebergaenge-befund.md` §5c, Nachtrag
  „loop-exit" — which also records why the `pair_aggregates` ban stays anyway (#290).
- **The pair-chain fit no longer stalls on letters that are composed on top of
  each other.** `analyze._generate_connector` emits its full Bézier subdivision
  whatever room the placement leaves and floors its handle at 0.05 xh, so where
  two letters touch or overlap the cubic doubles back into a cusp carrying two
  dozen anchors inside ~0.05 xh of arc. `chain._second_difference_operator`
  scales as 1/ds², which put the connector's smoothness block into the Hessian
  ~10⁷ times stiffer than on a normal join: `e_smooth(x0)` 5.2e6 against 53.7,
  `f(x0)` 51.9 against 0.026, and 24 of the 248 Stage-A occurrences — every
  `c→h`, `r→e`, `m→u`, `n→e` — burned their whole iteration budget unbending
  that connector while `e_geo`, `e_cov` and `e_wid` never moved from their
  starting values at all. `chain.regularise_connector_anchors` now
  re-discretises a connector whose chord is below
  `CHAIN_CONNECTOR_MIN_SPAN_UNITS`: the same curve, resampled by arc length to
  the anchor count that chord can carry (endpoints exact, so the shared seam
  anchors survive, and nothing above the threshold is touched). The affected
  occurrences go from 4 to 20 of 24 converged on the letter-local gate (#285).
- **`chainbench` exported an optimizer status key `chain.py` never writes.** The
  row read `fit_meta["status"]` while the fit writes `"message"`, so
  `chain_status_msg` was the empty string on every row and the L-BFGS-B
  termination reason — the one column that identifies a stalled solve — was
  invisible. The termination message, `optimizer_success`, the iteration and
  evaluation counts and the per-term energies at `x0` against `x*` are now all
  exported, with an explicit flag for a non-finite initial energy (which `_r`
  would otherwise round into an indistinguishable `None`) (#285).
- **The registered overlay of engine ink over the specimen pixels is back — and
  now also sits on the word evidence card.** The redesign had left it wired to
  a hardcoded `false`, so the sharpest error-finding view in the project was
  dead code while the surrounding copy still promised it. It returns as a
  switch (on by default) in the Wörter overview, and the traced-word card now
  draws the composed word in the same registered frame as the specimen and the
  trace — original ink, hand trace and engine output in one picture (#276).
- **A failed occurrence load is now visible instead of spinning forever.** The
  shared data layer set its error flag but kept the lists at `null`, so
  `loading` never ended and every occurrence panel sat on a spinner that could
  not resolve; the state is now ended by the error and reported as one quiet
  line per block (#276).
- **Filed tasks in the Auftragskorb link to their subject.** The basket named
  what was wrong and offered no way to it, although the three views are one
  link away for exactly those keys — a letter/pair/word row now navigates and
  closes the drawer (#276).
- **German singulars:** „1 Beleg" and „1 Vorlage" instead of „1 Belege" /
  „1 Vorlagen" (#276).

## [0.22.0] — 2026-08-02 — Hand model statistics: aggregates + gemessen vs. komponiert

### Added

- **Wordbench "gemessen vs. komponiert" columns (Handmodell H2): every composed
  letter join is now reported against the specimen's own dissected one.** The
  pair layer already knew what the writer did at each join — `pair_instances`
  holds one dissection per adjacent joined pair of the very specimens the bench
  scores — but the bench never looked at it, so a worse word said only *that*
  it got worse. `tools/wordbench/pairmeas.py` puts the two side by side per
  join: `doff`, the HORIZONTAL placement delta read in the frame the harvest
  measured in — the two letters' body endpoints (left glyph's last
  non-diacritic stroke end, right glyph's first non-diacritic stroke start)
  against the measured `geometry.offset`'s x — and `dconn`, the mean pointwise
  distance between the two connector centerlines, arc-length-resampled to the
  same 24 points the pair aggregation uses and then each shifted onto its own
  first sample, i.e. a translation-free shape-and-sweep distance. The frame is
  the whole point: the composer's coupling anchors sit up to ~2 xh away from
  the body endpoints after a capital ornament or a trimmed lead-in, so
  comparing them against a body-frame measurement reports an artifact rather
  than an error (`Of` read 2.06 that way, now 0.07). The measured offset's y is
  excluded by construction — the harvest cancels the relative vertical fit
  shift, so it is the composed body Δy at harvest time and would measure the
  composer against itself. The run prints `meas n=<matched>/<joins> doff=…
  dconn=…` on every scored row (zeros included, `-` where nothing matched) and
  appends `meas_matched`/`meas_excluded`/`meas_doff_median`/`meas_dconn_median`
  after the stable headline block, `pair_`-prefixed for the pairs set. Two
  kinds of join stay out of the medians and are counted instead: a dissection
  the harvest's own QC rejected (`fit_ok`, the gate the pair-aggregate rebuild
  applies too — 11 of 199 word rows, 3 of 33 pair rows), and a join rendered
  from an approved override, which IS a harvested centerline and would score
  ~0 against its own source. `compose_word(..., provenance=True)` additionally
  states each join's coupling endpoints `exit`/`entry` in word coordinates (the
  Endstrich has no `entry`) — not readable off the emitted centerline, kept for
  overlay diagnostics, deliberately not used by `doff`. The measured joins
  freeze as a new per-set fixture artifact `pair_instances.json`
  (`export_fixtures.py`, written atomically, with `--only pair-instances` to
  fill it into existing fixture roots without re-freezing — and thereby
  re-baselining — crops, masks, slots or templates); a corrupt or unreadable
  one costs the columns and one warning line, never the run. Report-only in the
  strict sense, like the slant column and the Gleichzug audit before it:
  computed under its own guard so a crash cannot move the number (and says so
  once per run), matched by `(kind, specimen_id, from_slot)` plus agreeing base
  keys so a shifted slot counts unmatched rather than comparing the wrong
  transition, and verified byte-identical — `bench_loss` 0.116886 and
  `pair_loss` 0.164506 to the last digit before and after, every per-entry loss
  unchanged. Null line: words 188/214 matched, doff median 0.135 · dconn median
  0.115; pairs 30/34, 0.192 · 0.217. The public `/write/word` payload and the
  compose golden fixture are untouched (provenance stays off by default) (#268).
- **"Gemessen vs. komponiert" on the Vergleich page's pair cards (Handmodell
  H2, read surface).** The Verbindungen tab showed a specimen beside the
  composed pair and left the verdict entirely to the eye, while the occurrence
  and aggregate layers already knew how far the generator sits from the measured
  median for exactly that join. Each pair card now carries a compact "Gemessen"
  chip row between header and body: the occurrence count (the aggregate's
  `n_instances`, falling back to the matched `pair_instances` OF THAT SAME HAND
  so a card keeps a number without the admin-gated layer, and a second hand
  harvested on the source can never inflate a number the tooltip credits to one
  writer) and the `gen_chamfer` mean — the audit number this layer exists for —
  with the fuller pooled QC in the tooltip (chamfer max, harvest chamfer, fit
  residual, offset ± MAD, ink-gap share, plate-kind histogram, the named hand),
  plus a "Fit unsicher" chip when THIS specimen's own occurrence carries
  `fit_ok: false`. A card without a median says WHICH of the four reasons
  applies, in the Werkbank's own wording — still loading, no hand on the
  occurrences, never rebuilt, or not loadable — so "keine Messung" is left to
  the one case it describes (the hand's aggregates are there, this join is not
  among them). Both lists load once per source rather than per card — the public
  pair occurrences, and the pair aggregates of the hand DERIVED from those rows
  (modal non-null `hand_id`, never a constant), reused as-is when the tab is
  left and re-entered; a failing admin read degrades to the occurrence numbers
  behind one quiet notice instead of emptying the tab. Deliberately numbers
  only: the median-connector sketch stays in the Werkbank's pair lens, and a
  registered overlay of measured connector on composed pair is not attempted
  (different frames — a false superposition would read as evidence). Scoped to
  the Verbindungen tab; the Fremdhand tab stays view-only and unmeasured, and
  the numbers are matched by the same base-key pair the pair-editor deep link
  uses, so a card's readout and its "Im Paar-Editor öffnen" can never describe
  two different joins. Frontend-only, no API change (#267).
- **Werkbank "Stufen-Einsicht" (W5): the hand-model statistics layers are now
  visible inside the context lenses.** Both aggregate layers existed and had no
  reader — H1 medians and H2 pair medians were numbers only a rebuild response
  ever printed, while the surface where a complaint is made showed the chart
  form and the raw occurrences with the whole condensation step invisible
  between them. The letter lens now draws the stored aggregate between the two:
  the per-anchor median as an anchor chain with per-anchor MAD circles over the
  baseline/midband hairlines („Aggregat-Median (Laufform-Quelle)"), plus the
  pooled layer-1 numbers (occurrences, specimens, fit RMSE ⌀/max, x-height,
  position histogram). The pair lens gains „Gemessen vs. komponiert": every
  loaded occurrence connector thin, the median connector bold on top and the
  median offset as a dot with its MAD whisker — occurrences, median and hull all
  share the one left-exit frame, so the sketch needs no registration, and a
  `/write/word` overlay is deliberately not attempted (different frame; the
  comparison stays side-by-side) — beside the pooled dissection QC with
  `gen_chamfer` as the audit number. The hand is derived from the loaded rows
  (the modal non-null `hand_id`, never a constant: the Werkbank shows exactly
  one source and therefore one hand) and is NAMED in every block's header, with
  a quiet warning when the occurrences do not all name the same one — one
  hand's medians over another hand's occurrences must never happen silently.
  The two layers load and refetch independently (own state, own error flag), so
  a failing pair read never mutes the letter block and a rebuild leaves the
  other lens — and its own result caption — untouched; the admin-gated reads sit
  outside the spine's load, so a 401 or an empty statistics table degrades to a
  quiet caption and leaves the spine and both lenses fully usable. Each block
  carries a quiet per-layer rebuild button — that recomputes statistics and
  touches no rendering, which is also why `apply-laufform` has no button here:
  it writes Laufform rows, and this surface displays generated stages rather
  than editing them (optimierungs-werkbank.md §3/§7). The sketches stay honest
  about their own material: occurrences the rebuild skipped as `fit_bad` are
  left out of the pair sketch and its bounds (and counted in the caption)
  instead of squashing the median they never fed, an absent MAD prints no „±"
  clause, and an aggregate missing for the selected key reads differently from a
  hand that was never rebuilt at all (#266).
- **Pair aggregates (Handmodell H2): the statistics layer over the observed
  letter joins.** `pair_instances` has held every dissected join since H1/H2,
  but nothing condensed them — the pair level had occurrences and no medians.
  Migration `0023` adds the additive `pair_aggregates` table, the pair twin of
  `aggregates`, keyed `(hand_id, left_key, right_key)`, and the admin-gated
  `GET /hands/{hand_id}/pair-aggregates` + `POST …/rebuild?min_n=1` fill it
  from a hand's occurrences across all sources. The math lives in the pure
  `core/aggregate.py::aggregate_pair_instances`: the placement offset condenses
  to a per-axis median, the connector centerlines are resampled to 24
  arc-length-uniform points (`_resample_polyline` — differently-sampled traces
  of one stroke only line up over arc length) and reduced to a per-point
  median, both with a MAD hull, alongside pooled dissection QC (`gen_chamfer`
  as the „gemessen vs. komponiert" audit number, ink-gap share, the
  word-plate/pair-drill histogram, distinct specimens). `kind` is pooled — an
  Abb.-19 word join and an Abb.-20 pair drill are the same hand writing the
  same transition — and `min_n` defaults to 1 rather than the glyph layer's 4,
  because pairs are sparse (87 occurrences over 45 pairs on the 1922 plates)
  and one clean dissection is still the only measured truth about that
  transition; `n_instances` rides along so consumers can weigh it. Deliberately
  without an `apply` counterpart: the pair statistics are read-only by design —
  `glyph_pairs` stays the sparse verbatim override, the §4 join generator stays
  the default, and nothing here reaches the writing path (#265).
- **Auftragskorb protocol (Werkbank W4): a filed task now has to be understood
  before it can be worked, and diagnosed before it can be closed.** A
  `work_items` row used to carry only the admin's note and a free-text
  resolution — the handling doctrine
  (`docs/proposals/optimierungs-werkbank.md` §5) lived purely in prose, and a
  bare `PATCH {status: "done"}` closed anything. Migration `0022` adds
  `understanding` · `reproduced` · `stage` · `acked_at` · `closed_at`
  (additive, nullable) and the status vocabulary grows to `open` → `ack` →
  `done`, plus `returned` for the hand-back the doctrine used to express as a
  string prefix. The API enforces the transitions in the pure, unit-tested
  `check_transition`: acking requires the session's own restatement of the task
  and whether it could reproduce the complaint, closing requires that
  restatement plus a `stage` from the fixed §3 vocabulary (`chart_ductus` ·
  `laufform` · `join_rule` · `composition` · `pair_override` · `word_trace` ·
  `not_reproducible`) and a non-empty `resolution` — anything less is a 422
  naming the missing field. Acking is deliberately its own call: a protocol
  field may not travel on a status-less PATCH, and closing needs the
  restatement to be *stored*, so it cannot be produced at the same moment as
  the result. What accumulates is the point: a searchable archive of symptom →
  verified reproduction → diagnosed stage → change → measured effect, instead
  of a wall of „erledigt" (#264).
- **A source-free work-item queue, so a session can find its own tasks.**
  Reading the basket used to require knowing a `source_id` first, which sent a
  session guessing `/work-items`, collecting a bare `{"detail":"Not Found"}`
  and grepping the router source for valid ids. The queue is now reachable
  without any prior knowledge: `GET /work-items[?status=&source_id=]`,
  `GET/PATCH /work-items/{item_id}`, with each row carrying its own
  `source_id` back and an unknown `source_id` answering 404 instead of a
  quietly empty list. The source-scoped routes stay for the SPA. Round start is
  wired up too — `/prime` lists the open items, and the new `/work-basket`
  skill runs the protocol end to end (reproduce → restate → triage → rule-fix
  before override → measure → close) (#264).
- **Word editor (Werkbank W3): every stored word occurrence can now be
  re-traced by hand.** Each card on `/admin/belege` opens the new
  `WordTraceEditorDialog` — the specimen crop as underlay with the row's own
  registration frame drawn on it (Grundlinie + Mittellinie), the stored trace as
  the starting point, and pointer/S-Pen capture in which every pen lift
  (Absetzen) starts a new stroke, exactly like the wizard's Weg step. Per-stroke
  undo, clear and reset-to-stored; saving writes the path as an `authored`
  `word_instance` through the existing batch endpoint with a SINGLE item and
  without `replace`, so the server's overwrite protection re-traces exactly that
  occurrence and leaves every other row — and every other authored trace —
  untouched. Slot labels are preserved and the registration (`registration_px`,
  `xh_px`) is carried over so the row stays displayable, while the replaced
  path's automatic fit QC is dropped instead of ranking a hand-fixed word by
  dead numbers. The crop↔trace mapping moved into the pure, unit-tested
  `sections/admin/belege/registration.ts` shared by the list and the editor, and
  the frontend API layer grew `putWordInstances` + `getHand` (the occurrence's
  writer is echoed back as read, so saving a trace cannot wipe the hand's
  era/note). Authored traces are ground truth for statistics and training, never
  a rendering patch (optimierungs-werkbank.md §3/§6) (#261).
- **Aggregates rebuild (Handmodell H1): the statistics layer finally gets
  filled.** `aggregates` has existed since migration `0004` and never held a
  row; the admin-gated `GET /hands/{hand_id}/aggregates` and
  `POST …/aggregates/rebuild?min_n=4` now condense a hand's stored `instances`
  into one aggregate per `(glyph_key, variant)` — the per-anchor elementwise
  median (which IS the running form, because occurrence anchors are stored
  centered: "shapes, not placements"), the per-anchor spread as a median
  absolute deviation hull, the pooled layer-1 statistics (fit RMSE, x-height,
  position histogram, distinct specimens) and `n_instances`. The median math
  lives in the new pure `core/aggregate.py` (no DB imports — the API image
  ships no `tools/`, same rationale as `core/word_metric.py`). The rebuild
  response reports the H1 Prüfstein per key: `laufform_dev_xh`, the mean anchor
  distance between the recomputed median and the stored Laufform (template
  variant 100). Reads are admin-gated too — an aggregate is learned geometry,
  not public product surface (quellen-und-rechte.md §5) — and nothing here
  touches rendering. Migration `0021` re-keys the table to
  `(hand_id, glyph_key, variant)` following the R2 position removal (drop +
  recreate: the table was empty) (#259).
- **The Laufform row is now DERIVED from the aggregate (Handmodell H1
  complete).** `POST /hands/{hand_id}/aggregates/apply-laufform` (admin-gated)
  writes the hand's stored aggregates into the style's running-form templates
  (variant 100): the per-anchor median becomes the anchors — occurrence anchors
  are stored centered, so the median already sits in the chart row's frame —
  while widths, stroke topology and entry/exit/advance keep coming from the
  chart template, through the very `build_laufform_canonical` helper the manual
  `PUT …/templates/{key}/laufform` uses. With that the variant-100 row stops
  being the harvest's end product and becomes a derivation from the persisted
  occurrences, and a following rebuild reports the H1 Prüfstein
  `laufform_dev_xh` as 0. It reads the STORED aggregates and never recomputes
  them: writing templates affects rendering, so promoting a statistic into a
  rendered form stays a deliberate, separate step from the rebuild. Only
  base-variant aggregates feed it (a variant-100 occurrence would let the row
  derive from itself); keys without a chart template or with a deviating anchor
  count are reported as skipped with their reason, never guessed at. The
  response reports the pre-write distance per key, so the answer shows what the
  apply actually changed (#260).

### Fixed

- **The `X-Admin-Token` break-glass path could never authenticate against the
  deployed API.** The `ADMIN_TOKEN` secret version had been created with a
  trailing newline; Cloud Run injects secret bytes verbatim, so
  `settings.admin_token` carried that newline while an HTTP header physically
  cannot transport one — `secrets.compare_digest` in `api/auth.py` therefore
  rejected *every* possible token value with 401, and no amount of re-copying
  the token could fix it. `core/config.py` now strips surrounding whitespace
  from all four Secret-Manager-backed settings (`database_url`,
  `cf_access_team_domain`, `cf_access_aud`, `admin_token`) and maps a
  whitespace-only value to `None`, so the admin gate still fails closed with 503
  when nothing is configured instead of comparing against an empty string. The
  malformed secret version was replaced in Secret Manager as well; the new
  `tests/test_config.py` pins both the stripping and the outage itself.
  `docs/reference/frontend-stack.md` now documents the two rules this cost us:
  a self-set `X-Admin-Token` only ever reaches Cloud Run via
  `api.kurrentschrift.ink` (the apex `/api/*` 302s at the Cloudflare Access edge
  first), and Secret Manager versions must be created with `printf '%s'`, never
  `echo` — with the byte-count diagnosis, because command substitution hides the
  newline and makes a fingerprint comparison report a false match (#262, #263).

## [0.21.0] — 2026-08-01 — Optimierungs-Werkbank + open-core moat

### Added

- **The Optimierungs-Werkbank page (`/admin/werkbank`, stage W2): word spine,
  switching context lens, Auftragskorb.** One admin surface where the three
  occurrence layers finally meet, per the doctrine in
  `docs/proposals/optimierungs-werkbank.md` §2. The left column is the word
  spine — every stored trace over its specimen crop, worst first — now with an
  interactive overlay: a dashed box per fitted letter and a dot on every join
  between two adjacent letters. Clicking one switches the right column's lens:
  a LETTER shows its chart form plus every stored occurrence as a cut-out
  thumbnail (worst residual first, click to jump back into that word) and
  offers the wizard jump; a JOIN lists its dissected occurrences with the
  generated connector's distance from the plate ink and opens the pair editor
  for exactly that pair. ⚑ (or shift-click) files the element into the
  Auftragskorb — the `work_items` backend from W1 — where a letter first has to
  pass the one pre-sort question §4 puts on the human ("does it look wrong on
  its own too?"): yes routes to the wizard and files nothing, no files the
  complaint. `WordSampleOut` gained the specimen's page `rect` so page-pixel
  occurrence boxes can be placed inside a crop; the existing pages
  (Vergleich · Paare · Belege) stay untouched until the Werkbank absorbs them (#255).

### Changed

- **The Auftragskorb card shows what a session understood, and lets the admin
  say it got it wrong.** `KorbPanel` groups by protocol state — handed back on
  top (those wait on the author), then the queue, then what is in work, with
  the archive behind the existing toggle — and renders the session's
  restatement as its own block with chips for „nachvollzogen" and the
  diagnosed stage. An acked item carries a `missverstanden` button: one click
  opens a correction field and puts the row back to `open` with the correction
  appended to the note, while the rejected restatement stays on the record. The
  round is deliberately NOT blocking — a session acks and keeps working; the
  veto exists so a misunderstanding costs one click instead of a whole round.
- **The word bench now composes with the frozen Laufform variants — the
  measurement stand catches up to production (handmodell plan H0).** The
  fixture export freezes the `LAUFFORM_VARIANT` template rows (median running
  forms) as `templates_laufform.json` next to `templates.json`, the runner
  passes them into `compose_word` exactly like `/write/word` does
  (`--no-laufform` keeps a chart-only diagnostic run), and `tools/wordlab`
  (fixture and live path) composes identically so its overlays show what the
  bench scores. Documented re-baseline in `qualitaetsmetrik.md` §6: words
  0.1208 → 0.1169, pairs flat at 0.1645 — decomposed into the export shift
  (five words + one pair newly scorable through the authored capitals) and
  the Laufform effect proper (−0.0053 on words) (#256).
- **Open-core moat hardened: the learned dataset is no longer publicly
  exfiltrable.** The README has always reserved the authored data (ductus
  templates, running forms, statistics) outside the MIT grant; now the
  technical side matches: `GET /sources/{id}/templates/{glyph_key}` — the
  full authored row incl. the raw stylus path, used by no public surface —
  is admin-gated (the public list keeps serving geometry-free summaries),
  the design-sync preview data file that embedded real diagnostic payloads
  is untracked (local-only, regenerate against the local API), and
  `quellen-und-rechte.md` §5 documents the whole enforcement picture: bench
  fixtures stay gitignored, `/write` payloads remain deliberate product
  surface under the README reservation + crawler policy, the compose-golden
  parity fixture (11 rendered words, no templates) is the accepted known
  exception with a follow-up to regenerate it from synthetic templates, and
  a public dataset only ever ships as a deliberate goal-7 release (#254).
- **The Optimierungs-Werkbank direction and its binding stage/role doctrine,
  documented.** `docs/proposals/optimierungs-werkbank.md` records the
  2026-07-31 decisions (ONE admin workbench page — word spine + letter/pair
  context lenses + Auftragskorb; the Korb as a `work_items` table the AI reads
  per API) and, centrally, the doctrine that prevents misunderstandings on
  both sides of a fix task: manual input only where it creates ground truth
  (chart ductus, word re-tracing where the auto-fit fails, pair overrides as
  last resort), everything generated gets flagged rather than hand-patched, a
  Korb entry names where the problem was SEEN while the stage triage (chart →
  Laufform/fit → class rule → placement → override) is the AI's duty, with a
  fixed `resolution` format and a "Rückgabe an Autor" path for ground-truth
  gaps. Indexed in `docs/index.md`; CLAUDE.md and the Copilot twin point to it
  as mandatory reading before working off a work item (#253).
- **The Auftragskorb: filed optimization tasks instead of screenshots
  (Werkbank stage W1).** The admin's channel into a working session gets a
  backend: the new additive `work_items` table (migration `0020`) holds one
  row per marked element — `kind` names the level (`letter` | `pair` |
  `word`), the key columns name the element, `specimen_kind`/`specimen_id`
  name the words.json sample the issue was seen in (same namespace semantics
  as the occurrence rows), and `note` carries the observation. A working
  session lists the open items at round start, works them off and closes each
  with status `done` plus a `resolution` note (what changed, PR reference).
  All of it runs over the new admin-gated
  `GET/POST /sources/{id}/work-items` + `PATCH/DELETE …/{item_id}` — unlike
  the occurrence reads even the list is gated, because these are internal work
  notes, not measurement or public content. Filing validates that the target
  is actually workable (a letter item needs its glyph_key, a pair both sides,
  a word its text or specimen) and that the keys are registry glyphs. Nothing
  here affects rendering (#252).

### Fixed

- **Werkbank: the context lens and Auftragskorb now stay beside the word being
  inspected.** The sticky positioning sat on the lens card, whose parent column
  is content-sized — no room to travel, so clicking far down the word spine
  showed the lens only after scrolling back to the top. The whole right column
  now sticks against the tall spine track (scrolling internally when taller
  than the viewport; single-column layouts stay in flow) (#257).

## [0.20.0] — 2026-07-31 — Hand model: occurrence layer + Belege

### Changed

- **Admin Belege page (`/admin/belege`) — the stored word traces, browsable.**
  Every word-occurrence trace of the active source rendered over its specimen
  crop (public `GET /word-instances` joined with the word-samples metadata,
  registered via the row's stored registration), sorted worst-first: unfitted
  letters weigh heaviest, mean fit RMSE breaks ties — the error-finding surface
  over the new occurrence layer and the designated entry point for the coming
  word editor (manual `authored` re-tracing). Cards carry provenance
  (traced/authored), fitted-count, unfitted-letter and RMSE chips (per-letter
  values in the tooltip) plus a word filter; a sidebar icon links the page (#251).
- **Occurrence persistence: every clean specimen fit becomes a database row
  (hand-model plan H1/H2).** Per the decision to store occurrences, not just
  medians: the laufform harvest now persists each clean per-occurrence M4 fit
  as an `instances` row (centered shape anchors; placement, specimen/slot
  context, neighbours and RMSE in `measurements`) and the pairlab harvest can
  persist EVERY dissected letter join as a row in the new additive
  `pair_instances` table (migration `0019` — geometry in the `glyph_pairs`
  frame plus dissection QC, unique per `(source, kind, specimen, slot)` since
  the word plates and the Abb.-20 drills are separate id namespaces). The
  word level completes the training template: `word_instances` stores one
  traced word per specimen sample — slot labels plus the fitted letter
  strokes as a pen path in the word's registration frame, pairing with the
  specimen crop the word-samples endpoints already serve. Word traces carry
  provenance `traced`/`authored`: an authored row (the future manual admin
  trace — the training-set growth loop) is never overwritten or replace-wiped
  by a re-harvest, and `DELETE` spares it unless explicitly included. All
  three flow through new admin-gated batch endpoints
  (`PUT /sources/{id}/instances` + `/pair-instances` + `/word-instances`,
  public reads alongside) that get-or-create the writer's `hands` row — the
  first real inhabitants of the statistics layer defined in migration 0004.
  Occurrence rows never affect rendering; the composer path is untouched (#250).
- **The staged hand-model plan and the July specimen-source research, documented.**
  `docs/proposals/handmodell-stufenplan.md` consolidates the Laufform round into
  a staged proposal (H0–H5): confirm the role model (chart cell = ductus prior,
  the written words of exactly ONE hand = form model, foreign hands = context,
  never averaged), then fill the schema's empty statistics layer — persist the
  per-occurrence M4 fits into `instances`/`hands` instead of discarding them
  after the median, add per-pair join statistics for observed pairs, move
  measurable hand constants from `core/compose.py` into per-hand aggregates
  behind a simplification gate, prove hand-genericity on a second historical
  hand, and finish on the user's own hand ("any text, in my own hand" — vision
  goal 6, "in meiner Hand, aber jeden Text").
  `docs/notes/quellen-recherche-2026-07.md` preserves the source-research round
  (ranked committable finds, rejected items with license reasoning, possible
  archive requests recorded but not commissioned); `docs/index.md` indexes both
  and syncs the stale R3–R5 status line (#249).

## [0.19.0] — 2026-07-31 — Laufformen: the running hand's letterforms

### Added

- **Laufform variants: median running forms as a reserved templates
  variant.** The doctrine split settled with the author: the chart cell is the ductus prior
  (stroke order, crossings), the written specimen words are the form model.
  A new admin endpoint `PUT/DELETE /sources/{id}/templates/{key}/laufform`
  stores a per-letter median running form (validated one-to-one against the
  chart row's anchor topology; entry/exit/advance ride their end anchors),
  and `/write/word` renders it for glyphs in a flowing run (≥ 3, the
  ascender-lean gate) — solo payloads, the Tafel and short drills stay
  chart-true, and the per-letter width factor stays as fallback for letters
  without a stored form. `tools/laufform/harvest.py` derives the medians
  from the frozen word fixtures (M4 fit per occurrence, clean-fit guards)
  and writes drafts through the admin API. The experiment run measured
  words bench 0.1208 → 0.1136 with the median shapes; the headline moves
  only once the rows are written and the fixtures re-exported (documented
  re-baseline). Without variant rows every composition stays
  byte-identical (golden fixture untouched) (#246, #247).

### Changed

- **Capital handover: the join leaves the capital's WORKING exit, never its
  ornament.** Prompted by the user spotting that Soldaten's S→o kept a high
  covering line where the 1922 plate restarts at the baseline; measuring all
  22 joined capital→lowercase plate occurrences confirmed no capital ever
  hands over high. Crest and low-ending capitals (S/O/B/K/P) now depart at
  their last low body pass (local minimum at/below 0.55 x-heights) with the
  ornament fully drawn and retraced over its own ink; descender-loop
  capitals (G/Z) already took the fork join; mid enders (E/F/W/I/D) keep
  their true exit. The round-body top coupling is suppressed after any
  capital (contradicted by every plate case — round bodies are met on their
  rising flank with the lead-in intact), capital joins never garland (they
  rise monotonically on the plates) and get the plates' wider clearance.
  Words bench 0.121625 → 0.120793, pairs 0.169987 → **0.165297**, and the
  words Gleichzug audit is **completely clean for the first time** (0
  gaps, 0 doublings; pairs keep 6 in the parked d→descender class).
  Seiten 0.101 → 0.068, Silber 0.120 → 0.098, Säbel 0.165 → 0.115. Golden
  re-pinned (qualitaetsmetrik.md §6 „Kapital-Runde jul31") (#245).
- **Running-form width (Laufform): bound letters render at their measured
  running width.** M4-fitting all 257 letter occurrences of the specimen
  words onto the plates shows the running hand writes most letters 3–11%
  wider than their chart cells (e/r/h/l/ſ up to +11%) — the plates get
  their word width from wider letters with tighter gaps, the composer so
  far from chart-narrow letters with wider gaps (the root of the
  "stretched" impression). The target-based fluent body widening already
  covers the round bodies (its jul08 targets match the new medians
  independently); the new `LAUFFORM_SX` rule scales the remaining letters
  (i/l/h/n/r/w/ſ wider, t/d slightly narrower) in bound context only —
  solitary glyphs and the Tafel stay chart-true, like the ascender lean.
  Words bench 0.130253 → **0.121625** (largest single improvement since
  the garland round; 28 words improve, e.g. Gewehr −0.060, Einen −0.048),
  pairs 0.169987, Gleichzug zero line unchanged, gap-rhythm spread
  0.197 → 0.186. Golden re-pinned (qualitaetsmetrik.md §6
  „Laufform-Runde jul31") (#244).

### Fixed

- **Laufform rows move to reserved variant 100 — variant 1 belongs to the
  authored chart-form variants.** The live check after the first Laufform
  write-up found the collision: authored "A = A" teaching-chart variants
  already occupy variants 1..n (Sütterlin Q and ü carry 1+2), so
  `/write/word` had started rendering those authored alternatives as
  running forms in flowing words, and the Laufform upsert for `i` silently
  overwrote a pre-existing authored variant-1 row (its content needs a
  backup restore or re-authoring; Q/ü were untouched). The Laufform
  endpoint, the `/write/word` fetch and the harvest tool now use the
  reserved `LAUFFORM_VARIANT` (100), the 13 derived rows were migrated
  there and the 12 freshly-created variant-1 rows removed, and a
  regression test pins that an authored variant-1 row is never picked up
  as a running form (#247).

## [0.18.0] — 2026-07-31 — One-flow writing: six connection classes + Gleichzug audit

### Changed

- **A Gleichzug audit as wordbench report columns — the one-flow, one-width
  invariant made measurable.** A Sütterlin word is written in one flow (pen
  lifts only for diacritics) with a line that is always one nib wide; the new
  `tools/wordbench/gleichzug.py` detects the two violations on the composed
  centerline path alone — flow gaps (the pen teleports between items) and
  parallel doublings (two near-parallel stretches at a perpendicular offset
  between the retrace epsilon and ~1.35× the nib read as a double-width
  stroke, which a one-width nib cannot write). Retraces, transversal
  crossings and near-parallel pairs inside ONE letter (authored letterform)
  are classified out via the compose provenance tags. Report-only like the
  slant column (`flow gaps=… dbl=…` per entry, `gleichzug_*` totals per
  block), verified headline-neutral to the last byte; unit-tested. Current
  zero line after the join round: 0 gaps everywhere; after calibrating the
  doubling band against the user-approved renders (fully-merged runs below
  half a nib and short junction lobes are pen-authentic — the lower band
  edge scales with the nib, minimum event arc 0.25, parallel threshold 22°)
  the doubling worklist is 3 words / 17 pairs, concentrated in three known
  classes (capital joins, d into descenders, ſ into hanging bowls). The
  wordbench fixtures were also
  re-exported after the author completed the letter set — words 58/63
  scorable (only the five ß words remain), pairs 32/33, abb22 106/106; the
  new headlines (words 0.131392, pairs 0.182982) are a documented
  re-baseline, not comparable to the jul08-fixture numbers
  (qualitaetsmetrik.md §6) (#240, #241).
- **Fork joins for the long-s and the t/f bar — the two plate-measured
  stem-launch classes.** After a long-s the rising connector no longer
  climbs 0.08 x-heights BESIDE the stem (a sustained parallel track the
  plates never write — the Gleichzug audit's ſ shortlist): it rejoins the
  stem, retraces it to a fork at ~0.4 of the coupling height and swings
  out on a straight diagonal into a high coupling; hanging bowls place on
  the 45° line from the fork while c/t keep their calibrated run-down
  placement (overlay-verified plate-exact) and couple mid-flank. For t/f
  the second specimen measurement (all 8 joined occurrences) showed the
  plates end t's crossbar AT the stem (right of it: no ink — the long
  chart bar is table form) and leave the STEM on a shallow 16–27° rise
  into the next letter's apex: in bound context the rendered bar is cut
  at its own last ink crossing (word-final keeps the chart form) and the
  join is one straight rise, with placement on that line. Also fixes a
  latent shared-payload mutation (the stub/bar cuts edited cached stroke
  lists in place — a word-final t after any bound t lost its bar and
  Endstrich in cached-payload runs like the wordbench). Words bench
  0.130439 → 0.130253, pairs 0.174158 → 0.170674, Gleichzug doublings
  3 → 1 (words) / 17 → 9 (pairs); golden re-pinned
  (qualitaetsmetrik.md §6 „Gabel-Runde jul30") (#243).
- **Height-aware join kerning — ink at different heights may overlap columns
  like on the teaching plates.** The specimen gap measurement (every letter
  of all 58 Abb.-19 words re-fit independently onto its plate) showed the
  composed rhythm, not the total width, is what reads as stretched: the
  overall width ratio is 0.96 and the join-advance median ±0.00, but
  high-exit classes sat 0.13–0.36 x-heights wider than the plate (t/f bar,
  c/b/l/o arcs — the plate even slides the next letter's body under the
  t-bar) while baseline diagonals already matched. Joined placement now
  judges clearance per y-bin (the nine fusion-guard bins) between A's
  rightmost and B's leftmost band ink — bins where only one side has ink
  impose nothing, which is exactly the plates' tuck-under; the covering-arm
  exemption (r/p) collapses into it as a special case and backward bow exits
  (w/v) keep the scalar clearance. Words bench 0.131392 → 0.130439, pairs
  0.182982 → 0.174158, Gleichzug zero line unchanged (3/17), per-class
  advance error halved (c→h −0.26 → −0.13, b→e −0.28 → −0.14, l to 0.00);
  compose golden fixture deliberately re-pinned. The t/f bar class needs a
  fork join (retrace the own stroke, then fall) — measured on the plates for
  both the bar and the ſ ascent — and follows as its own round
  (qualitaetsmetrik.md §6 „Dehn-Runde Stufe 1") (#242).
- **A sketch-driven join round: six Sütterlin connection classes rebuilt
  toward "one flow, one nib width".** An annotated feedback loop (the user
  marking defects directly on rendered words) rebuilt the generated
  Übergänge in `core/compose.py`, each as a letter-CLASS rule, never a
  bigram: (1) a descender-loop exit (ſ) returns THROUGH the baseline and
  rides the next Anstrich letter's lead-in line up from the Grundlinie
  (class `{c, t}`; hanging bowls keep their direct coupling); (2) the
  Deckstrich arm (r/p) is classified exhaustively in the bow band — no
  crest-roll above the arm (the double-wave), and the covering arm no
  longer kerns the next letter away (arm-exempt clearance with a
  height-aware knob guard); (3) the arm FUSES onto the next letter's
  lead-in crest apex (round bodies + r + i, `ARM_FUSE_GAP` 0.02) — the bow
  rolls over in one motion, no parallel double-stroke; (4) same-slant
  sawtooth diagonals (e→n, i→n, …) couple as ONE straight through-line
  arriving high on the flank, placement untouched; (5) a bound loop-return
  letter (d, round s) no longer writes the chart cell's finishing stub at
  all — the return crosses the stem and continues in one motion into the
  next letter (word-final keeps the complete chart form plus a new
  level-launch late-rise loop finial); this supersedes the twice-rejected
  O3 stub trim, which fails only with a tip-anchored connector
  (qualitaetsmetrik.md §6); (6) every generated stroke now overlaps its
  neighbours' ink by `CONNECT_OVERLAP` under the round cap, closing the
  hairline white cracks at item handoffs. Wordbench: words
  0.123703 → 0.122287, pairs 0.191805 → 0.183317; compose golden re-pinned
  deliberately per stage (#239).

## [0.17.0] — 2026-07-28 — Fast public writes + crawler policy

### Changed

- **A written-down crawler policy — AI retrieval welcome, AI training declined.**
  Cloudflare answered every AI user agent with a hard `403` across the whole
  zone, `llms.txt` and `api.kurrentschrift.ink` included, so the file written
  for AI agents was unreachable to every agent it was written for — and
  user-directed fetches (`Claude-User`, `ChatGPT-User`, i.e. a human asking
  their assistant to open the page) were blocked along with the scrapers.
  `app/public/robots.txt` now carries the whole policy itself — the content
  signals incl. `ai-train=no` as the express reservation of rights under
  Art. 4 EU-DSM, the welcomed retrieval/citation agents, the declined training
  collectors — so it holds with Cloudflare's managed block turned off. The new
  `docs/reference/crawler-richtlinie.md` records the measurement, the decision,
  the dashboard steps that lift the block and the rejected alternatives;
  lifting it at the edge is a Cloudflare action, not a repo change (#232).
- **The SPA lint gate now enforces the React Compiler rules
  (`eslint-plugin-react-hooks` 5 → 7).** v7 folds the stabilised React Compiler
  rule set into `recommended`: 16 rules where v5 shipped two, of which **11 are
  enforced at error** — previously only `rules-of-hooks` was. Ten of the newly
  adopted error-level rules (`purity`, `immutability`,
  `preserve-manual-memoization`, `static-components`, `error-boundaries`,
  `set-state-in-render`, `globals`, `use-memo`, `config`, `gating`) are already
  clean on the tree, so the gate gets strictly stronger at no cost. The two
  that are not — `react-hooks/refs` (the latest-ref `ref.current = prop` write
  during render, 4 sites) and `react-hooks/set-state-in-effect` (the "reset
  transient state when the input prop changes" effects, 21 sites) — are
  configured as warnings rather than switched off, because clearing them is a
  behavioural refactor of `WrittenGlyph`/`WrittenWord`, the diagnostics dialogs
  and the admin compare views, tracked with every site listed in issue #227.
  `npm run lint` therefore
  reports 0 errors / 45 warnings (20 pre-existing `react-refresh` + the 25
  above); tests, build and `npm ci` are unaffected (#190).
- **Ruff no longer formats the Markdown docs.** Ruff 0.16 extends `ruff format`
  to Python code blocks inside Markdown, which reflows the illustrative
  snippets under `docs/` and in the tool READMEs — schema sketches,
  pseudo-code and column-aligned trailing comments whose alignment is the
  point. `*.md` therefore joins `[tool.ruff] exclude`; the formatter's scope
  stays the 128 Python files it always covered. Unblocks the ruff
  0.15.20 → 0.16.0 bump (#226).
- **Public `/write` endpoints: p95 latency ~1100 ms → ~100 ms (rendered
  geometry byte-identical).** A cProfile of a realistic workload (real
  120-anchor Sütterlin templates, mixed words up to the 160-char cap, gzip
  on) showed 74 % of request CPU re-rendering the SAME glyph payloads per
  request, dominated by per-segment Python-loop shapely buffers plus
  `union_all`, with FastAPI's `jsonable_encoder` walk and level-9 gzip on
  top. Four independent, output-preserving fixes: (1) `api/rendering.py`
  memoises `render_payload_for_template` per
  `(style, glyph_key, template id+updated_at, resolver, ratio, nib, pen)`
  with the same TTL + invalidation discipline as the pooled-nib cache
  (admin template writes clear the style's entries; callers copy before
  annotating — the shared payloads are never mutated, pinned by the golden
  parity fixture); (2) `core/template.py` builds the capsule/chisel
  silhouette geometries with shapely 2.x vectorized array calls instead of
  93k Python-level `buffer()` calls — bit-identical output verified against
  the previous implementation on all fixture glyphs plus randomized
  degenerate inputs (capsule 1.6×, chisel 3.5× faster); (3) the three write
  endpoints serialize straight through `orjson` (new runtime dependency),
  bypassing the `jsonable_encoder` walk over ~100k floats per response, and
  the write-path template fetches defer the unused `raw_path`/`measurements`
  JSONB columns (~100 KB per glyph off every request); (4) `GZipMiddleware`
  drops from the implicit compresslevel 9 to 6 (~3× faster on the large
  geometry bodies for ~1 % more bytes). In-process benchmark, 84 mixed
  requests: `/write/word` p95 1116 → 100 ms (max 217 ms), the 23-key
  `/write/glyphs` batch p95 1031 → 26 ms (#225).

### Fixed

- **Eraser mask correctly applies to inserted donor cells ("Patches").**
  Previously, when placing a second cell (Zelle einsetzen) into a crop via the
  admin wizard, the eraser tool (Ausschluss/Radierer) could not remove its ink
  because patches were composited *after* the eraser ran. The crop pipeline now
  composites patches before the eraser, matching the frontend's visual layering
  and allowing the eraser to clean up unwanted ink from donor cells (#238).
- **Robust `_rasterize_strokes` against malformed payloads.**
  The `core/chart.py` rasterizer now uses `isinstance` checks and `try...except` 
  blocks when parsing `mask_strokes` and `ink_strokes`. A malformed JSON row in 
  the database (e.g. flat integers instead of coordinate pairs) will now be 
  safely skipped instead of crashing the pipeline with a 500 error (#238).
- **Wizard gestures stranded by their own save — the eraser that kept
  painting and the Grundlinie that blocked the Weg.** Handing the preview
  over only once the commit lands (above) clears the gesture by identity,
  but nothing ended the POINTER's turn at pen-up: every pointer-move during
  the ~round trip replaced that same state with a new object, so the identity
  clear found a stranger and skipped. The gesture then lived forever — the
  red Ausschluss draft kept growing on plain hover moves and only vanished on
  the next press, and a leaked Grundlinie/Mittellinie drag survived the step
  change and swallowed every pointer sample on the Weg step (`if (calibDrag)`
  returns ahead of the trace branch), so the ductus could not be drawn at all
  and the stale value was committed on the next click. `WizardCanvas` now
  separates the two lifetimes explicitly (`gestureUtils.ts`): a pointer
  **grip** claimed at pen-down and released at the top of pointer-up, before
  the commit is awaited — so the preview still waits for its write while no
  sample can rewrite it. The grip also makes one pointer own the canvas (a
  palm resting beside the S-Pen no longer hijacks a stroke, and only the
  owning pointer's release commits), adds a `buttons === 0` backstop that
  finishes a gesture whose pointer-up never arrived, and a step change is now
  a hard gesture boundary (#231).
- **Admin writes answered with the state from *before* the write.** Every
  repository `upsert` writes through a Core insert-on-conflict the ORM session
  cannot see, then re-selects the row — and a plain re-select returns the
  instance already in the session's identity map, unrefreshed. Since the
  handlers load the row first (the bbox PUT's coalesce lookup, the `/trace`
  identity guard), every response carried the pre-write values. The setup
  wizard builds each next edit on the last response, so it re-sent a
  one-edit-old bbox: guide drags snapped back to their old position before
  jumping forward a round trip later, and every second eraser/ink stroke was
  silently dropped — erased neighbour ink reappeared as the crop "jumped back
  and forth". The three upserts (bbox, template, glyph pair) now re-select with
  `populate_existing` (#230).
- **Wizard gestures no longer snap back for the duration of their save.** The
  in-flight drag/stroke preview (Grundlinie, Mittellinie, Schräglage, donor
  cell, eraser and ink brush) was cleared *before* the PUT resolved, so the
  guide line or stroke rendered from the still-unsaved bbox for one round trip.
  The preview now hands over to the stored value only once the commit lands,
  cleared by gesture identity so a gesture started during the save survives (#230).

## [0.16.0] — 2026-07-20 — Writing-system redesign: one form per glyph + pair overrides

### Added

- **Admin pair matrix (`/admin/paare`, redesign R1).** Every two-letter
  combination of a chosen letter (capitals only on the left), composed
  server-side via the cacheable `/write/word` and rendered lazily per
  IntersectionObserver — an unnatural join is visible directly instead of
  hiding inside a longer word (#213).
- **Word-specimen comparison on `/admin/vergleich` (redesign R1b, stage 1).**
  The page now has tabs — Buchstaben (the existing per-letter view) plus
  Wörter/Verbindungen/Andere Hand: every connected-writing specimen from the
  source's `words.json` sidecar next to the same word written by the engine,
  side-by-side or with the engine ink overlaid on the specimen pixels,
  registered exactly over the sidecar lineature (baseline/midband → scale);
  unauthored letters surface as `missing` chips, the other-hand plate
  (Abb. 22) is labeled as view-only context (#213).
- **Public word-sample reads.** New `word_samples` router:
  `GET /sources/{id}/word-samples` (metadata with crop-local lineature) and
  `GET /sources/{id}/word-samples/{sample_id}/crop` (grayscale PNG, exclude
  rects painted paper-white), backed by `core/chart.py::load_word_samples` +
  `word_sample_crop_to_png_bytes` over the committed sidecar — public like
  the bbox crops (`<img>` cannot send the admin header), cached, covered by
  a new HTTP test suite (#213).
- **Writing-system redesign proposal (`docs/proposals/schreibsystem-redesign.md`).**
  Records the accepted direction from the 2026-07-17 review: one authored
  form per glyph with the position triplication removed (R2), an admin
  pair-matrix view over `/write/word` (R1), sparse *harvested* pair
  overrides with capital-joins first as the concrete form of proposal B
  (R3), placement-residual + O3 re-evaluation (R4), and a new measured
  slant finding — the specimen hand's d-ascender loop leans ~4–5° right
  of the upright chart cell while medians match (R5). Cross-referenced
  from `docs/index.md` and `planaenderungen.md` (proposals B and D) (#212).

### Changed

- **Straight-fit flank coupling for sawtooth letter pairs (the "ne" kink).**
  Between two mid-band diagonals whose entry foot sits at/below the previous
  exit (n→e and friends), no spacing can make the generated connector
  collinear — the taut cubic ran visibly flatter than both ink flanks (n→e
  chord −7° between 41°/39° tangents on the golden payloads), the kink the
  connected-writing review kept flagging. `core/compose.py` now solves the
  PAIR DISTANCE together with the coupling point, in two stages. Fusion
  (`_fused_flank_placement`): the join continues the stroke direction
  itself — the pair is pushed together until the line through the exit at
  the FULL mean ink tangent meets the rising lead-in flank, the connector
  degenerates to a short collinear piece and the stub below the coupling
  point is absorbed by the join (the O2 trim mechanism, silhouette
  included); since fusing stroke ends overlap in x by design, legitimacy is
  judged by a new height-aware per-y-bin clearance guard
  (`_fused_clearance_ok`) instead of the column ink floor. Fallback
  (`_flank_couple_steepest`): a rejected fusion places at the stub-relaxed
  column floor and couples the steepest reachable straight line instead of
  dipping below both flanks; connectors whose crossing already lies inside
  the couple-able window (a→n, g→e) degenerate to the exact straight middle
  piece at unchanged placement. On the golden payloads n→e goes from a −7°
  dipping cubic to a 39.9° straight between 41.2°/40.9° flanks — seam kinks
  −1.3°/+1.0°, one continuous diagonal. Guarded to the sawtooth class: both
  tangents inside `ALIGN_TAN_DEG`, coupling below `ALIGN_MAX_ENTRY_Y`, entry
  drop bounded by `FLANK_COUPLE_MAX_DROP` so the nested-fall letters (t's
  bar, f's flag) keep their bench-confirmed authentic S-join. Golden fixture
  deliberately re-pinned; the wordbench headline still needs a re-measure in
  a DB-connected session (qualitaetsmetrik.md §6) (#221).
- **Harvest importer for glyph-pair overrides (redesign R3 Erstbefüllung).**
  `tools/pairlab/harvest.py` dissects every adjacent joined pair in the frozen
  Abb.-20 pair fixtures (independent rigid fits + M4 ductus traces) and derives
  the `PairGeometry` the composer replays verbatim: placement offset from the
  rigid fits, connector centerline from the specimen's own joining stroke,
  baseline-locked so the stored path meets the composed entry
  (`connector[-1] == offset`). One best occurrence per pair with QC (fit
  residuals, gap ink, harvested vs generated chamfer); `--apply` PUTs
  unapproved `harvested` drafts through the admin API's validation and
  `--approve left:right` flags measured winners in the same upsert. The word
  bench gains `--overrides <harvest.json>` — an override run is its own
  measurement, never the headline; with only the four capital pairs B:i, I:n,
  D:u, O:f overridden, `pair_loss` falls 0.1918 → 0.1864 on the frozen
  fixtures (#220).
- **Slant report column in the word bench (redesign R5, stage 1).**
  `tools/wordbench/slant.py` implements the shear-search estimator from the
  redesign findings (−30°…+30° in 0.25° steps, maximum sum of squared column
  profile; 90° = upright, < 90 = right-leaning). Every scored row reports
  `slant <specimen>/<composed>` plus per-block medians; report-only —
  headlines and per-word losses verified byte-identical. On the frozen
  references it reproduces the d-loop finding: das 86.2°, der 87.2°,
  die 88.0° against a rigid ~90° engine (#220).
- **Composer placement: nested-fall class rule (redesign R4).** With the
  global advance bias gone, the pairlab residuals are class-shaped: rising
  mid-band exits whose neighbour enters below them (t's bar, f's flag, c's
  hook — no sawtooth pass-through possible) composed up to 0.34 xh too wide
  because their far-right ink pinned the clearance floor. On the plates the
  next letter nests under that ink: the ink floor now relaxes to
  `ALIGN_MIN_CLEARANCE` for exactly this class. Words bench 0.1185 → 0.1178,
  pairs unchanged. Re-evaluated and again rejected in the same loop: the
  ligature-remnant tuck and the O3 A-side d-stub trim — the latter with a
  sharpened diagnosis (the trimmed stub retraces the loop's crossing stretch,
  which carries real specimen ink; both headlines regress) (#220).
- **Bound d leans its ascender loop like the school hand (redesign R5,
  stage 2).** The measured d-Oberlängen-Schleife leans 4–5° right in
  connected writing while the chart cell stands upright. A bound d in a
  joined run of ≥ 3 letters now shears its above-midband part 4.5° right at
  render time — centerlines, silhouette rings and every downstream
  measurement consistently; the stored template stays the chart measurement,
  a solitary d and the isolated two-letter drills (measured upright) render
  chart-true. Bench-neutral within ruler noise; decided by the slant
  measurement and the das/der overlays. Extending the class to b/h/k was
  checked and not adopted (no measured lean). The compose golden fixture is
  deliberately re-pinned for this intentional output change (#220).
- **Pair cards link into the pair editor with the specimen as underlay.**
  Closing the redesign's R1b→R3 circle: every letter-pair card in the
  `/admin/vergleich` Verbindungen tab gets an "Im Paar-Editor öffnen" action
  that opens the pair editor for exactly that join, with the Abb.-20 specimen
  crop rendered as a semi-transparent, lineature-registered underlay in the
  drawing scene (baseline on y = 0, scale from the sidecar lineature; a
  "Vorlage unterlegen" toggle hides it) — the connector is drawn over the
  real pen's path instead of from memory. Saving an override invalidates
  that card's cached score; pairs that don't shape to exactly two slots
  offer no link. The shared `pairKeysOf` helper moved to its own module (#219).
- **Specimen scores in the admin word comparison (redesign R1b, stage 2).**
  New admin-gated endpoint `GET /sources/{id}/word-samples/{sample_id}/score`:
  it runs the frozen wordbench ruler on the same composition `/write/word`
  serves (shared `compose_word_payload`, approved pair overrides included)
  and returns loss/components plus per-letter/per-join segment attribution
  from compose provenance; a specimen with a missing template scores
  `failed`/1.0 (the bench crash rule). The `/admin/vergleich` word and pair
  tabs gain a "Scores berechnen & sortieren" action that fetches each card's
  score sequentially, shows a colour-coded loss chip (tooltip: the three
  worst segments) and sorts worst-first; the other-hand tab is deliberately
  never scored. To serve the metric from the API image (which ships no
  `tools/`), the ruler moved to `core/word_metric.py` — together with the
  exporter's specimen-reference pipeline and a per-sample skeleton cache —
  while `tools/wordbench/metric.py` remains as a re-export shim, so the
  bench's frozen import path and behaviour are unchanged (#217).
- **Pair editor + override badges (redesign R3, stage 2).** Clicking a cell
  in `/admin/paare` opens the new `PairEditorDialog`: both letters rendered
  at an adjustable coupling offset (right entry relative to left exit), the
  connector drawn directly with the pointer/stylus, an approval checkbox and
  a cache-busted live `/write/word` preview. Freehand saves are stored as
  `authored`; approving an untouched harvested row keeps its provenance and
  specimen citation. Matrix cells show green (approved) / orange (draft)
  override badges; ligature-folding cells (ch, ck, …) have no join and stay
  non-clickable. New client endpoints for `/pairs` CRUD (#216).
- **Glyph-pair override layer (redesign R3, stage 1).** New `glyph_pairs`
  table (migration `0018`): sparse per-pair overrides over the §4 join
  generator, carrying a connector centerline + placement offset relative to
  the left glyph's exit, with `provenance` (harvested/authored), a specimen
  reference and an `approved` gate. `core/compose.py` renders an approved
  override verbatim for exactly its adjacent pair (left-to-right precedence);
  with no override the generator path stays byte-identical (golden-pinned).
  `GET /sources/{id}/write/word` fetches the approved rows in one query;
  new public reads + admin-gated writes under `/sources/{id}/pairs/…` with
  registry-key and geometry validation. The harvest importer and the pair
  editor follow as the next slices (#215).
- **Position removal (redesign R2).** One authored form per glyph:
  glyph_keys lose their `-initial/-medial/-final` suffix (`a-medial` → `a`;
  the s-allographs untangle to `longs` — historically `s-medial` — and `s`),
  the admin fan-out/split machinery is gone, `templates.position` and
  `bboxes.split` are dropped and the identity constraint becomes
  `(style_id, glyph, variant)` (migration `0017`, which collapses sibling
  rows — a genuinely differing sibling survives as an extra `variant`, bbox
  locks are OR-merged). The word position stays per-slot render context in
  `core/shaping.py`/`shaping.ts`. Render output is unchanged: the compose
  golden fixture stays byte-identical in geometry (only key names moved).
  `architektur.md` §3 updated in the same change (#214).

## [0.15.0] — 2026-07-17 — Full-repo audit: hardening, tests, deploy gating

### Added

- **"Einen alten Brief entziffern" section on /schriftkunde.** A method-only
  five-step decipherment guide (anchors first, stock formulas, chart
  side-by-side, the classic f/ſ–n/u–e/n traps, skip-and-return) with a
  pointer to the Schreibtafel — the practical how-to the page's own intro
  audience was missing (#211).
- **Quiz provenance caption.** The quiz setup now names its source like the
  Tafel and Federprobe do ("Nachgebildet aus der gemeinfreien
  Sütterlin-Ausgangsschrift von 1922.") (#211).
- **Structured data + meta polish.** Static `WebSite`/`Person` JSON-LD in
  `index.html`, a `twitter:image:alt`, and `<lastmod>` on every sitemap entry (#211).
- **`docs/reference/werkzeuge.md`.** Human-facing entry point for
  glyphlab/wordlab/pairlab (exact CLI, `--live` read-only pulls, `temp/`
  output) with pointers to the bench and quizgen docs; indexed in
  `docs/index.md` (#211).
- **Admin `useInView` hook.** `/admin/vergleich` gates each card's heavy
  diagnostic fetch behind an IntersectionObserver and lazy-loads crop images
  instead of firing ~30 JSON requests on mount (#211).
- **HTTP tests for the admin compute endpoints + the untested public reads.**
  New `tests/test_api_compute_endpoints.py` (15 tests): `/trace-preview`
  (pressure raw/refined + the constant-style compute-once branch, dry-run
  proof), the full `/resample` 409/404/409/423 ladder incl. the legacy
  no-raw_path row, `/diagnostic` 404s + payload, `/quality` 409 without
  pixel meta + a real stored/candidate score, `/fit` 404, both chart image
  endpoints (PNG magic + cache headers), the single-glyph `/write` read,
  `/write/word` input bounds + the ligature-decompose fallback over HTTP,
  the new bbox geometry 422s, and the styles/sources/hands get-by-id 404s.
  `api/routers` coverage: templates 41→57 %, chart 47→84 %, write 61→67 % (#208).
- **Pooled nib/pen memoisation unit tests.** `tests/test_rendering_pool.py`
  pins the TTL cache the admin-trace→public-render coherence hangs on
  (hit, expiry, explicit invalidation, no-scan for constant styles) with a
  fake repository and a frozen clock — `api/rendering.py` 68→90 % (#208).
- **Guard against silent lab-test skip rot.** The glyphlab/wordlab/pairlab
  suites skip in CI on gitignored fixtures by design, so a renamed export
  dir would disable them forever without anyone noticing;
  `tests/test_lab_fixture_wiring.py` pins the consumers' fixture dirs to
  the exporters' output dirs and the shared manifest name (#208).
- **Vitest suite for the glyph lock/split helpers.** `domain/glyphs.test.ts`
  (10 tests) pins `siblingKeys` (incl. the s/ſ allograph overrides),
  `isLetterSplit`'s `.some` contract and `quizKeysFromLocked` (lock-as-one
  collapse, canonical-preferring representative, split units, punctuation
  exclusion, allograph separation) (#208).
- **Own-code deprecations now fail the test suite.** The deprecated
  `HTTP_422_UNPROCESSABLE_ENTITY` starlette constant (9 accumulated
  warnings) is renamed to `HTTP_422_UNPROCESSABLE_CONTENT` across the
  routers, and `filterwarnings` turns DeprecationWarnings raised from
  `api`/`core`/`tools` code into errors — third-party warnings stay
  warnings (#208).
- **`/verify-migrations` skill + a hardened CI migrations job.** The CI job now
  runs the full sequence — `alembic upgrade head`, `alembic check`
  (model↔migration autogenerate drift) and a `downgrade -1`/`upgrade head`
  roundtrip — against its throwaway Postgres 16; the new skill runs the exact
  same sequence locally (Docker or the container's unprivileged Postgres), so
  the shared Cloud SQL DB never sees an untested revision. This closes the
  Alembic entry in CLAUDE.md's "known gaps without a loop" (#204).
- **Post-deploy prod smoke.** `api/cloudbuild.yaml` ends with a smoke step
  against the freshly deployed revision: `/health`, `/styles` non-empty,
  `/write/word?text=lesen` returns items, and an uncredentialed write answers
  401 (fail-closed gate proven live) — a bad image that still answers /health
  can no longer ship silently (#204).
- **Frontend coverage reporting.** `npm run test -- --coverage`
  (`@vitest/coverage-v8`) uploads to Codecov under a new `frontend` flag
  (informational patch status to start); `app/` is no longer ignored in
  `codecov.yml`, so SPA regressions become visible to the patch gate (#204).
- **`REGEN_SHAPING=1` regen path for the shaping-twin fixture.** Mirrors the
  compose-golden pattern: a legitimate shaping change regenerates
  `tests/fixtures/shaping_cases.json` from the Python source of truth instead
  of hand-editing JSON that two suites assert (#204).
- **Pre-commit config.** `ruff-check` + `ruff-format` hooks (same versions CI
  pins), so format-only red CI runs stop happening; ESLint stays CI-only (#204).
- **`docs/reference/write-api.md`.** The shipped public render endpoints
  (`/write/glyphs` + `/write/word`) graduate from the proposal into a proper
  reference doc (pipeline, wire format, cache semantics, render-cache
  consumption), indexed in `docs/index.md` (#204).

### Changed

- **CORS is now environment-scoped.** Production allows only the
  `kurrentschrift.ink` origins; the localhost/LAN developer conveniences no
  longer apply to prod (where `allow_credentials` rides the CF Access
  cookie). An env override remains available (#211).
- **Template writes commit before invalidating the pooled-nib cache**, so a
  concurrent public read can no longer repopulate the 600 s TTL cache from
  pre-write state (#211).
- **Ligatures require both characters lowercase** in the shaping twins
  (Python + TS): `sT` / `McHale` no longer swallow capitals into
  `longst`/`ch` ligatures; pinned by new shared fixture cases (#211).
- **Wizard stroke capture stores relative timestamps.** Points now carry
  `performance.now() - traceEpoch` instead of a `t=0` first point followed
  by raw epoch values — saved traces become usable for the post-MVP
  velocity/style analysis (#211).
- **Quiz play/results panels use semantic headings and the type ladder.**
  Section titles are real `h2`/`h3`s in ladder variants (Playfair-600 rule);
  ad-hoc pixel sizes are mapped to the nearest rung, deliberate display
  figures are marked as such (#211).
- **Public copy audit fixes.** The Gleichzugfeder paragraph no longer calls
  the *pen* a school script; the 1915 timeline entry drops the four-year
  hedge; the Schriftkunde lead anakoluth is split; the Tafel intro says
  "Schreibvorlagen" instead of claiming "die drei Ausgangsschriften"; the
  hero caption is honest about being type, not the engine; the quiz SEO line
  no longer overclaims; the Federprobe page finally carries its own name as
  the h1; "kuratiert" jargon is replaced; the worksheet uses the DIN/Süß
  terms (Ober-/Mittel-/Unterlänge, "Mittellänge (Schreibhöhe)") instead of
  Band/x-Höhe (#211).
- **Impressum wording made defensible.** EU data-centre claim now names
  Google/Cloudflare as US providers certified under the EU-US Data Privacy
  Framework; the rights paragraph is reconciled with the 30-day server logs;
  date bumped to July 2026 (#211).
- **Quiz gloss corrections.** "Groschen" (era-scoped: 10-Pfennig piece only
  in the Kaiserreich) and "Witwe" (precise definition) fixed in the
  generator, the regenerated word bank, the bundled fallback bank, and
  in place via migration `0016_quiz_gloss_fixes` (#211).
- **The quiz is named "Lese-Quiz" in the UI too.** The six "Buchstaben-Quiz"
  strings (page title, hub/landing/Schriftkunde cards, SEO title) and the
  letters-only SEO/landing descriptions now match the shipped scope
  (letters + whole words), consistent with the docs rename below (#211).
- **Docs sync.** copilot-instructions' schema section now states both
  template unique constraints (the `(style_id, glyph_key, variant)` one
  shipped in 0015) instead of calling `glyph_key` UI-only;
  `write-api.md` documents the single-glyph read; the letter quiz is renamed
  to the shipped reading quiz (letters + words) across README/docs/guides;
  the two agent guides agree on read-first and language rules; implemented
  proposals are annotated in `docs/index.md`; README explains the
  Sütterlin-first validation order and lists `tools/`/`tests/` (#211).
- **Cloud Run request timeout lowered to 60 s** (from 600) — nothing
  legitimate runs ten minutes (#211).
- **Deploys go no-traffic → smoke → promote.** `api/cloudbuild.yaml` used to
  route 100 % of traffic and only then smoke — a bad revision served users
  until the build went red. The deploy now carries `--no-traffic` +
  `--tag=candidate` + a deterministic `--revision-suffix`, the smoke suite
  probes the candidate's tag URL (and asserts the tag still points at this
  build's revision), and a final `update-traffic --to-revisions` step promotes
  exactly the smoked revision — never a concurrent build's unsmoked one (#210).
- **The Tafel boots from the slim bbox read.** `BboxStatusOut` gains the six
  layout scalars (`x0/x1/y0/y1/baseline_y` + flags) the sheet layout needs,
  and `useGrundtafeln` switches from the full `BboxOut` list — the same
  multi-MB mask/ink/patch JSONB payload the quiz was weaned off in the last
  audit round — to `GET /bboxes/status`. The three chart scans (~1.4 MB of
  JPEG, two below the fold) now load lazily like the other public images (#210).
- **One version source for the API.** `api/main.py` read `0.2.0` while
  pyproject said `0.1.0` and the last release was 0.13.0; `/docs` now reads
  `project.version` from the shipped `pyproject.toml` (bumped to 0.13.0), and
  the release note covers the bump (#210).
- **pre-commit runs ruff through uv.** The mirror-based hooks pinned their own
  `rev` that Dependabot never bumps — pre-commit-green/CI-red was weeks away;
  the hooks are now `repo: local` `uv run --extra dev ruff …`, so uv.lock is
  the single ruff version source (#210).
- **Palette rgba literals replaced with `alpha(token, …)`.** The quiz panels
  and the Tafel sheet baked `paper.viridian`/`pigment.vermilion`/`paper.line`
  into rgba strings a palette retune would silently miss — `PublicHeader`'s
  bar background had in fact already drifted from a pre-retune `paper.bg`
  (rgb 231,221,193 vs the token's 231,218,191); all derive from the tokens now (#210).
- **Docs drift pass from the audit.** `animation-rendering.md` §1 now
  describes the SHIPPED engine — WAAPI via `useStrokeReveal`/`el.animate`
  with two-thirds-law keyframes and isochrony from `lib/strokeTiming`, not
  the "CSS keyframes, constant speed" it claimed — and its §3 sketch uses the
  real `width_resolver == "constant"` property and the `/write` payload path;
  the `/open-pr` skill learns CI's third job (migrations) and the
  `/verify-migrations` precondition; `CITATION.cff` catches up to release
  0.13.0/2026-07-09 and the CHANGELOG header makes the bump part of every
  release; `quiz-wortbank.md` states the real 75/25 modern/historic ratio
  (was 60/40); `docs/index.md` names the full library tuple
  `(style, glyph, position, variant)` and a current status line;
  `frontend-stack.md`'s route map stops claiming a live-written hero;
  `design-system.md`'s colour table gains the shipped `paper.viridianText`
  token + its usage rule; `planaenderungen.md` Vorschlag D gets a status
  note (core/shaping.py is the shipped precursor; the `glyphs` table is
  `templates` since 0004); `[Unreleased]` regrouped to one heading per
  category (#209).
- **CI frontend job on Node 22** (20 reached EOL 2026-04-30); `app` engines
  field now requires `>=22` (#204).
- **Docs and agent-surface refresh from the audit.** `.claude/commands/prime.md`
  rewritten from the current repo layout (it described the pre-library-schema
  world: `glyphs.py` router, `constants.ts`, `state.tsx`); `verify-api` skill
  aligned with reality (admin-gated `/fit`+`/quality`, four seeded sources,
  `/write/*` + `/quiz-words` + `/bboxes/status` in the sweep); `verify-core`
  drops stale test counts; `verify-frontend` drops the obsolete favicon-404
  gotcha and describes the render-cache quiz boot; `write-docs` matches the
  real `docs/index.md` structure (notes/ IS indexed, `schriftkunde/` exists);
  CLAUDE.md corrections (hero is font-first with an open engine seam,
  koch-1928 is a live seeded source, migration 0008 listed, known-gaps
  updated) mirrored to `.github/copilot-instructions.md` (CI = three jobs);
  `naming-und-setup.md` §1 reflects the Sütterlin pivot; `docs/index.md`
  prose sections list style-guide/design-system/federmodelle/qualitaetsmetrik;
  `frontend-stack.md` names `HeroWritten` and clarifies "keine eigene
  Komponenten-Bibliothek"; `animation-rendering.md` §1 describes the
  render-cache data path; `contributing.md` names the full live feature set;
  `sprachregelung.md` documents the EN-proposals exception (#204).
- **Public copy pass from the content audit.** /schriftkunde's intro no longer
  switches to Sie-form on an otherwise du-form site; German closing quotes are
  typographic („…“) everywhere; the hub/SEO texts stop promising trace-along
  words the worksheet generator doesn't produce and stop overclaiming the
  Tafel ("jeder Buchstabe, wie ihn die Feder schreibt" → only the Sütterlin is
  engine-written); the landing quiz card stops calling the Sütterlin-only quiz
  "Kurrent-Buchstaben" (and fixes "weist" → "zeigt"); quiz feedback "Super
  Übereinstimmung" → "Richtig gelesen."; quiz/tafel availability notes use the
  same wording (freigegeben instead of admin-jargon "kalibriert und gesperrt");
  the worksheet tool is consistently named "Übungsblatt" and the presets
  "Ausgangsschrift"; fact fixes against docs/schriftkunde: Sütterlin school
  introduction 1915 (Prussia) / ~1930 elsewhere instead of "1920er Jahre" and
  "Schulschrift von 1911", the Swiss phase-out 1890–1930 instead of "um 1900",
  the ß note now attributes the ſ+s reading to the Antiqua tradition, the
  1915/1918 timeline entry carries the divergent-sources caveat, and Kurrent is
  "die alte Alltagsschrift, ohne einheitliche Norm" instead of "die ältere
  Norm"; grammar fixes ("Das Schreiben lernte man …", "niederschrieben");
  the static `<title>`/description in `index.html` now match the SEO catalogue
  (full home title for no-JS crawlers, description trimmed to ~155 chars) (#202).
- **`/fit` and `/quality` are admin-gated; the crop endpoint leaves the event
  loop.** Both diagnostics cost seconds of pure CPU per call and back
  admin-only workflows, so they now require the admin credential like the
  writes (the SPA already sends it on every request); `GET /crop` runs its
  chart decode + binarisation in the threadpool like the other CPU-bound
  endpoints instead of freezing concurrent public requests (#201).
- **Admin locale namespaces left the public bundle.** The `admin`/`wizard`
  message catalogs moved from the shared locales barrel into a new
  `@/locales/admin` superset barrel imported only by admin code — ~24 kB of
  admin-only German strings no longer ship to every visitor (locales chunk
  51.7 → 45.5 kB gzip) (#201).
- **Boot states keep the navigation, and the cold-start copy speaks German,
  not ops.** The quiz and Tafel cold-start/loading/error states render inside
  the public layout (header + footer stay usable through the ~47 s worst
  case), and the boot message now says the server is waking up instead of
  "Cold Start" (#201).
- **Accessibility polish on the public pages.** The quiz verdict line is an
  `aria-live` region and focus moves to "Weiter" after a wrong answer (the
  disabled answer buttons used to drop focus on `<body>`); landing cards and
  header nav links gained visible `:focus-visible` outlines; the Federprobe
  disclaimer switched from the too-light `sepiaFaint` to readable `sepia`; the
  404 page sets its own title (#201).
- **Portable JSON column type.** Model columns now declare
  `JSON().with_variant(JSONB, "postgresql")` — identical behaviour on
  Postgres, creatable on SQLite for the new API test harness; migrations keep
  their own explicit JSONB types (#201).
- **Docs refreshed to current reality.** The agent guides
  (`copilot-instructions`, `CLAUDE.md`) now describe the live two-service
  Cloud Run deployment, the CI-gated Vitest suite and the full UI inventory
  (`inkReveal`, `InfoHint`, `tafel/`, `impressum/`, `/admin/vergleich`);
  `frontend-stack.md` §2/§7 carry the real route map (three areas, hubs,
  `/federprobe`, `/tafel`) with planned P1+ routes split out; the README's
  "what you can use today" covers Schriftkunde, Tafel and Federprobe;
  `style-guide.md` §3 states the 19/17/14 px type floor;
  `sprachregelung.md` documents the English `contributing.md` exception;
  `mvp-roadmap`/`architektur` §16/`qualitaetsmetrik`/`docs/index` status
  lines corrected (#201).
- **Deduped shared geometry/payload helpers and decomposed the oversized `core/`
  functions (no behaviour change).** The two canonical derivations now share one
  `_assemble_canonical_payload` (+ `_serialize_raw_path`) in `core/pipeline.py`
  instead of ~45 near-verbatim lines each — the pixel→template normalisation,
  entry/exit tangents, raw-path pen-lift serialization and the wire dict live
  once; the per-script differences (`method`, the Sütterlin `nib_radius_px`/
  `smooth`/`vertical` keys and the snap/refine notes) ride in one `method` string
  plus an `extra_trace_meta` dict. `bilinear` moved from `core/fit.py` to
  `core/geometry.py`, so `core/quality.py` and `core/quality_suetterlin.py` sample
  the shared field without importing the heavy `fit` module; `suetterlin`'s
  `_unit_tangents` now reuses `geometry.unit_tangents` and `compose`'s `_median`
  reuses `statistics.median`. The multi-closure giants are stage-extracted into
  named module-level helpers: `compose_word`'s pen/Endstrich/connector geometry
  became `_apply_pen`/`_endstrike_centerline`/`_connector_centerline`, and
  `fit_template_to_instance`'s objective/energy closures became an `_InstanceFit`
  dataclass mirroring the existing `_RefineRound` idiom. The compose golden fixture
  stays byte-identical and the full core suite is unchanged (#200).
- **Unified the "as written" ink-reveal across the three surfaces into a shared
  primitive.** `WrittenGlyph`, `WrittenWord` and `WrittenSheet` each
  reimplemented the identical SVG reveal technique (y-negated centerline paths,
  the `feTurbulence`/`feDisplacementMap` ink-bleed filter, the swept
  `stroke-dashoffset` mask, the iron-gall settle, the faint baseline/midband
  guides, the replay button). That lives once now in
  `app/src/components/inkReveal` (`InkBleedFilter` · `RevealMask` · `InkGuides` ·
  `ReplayButton` · `inkGroupSx` settle helper); the y-negating polyline path
  moved to `lib/svg.ts` (`polylineToPathD`, replacing the three per-file
  `pathD`/`lineD` copies); and the timing magic numbers moved to
  `lib/strokeTiming.ts` as named, justified defaults plus one shared
  `sequenceReveal` cursor walk — reconciling the drifted pen-lift pause (was
  110/130/150 ms across siblings → one `PEN_PAUSE_MS = 130`). The three surfaces
  are now thin consumers. No SVG/filter/timing behaviour change beyond that pause
  reconciliation (#199).
- **Folded `WrittenWord`'s private `/write/word` cache into `renderCache.ts`.**
  The composed-word FIFO cache lived in a second module-level `Map` inside
  `WrittenWord` with its own key scheme, undermining the "ONE shared render
  cache" invariant. It is now `fetchRenderWord` alongside the glyph cache
  (same key helper, same cold-start retry, same evict-on-error) — no private
  render cache remains outside `renderCache.ts` (#199).
- **Trimmed `app/src/domain/shaping.ts` to the quiz-gating subset.** With word
  composition living server-side (`core/compose.py`), the TS shaper only needs the
  `text → glyph_keys` mapping the quiz word-bank gating consumes (`shapeText` +
  `glyphKeysOf`). Dropped the now-dead exports `decomposeLigatureSlot` and
  `stripFugen`, and made `shapeWord`/`FUGE` module-private; the header note now
  states the reduced scope and points at the shared fixture that keeps the mapping
  in sync with `core/shaping.py`. No runtime behaviour change (the quiz imports are
  untouched) (#198).
- **API helper consolidation (no behaviour change).** Collapsed copy-pasted `api/`
  boilerplate onto single sources of truth: `resolve_render_context(source, db)` in
  `api/rendering.py` now resolves the style + source-pooled nib/pen for every write and
  template render path, so the "constant nib if constant else None" branch lives in one
  place; `Bbox.to_pipeline_dict()` is the ONE crop-affecting serializer consumed by the
  crop preview, the trace/resample/diagnostic derivation and the bbox read response (a
  new crop-affecting field can no longer be added to one and dropped from the others);
  `put_bbox` loads the stored row once and coalesces the optional fields via one
  `_coalesce` helper; `CACHE_CONTROL` moved to a shared `api/http.py`; the `n_anchors`
  bound is one `NAnchors` annotated type and `QuizWordOut.era` is a
  `Literal["modern", "historic"]`; `GET /styles` fetches all sources in one query and
  groups in Python (no more per-style N+1, chart `.exists()` memoised); and the router
  `HTTPException`s use named `status.*` constants. Response shapes are unchanged (#197).

### Removed

- **Orphaned design artifacts in `docs/reference/`.** The pre-design-system
  landing mockup `kurrentschrift-landing.html` (Google-Fonts era, referenced
  by nothing) and the duplicate `gl-germancursive.woff2` (the live copy is
  `app/src/assets/fonts/`) are gone (#209).
- **Unused runtime dependencies `cairosvg` and `python-multipart`.** Neither is
  referenced anywhere in the codebase; both (plus cairosvg's native transitive
  chain) leave the Cloud Run image (#201).

### Fixed

- **Cross-source render-cache poisoning.** `WrittenGlyph` seeded admin
  payloads from the runtime-switched active source under the *public*
  source's cache keys, so after a source switch in the admin, `/quiz` and
  `/tafel` could serve the wrong script in the same SPA session. The
  component now takes a `sourceId` prop used for peek/seed/fetch alike,
  threaded from all three admin surfaces (#211).
- **Quiz word bank no longer degrades silently on cold start.** The boot
  read now retries like its siblings instead of falling back to the small
  bundled bank for the whole session after one failed fetch (#211).
- **Out-of-chart bboxes are rejected (422)** instead of storing a box that
  later 500s the public `/crop` with a zero-size crop (#211).
- **DELETE /templates and /bboxes return 404 for nonexistent rows** instead
  of a false 204 on a typo'd glyph key (#211).
- **Error details no longer leak internals.** The public chart 404 hid the
  absolute container path and the style-resolution 500 its referential
  detail; specifics now go to the server log (#211).
- **`/hands` responses carry the shared Cache-Control** like styles/sources (#211).
- **`/fit` query params are bounded**; `require_db`'s 503 distinguishes
  "not configured" from "initialisation failed" (#211).
- **Quiz results word render falls back to plain type on error** instead of
  spinning forever after a cache eviction + failed refetch (#211).
- **`/diagnostic` is admin-gated like its compute siblings.** The 3-column
  diagnostic re-runs the image pipeline (chart decode + binarise +
  skeletonise, ~0.2 s CPU) per request; `/fit` and `/quality` were gated for
  exactly that reason but `/diagnostic` stayed public and uncached on the
  max-instances=1 service. Only admin surfaces consume it — the public
  renderer reads the cached `/write` payloads. The admin-gate HTTP test
  matrix now includes it (#207).
- **Structural uniqueness for `glyph_key`.** Every template read — including
  the public `/write` endpoints — keys on `glyph_key` via
  `scalar_one_or_none()`, so two rows sharing `(style, glyph_key, variant)`
  would turn every read into a 500; the API's 409 backstops are
  read-then-write and bypassable out of band. Migration 0015 adds the unique
  constraint (mirrored in the model), making the backstops UX instead of the
  only defense (#207).
- **Bbox saves reject degenerate rectangles.** `PUT /bboxes/{key}` accepted
  inverted or negative rectangles (`x1 <= x0`, `y1 <= y0`), which stored fine
  and then 500ed the public crop/derivation paths on an empty crop; the
  handler now 422s with a clear message, alongside the existing
  baseline/midband check (#207).
- **Cross-source pen-pool invalidation.** A style can pool from several chart
  sources (Kurrent: loth-1866 + petzendorfer-1889); a trace/resample/delete
  issued through source A that touches a template whose provenance is B left
  B's pooled nib/pen stale for the 10-minute TTL. Template writes now clear
  the whole style's pools (they are tiny), with a unit test pinning it (#207).
- **Cache-Control on the remaining public reads.** `GET /bboxes/status` (the
  quiz boot) and the crop PNGs (quiz prompt fallback; the wizard busts via
  its version param) now carry the shared public cache header; `GET
  /templates` deliberately stays uncached — the admin sidebar reads the same
  list and needs a fresh `has_data` right after a trace, and the code now
  says so (#207).
- **Fact-checked public copy, with the fact sheets updated to match.** A
  research pass with primary sources settled the audit's content findings:
  the Schriftkunde chronology note claimed the Swiss cantons dropped Kurrent
  "um 1900" while the geography section of the same page (correctly, per the
  cited ZB Zürich source) says 1890–1930 — the note now matches. The 1941
  passage attributes the "foreigners can't read it" justification precisely
  (Lammers, Chef der Reichskanzlei, forwarding note of 13 Jan 1941) and the
  fact sheets now name Bormann's party-office circular (3 Jan), Lammers'
  forwarding (13 Jan) and the Reich education ministry's school decree
  (1 Sept) with sources. The Gleichzugfeder blurb no longer claims Sütterlin
  "setzte sich in den 1920er Jahren durch" (Prussia from 1915, most Länder
  only around 1930). The Sütterlin-never-in-Switzerland claim is now backed
  by a direct ZB Zürich quote in the fact sheet, and the Swiss 1890–1930
  range gained an academic reference (Boser/Hofmann 2019) (#206).
- **Quiz gloss for "Gulden": silver, not gold.** The 19th-century South
  German Gulden was a silver coin (only the name derives from the medieval
  gold "guldin"); the generator source, `quiz_words.json` and — via new
  migration 0014 — the already-seeded DB row now read "alte Silbermünze
  (süddeutsche Währung)" (#206).
- **Impressum/llms.txt no longer overclaim synthesis.** "Alle gezeigten
  Schriftzüge sind … kein historisches Original" contradicted the
  Schreibtafel's genuine public-domain scans and the Koch 1928 original on
  /schriftkunde; both texts now distinguish synthesized forms (marked as
  such) from the PD originals shown with provenance. The privacy section's
  "keine personenbezogenen Daten" now carves out the 30-day server logs the
  same page already discloses (IPs are personal data) (#206).
- **Copy polish across the public pages.** Landing no longer claims all
  three scripts are engine-written ("die Sütterlin schreibt hier schon");
  the Federprobe card invites a word *or short sentence* (the input takes
  48 chars); "↻ noch einmal schreiben" matches the other replay labels;
  the worksheet intro gains its missing article; the written-glyph aria
  label says "alte Schreibschrift" instead of naming Kurrent while the
  engine writes Sütterlin; trailing ellipses uniformly get their narrow
  space; the Schwellzug explainer no longer has the *pen* swelling; the
  show-script font is consistently "GL-GermanCursive"; the sources intro
  points readers to the GitHub fact sheets (#206).
- **Straight-quote pairing spans the whole text, not one word.** The shaping
  twins (`core/shaping.py` + `app/src/domain/shaping.ts`) reset the
  low/high quote parity per whitespace-split word, so a multi-word quote —
  `"Guten Tag"` in the Federprobe — rendered two opening „ quotes. The parity
  now threads through `shape_text`/`shapeText`; the shared fixture gained the
  multi-word case and was regenerated via `REGEN_SHAPING=1` (#205).
- **Quiz word prompt no longer spins forever on a failed compose.** The word
  branch of the question card passed no `onError` to `WrittenWord`, so a
  compose request that died mid-cold-start (the render cache's retry budget is
  much shorter than the boot loads') left an infinite `CircularProgress`. The
  prompt now offers the same retry affordance as the Federprobe — a plain-type
  fallback would hand the solution to the learner, so it retries instead; the
  post-answer comparison forms fall back to plain type (#205).
- **Quiz keyboard focus survives a correct answer.** Focus moved to "Weiter"
  only on a wrong pick; on a correct one every answer button disables and focus
  fell to `<body>` — reduced-motion users got a "Weiter" button that never
  received focus, everyone else lost their tab position each auto-advance. The
  advance control now receives focus on every verdict, and after the advance
  focus returns to the answer grid (#205).
- **`quiz_words.created_at` is NOT NULL like every other `created_at`.**
  Migration 0010 forgot `nullable=False` (0004 declares it on all other
  tables) while the model implies NOT NULL — the very first `alembic check`
  run caught the drift; migration 0013 tightens the column (safe: it carries
  `server_default=now()`) (#204).
- **Slim public reads for the heavy list payloads.** New
  `GET /sources/{id}/bboxes/status` returns only the availability flags
  (glyph_key, locked, split) and `TemplateRepository.list_summaries()` feeds
  the template list from a column-select — the admin sidebar and the public
  quiz no longer decode multi-MB of `raw_path`/`anchors`/mask/ink/patch JSONB
  for six scalar fields. The quiz left the pinned AdminProvider entirely: a
  new `useQuizSource` hook boots from source + template summaries + status
  flags (same cold-start retry), so `/quiz` stops downloading the full
  crop-editing bbox payload (#202).
- **jsx-a11y lint gate.** `eslint-plugin-jsx-a11y` (recommended rules) now runs
  in the frontend lint, so the mechanical accessibility slips on the SVG-heavy
  custom surfaces get caught before review (#202).
- **`PaperCardLink` + `PaperCardCta`.** The public "paper card that is a link"
  (hover/focus lift, viridian border, focus ring, CTA underline sweep) that
  LandingView, HubView and the Schriftkunde try-cards each copy-pasted is now
  one shared component — contrast and focus fixes land once (#202).
- **Authorized admin-write and Cloudflare-Access test suites.** New
  `tests/test_api_admin_writes.py` exercises the gated handlers with a CORRECT
  token: bbox PUT/GET roundtrip incl. the coalesce contract (omitted
  `locked`/`n_anchors` preserve stored values), the full `/trace` pipeline
  against the on-disk synthetic chart (persisted template, list `has_data`,
  bbox anchor-count sync), the 423 lock + `force` override, and DELETE
  semantics for bboxes and templates. New `tests/test_api_auth.py` covers the
  JWT branch that actually gates prod: listed email → authorized, unlisted →
  hard 403 (no token fallback), unverifiable JWT → break-glass token path, plus
  unit tests of `_verify_cf_access_jwt` (lowercasing, PyJWTError → None,
  missing email claim, unconfigured). The shared ASGI harness moved from
  `test_api_http.py` into `tests/api_harness.py` + a conftest `api` fixture so
  all three API suites reuse it (#202).
- **HTTP-level API test suite + an Alembic migration check in CI.** New
  `tests/test_api_http.py` runs the FastAPI app under pytest against an
  in-memory aiosqlite session (dependency-overridden `get_db`, no
  Postgres/network): the admin gate (401 on missing/wrong token, fail-closed
  503 when unconfigured) is asserted for every write endpoint incl. the newly
  gated `/fit` + `/quality`, plus Cache-Control on the public reads and
  `/write/glyphs` + `/write/word` end-to-end with synthetically seeded
  templates. A new `migrations` CI job runs `alembic upgrade head` (schema +
  seeds) against a throwaway Postgres 16 service on every PR, so a broken
  revision can no longer reach the shared Cloud SQL instance. Vitest gains
  `renderCache.test.ts` (request batching, in-flight dedupe, cache hits,
  missing-as-null, error eviction, cold-start retry) (#201).
- **Brand icons + social preview image.** `favicon.ico` (multi-size),
  `apple-touch-icon.png` and a 1200×630 `og.png` — the viridian Kurrent K on
  the paper gradient, rendered from the bundled GLKurrent face — wired into
  `index.html` with a `summary_large_image` twitter card; link previews and
  browser tabs stop being generic (#201).
- **Shareable Federprobe.** The typed text syncs to a `?text=` URL parameter
  (debounced, history-friendly) with a "Link kopieren" button and a character
  counter on the input — the page's output is now deep-linkable (#201).
- **"Jetzt ausprobieren" cross-links on `/schriftkunde`.** The primer closes
  with hub-style cards into the quiz, the Schreibtafel and the Federprobe
  instead of dead-ending after the chronology (#201).
- **Chart image LRU cache + Cache-Control on stable reads.** Decoded chart
  grayscale arrays are cached per resolved path (read-only, max 4 entries), so
  repeated crops/diagnostics/fits stop re-decoding the same immutable PD scan;
  `/styles` and `/sources` responses now carry the shared cache policy and the
  chart image caches for a day (#201).
- **Direct unit tests for the pure-math core modules + a mechanical shaping twin
  guard.** New `tests/test_geometry.py` and `tests/test_widths.py` pin the
  deterministic numeric helpers in `core/geometry.py` (tangents, arc length,
  curvature, straightness residual, TLS line fit, vertical-run/crossing/retrace
  detectors) and `core/widths.py` (the `BroadNib` law + vectors, per-stroke
  tangents, every `resolve_half_widths` branch) with known inputs/outputs, so the
  upcoming core-dedup refactor has a behavioural net; `_locally_straight_mask`
  gains direct coverage in `tests/test_quality_components.py`. The
  `core/shaping.py` ↔ `app/src/domain/shaping.ts` twin is now enforced by a shared
  fixture (`tests/fixtures/shaping_cases.json`, generated from the Python source of
  truth) asserted by both `tests/test_tri_script.py` and a new Vitest test
  (`app/src/domain/shaping.test.ts`) — mutating one shaping without the other fails
  CI. Wires a `test` script + `vitest` into `app/` and a Vitest step into the
  frontend CI job (build-only before) (#198).
- **WCAG AA contrast for viridian text and the quiz answered state.** New
  `paper.viridianText` (#2e6152 — derived for contrast, not a period hex;
  5.15:1 on the paper ground vs 3.28:1 for the accent #40826d) is used
  wherever viridian is body-size text: card CTAs, the hub/landing links, the
  quiz score and verdict, the Scribe copy confirmation, Tafel chip/provenance
  links, prose-link hovers. `quiz.resolvedText` darkened to #6e5c42 (5.5:1 on
  the answered button face, was 3.61:1). The accent #40826d stays for large
  display, initials, borders, fills and focus rings (#202).
- **Contiguous heading outline on every public page.** Card titles now carry
  explicit heading components (hub cards `h2` under the page `h1`; landing,
  Schriftkunde and Tafel cards `h3` under their `h2` section headings), and
  MUI's default subtitle→`<h6>` mapping is overridden to `<p>` at the theme
  level — definition-row terms and timeline years no longer appear as phantom
  section headings to screen readers (#202).
- **The nav marks the current area.** PublicHeader links carry
  `aria-current="page"` plus a visible active state (ink colour + full
  viridian underline) for the area whose page is open (#202).
- **`/trace` can no longer cross-link template rows.** The template upsert
  conflicts on `(style, glyph, position, variant)` while reads go by
  `glyph_key`, so a client bug pairing a wrong URL key with a payload identity
  could conflict-update another row and rewrite its `glyph_key` — reads then
  silently 404 on the shared prod DB. `POST /trace` now derives the expected
  key from the shared registry (`core.shaping.expected_glyph_key`, the Python
  twin of `glyphs.ts`; `{base}-{position}` convention as fallback) and rejects
  a mismatch with 422 (#202).
- **DB engine init race closed.** The lazy `asyncio.Lock` getter in
  `core/database/connection.py` was itself check-then-set, so two first
  requests could each mint their own lock, both enter `init_db()`, and the
  loser's engine (and Cloud SQL connector) leaked without `dispose()`. The
  lock is now created at import; the dead `_sync_init_lock` is gone (#202).
- **No more raw English error strings on public pages.** `/quiz` and `/tafel`
  showed `String(e)` (e.g. "TypeError: Failed to fetch") as the BootStatus
  detail under a German title; both now show a fixed German sentence
  (`common.boot.sourceUnreachableDetail`) and log the exception to the console (#202).
- **A late word-compose rejection can no longer evict a fresh cache entry.**
  `fetchRenderWord`'s error eviction now checks entry identity before deleting
  (like the glyph cache): after a FIFO eviction + re-fetch under the same key,
  the old promise's rejection used to delete the new, valid entry (#202).
- **The nav's current-area marker covers the standalone tool routes.** /quiz
  and /tafel light up Lesen, /federprobe lights up Schreiben (they keep their
  stable top-level URLs and are not nested under the hubs); only the exactly
  matching page uses `aria-current="page"`, area membership uses `"true"` (#202).
- **CHANGELOG `[Unreleased]` consolidated to one heading per category.**
  Successive PR insertions had produced duplicate Added/Changed/Fixed headings
  with bullets filed under the wrong category; regrouped per Keep-a-Changelog (#202).
- **The Cloud SQL connector fallback is now truly async.** The
  `INSTANCE_CONNECTION_NAME` path built a *sync* pg8000 engine and handed it to
  `async_sessionmaker(..., class_=AsyncSession)` — the first session would have
  raised `ArgumentError` and `close_db` would have crashed on `await
  engine.dispose()`; it now uses the native async Cloud SQL Connector with an
  asyncpg `async_creator`. A failing lazy `init_db()` in the session dependency
  is also caught and surfaces as the clean 503 instead of an unhandled 500 (#201).
- **Wizard brush commits can no longer overwrite each other.** All bbox writes
  are serialized through one queue and compute their payload from the
  then-current bbox at write time — two quick eraser/ink strokes (S-Pen taps
  faster than the PUT round-trip) used to both build on the same stale state,
  silently dropping the first stroke. Bbox saves also stopped echoing a stale
  `n_anchors` back, which used to revert the server-side sync with the derived
  canonical (`_sync_bbox_anchor_count`); and the canvas renders committed
  strokes/patches/saved-trace through memoised layers, so a 240 Hz pen gesture
  only re-renders the in-flight stroke (#201).
- **Federprobe and Schreibtafel fail loudly instead of silently.** A failed
  compose fetch on `/federprobe` now shows an error message with a retry button
  instead of an endless spinner, and a failed letter batch on the Tafel shows a
  notice + retry instead of silently rendering an empty ruled sheet (#201).
- **Mask preview halves its binarisation work.** The "Maske zeigen" preview
  derives the filled mask from the already-thresholded raw mask via
  `fill_small_holes` instead of running the adaptive threshold twice
  (identical output) (#201).

## [0.14.0] — 2026-07-13 — Specimen-true joins + compose calibration

### Changed

- **Pairlab-calibrated placement (O1).** `core/compose.py` places letters with two
  measured corrections: a HIGH exit is treated as a coupling-stub tip, not the pen's
  true departure — the next letter tucks back under it proportionally to the exit
  height (`TUCK_RATE`·(exit − 0.6)⁺; the d-class needed −0.33 xh) — and a BACKWARD
  exit tangent (the w/v bow) gets `BACKWARD_INK_CLEARANCE` 0.30 instead of 0.14 (the
  join must clear the whole bow; w joins measured +0.23 xh too tight). Re-measured
  against the pairlab independent fits over all 48 scorable specimen words: joins
  needing ≥ 0.25 xh correction drop from 31 to 21 of 146 (d-class −0.33 → −0.07,
  w-class +0.23 → +0.08 median) (#179).
- **Coupling anchors for high-exit joins (O2, B side).** After a Deckstrich bow,
  d-loop or r-arm exit (≥ 0.7 xh) the generated connector no longer bridges to the
  next letter's entry-stub foot ("shelf") but falls onto the RISING flank of its
  first downstroke at y 0.78, and the chart cell's stub piece below the anchor is
  removed from the centerline and the filled silhouette (new
  `core/template.py::erase_silhouette_piece`). Word-initial stubs stay — they are
  the Anstrich; low arcade joins are untouched (the standard diagonal is generically
  right per the pairlab findings) (#179).
- **Level Auslauf for high word-final exits.** A word ending on a high forward exit
  (the r-arm) now runs a short level finishing stroke (0.25 xh) like the plates,
  instead of stopping dead at the arm end — `der`/`der-2` carried the bench's
  largest width penalties for the missing stroke. Words ending low keep their
  rising Endstrich (#179).
- **Word bench headline** 0.1253 → 0.1183 (−5.6 %) over the frozen `jul08`
  references; `pair_loss` (report-only) 0.199 → 0.195. Loop protocol, keeps,
  discards (incl. the measured-but-rejected A-side d-stub trim) in
  `docs/reference/qualitaetsmetrik.md` §6, Lauf `jul11`; the compose golden fixture
  is deliberately re-pinned (#179).
- **Doc & instruction-sync hygiene.** Re-aligned `.github/copilot-instructions.md`
  with `CLAUDE.md`: corrected the stale "no tests exist yet", "ruff/ESLint when
  configured" and "no automated AI workflows configured" claims (a pytest suite,
  ruff, and `.github/workflows/ci.yml` all exist); fixed the dead `app/src/constants.ts`
  and `app/src/components/wizard/SetupWizard.tsx` paths to `app/src/domain/glyphs.ts`
  and `app/src/sections/admin/setup-wizard/`; added `quiz_words` to the schema table;
  and added the missing Working Guardrails section. Removed the stale references to the
  deleted `app/src/domain/compose.ts` in `app/src/domain/shaping.ts`,
  `app/src/sections/scribe/ScribeView.tsx` and the `schreibsystem-und-wortbench.md` proposal. Added the `kurrent-writer-and-recognizer.md`
  proposal and `docs/notes/` to `docs/index.md` (#186).

### Fixed

- **Third wordbench set: the Abb. 22 Schülerschrift plate (cross-hand reference).** The
  1922 Leitfaden's only other connected Ausgangsschrift specimen — a pupil's hand
  (Bruno Krüger, 3rd school year, Breitkantfeder, 106 words of Hoffmann von
  Fallersleben's "Hab' Dank, du lieber Wind!") — is now measured like Abb. 19
  (`words-abb22.png` + 106 sidecar entries, boxes proposed, line-QC'd and hand-corrected).
  Sidecar entries carry a new optional `set` field; `export_fixtures`/`run`/`wordlab`
  accept custom set names, so the plate freezes into its own sibling fixture root
  (`suetterlin-1922-abb22`, `--set abb22`) and its cross-writer numbers are never averaged
  into the same-hand headlines. Provenance + PD rationale in the source's `SOURCE.md` (#188).
- **ESLint gate for the SPA.** Added a flat `app/eslint.config.js` (JS +
  typescript-eslint recommended + `react-hooks`, react-refresh as warnings),
  a `npm run lint` script, and an ESLint step to the CI frontend job — the
  `react-hooks/exhaustive-deps` suppressions in the tree are now enforced
  instead of inert. Fixed the findings this surfaced: `prefer-const` in
  `TafelView.tsx`, a missing hook dep in `RederiveAllDialog.tsx`, and added
  the missing justification to a `WrittenWord.tsx` suppression; kept the
  `_`-prefix unused-args convention and allowed intentional non-breaking
  spaces in UI strings. Updated `.github/copilot-instructions.md` to record
  that ESLint is now configured (#187).
- **`tools/pairlab` — independent-fit dissection of letter joins.** For every real
  occurrence of a letter pair in the Abb.-19/Abb.-20 specimens it re-fits each letter
  INDEPENDENTLY onto the frozen skeleton (bounded translation grid), regenerates the
  production connector between the two placements (same constants/guards as
  `core/compose.py`), tracks the specimen's own connecting stroke through the
  inter-letter gap, and measures tail/head adaptation profiles — how far into each
  glyph the real pen departs from the template before the join. Separates the three
  entangled failure modes (connector shape · placement · glyph-end adaptation) the
  word bench cannot tell apart. Additionally it TRACES the real pair along the known
  ductus: the M4 fit (`core/fit.py`) warps both templates onto the specimen ink, so
  every occurrence yields its ground-truth target — true coupling heights/tangents
  per join class and the stub-trim signal (fitted endpoint vs. tracked departure).
  Overlay + deviation-profile PNGs per occurrence, JSON aggregation, unit-tested
  pure geometry core (`tests/test_pairlab.py`) (#178).
- **Transition findings 2026-07-11** (`docs/proposals/uebergaenge-befund.md`): the
  pairlab survey over 87 occurrences / 45 pairs. Placement is the largest single
  error (39/87 need ≥ 0.25 xh correction); the standard diagonal join is generically
  right once letters sit correctly (f→e/t→e's bench penalty was placement); high
  exits (d loop, o/b/v/w Deckstrich bows, the r arm) systematically REPLACE both
  coupling stubs (0.2–0.4 xh per side) with one diagonal into the next letter's
  first-downstroke apex — confirming the stub hypothesis class-wise, not per pair.
  Solution options O1–O3 (placement first, coupling anchors, gated pair overrides)
  with cross-references from `qualitaetsmetrik.md` §6 and Vorschlag B (#178).
- **Connectors follow the school hand's join grammar.** The jul09/10 join audit (all
  generated Übergänge ranked with seam-kink angles against the Abb. 19/20/22 specimens)
  adds the plates' entry-class join grammar on top of the jul11 coupling composer:
  arcade entries (n m i u …) that must lose height now couple low through a baseline
  garland that merges tangentially onto their lead-in line (bi/on originals), the r-arm
  sets off with its authentic Absatz corner before a deep garland, clamped bow exits
  roll G1 over the crest instead of cornering (the b→e "extra Zacken"), sawtooth pairs
  (e→n family) pull onto one continuous diagonal instead of leaving a mid-height shelf,
  and the low-exit word-final Endstrich is a two-tangent quadratic that flattens like the
  plates (short flick after descender exits) while high forward exits keep the jul11 level
  Auslauf. Round bodies after a high exit stay on the jul11 rising-flank coupling anchor
  (O2), which subsumes the garland there. Measured standalone against the pre-jul11 base
  the grammar scored words 0.1253 → 0.1241 / pairs 0.1992 → 0.1927; the combined headline
  on top of jul11 was not re-measured in the merge environment (the wordbench needs the
  shared DB), but both composer unit-suites (`test_compose_coupling`, `test_compose_joins`)
  pass and the compose golden fixture is deliberately re-pinned (#188).

## [0.13.0] — 2026-07-09 — Tri-script pen foundation + human writing kinematics

### Added

- **`llms.txt` for agentic browsing.** The site now serves a spec-compliant `/llms.txt`
  (H1, summary, linked sections: the three public areas, legal, GitHub, the open read
  API's OpenAPI docs) so AI agents get a crawlable map instead of the SPA's index.html
  fallback — fixes the Chrome "agentic browsing" audit error (#174).
- **The public repository is linked.** Every public page's footer now carries a GitHub
  link next to the Impressum link (on phones the row wraps onto its own line), and the
  Impressum's "Quellen & Lizenzen" no longer announces the repository as planned but links
  it directly. A "Weitere Projekte" block (mirroring the anyplot legal page) lists
  anyplot.ai and cite-citadel after the operator disclaimer — deliberately in the
  Impressum and not in the footer (#172).
- **Petzendorfer 1889 seeded as a separate Kurrent source** (migration 0012): the only PD
  Kurrent chart with a digits row — the Kurrent digit templates' authoring source. A
  deliberately separate hand (~57° calligraphic Kurrent), never merged into loth-1866
  (#171).
- **Broad-nib pen model — the Offenbacher Bandzugfeder writes for real.** `core/widths.py`
  gains the `BroadNib` model (`w(φ) = W·|sin(φ−α)| + t·|cos(φ−α)|` at Koch's constant 15°
  edge angle, primary source *Die Offenbacher Schrift*, 1928) and
  `core/template.py::chisel_union_rings` sweeps the W×t nib rectangle along the centerline,
  so chisel ends fall out naturally — never round caps. The writing path regenerates widths
  from the model (warp-invariant, inks generated connectors, repairs scan noise); the stored
  measurement is untouched and keeps serving the diagnostic. `api/rendering.py::pooled_pen`
  calibrates the nib per source from the pooled measured profiles (#170).
- **Digits and punctuation as detached glyphs.** `0–9` and `. , ; : ! ? ' „ “ - – ( ) §`
  are real glyphs with `joins: false` in both shaping twins (`core/shaping.py`,
  `app/src/domain/{glyphs,shaping}.ts`): written without any Übergang, placed by whole-ink
  clearance, pen lift into them, Endstrich + diacritic flush before them. ASCII `-` maps to
  the historical double-stroke hyphen; straight `"` pairs low-then-high by occurrence
  parity. The admin sidebar gains Ziffern/Satzzeichen groups; digits are quizzable,
  punctuation is not; unauthored marks surface in the Federprobe "noch nicht kuratiert"
  note instead of failing silently (#170).
- **Pen-aware composition.** `compose_word(…, pen=…)`: `pressure` (Kurrent Spitzfeder) caps
  generated strokes at the source's pooled hairline — pressure never travels between
  letters; `broad_nib` ships connectors as swept-nib rings (the client already fills rings,
  zero client changes). `pen=None` stays byte-identical: golden fixture, wordbench 0.125337
  and both glyph benches (Sütterlin 0.1865, Kurrent 0.1251) reproduce their baselines
  (#170).
- **Design doc `docs/concepts/federmodelle.md`** — three pens, one render path: the
  Bandzugfeder law + chisel sweep, Spitzfeder hairline rules and the planned synthesis
  model/naturalness metric, the digits/punctuation glyph space, per-script authoring
  sources, and the rejected alternatives (#170).
- **`tools/glyphbench --style offenbacher`** routes through the pressure derivation and the
  Schwellzug pixel metric (honest for extraction quality — it scores the measured profile)
  until a dedicated width-direction naturalness metric is calibrated (#170).

### Changed

- **The handwriting reveal follows human kinematics.** `lib/strokeTiming` applies the
  two-thirds power law (the pen visibly slows in curves — non-linear dashoffset keyframes
  per stroke) and isochrony (stroke durations grow sublinearly with length) to
  `WrittenWord` and `WrittenGlyph`, replacing the constant-speed sweep
  (docs/concepts/federmodelle.md §5) (#171).
- **The Schreibtafel writes with the same hand.** `WrittenSheet` (the `/tafel` alphabet
  rows) now runs through the shared kinematic reveal (strokeTiming + the WAAPI hook)
  instead of its own linear keyframes — the most glyph-dense writing surface no longer
  sweeps at machine-constant speed; cascade stagger, tap-replay and the ink settle are
  unchanged (#173).

### Fixed

- **Trailing punctuation no longer steals the round Schluss-s.** Positions are assigned per
  run of same joins-class, so `"Haus,"` keeps `s-final` (previously the comma made the s
  read as medial → long-ſ) (#170).

## [0.12.0] — 2026-07-08 — Word bench full coverage + compose loop

### Added

- **All 63 Abb.-19 words + 33 Abb.-20 letter pairs annotated**; the word bench scores pairs
  separately with their own `pair_loss` headline (#163).
- **Word diagnostics layer**: `tools/wordlab` overlays a composed word on its specimen with
  per-connector penalty callouts; compose provenance + segment metric (#166).
- **Word-final Endstrich**: the composer generates the finishing upswing of the school hand
  (words bench 0.1284 → 0.1240) (#168).

### Changed

- **Fluent body widening**: the chart-pinched round letters (e/a/u/o) open to the connected
  hand's measured pitch at render time (#169).

## [0.11.0] — 2026-07-04 — Repo goes public

### Added

- **Community files + public README** with hero image and live-first structure (#151, #162);
  Codecov coverage reporting for the backend (#161).

### Changed

- Dependency refresh across Python, npm and Actions via grouped Dependabot PRs (#152–#160).

## [0.10.0] — 2026-07-03 — Server-side word composition + word bench

### Added

- **Public write API** (`/write/glyphs`, `/write/word`) with a shared render cache — whole
  words compose server-side in one cacheable request (#142, #143).
- **The word bench**: frozen same-hand word specimens (Sütterlin Abb. 19) scored against the
  composer, `tools/wordbench` (#144); first transition-redesign loop against it (#145).
- **Quiz word mode + "Tinte & Vergleich" redesign** (#139), an expanded ~500-word reading
  bank with runtime distractor draw (#148, #149, #150).

### Changed

- Sütterlin diacritics defer to the end of the word; connectors join on rendered-centerline
  tangents (#136, #137); public reads route via the open `api.` subdomain (#140).

## [0.9.0] — 2026-06-26 — Public redesign: three areas + Schreibtafel

### Added

- **The word-composition engine**: glyphs connect into live-written words (#112).
- **Public Schreibtafel** with written-letter playback and all three Grundtafeln (#114, #123,
  #127–#130); the `/lehrbuch` primer, later renamed and expanded to `/schriftkunde` (#116–#118).
- **ü/ö/Ü/Ö authored from two chart pieces** (crop patches) in the admin (#135).

### Changed

- **Public redesign**: width/typo/surface foundation, three-area nav + hubs, single-column
  written-word hero, unified PageHeader, SEO baseline (#120, #122, #124–#126, #131).

## [0.8.0] — 2026-06-21 — Sütterlin naturalness metric

### Added

- **The Gleichzug naturalness metric** (`core/quality_suetterlin.py`) with bench + glyphlab
  tooling (#96) and two deliberate re-baselines (#97, #106).
- Admin wizard: per-category score breakdown in Optimieren, the Weg "Anpassen" nudge tool
  (#101, #102); a decluttered admin with one action hub (#111, #113).

### Changed

- Sütterlin ductus tuning: through-stem straightening, Spitze-tip retrace collapse then
  taper (#103–#105); `/quality` scores with the style's own metric (#98).

## [0.7.0] — 2026-06-17 — Sütterlin writes (Gleichzug derivation)

### Added

- **Skeleton-locked Gleichzug derivation** for Sütterlin (#83) with edge-following in merged
  double-stroke regions (#92), smooth strokes + the source-pooled nib (#93), corner-aware
  verticalization + the glyphlab inspection tool (#95).
- Wizard ink brush + per-glyph speck auto-fill + mask preview (#80); admin glyph comparison
  view (#82); InfoHint affordance + legibility pass (#89).

### Changed

- Quiz UX rounds: written/crop toggle, steady prompt, compact setup, crop-overlay reveal
  (#84–#88).

## [0.6.0] — 2026-06-12 — Glyph quality pipeline + the Sütterlin pivot

### Added

- **Image-space quality metric + the hermetic glyph bench** (#63), corner knots + template
  refinement (#64), the `/optimize-glyphs` experiment-loop skill (#65), admin quality
  feedback + re-derive flows (#66, #68–#70, #73, #74).
- **Medial-axis snap + crossing-width resolution** for the drawn ductus (#61).
- `/impressum` with period letter-register copy (#75).

### Changed

- **Pivot to Sütterlin as the active public script**: PD 1922 chart seeded, width resolver
  activated, runtime source switcher (#77–#79); experiment run pressure-cone prior + refine
  tuning, bench 0.1339 → 0.1251 (#71, documented in the new Qualitätsmetrik reference #72).

## [0.5.0] — 2026-06-10 — Paper & ink identity (style rounds R1–R9)

### Added

- **The period visual identity**: pigment palette, ink settle + fibre-wicked edges, Schulheft
  ruling, exercise-book blue guides, letterpress deboss + Playfair Display, static paper
  grain (#47–#53, decisions recorded in the style guide #54).
- The self-verification skill family + working guardrails (#55); Schriftkunde docs + PD
  chart sources with corrected slant geometry (#57, #58).

### Changed

- **App restructure**: components/layouts/sections/hooks refolder, lazy routes, typed API
  layer, German locales namespaces, split quiz/chart/wizard modules (#33, #34, #38–#46);
  quiz letters render "as written" via the ductus (#32).

## [0.4.0] — 2026-06-08 — Library schema + setup wizard

### Added

- **The library schema** (styles/templates/instances) with German lineature terms and the
  step-by-step setup wizard as the admin's single editing surface (#25, #26).
- **Multi-stroke ductus capture** — pen lifts no longer bridge strokes (#29); per-line slant,
  box move/resize/lock, zoom + pan, mobile fixes (#22–#24, #27, #28, #30).

## [0.3.0] — 2026-06-04 — Public site v1: landing, quiz, worksheet

### Added

- **Public letter-recognition quiz** (`/quiz`) with end-screen stats (#12, #13, #15);
  the Lineatur worksheet generator (#11); the serif landing with ductus timeline, rebuilt
  in the "paper & ink" identity (#9, #19–#21).
- **M4 fit routine** + editor fit overlay (#8); CI pipeline (ruff + pytest) (#14); alembic
  migrations run on deploy (#18).

## [0.2.0] — 2026-05-29 — Deployed: Cloud Run + Cloudflare Access

### Added

- **Cloud Run + Cloudflare Access deploy bootstrap** (#5) with operational status notes
  (#6); Plausible analytics routed off the Access-gated apex.
- Vision + architecture docs restructured holistically (#1–#4).

## [0.1.0] — 2026-05-22 — MVP kernel: ductus extraction

### Added

- **Two-channel ink extraction** (width = pressure via skeleton + distance transform,
  darkness = ink) on the PD Loth 1866 Kurrent chart (M0).
- **Canonical ductus templates** for the §9 core glyphs with editable bboxes, exclude
  regions and a chart annotator (M3 Phase A).
- **The admin**: web UI for canonical extraction, from CLI tooling (v1) to real UI with
  2:1:2 calibration + resample (v2) to `/core` + Postgres + Alembic + SVG diagnostic (v3).
- The founding design docs (analysis-by-synthesis architecture, MVP gates, naming/licensing)
  and the first PD source.
