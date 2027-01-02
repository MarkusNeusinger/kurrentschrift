// Thin endpoint wrappers over the FastAPI backend. Every source-scoped path
// takes the source id explicitly: the public pages stay pinned to the
// site-wide CONFIG.sourceId, while the admin passes its runtime-switchable
// active source (see AdminContext) — a hidden global here would let the
// admin's selection leak into the public surfaces.

import { CONFIG } from '@/global-config';
import { apiFetch, asJson, type RetryOptions } from '@/lib/api/client';
import type {
  AggregateOut,
  AggregateApplyOut,
  AggregateRebuildOut,
  BatchStoreOut,
  BboxIn,
  BboxOut,
  BboxStatusOut,
  ComposedWordOut,
  DiagnosticData,
  EigenhandBestand,
  EigenhandFleck,
  EigenhandHands,
  EigenhandPfad,
  EigenhandPfadBoxes,
  EigenhandPfadList,
  EigenhandPfadListWithEtag,
  EigenhandPrinted,
  EigenhandPrintRequest,
  EigenhandSetup,
  EigenhandSetupList,
  EigenhandStripFilter,
  EigenhandStripList,
  FitData,
  GlyphLandmarksOut,
  GlyphOut,
  GlyphSummary,
  HandOut,
  InstanceOut,
  PairAggregateOut,
  PairAggregateRebuildOut,
  PairInstanceOut,
  PenaltySitesOut,
  QualityComparison,
  QuizWordOut,
  LesartenOut,
  SourceOut,
  StyleOut,
  GlyphPairIn,
  GlyphPairOut,
  TemplateQualityOut,
  TracePreviewOut,
  TraceRequest,
  WordInstanceBatchIn,
  WordInstanceOut,
  WordSampleOut,
  WordSampleScoreOut,
  WorkItemIn,
  WorkItemOut,
  WorkItemStatus,
  WorkItemUpdate,
  WriteGlyphsOut,
} from '@/lib/api/types';

// Where to reach the API. The apex `/api/*` is gated by Cloudflare Access — it
// 302-redirects anonymous visitors to the CF login, and following that
// cross-origin redirect trips the browser's CORS check, so PUBLIC pages can't
// read it. They go straight to the open `api.` subdomain (CONFIG.publicApiBase)
// instead: same data, no auth gate. The ADMIN (`/admin/*`) keeps the apex so
// its CF-Access cookie still authorizes writes — Access injects the verifying
// JWT only on that path. Dev has neither gate; the Vite proxy serves `/api`
// same-origin, so we stay on apiBase there. Resolved per call (read at request
// time) so client-side navigation between public and admin routes is honoured.
const onAdminRoute = (): boolean =>
  typeof window !== 'undefined' && window.location.pathname.startsWith('/admin');
const apiRoot = (): string =>
  (import.meta.env.DEV || onAdminRoute()) ? CONFIG.apiBase : CONFIG.publicApiBase;

const src = (sourceId: string, path: string) => `${apiRoot()}/sources/${encodeURIComponent(sourceId)}${path}`;

export const getStyles = (retry?: RetryOptions): Promise<StyleOut[]> =>
  apiFetch(`${apiRoot()}/styles`, {}, retry).then(asJson<StyleOut[]>);

// The public reading-drill word bank (un-scoped, not source-specific).
export const getQuizWords = (retry?: RetryOptions): Promise<QuizWordOut[]> =>
  apiFetch(`${apiRoot()}/quiz-words`, {}, retry).then(asJson<QuizWordOut[]>);

// The Lesart page's readings of one guessed word (public, cached like the
// other reads; the vocabulary itself never leaves the server).
export const getLesarten = (text: string, retry?: RetryOptions): Promise<LesartenOut> =>
  apiFetch(`${apiRoot()}/lesarten?text=${encodeURIComponent(text)}`, {}, retry).then(asJson<LesartenOut>);

// The three tiles of /statistik, one read each so each tile loads and fails
// on its own. They resolve to the RAW body (`unknown`): the tile reads it
// through sections/statistik/readers.ts, which tolerates an older or newer
// API shape and turns a foreign body into the tile's „nicht verfügbar"
// instead of a crash. The wire shapes are the Stats* types in types.ts.
export type StatsTile = 'visitors' | 'machine-readers' | 'shared-links';

export const getStatsTile = (tile: StatsTile, signal?: AbortSignal, retry?: RetryOptions): Promise<unknown> =>
  apiFetch(`${apiRoot()}/stats/${tile}`, { signal }, retry).then(asJson<unknown>);

export const getSources = (retry?: RetryOptions): Promise<SourceOut[]> =>
  apiFetch(`${apiRoot()}/sources`, {}, retry).then(asJson<SourceOut[]>);

// The own-hand capture chain (admin-gated, hand-scoped rather than
// source-scoped): what a hand already holds, and the Bogen printer.
export const getEigenhandHands = (retry?: RetryOptions): Promise<EigenhandHands> =>
  apiFetch(`${apiRoot()}/eigenhand/hands`, {}, retry).then(asJson<EigenhandHands>);

export const getEigenhandBestand = (hand: string, retry?: RetryOptions): Promise<EigenhandBestand> =>
  apiFetch(`${apiRoot()}/eigenhand/bestand/${encodeURIComponent(hand)}`, {}, retry).then(
    asJson<EigenhandBestand>,
  );

export const printEigenhandSheets = (body: EigenhandPrintRequest): Promise<EigenhandPrinted> =>
  apiFetch(`${apiRoot()}/eigenhand/sheets`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }).then(asJson<EigenhandPrinted>);

// The Bogen PDF. Fetched rather than linked: the admin token travels as a
// HEADER in dev, which a plain <a href> would not send — so the caller gets
// bytes and makes its own object URL.
export const fetchEigenhandSheetPdf = async (hand: string, sheet: string): Promise<Blob> => {
  const res = await apiFetch(
    `${apiRoot()}/eigenhand/sheets/${encodeURIComponent(hand)}/${encodeURIComponent(sheet)}/pdf`,
  );
  if (!res.ok) {
    await asJson<never>(res); // raises the typed ApiError with the server's detail
  }
  return res.blob();
};

// A whole print job as ONE document, one page per Bogen, in the order the job
// returned them — what actually goes to the printer.
export const fetchEigenhandStackPdf = async (hand: string, sheets: string[]): Promise<Blob> => {
  const res = await apiFetch(
    `${apiRoot()}/eigenhand/stacks/${encodeURIComponent(hand)}/pdf?sheets=${encodeURIComponent(sheets.join(','))}`,
  );
  if (!res.ok) {
    await asJson<never>(res);
  }
  return res.blob();
};

// Every hand's standing setup in one read. A hand without one is the normal
// state before its first session, so the panel picks its row out of this list
// instead of asking for the row and reading a 404 as the answer. The payload is
// one small record per hand (two today).
export const getEigenhandSetups = (retry?: RetryOptions): Promise<EigenhandSetupList> =>
  apiFetch(`${apiRoot()}/eigenhand/setups`, {}, retry).then(asJson<EigenhandSetupList>);

// No SPA caller since the panel reads the list above; kept because this file
// mirrors the API surface and the route stays (the eigenhand tools read it).
export const getEigenhandSetup = (hand: string): Promise<EigenhandSetup | null> =>
  apiFetch(`${apiRoot()}/eigenhand/setups/${encodeURIComponent(hand)}`).then(async (res) => {
    // A hand that has never had a setup typed is the normal state before the
    // first session — an answer, not an error.
    if (res.status === 404) return null;
    return asJson<EigenhandSetup>(res);
  });

export const putEigenhandSetup = (
  hand: string,
  body: Partial<Omit<EigenhandSetup, 'hand' | 'updated_at'>>,
): Promise<EigenhandSetup> =>
  apiFetch(`${apiRoot()}/eigenhand/setups/${encodeURIComponent(hand)}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }).then(asJson<EigenhandSetup>);

// The strip listing, optionally narrowed to the strips carrying a word or an
// item. The server filters at strip level (any box matches); which BOXES of a
// listed strip match is the view's call — it has every box's items.
export const getEigenhandStrips = (
  hand: string,
  filter: EigenhandStripFilter = {},
  retry?: RetryOptions,
): Promise<EigenhandStripList> => {
  const params = new URLSearchParams();
  if (filter.wort) params.set('wort', filter.wort);
  if (filter.item) params.set('item', filter.item);
  const qs = params.toString();
  return apiFetch(`${apiRoot()}/eigenhand/strips/${encodeURIComponent(hand)}${qs ? `?${qs}` : ''}`, {}, retry).then(
    asJson<EigenhandStripList>,
  );
};

// The strip image, whole or cut down to one word. Fetched rather than linked
// for the same reason as the Bogen PDF — a plain <img src> cannot send the
// admin header — and additionally because these pixels are the reserved
// own-hand dataset: the response is `private, no-store`, so the blob lives
// exactly as long as the object URL the caller makes.
// `box` is the word's INDEX in the row, not its text: a row may carry the same
// word twice, and the API resolves a repeated word to its first box by design —
// the index is what tells the occurrences apart.
// `ohneLineatur` asks for the DERIVED view — a colour strip with its cyan
// rulings lifted to paper, computed on request; a greyscale strip comes back
// unchanged.
// `roh` asks for the filed bytes WITH the printer's specks. The Fleckenmaske
// is applied by default, because a toner speck is nobody's ink; the raw view
// is what the eraser needs while the brush is out.
export const fetchEigenhandStrip = async (
  hand: string,
  strip: string,
  fassung: string,
  box?: number,
  ohneLineatur = false,
  roh = false,
  retry?: RetryOptions,
): Promise<Blob> => {
  const params = new URLSearchParams();
  if (box !== undefined) params.set('box', String(box));
  if (ohneLineatur) params.set('lineatur', 'ohne');
  if (roh) params.set('flecken', 'mit');
  const query = params.toString();
  const qs = query ? `?${query}` : '';
  const res = await apiFetch(
    `${apiRoot()}/eigenhand/strips/${encodeURIComponent(hand)}/${encodeURIComponent(strip)}/${encodeURIComponent(
      fassung,
    )}${qs}`,
    {},
    retry,
  );
  if (!res.ok) {
    await asJson<never>(res); // raises the typed ApiError with the server's detail
  }
  return res.blob();
};

// The Fleckenmaske of one Fassung — a FULL replacement of the circle list.
// Full replace because the brush both adds and removes: a merge would have to
// guess what a missing circle meant, and the view holds the whole list anyway.
// The strip's own bytes are never touched by this; the mask is applied on read.
export const patchEigenhandFlecken = (
  hand: string,
  strip: string,
  fassung: string,
  flecken: EigenhandFleck[],
): Promise<{ strip: string; fassung: string; flecken: EigenhandFleck[] }> =>
  apiFetch(
    `${apiRoot()}/eigenhand/strips/${encodeURIComponent(hand)}/${encodeURIComponent(strip)}/${encodeURIComponent(
      fassung,
    )}/flecken`,
    {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ flecken }),
    },
  ).then(asJson<{ strip: string; fassung: string; flecken: EigenhandFleck[] }>);

// The Streifen-Pfade of one Fassung — the followed pen path per written word.
// Its own request rather than a field of the strip listing, and for the same
// reason as the pixels: a path is a few thousand points per word, the listing's
// question („which rows does this hand hold") never needs one, and the column
// is deferred server-side to match. Fetched on demand, per Fassung.
export const getEigenhandPfade = (
  hand: string,
  strip: string,
  fassung: string,
  retry?: RetryOptions,
): Promise<EigenhandPfadList> =>
  apiFetch(
    `${apiRoot()}/eigenhand/strips/${encodeURIComponent(hand)}/${encodeURIComponent(strip)}/${encodeURIComponent(
      fassung,
    )}/pfade`,
    {},
    retry,
  ).then(asJson<EigenhandPfadList>);

// The same read, plus the `ETag` it answered with — what the editor asks for,
// because whoever draws a box has to be able to say which list they drew it on.
// A second function rather than a second return value on the read above: the
// overlay callers read to DRAW and never write, and a concurrency token they
// have no use for is one more thing that can be stored somewhere stale.
export const getEigenhandPfadeWithEtag = async (
  hand: string,
  strip: string,
  fassung: string,
  retry?: RetryOptions,
): Promise<EigenhandPfadListWithEtag> => {
  const res = await apiFetch(
    `${apiRoot()}/eigenhand/strips/${encodeURIComponent(hand)}/${encodeURIComponent(strip)}/${encodeURIComponent(
      fassung,
    )}/pfade`,
    {},
    retry,
  );
  // The header is read BEFORE the body, because `asJson` throws on a refusal
  // and would take the token with it — and a 4xx still carries the state the
  // caller has to re-read against.
  const etag = res.headers.get('ETag');
  return { list: await asJson<EigenhandPfadList>(res), etag };
};

// ONE word box's Bahn, drawn by hand — the write door of the strip editor.
// A PATCH because the editor knows one box: a full push would have to restate
// the rest of the row from a list this tab read minutes ago, and any follower
// run that landed in between would be overwritten by it. `etag` is the token of
// the list the box was drawn on, and the server refuses (412) when the stored
// list has moved on since — read again and redraw rather than write blind.
// `verfahren` is deliberately not a parameter: the route stamps `authored`,
// and a derivation goes through the full push, which is where the rules for one
// live. The answer is the whole list again, with the token the NEXT save needs —
// so „Speichern & weiter" never has to re-read between two boxes.
export const patchEigenhandPfad = async (
  hand: string,
  strip: string,
  fassung: string,
  box: number,
  pfad: Omit<EigenhandPfad, 'verfahren'>,
  etag: string,
  format: number,
): Promise<EigenhandPfadListWithEtag> => {
  const res = await apiFetch(
    `${apiRoot()}/eigenhand/strips/${encodeURIComponent(hand)}/${encodeURIComponent(strip)}/${encodeURIComponent(
      fassung,
    )}/pfade/${encodeURIComponent(String(box))}`,
    {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json', 'If-Match': etag },
      body: JSON.stringify({ format, pfad: { ...pfad, verfahren: 'authored' } }),
    },
  );
  const next = res.headers.get('ETag');
  return { list: await asJson<EigenhandPfadList>(res), etag: next };
};

// The same paths as STATE, hand-wide: which word boxes carry which Bahn, what
// the Tintentreue says about each and which of them are still work. One
// request instead of one per (strip, Fassung), and without a single point —
// `getEigenhandPfade` above stays the way to the Bahn itself, one Fassung at a
// time, when a surface actually draws one.
// `nur: 'offen'` narrows it to the boxes that still want work and drops a
// Fassung that has none left; the per-Fassung counter is taken BEFORE that, so
// it answers the Fassung and not the query.
export const getEigenhandPfadBoxes = (
  hand: string,
  nur?: 'offen',
  retry?: RetryOptions,
): Promise<EigenhandPfadBoxes> =>
  apiFetch(
    `${apiRoot()}/eigenhand/pfade/${encodeURIComponent(hand)}${nur ? `?nur=${encodeURIComponent(nur)}` : ''}`,
    {},
    retry,
  ).then(asJson<EigenhandPfadBoxes>);

export const getSource = (sourceId: string, retry?: RetryOptions): Promise<SourceOut> =>
  apiFetch(src(sourceId, ''), {}, retry).then(asJson<SourceOut>);

export const chartUrl = (sourceId: string): string => src(sourceId, '/chart');
// `view='mask'` returns the binarised mask the skeleton sees (auto-fill
// colour-coded) instead of the raw grayscale scan — the wizard's "Maske zeigen".
export const cropUrl = (sourceId: string, glyphKey: string, cacheBust?: number, view?: 'raw' | 'mask'): string => {
  const qs = new URLSearchParams();
  if (cacheBust) qs.set('t', String(cacheBust));
  if (view === 'mask') qs.set('view', 'mask');
  const s = qs.toString();
  return src(sourceId, `/bboxes/${encodeURIComponent(glyphKey)}/crop${s ? `?${s}` : ''}`);
};

// Letter-pair overrides (redesign R3). Public callers see approved rows only;
// `all: true` (the admin matrix/editor) additionally returns unreviewed rows
// and rides the admin auth the client already sends on /admin routes.
export const getPairs = (sourceId: string, opts?: { all?: boolean }, retry?: RetryOptions): Promise<GlyphPairOut[]> =>
  apiFetch(src(sourceId, `/pairs${opts?.all ? '?all=true' : ''}`), {}, retry).then(asJson<GlyphPairOut[]>);

// No SPA caller since the editor picks its row out of the list above (the 404
// this answers for a pair without an override is the normal case); kept because
// this file mirrors the API surface and the route stays.
export const getPair = (sourceId: string, leftKey: string, rightKey: string): Promise<GlyphPairOut> =>
  apiFetch(src(sourceId, `/pairs/${encodeURIComponent(leftKey)}/${encodeURIComponent(rightKey)}`)).then(
    asJson<GlyphPairOut>,
  );

export const putPair = (
  sourceId: string,
  leftKey: string,
  rightKey: string,
  body: GlyphPairIn,
): Promise<GlyphPairOut> =>
  apiFetch(src(sourceId, `/pairs/${encodeURIComponent(leftKey)}/${encodeURIComponent(rightKey)}`), {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }).then(asJson<GlyphPairOut>);

export const deletePair = (sourceId: string, leftKey: string, rightKey: string): Promise<void> =>
  apiFetch(src(sourceId, `/pairs/${encodeURIComponent(leftKey)}/${encodeURIComponent(rightKey)}`), {
    method: 'DELETE',
  }).then(asJson<void>);

// The connected-writing specimens of a source (words.json sidecar) — empty for
// sources without plates. The crop is an <img>-loadable public URL like cropUrl.
// `v` is a cache-buster, bumped when the response CONTENT changes shape or the
// sidecar data itself is corrected (v=2: `rect`; v=3: widened rects for
// haben/ein/einen/zwei/regieren): the endpoint and the crops are cached with a
// days-long stale-while-revalidate window, so without it browsers/CDNs keep
// serving the old data long after a deploy. `bust` additionally rides the
// admin-wide reload stamp, so „Neu laden" re-fetches past every cache.
const WORD_SAMPLES_V = 3;

export const getWordSamples = (
  sourceId: string,
  retry?: RetryOptions,
  bust?: number,
): Promise<WordSampleOut[]> =>
  apiFetch(
    src(sourceId, `/word-samples?v=${WORD_SAMPLES_V}${bust ? `&t=${bust}` : ''}`),
    {},
    retry,
  ).then(asJson<WordSampleOut[]>);

export const wordSampleCropUrl = (sourceId: string, sampleId: string, bust?: number): string =>
  src(
    sourceId,
    `/word-samples/${encodeURIComponent(sampleId)}/crop?v=${WORD_SAMPLES_V}${bust ? `&t=${bust}` : ''}`,
  );

// The stored word-occurrence traces of a source (handmodell H1/H2). Public
// GET; a row's crop is wordSampleCropUrl(sourceId, row.specimen_id). `word`
// lists every occurrence of one word TEXT ("wenn" matches wenn + wenn-2).
// `bust` re-fetches past any intermediate cache after a write (the word
// editor's save) — the endpoint itself is uncached.
export const listWordInstances = (
  sourceId: string,
  opts?: { specimenId?: string; word?: string; bust?: number },
  retry?: RetryOptions,
): Promise<WordInstanceOut[]> => {
  const qs = new URLSearchParams();
  if (opts?.specimenId) qs.set('specimen_id', opts.specimenId);
  if (opts?.word) qs.set('word', opts.word);
  if (opts?.bust) qs.set('t', String(opts.bust));
  const s = qs.toString();
  return apiFetch(src(sourceId, `/word-instances${s ? `?${s}` : ''}`), {}, retry).then(asJson<WordInstanceOut[]>);
};

// Admin-gated batch write of word traces (handmodell H1/H2). The word editor
// sends exactly ONE item with provenance 'authored' and without `replace` — the
// server's overwrite protection then replaces that occurrence and leaves every
// other row (and every other authored trace) untouched.
export const putWordInstances = (sourceId: string, body: WordInstanceBatchIn): Promise<BatchStoreOut> =>
  apiFetch(src(sourceId, '/word-instances'), {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }).then(asJson<BatchStoreOut>);

// Hand-scoped paths — statistics belong to the WRITER, not to the plate
// (architektur.md §12), so these are not source-scoped.
const hnd = (handId: string, path: string) => `${apiRoot()}/hands/${encodeURIComponent(handId)}${path}`;

// One writer. Public read; the word editor uses it to echo the occurrence's
// hand back into its batch (id + label + era + note) instead of re-inventing it.
export const getHand = (handId: string, retry?: RetryOptions): Promise<HandOut> =>
  apiFetch(hnd(handId, ''), {}, retry).then(asJson<HandOut>);

// The per-hand statistics over the occurrence layer (Stufenplan H1/H2) —
// FULLY admin-gated, reads included: an aggregate is learned geometry
// (quellen-und-rechte.md §5). Read and rebuild affect no rendering, which is
// why the Werkbank may show and refresh them; the rendering-CHANGING step
// `POST …/aggregates/apply-laufform` is deliberately not wrapped here
// (optimierungs-werkbank.md §3: generated stages are displayed, not edited).
export const listAggregates = (handId: string, retry?: RetryOptions): Promise<AggregateOut[]> =>
  apiFetch(hnd(handId, '/aggregates'), {}, retry).then(asJson<AggregateOut[]>);

// `leftKey`/`rightKey` narrow the listing to one letter's joins or to exactly
// one transition; without them the hand's whole matrix comes back.
export const listPairAggregates = (
  handId: string,
  opts?: { leftKey?: string; rightKey?: string },
  retry?: RetryOptions,
): Promise<PairAggregateOut[]> => {
  const qs = new URLSearchParams();
  if (opts?.leftKey) qs.set('left_key', opts.leftKey);
  if (opts?.rightKey) qs.set('right_key', opts.rightKey);
  const s = qs.toString();
  return apiFetch(hnd(handId, `/pair-aggregates${s ? `?${s}` : ''}`), {}, retry).then(asJson<PairAggregateOut[]>);
};

// Recompute a hand's aggregates from its stored occurrences, replacing the
// previous rows wholesale. Both routes default to `min_n = 1` — seeing a median
// renders nothing, so the statistics layer shows every attested key and the
// caution lives at the apply step below (issue #273). The UI does not
// second-guess the default.
export const rebuildAggregates = (handId: string): Promise<AggregateRebuildOut> =>
  apiFetch(hnd(handId, '/aggregates/rebuild'), { method: 'POST' }).then(asJson<AggregateRebuildOut>);

export const rebuildPairAggregates = (handId: string): Promise<PairAggregateRebuildOut> =>
  apiFetch(hnd(handId, '/pair-aggregates/rebuild'), { method: 'POST' }).then(asJson<PairAggregateRebuildOut>);

// Write the hand's STORED aggregates into the style's Laufform rows (template
// variant 100) — the one step of the whole hand model that changes what the
// engine writes. Everything else here measures; this one renders, which is why
// the UI puts a confirmation in front of it (docs/proposals/
// optimierungs-werkbank.md §3, issue #270) and why it is deliberately NOT a
// side effect of the rebuild above.
//
// `glyphKeys` narrows the write to exactly those letters (repeated query
// parameter). Omitted, the endpoint writes every stored aggregate — the
// pre-#273 behaviour; the dialog always sends its selection explicitly, so the
// request says the same thing the checkboxes did.
export const applyLaufform = (
  handId: string,
  glyphKeys?: string[],
  // Below the endpoint's own floor only on purpose: omitted, the server keeps
  // its LAUFFORM_MIN_OCCURRENCES and reports thin aggregates as skips.
  minOccurrences?: number,
): Promise<AggregateApplyOut> => {
  const qs = new URLSearchParams();
  // An EMPTY selection must not fall back to "all": no parameter at all is how
  // the wire says "every key", so an empty array sends one empty value instead
  // — it matches no glyph, the response excludes everything and nothing is
  // written. (The dialog disables its confirm anyway; this is the guard for
  // every other caller.)
  if (glyphKeys && glyphKeys.length === 0) qs.append('glyph_keys', '');
  for (const key of glyphKeys ?? []) qs.append('glyph_keys', key);
  if (minOccurrences !== undefined) qs.set('min_occurrences', String(minOccurrences));
  const s = qs.toString();
  return apiFetch(hnd(handId, `/aggregates/apply-laufform${s ? `?${s}` : ''}`), { method: 'POST' }).then(
    asJson<AggregateApplyOut>,
  );
};

// The stored LETTER occurrences of a source (handmodell H1). Public GET; the
// boxes are page pixels of the specimen plate, so a crop-local box needs the
// word sample's `rect` origin. The Werkbank loads the whole source once (a few
// hundred rows) and groups client-side; `glyphKey` narrows to one letter.
export const listInstances = (
  sourceId: string,
  opts?: { glyphKey?: string },
  retry?: RetryOptions,
): Promise<InstanceOut[]> => {
  const qs = opts?.glyphKey ? `?glyph_key=${encodeURIComponent(opts.glyphKey)}` : '';
  return apiFetch(src(sourceId, `/instances${qs}`), {}, retry).then(asJson<InstanceOut[]>);
};

// The stored JOIN occurrences of a source (handmodell H2). Public GET, same
// load-once-and-group pattern as listInstances; `leftKey`/`rightKey` narrow to
// one pair.
export const listPairInstances = (
  sourceId: string,
  opts?: { leftKey?: string; rightKey?: string },
  retry?: RetryOptions,
): Promise<PairInstanceOut[]> => {
  const qs = new URLSearchParams();
  if (opts?.leftKey) qs.set('left_key', opts.leftKey);
  if (opts?.rightKey) qs.set('right_key', opts.rightKey);
  const s = qs.toString();
  return apiFetch(src(sourceId, `/pair-instances${s ? `?${s}` : ''}`), {}, retry).then(asJson<PairInstanceOut[]>);
};

// The Auftragskorb (Werkbank W1) — FULLY admin-gated, reads included: these
// are internal work notes, not measurement. `status` splits the round's queue
// ('open') from the archive ('done'); without it both come back, oldest first.
export const listWorkItems = (
  sourceId: string,
  opts?: { status?: WorkItemStatus },
  retry?: RetryOptions,
): Promise<WorkItemOut[]> => {
  const qs = opts?.status ? `?status=${opts.status}` : '';
  return apiFetch(src(sourceId, `/work-items${qs}`), {}, retry).then(asJson<WorkItemOut[]>);
};

export const createWorkItem = (sourceId: string, body: WorkItemIn): Promise<WorkItemOut> =>
  apiFetch(src(sourceId, '/work-items'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }).then(asJson<WorkItemOut>);

// Partial update. The UI's one use is the admin REJECTING a session's
// restatement: back to 'open' with the correction appended to the note. Acking
// and closing belong to the working session and are gated by the API's
// protocol check (§5) — the UI cannot and should not fake them.
export const patchWorkItem = (sourceId: string, itemId: number, body: WorkItemUpdate): Promise<WorkItemOut> =>
  apiFetch(src(sourceId, `/work-items/${itemId}`), {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }).then(asJson<WorkItemOut>);

// Drops a misfiling. A WORKED item is closed with status 'done' + a resolution
// note instead, so the archive stays readable.
export const deleteWorkItem = (sourceId: string, itemId: number): Promise<void> =>
  apiFetch(src(sourceId, `/work-items/${itemId}`), { method: 'DELETE' }).then(asJson<void>);

// Admin-only: the frozen wordbench ruler on one specimen vs the CURRENT
// composition (redesign R1b Stufe 2). CPU-bound server-side — callers fetch
// sequentially, not in a fan-out.
export const getWordSampleScore = (sourceId: string, sampleId: string): Promise<WordSampleScoreOut> =>
  apiFetch(src(sourceId, `/word-samples/${encodeURIComponent(sampleId)}/score`)).then(asJson<WordSampleScoreOut>);

export const getBboxes = (sourceId: string, retry?: RetryOptions): Promise<BboxOut[]> =>
  apiFetch(src(sourceId, '/bboxes'), {}, retry).then(asJson<BboxOut[]>);

// Slim public read for the quiz's availability gating — flags only, none of
// the heavy crop-editing fields.
export const getBboxStatuses = (sourceId: string, retry?: RetryOptions): Promise<BboxStatusOut[]> =>
  apiFetch(src(sourceId, '/bboxes/status'), {}, retry).then(asJson<BboxStatusOut[]>);

export const putBbox = (sourceId: string, glyphKey: string, bbox: BboxIn): Promise<BboxOut> =>
  apiFetch(src(sourceId, `/bboxes/${encodeURIComponent(glyphKey)}`), {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(bbox),
  }).then(asJson<BboxOut>);

export const deleteBbox = (sourceId: string, glyphKey: string): Promise<void> =>
  apiFetch(src(sourceId, `/bboxes/${encodeURIComponent(glyphKey)}`), { method: 'DELETE' }).then(asJson<void>);

export const getGlyphs = (sourceId: string, retry?: RetryOptions): Promise<GlyphSummary[]> =>
  apiFetch(src(sourceId, '/templates'), {}, retry).then(asJson<GlyphSummary[]>);

export const getGlyph = (sourceId: string, glyphKey: string): Promise<GlyphOut> =>
  apiFetch(src(sourceId, `/templates/${encodeURIComponent(glyphKey)}`)).then(asJson<GlyphOut>);

export const postTrace = (sourceId: string, glyphKey: string, body: TraceRequest): Promise<GlyphOut> =>
  apiFetch(src(sourceId, `/templates/${encodeURIComponent(glyphKey)}/trace`), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }).then(asJson<GlyphOut>);

// Dry run of /trace: derives the raw and the optimized variant for the
// wizard's before/after comparison — nothing is written.
export const postTracePreview = (
  sourceId: string,
  glyphKey: string,
  body: TraceRequest,
): Promise<TracePreviewOut> =>
  apiFetch(src(sourceId, `/templates/${encodeURIComponent(glyphKey)}/trace-preview`), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }).then(asJson<TracePreviewOut>);

// nAnchors omitted => re-derive with the current pipeline code AND its current
// recommended anchor density (server DEFAULT_N_ANCHORS); force overrides the
// server-side lock guard (423 otherwise).
export const postResample = (
  sourceId: string,
  glyphKey: string,
  opts: { nAnchors?: number; force?: boolean } = {},
): Promise<GlyphOut> =>
  apiFetch(src(sourceId, `/templates/${encodeURIComponent(glyphKey)}/resample`), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ n_anchors: opts.nAnchors ?? null, force: opts.force ?? false }),
  }).then(asJson<GlyphOut>);

export const getQuality = (sourceId: string, glyphKey: string): Promise<QualityComparison> =>
  apiFetch(src(sourceId, `/templates/${encodeURIComponent(glyphKey)}/quality`)).then(asJson<QualityComparison>);

// Every letter's STORED score in one admin read — the number the derivation
// stamped at trace/resample time, not a re-score. The per-glyph getQuality
// above re-derives from the crop (0.3–2.5 s per glyph), which an alphabet
// overview cannot afford; use this for the grid and that one for a verdict on
// a single letter.
export const getTemplateQuality = (
  sourceId: string,
  retry?: RetryOptions,
): Promise<TemplateQualityOut[]> =>
  apiFetch(src(sourceId, '/templates/quality'), {}, retry).then(asJson<TemplateQualityOut[]>);

export const getDiagnostic = (sourceId: string, glyphKey: string): Promise<DiagnosticData> =>
  apiFetch(src(sourceId, `/templates/${encodeURIComponent(glyphKey)}/diagnostic`)).then(asJson<DiagnosticData>);

// The structure landmarks of one letter — crossings, retrace zones, lifts,
// corners and Kringel — for the Landmarken-Linse. BOTH stored rows come back
// in one read (chart ductus + Laufform where it exists): the lens toggles
// between them, and a second round trip would show two different moments of
// the same letter. Admin-gated like the raw row it is derived from.
export const getLandmarks = (sourceId: string, glyphKey: string): Promise<GlyphLandmarksOut> =>
  apiFetch(src(sourceId, `/templates/${encodeURIComponent(glyphKey)}/landmarks`)).then(asJson<GlyphLandmarksOut>);

// Where the Gleichzug score takes its points off one letter, for the
// Abzugs-Linse: every deduction category split into located sites in the
// crop's own pixels. Re-scored against the chart per request (0.3–2.5 s, like
// getQuality's `stored` half) — never the stamp, so the sites add up to a
// number measured with today's ruler. Admin-gated like the score it localizes.
export const getPenaltySites = (sourceId: string, glyphKey: string): Promise<PenaltySitesOut> =>
  apiFetch(src(sourceId, `/templates/${encodeURIComponent(glyphKey)}/penalty-sites`)).then(asJson<PenaltySitesOut>);

// Batch render payloads for the public writer (one round trip per word/Tafel).
// Keys are sorted so the same letter set always yields the same URL — the
// response carries Cache-Control, so a stable URL turns repeat visits into
// browser/edge cache hits.
// `variant` selects which stored form is rendered — 0 (the default, and the
// only one the public surfaces ask for) is the authored chart ductus, 100 the
// derived Laufform the admin letter view shows beside it. It is omitted from
// the URL at 0 so the public cache entries keep their existing shape.
// `bust` is the admin's canonical version stamp. It has to reach the URL, not
// only the in-memory render cache: the response carries
// `max-age=300, stale-while-revalidate`, so after a re-trace the browser would
// answer the identical URL from its own copy for minutes. Same `t=` idiom as
// the crop and word reads, and likewise omitted when unset so the public
// entries stay untouched.
export const getWriteGlyphs = (
  sourceId: string,
  keys: string[],
  retry?: RetryOptions,
  variant = 0,
  bust?: number,
): Promise<WriteGlyphsOut> =>
  apiFetch(
    src(
      sourceId,
      `/write/glyphs?keys=${encodeURIComponent([...keys].sort().join(','))}${variant ? `&variant=${variant}` : ''}${
        bust ? `&t=${bust}` : ''
      }`,
    ),
    {},
    retry,
  ).then(asJson<WriteGlyphsOut>);

// A whole word/line composed server-side (shaping + placement + Übergänge in
// core/shaping.py + core/compose.py) — one cacheable request per text. The
// text is NFC-normalised + trimmed HERE (mirroring the server) so semantically
// equal inputs always share one URL and one browser/edge cache entry.
export const getWriteWord = (
  sourceId: string,
  text: string,
  retry?: RetryOptions,
  bust?: number,
): Promise<ComposedWordOut> =>
  apiFetch(
    src(
      sourceId,
      `/write/word?text=${encodeURIComponent(text.normalize('NFC').trim())}${bust ? `&t=${bust}` : ''}`,
    ),
    {},
    retry,
  ).then(asJson<ComposedWordOut>);

export const getFit = (
  sourceId: string,
  glyphKey: string,
  lambdaReg?: number,
  widthWeight?: number,
): Promise<FitData> => {
  const q = new URLSearchParams();
  if (lambdaReg != null) q.set('lambda_reg', String(lambdaReg));
  if (widthWeight != null) q.set('width_weight', String(widthWeight));
  const qs = q.toString();
  return apiFetch(src(sourceId, `/templates/${encodeURIComponent(glyphKey)}/fit${qs ? `?${qs}` : ''}`)).then(
    asJson<FitData>,
  );
};

export const deleteGlyph = (sourceId: string, glyphKey: string): Promise<void> =>
  apiFetch(src(sourceId, `/templates/${encodeURIComponent(glyphKey)}`), { method: 'DELETE' }).then(asJson<void>);
