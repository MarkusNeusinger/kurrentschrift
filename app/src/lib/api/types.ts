// Wire types — hand-synced with `api/schemas.py`. The API is small enough
// that codegen would be more bookkeeping than it saves.

// One freeform eraser stroke (German: Radierer): a brush polyline + radius, in
// chart-pixel coords. Replaces the old rectangle excludes. Mirrors MaskStroke
// in api/schemas.py.
export interface MaskStroke {
  points: Array<[number, number]>;
  radius: number;
}

// One crop patch (German: eingesetzte Zelle): a donor rectangle copied from
// elsewhere on the *same* chart into the crop at a destination, all chart-pixel
// coords. `src` is [x0, y0, x1, y1], `dst` is the top-left [x, y]. Composited by
// darken before binarisation, so only the donor's ink lands — lets a glyph with
// no own cell borrow another's strokes (e.g. ü/ö taking the umlaut from ä).
// Mirrors Patch in api/schemas.py.
export interface Patch {
  src: [number, number, number, number];
  dst: [number, number];
}

export interface StyleOut {
  id: string;
  name: string;
  width_resolver: string;
  default_slant_deg: number;
  default_style_ratio: number[];
  description: string | null;
  // Whether a teaching-chart source exists for this style yet (only then can
  // templates be authored against it).
  authorable: boolean;
}

// A reading-drill quiz word. Mirrors QuizWordOut in api/schemas.py. `word` is
// the clean display/answer form; `fugen` is the optional render form carrying a
// `|` morpheme marker (round Schluss-s in compounds); `note` glosses dated
// words in the reveal. Same shape as the local WordEntry fallback.
export interface QuizWordOut {
  word: string;
  distractors: string[];
  era: 'modern' | 'historic';
  note?: string | null;
  fugen?: string | null;
}

// GET /lesarten?text=… — the real words a guessed word could be read as
// (api/schemas.py LesartenOut): same length, every differing letter a
// documented look-alike; `swaps` lists those letters, `cost` sums the pair
// distances, `bank` marks the project's own curated words.
export interface LesartSwapOut {
  index: number;
  from: string;
  to: string;
}

export interface LesartReadingOut {
  word: string;
  bank: boolean;
  cost: number;
  swaps: LesartSwapOut[];
}

export interface LesartDictionaryOut {
  source: string;
  forms: number;
  sha256: string;
  // True while the live vocabulary is still bucketed by an older look-alike
  // fold than the server folds a guess with — an operational flag for the
  // reload (tools.lesarten.sync), not something the page acts on.
  stale?: boolean;
  updated_at?: string | null;
}

export interface LesartenOut {
  text: string;
  readings: LesartReadingOut[];
  // null until a vocabulary has been loaded (a fresh DB).
  dictionary: LesartDictionaryOut | null;
}

export interface SourceOut {
  id: string;
  style_id: string;
  hand_id: string | null;
  kind: string;
  title: string;
  license: string;
  chart_path: string;
  chart_size: { w: number; h: number };
  // Resolved: per-source override if set, else the style default.
  style_ratio: number[];
  slant_deg: number;
  attribution: string | null;
  origin_url?: string | null;
  note?: string | null;
}

// One connected-writing specimen (word or letter pair) from a source's
// words.json sidecar. Mirrors WordSampleOut in api/schemas.py. baseline_y /
// midband_y are crop-local pixels, so an engine-written overlay registers with
// scale = baseline_y - midband_y px per x-height unit; the crop bytes come
// from wordSampleCropUrl.
export interface WordSampleOut {
  id: string;
  word: string;
  kind: 'word' | 'pair';
  // Sidecar `set` tag — a plate by another writer (e.g. the Abb.-22
  // Schülerschrift); null for the headline hand.
  sample_set: string | null;
  width: number;
  height: number;
  baseline_y: number;
  midband_y: number;
  // The sample's rect on the plate page, [x0, y0, x1, y1] in PAGE pixels —
  // the origin that turns a page-pixel occurrence box (InstanceOut) into a
  // crop-local one: cropX = x0 - rect[0], cropY = y0 - rect[1]. Optional
  // because the endpoint is cached long (stale-while-revalidate spans days):
  // a browser/CDN may still serve the pre-`rect` schema after a deploy.
  rect?: number[];
  // Sidecar flag: this specimen's own ink is clipped (cut-off i-dot, last
  // letter running off the plate), so it can never be traced by hand. Optional
  // for the same cache reason as `rect` — absent reads as "not flagged".
  incomplete?: boolean;
  // The sidecar's per-entry prose — the reason behind `incomplete`, or a
  // reading caveat. Optional for the same cache reason.
  note?: string | null;
}

// Fit context of one stored word trace (see tools/laufform/harvest.py). Every
// field optional: authored rows written by hand may carry less. registration_px
// + xh_px map trace units to crop pixels: px = (u·xh + tx, baseline_row + ty − v·xh).
// Slot indices (fitted/unfitted/rmse keys) index into the row's `slots` list.
export interface WordInstanceMeasurements {
  registration_px?: { tx: number; ty: number; baseline_row: number };
  xh_px?: number;
  fitted_slots?: number[];
  unfitted_slots?: number[];
  geo_rmse_px_by_slot?: Record<string, number>;
}

// One stored word-occurrence trace (handmodell H1/H2). Mirrors WordInstanceOut
// in api/schemas.py: slot labels + the traced pen path in the word's
// registration frame (template units, baseline = 0, midband = 1, y up), one
// polyline per pen-down stretch. `authored` rows are manual admin traces a
// re-harvest never overwrites; the matching crop comes from wordSampleCropUrl.
export interface WordInstanceOut {
  kind: 'word' | 'pair';
  specimen_id: string;
  word: string;
  slots: string[];
  strokes: Array<Array<[number, number]>>;
  provenance: 'traced' | 'authored';
  hand_id: string | null;
  measurements: WordInstanceMeasurements;
  // When the row was last written. The other half of a trace's provenance:
  // `provenance` says WHO drew the line (harvest or the author's own hand),
  // this says when — what lets a drawn path be captioned as evidence rather
  // than as an undated overlay. Absent on a payload served before the field
  // existed (the admin reads are uncached, but a tab can be older).
  updated_at?: string | null;
}

// One item of `PUT /sources/{id}/word-instances`. Mirrors WordInstanceItem in
// api/schemas.py — same frame as WordInstanceOut.strokes, plus the schema
// bounds the editor has to respect (1..128 strokes, 2..4096 points each,
// |coord| ≤ 100; see sections/admin/belege/registration.ts). `authored` marks a
// manual admin trace: it replaces a harvested row and survives every re-harvest.
export interface WordInstanceItemIn {
  kind: 'word' | 'pair';
  specimen_id: string;
  word: string;
  slots: string[];
  strokes: Array<Array<[number, number]>>;
  provenance: 'traced' | 'authored';
  measurements?: WordInstanceMeasurements;
}

// The writer a batch of occurrences belongs to (get-or-create). Mirrors HandIn.
// The server upserts the row wholesale, so a caller editing ONE occurrence
// echoes the hand back as read (getHand) instead of sending id + label only —
// otherwise era/note would be wiped as a side effect of saving a trace.
export interface HandIn {
  id: string;
  label: string;
  era?: string | null;
  note?: string | null;
}

export interface HandOut {
  id: string;
  style_id: string | null;
  label: string;
  era: string | null;
  note: string | null;
}

// Body of the word-instance batch PUT. `replace: true` is the harvest's wipe —
// the word editor sends a single item without it.
export interface WordInstanceBatchIn {
  hand: HandIn;
  replace?: boolean;
  items: WordInstanceItemIn[];
}

// Result of an occurrence batch write (BatchStoreOut). `skipped` counts the
// items the authored-overwrite protection refused.
export interface BatchStoreOut {
  hand_id: string;
  stored: number;
  deleted: number;
  skipped: number;
}

// Fit context of ONE stored letter occurrence (tools/laufform/harvest.py).
// `specimen_id` + `slot` tie the row back to its word sample and the slot
// index inside it; `geo_rmse_px` is that fit's residual — the Werkbank's
// worst-first ranking per letter.
export interface InstanceMeasurements {
  specimen_id?: string;
  slot?: number;
  prev_key?: string | null;
  next_key?: string | null;
  shift_xh?: [number, number];
  registration_px?: [number, number];
  geo_rmse_px?: number;
  xh_px?: number;
}

// One stored letter occurrence (handmodell H1). Mirrors InstanceOut in
// api/schemas.py. The box (y0/y1/x0/x1) is in PAGE pixels of the specimen
// plate — subtract the word sample's `rect` origin for crop-local coords.
export interface InstanceOut {
  glyph_key: string;
  glyph: string;
  position: string;
  variant: number;
  hand_id: string | null;
  y0: number;
  y1: number;
  x0: number;
  x1: number;
  anchors: Array<[number, number]>;
  half_widths: number[];
  measurements: InstanceMeasurements;
}

// Dissection QC of one observed join (tools/pairlab/harvest.py): `gen_chamfer`
// is how far the GENERATED Übergang sits from the specimen ink (xh units,
// lower better), `fit_ok` whether both letters fitted cleanly enough for the
// dissection to be trusted. The coupling keys (issue #274) say what the join
// does to the two letters: how much of the left tail / right head the pen
// re-shapes (arc length), at which height it leaves the one and reaches the
// other (`real_*`, read off the ink), and where the fitted left letter's last
// stroke ends and the right one's first begins (`target_*`, only as good as the
// trace of that letter; not the coupling height where the join attaches
// elsewhere, as on a long ſ). All in x-height units; a key nobody could measure
// is absent, never 0.
export interface PairInstanceMeasurements {
  fit_ok?: boolean;
  gen_chamfer?: number;
  harvest_chamfer?: number;
  a_resid?: number;
  b_resid?: number;
  tail_adapt?: number;
  head_adapt?: number;
  real_depart_y?: number;
  real_arrive_y?: number;
  target_exit_y?: number;
  target_entry_y?: number;
  a_trace_converged?: boolean;
  b_trace_converged?: boolean;
}

// One stored join occurrence (handmodell H2). Mirrors PairInstanceOut in
// api/schemas.py — `geometry` shares the glyph_pairs frame (connector +
// placement offset relative to the left glyph's exit), so an occurrence
// compares directly with the override the pair editor writes.
export interface PairInstanceOut {
  left_key: string;
  right_key: string;
  kind: 'word' | 'pair';
  specimen_id: string;
  slot: number;
  hand_id: string | null;
  geometry: PairGeometry;
  measurements: PairInstanceMeasurements;
}

// Pooled layer-1 statistics of ONE glyph aggregate (core/aggregate.py::
// _mean_stats). Every sub-key is optional by design: a measurement missing
// across the whole group is omitted rather than written as a null — an absent
// measurement is not a measured zero.
export interface AggregateMeanStats {
  geo_rmse_px?: { mean: number; max: number };
  xh_px_mean?: number;
  // Histogram of the occurrence positions (initial/medial/final/…).
  positions?: Record<string, number>;
  n_specimens?: number;
}

// Per-anchor, per-axis median absolute deviation — same order and length as
// `cluster_center`, in the same template units.
export interface AggregateHull {
  anchor_mad?: Array<[number, number]>;
}

// One per-hand glyph aggregate (Stufenplan H1). Mirrors AggregateOut in
// api/schemas.py: `cluster_center` is the per-anchor median of the hand's
// occurrences — the Laufform in normalised template coordinates (baseline = 0,
// midband = 1, y up) — and `hull.anchor_mad` its spread. Admin-gated read:
// an aggregate is learned geometry (quellen-und-rechte.md §5).
export interface AggregateOut {
  glyph_key: string;
  glyph: string;
  variant: number;
  cluster_center: Array<[number, number]>;
  hull: AggregateHull;
  mean_stats: AggregateMeanStats;
  n_instances: number;
  // What the engine CURRENTLY writes for this glyph in a flowing run (the
  // stored template variant 100) and how far it sits from the median above, in
  // x-height units. Both null where the comparison has no meaning: a non-base
  // variant, no stored running form yet, or a differing anchor count. This is
  // the freshness read the deliberate apply step is judged by.
  laufform_anchors: Array<[number, number]> | null;
  laufform_dev_xh: number | null;
}

// One rebuilt key in the rebuild report. `laufform_dev_xh` is the H1 Prüfstein
// (mean anchor distance between the recomputed median and the stored Laufform
// row, x-height units); null when there is no such row or its anchor count
// differs.
export interface AggregateKeySummary {
  glyph_key: string;
  variant: number;
  n_instances: number;
  laufform_dev_xh: number | null;
}

// Result of POST /hands/{hand_id}/aggregates/rebuild. `deleted` counts the
// hand's previous rows (the rebuild replaces wholesale), `skipped` the
// occurrences left out per reason ('anchor_shape', 'below_min_n').
export interface AggregateRebuildOut {
  hand_id: string;
  stored: number;
  deleted: number;
  skipped: Record<string, number>;
  keys: AggregateKeySummary[];
}

// One glyph whose Laufform row the apply step derived from the stored
// aggregate. `laufform_dev_xh` is measured BEFORE the write — the distance the
// apply just closed (null when no running form existed yet or its anchor count
// differed); `created` separates a first write from an update.
export interface AggregateApplyKeySummary {
  glyph_key: string;
  variant: number;
  n_instances: number;
  laufform_dev_xh: number | null;
  created: boolean;
}

// One aggregate the apply left alone. Reasons: 'laufform_variant' /
// 'non_base_variant' (only base-variant aggregates may feed the derived row —
// never itself), 'no_base_template' (the chart ductus prior is missing),
// 'anchor_count' (aggregate and chart row disagree, so the topology would not
// carry over) and 'foreign_hand' (the Eigner-Regel: this style's running form
// belongs to another hand).
export interface AggregateApplySkip {
  glyph_key: string;
  variant: number;
  reason: string;
  // Filled for `below_min_occurrences`, where the count IS the reason; null for
  // the reasons no number took part in.
  n_instances?: number | null;
  // Filled for `anchor_spike` (the row gate, messjournal.md §14 LF8): the
  // row's anchor spike ratio („Anker im leeren Papier") and the gate it
  // exceeded.
  spike_ratio?: number | null;
  spike_max?: number | null;
  // Filled for `head_deviation` (the head gate, §14 LF9): how far the row's
  // first stroke lands from the chart's landing direction, in degrees, and
  // the gate it exceeded.
  head_deviation?: number | null;
  head_max?: number | null;
  // Filled for `foreign_hand`: the hand the running-form row belongs to — its
  // own stamp, else the hand this style's plate is registered to. Null when
  // the registration names no single owner.
  owner_hand_id?: string | null;
}

// Result of POST /hands/{hand_id}/aggregates/apply-laufform — the ONE step that
// promotes learned statistics into what the engine actually writes.
// `excluded` names the glyph keys the request's own `glyph_keys` selection left
// out — the caller's decision, kept apart from `skipped` (which stays the
// endpoint's "could not" report). Empty when the request named no selection.
export interface AggregateApplyOut {
  hand_id: string;
  style_id: string;
  applied: AggregateApplyKeySummary[];
  skipped: AggregateApplySkip[];
  excluded: string[];
}

// One pooled coupling measurement (core/aggregate.py::_coupling_stats). `n` is
// the count behind THIS number and can be smaller than the row's
// `n_instances`: touching letters show no ink to read a height off.
export interface CouplingStat {
  median: number;
  mad: number;
  n: number;
}

// Pooled dissection QC of ONE pair aggregate (core/aggregate.py::
// _pair_mean_stats), same optional-key convention as AggregateMeanStats.
// `gen_chamfer` is the audit number this layer exists for: how far the
// GENERATED Übergang sits from the specimen skeleton (x-height units).
export interface PairAggregateMeanStats {
  gen_chamfer?: { mean: number; max: number };
  harvest_chamfer?: { mean: number; max: number };
  resid?: { mean: number; max: number };
  gap_ink_share?: number;
  // Histogram over the word plates vs. the pair drills.
  kinds?: Record<string, number>;
  n_specimens?: number;
  // Same names and frame as in PairInstanceMeasurements.
  tail_adapt?: CouplingStat;
  head_adapt?: CouplingStat;
  real_depart_y?: CouplingStat;
  real_arrive_y?: CouplingStat;
  target_exit_y?: CouplingStat;
  target_entry_y?: CouplingStat;
}

export interface PairAggregateHull {
  offset_mad?: [number, number];
  connector_mad?: Array<[number, number]>;
}

// One per-hand pair aggregate (Stufenplan H2). Mirrors PairAggregateOut in
// api/schemas.py — the median transition in the SAME frame as a glyph_pairs
// override and as every PairInstanceOut.geometry (template units relative to
// the left glyph's exit, baseline-locked, y up), so occurrences, median and
// override all draw in one sketch. `connector_center` is the per-point median
// of the arc-length-resampled centerlines and ends at `offset_center`.
// Read-only by design: no `apply` counterpart exists, the §4 generator stays
// the writing path's default.
export interface PairAggregateOut {
  left_key: string;
  right_key: string;
  offset_center: [number, number];
  connector_center: Array<[number, number]>;
  hull: PairAggregateHull;
  mean_stats: PairAggregateMeanStats;
  n_instances: number;
}

export interface PairAggregateKeySummary {
  left_key: string;
  right_key: string;
  n_instances: number;
  gen_chamfer_mean: number | null;
}

// Result of POST /hands/{hand_id}/pair-aggregates/rebuild; `skipped` reasons
// are 'fit_bad', 'geometry', 'below_min_n'.
export interface PairAggregateRebuildOut {
  hand_id: string;
  stored: number;
  deleted: number;
  skipped: Record<string, number>;
  pairs: PairAggregateKeySummary[];
}

// One filed Auftragskorb task (Werkbank W1). Mirrors WorkItemIn/WorkItemOut in
// api/schemas.py: `kind` decides which target fields are required ('letter' →
// glyph_key, 'pair' → left_key + right_key, 'word' → word or specimen_id), and
// specimen_kind/specimen_id must be sent TOGETHER or not at all (422 otherwise
// — an id without its namespace may point at nothing). 'note' is the
// target-less fourth kind: a general small thing whose whole content is the
// `note` text, so that is the field IT requires. Fully admin-gated.
export interface WorkItemIn {
  kind: WorkItemKind;
  glyph_key?: string | null;
  left_key?: string | null;
  right_key?: string | null;
  word?: string | null;
  specimen_kind?: SpecimenKind | null;
  specimen_id?: string | null;
  note?: string;
}

// The namespaces a specimen id may live in. Two are plates (the words.json
// namespace of the occurrences); `strip` is the third and is no plate at all —
// a written word BOX of the author's own hand, addressed `S0041/F02#2`
// (Vorgabe V7). It carries no `kind` of its own: a complaint about a written
// word is a word item wherever the word was written.
export type SpecimenKind = 'word' | 'pair' | 'strip';

// The marked level. The three doctrine levels, plus 'note' (no target and no
// writing-path stage — it closes on its resolution alone) and 'landmark' (one
// DETECTED structure of a letter: it reuses glyph_key, and the note's first
// line names which landmark, written by the Landmarken-Linse itself).
export type WorkItemKind = 'letter' | 'pair' | 'word' | 'note' | 'landmark';

// The stages of the writing path a complaint can be traced to
// (optimierungs-werkbank.md §3), in the triage order §5 prescribes. Mirrors
// WORK_ITEM_STAGES in api/schemas.py. `landmark_detector` is the one entry
// that names no writing step: the letter was right and the detector wrong.
export type WorkItemStage =
  | 'chart_ductus'
  | 'laufform'
  | 'join_rule'
  | 'composition'
  | 'pair_override'
  | 'word_trace'
  | 'landmark_detector'
  | 'not_reproducible';

// filed -> understood -> closed, plus the two exits: 'open' is also where a
// rejected restatement lands again, 'returned' means the author has to supply
// ground truth before anything can be fixed.
export type WorkItemStatus = 'open' | 'ack' | 'done' | 'returned';

export interface WorkItemOut {
  id: number;
  source_id: string;
  kind: WorkItemKind;
  glyph_key: string | null;
  left_key: string | null;
  right_key: string | null;
  word: string | null;
  specimen_kind: string | null;
  specimen_id: string | null;
  note: string;
  status: WorkItemStatus;
  // The working session's protocol (§5, Werkbank W4): what it understood the
  // task to be and whether it reproduced the complaint, written BEFORE it
  // changes anything; then the diagnosed stage and what changed.
  understanding: string | null;
  reproduced: 'yes' | 'no' | 'partly' | null;
  stage: WorkItemStage | null;
  resolution: string | null;
  acked_at: string | null;
  closed_at: string | null;
  created_at: string | null;
  updated_at: string | null;
}

// Partial update. The API enforces the protocol: 'ack' needs understanding +
// reproduced, 'done'/'returned' need a stored understanding, a stage and a
// resolution (422 otherwise). The UI only ever sends the way back to 'open' —
// the admin rejecting a restatement, which is always allowed.
export interface WorkItemUpdate {
  note?: string;
  status?: WorkItemStatus;
  understanding?: string;
  reproduced?: 'yes' | 'no' | 'partly';
  stage?: WorkItemStage;
  resolution?: string;
}

// Per-segment attribution row of a scored specimen (redesign R1b Stufe 2) —
// a connector row names the join (`pair`), a glyph row the letter; `penalty`
// is the row's headline component on the metric's saturation scale.
export interface WordSampleScoreSegment {
  kind: 'connector' | 'glyph';
  penalty: number;
  pair?: [string | null, string | null] | null;
  glyph_key?: string | null;
}

// Admin-only score of one specimen: the frozen wordbench ruler run on the
// SAME composition /write/word serves (loss = 0.45·transition +
// 0.35·coverage + 0.20·width, lower better; failed = a template hole scores
// 1.0). Mirrors the /word-samples/{id}/score response.
export interface WordSampleScoreOut {
  id: string;
  word: string;
  loss: number;
  failed: boolean;
  transition?: number;
  coverage?: number;
  width?: number;
  missing: string[];
  segments: WordSampleScoreSegment[];
}

// One letter-pair override (redesign R3). Mirrors GlyphPairOut/PairGeometry in
// api/schemas.py: `offset` is where the right glyph's entry lands relative to
// the LEFT glyph's exit (template units; the composer applies the horizontal
// part), `connector` is the join's centerline relative to the left glyph's
// exit, drawn verbatim instead of the generated Übergang. Only `approved`
// rows ever render; `provenance` = harvested (M4-fitted from a specimen,
// citing specimen_id) | authored (freehand in the pair editor).
export interface PairGeometry {
  offset: number[];
  connector: Array<[number, number]>;
}

export interface GlyphPairOut {
  left_key: string;
  right_key: string;
  variant: number;
  geometry: PairGeometry;
  provenance: 'harvested' | 'authored';
  provenance_source_id: string | null;
  specimen_id: string | null;
  approved: boolean;
}

export interface GlyphPairIn {
  geometry: PairGeometry;
  provenance: 'harvested' | 'authored';
  specimen_id?: string | null;
  approved: boolean;
  variant?: number;
}

// Practice-sheet-style guide lines (Hilfslinien) drawn over a glyph crop —
// same vocabulary as the worksheet rulers in lib/lineatur.ts. baseline + waist
// come from the bbox calibration; ascender/descender are toggleable; slant is
// one or more positionable, angled main lines. slant_deg is measured from the
// horizontal baseline (90° = upright; Kurrent um 1900 ~60-70°, the Loth 1866
// chart measures ~50°), matching source.slant_deg. slant_xs lists the baseline crossing of each slant line
// (all share slant_deg) — individually draggable for letters like m/n/u;
// slant_x is the single-line fallback. Mirrors GuideConfig in api/schemas.py.
export interface GuideConfig {
  slant_deg?: number | null;
  slant_x?: number | null;
  slant_xs?: number[] | null;
  show_ascender?: boolean;
  show_descender?: boolean;
}

// Item of GET /sources/{id}/bboxes/status — flags + layout scalars only. The
// public quiz gates its vocabulary on locked, the public Tafel lays its
// sheet out from the crop rect + baseline; the full BboxOut list would drag
// every mask/ink/patch blob over the wire for those few scalars.
export interface BboxStatusOut {
  glyph_key: string;
  locked: boolean;
  x0: number;
  x1: number;
  y0: number;
  y1: number;
  baseline_y: number;
}

export interface BboxOut {
  glyph_key: string;
  y0: number;
  y1: number;
  x0: number;
  x1: number;
  mask_strokes: MaskStroke[];
  // Manual ink brush (German: Tinten-Pinsel): the eraser's positive twin, same
  // {points, radius} shape, painted as ink before binarisation.
  ink_strokes: MaskStroke[];
  // Crop patches (German: eingesetzte Zelle): donor regions from elsewhere on
  // the same chart composited into the crop, for glyphs with no own cell (e.g.
  // ü/ö borrowing ä's umlaut). See Patch.
  patches: Patch[];
  baseline_y: number;
  midband_y: number;
  n_anchors: number;
  guides: GuideConfig;
  // Manual "done" marker: the glyph is finished, shown as complete on the chart
  // and protected from accidental edits. See ChartPage / the wizard's lock step.
  locked: boolean;
  // Per-glyph speck auto-fill (German: Lücken füllen): max enclosed-hole area
  // (px²) filled before skeletonisation; 0 = off.
  fill_holes_max_area: number;
}

export interface BboxIn {
  y0: number;
  y1: number;
  x0: number;
  x1: number;
  mask_strokes: MaskStroke[];
  ink_strokes: MaskStroke[];
  // Replace-semantics like ink_strokes: the client holds the full list and
  // resends it on every save, so an omitted/empty list clears the patches.
  patches: Patch[];
  baseline_y: number;
  midband_y: number;
  // Optional so an omitted value preserves the stored count (mirrors the API's
  // BboxIn): the server keeps bbox.n_anchors truthful to the derived canonical
  // after trace/resample, so routine bbox saves must not echo a stale value back.
  n_anchors?: number | null;
  guides?: GuideConfig;
  // Optional so an omitted value preserves the stored flag (mirrors guides).
  locked?: boolean;
  // Optional so an omitted value preserves the stored setting (mirrors locked).
  fill_holes_max_area?: number;
}

export interface StrokePoint {
  x: number;
  y: number;
  pressure?: number | null;
  t?: number | null;
  // Last sample of a stroke before the pen is lifted (German: Absetzen); the
  // next point starts a new stroke. Absent/false continues the stroke, so a
  // single-stroke path carries no markers. Mirrors StrokePoint in schemas.py.
  pen_up?: boolean;
}

export interface TraceRequest {
  glyph: string;
  raw_path: StrokePoint[];
  n_anchors?: number | null;
  variant?: number;
  // A locked glyph (Bbox.locked) rejects writes (423) unless this is set —
  // overriding the lock is an explicit, deliberate decision.
  force?: boolean;
}

// One end of a stroke: where the pen lands/leaves and in which direction.
// Mirrors EndPointOut in api/schemas.py. Rows authored before the coupling
// label was dropped still carry a `coupling` key in their stored JSON; nothing
// reads it (the coupling height is the composer's class rule).
export interface EndPointOut {
  xy: [number, number];
  tangent_deg: number;
}

export interface GlyphSummary {
  glyph_key: string;
  glyph: string | null;
  variant: number;
  advance: number | null;
  has_data: boolean;
}

export interface GlyphOut {
  glyph_key: string;
  glyph: string;
  variant: number;
  advance: number;
  entry: EndPointOut;
  exit_pt: EndPointOut;
  anchors: Array<[number, number]>;
  half_widths: number[];
  raw_path: StrokePoint[];
  trace_meta: Record<string, unknown>;
  measurements: Record<string, unknown>;
}

// ------------------------------------------------------------------ Landmarken
//
// The Landmarken-Linse (optimierungs-werkbank.md §8). Mirrors LandmarkOut /
// TemplateLandmarksOut / GlyphLandmarksOut in api/schemas.py. Every coordinate
// is in TEMPLATE units (baseline 0, midband 1, y up) — the frame WrittenGlyph
// draws in, so a marker lands on the ink instead of near it.

// What the structure detectors distinguish. 'retrace' | 'touch' | 'overlap'
// are the three meanings of ONE detector; 'overlap' is the merge indicator —
// a pass whose partner runs in a DIFFERENT pen stroke.
export type LandmarkKind = 'crossing' | 'retrace' | 'touch' | 'overlap' | 'lift' | 'corner' | 'loop';

export interface LandmarkOut {
  kind: LandmarkKind;
  // Counts within the kind — the handle a complaint names ("Kringel #1").
  index: number;
  x: number;
  y: number;
  // The kind's own measured values: a crossing's angle and the two pen strokes
  // that met, a loop's aperture and catalogue verdict, a zone's arc.
  numbers: Record<string, number | string | boolean | null>;
  // The path a zone covers; empty for a point landmark.
  points: Array<[number, number]>;
}

// A catalogue row NO loop of this row could be paired with — the honest half.
// The `t` is the standing case: three plate counters, no detected loop.
export interface CatalogueLoopOut {
  loop: number;
  size_class: string;
  state: string;
  d0_plate: number | null;
  occurrences: number | null;
  with_counter: number | null;
}

export interface TemplateLandmarksOut {
  variant: number;
  strokes: number;
  n_anchors: number;
  landmarks: LandmarkOut[];
  // The raster-free ductus loop finder's anchor ranges (core/aggregate.py
  // loop_ranges). Empty where it sees no loop at all — a finding, not a gap.
  loop_ranges: Array<[number, number]>;
  unmatched_catalogue: CatalogueLoopOut[];
}

// Which frozen Kringel catalogue answered, or why none did: it is read off ONE
// hand with ONE pen, so a foreign style gets no verdict rather than a guessed
// one.
export interface KringelCatalogueOut {
  available: boolean;
  style: string | null;
  root: string | null;
  pen_half_width_units: number | null;
}

export interface GlyphLandmarksOut {
  glyph_key: string;
  style_id: string;
  catalogue: KringelCatalogueOut;
  // The chart ductus (variant 0) and, where it exists, the derived Laufform.
  rows: TemplateLandmarksOut[];
}

// ---------------------------------------------------------------- Abzugs-Linse
//
// Where the Gleichzug metric takes its points off one letter
// (`core/quality_localize.py`, qualitaetsmetrik.md §5). Mirrors PenaltyPathOut /
// PenaltySiteOut / PenaltyCategoryOut / PenaltyPinOut / PenaltyFrameOut /
// PenaltySitesOut in api/schemas.py. Unlike the Landmarken above, everything
// here is in CROP PIXELS — the frame the ruler measured in: x right, y down,
// the pixel in column c and row r centred on (c, r). An overlay over the crop
// image (pixel c spans [c, c+1]) draws a point at (x + 0.5, y + 0.5) and a cell
// run as the rect (x, y, width, 1).

// The six deductions, keyed like the metric's `components`.
export type PenaltyCategoryKey = 'smoothness' | 'verticality' | 'corner' | 'collinearity' | 'retrace' | 'coverage';

// A named polyline of a site — a run, a fitted line, an approach, a whisker.
// `values` (when present) runs along `points`: the per-sample share of a Glätte
// segment or a Geo run, the signed x-deviation of a Senkrechte run.
export interface PenaltyPathOut {
  role: string;
  points: Array<[number, number]>;
  values: number[];
}

// One Abzugsstelle — or, with `x`/`y` null, the honest part without a place.
// `value` is the site's part of its category's number, apportioned to four
// places so the parts add up to that number exactly; `exact` says whether it
// is the literal term (Ecken, Kreuzungsflucht, Doppelzug) or a proportional
// share. `points_est` is the linearised score cost — for ranking and detail
// only, never the number shown for a category. `cells` are pixel runs
// `[x, y, width]`. `index` is the handle a complaint names.
export interface PenaltySiteOut {
  index: number;
  kind: string;
  value: number;
  share: number;
  exact: boolean;
  points_est: number;
  x: number | null;
  y: number | null;
  numbers: Record<string, number | string | boolean | null>;
  paths: PenaltyPathOut[];
  cells: Array<[number, number, number]>;
}

// One deduction category. `value` is the component as the metric computed it
// today (not the stamp); `applicable` false means „nicht anwendbar", never a
// measured 0; `in_sync` false means the map was dropped and the whole value is
// one unlocated site. `parts` splits Deckungslücke into dice · chamfer · geo;
// `context_*` is drawn AROUND the sites (Glätte corner windows, Doppelzug zone).
export interface PenaltyCategoryOut {
  value: number;
  applicable: boolean;
  in_sync: boolean;
  exact: boolean;
  points_est: number;
  sites: PenaltySiteOut[];
  numbers: Record<string, number | string | boolean | null>;
  parts: Record<string, number>;
  context_paths: PenaltyPathOut[];
  context_cells: Array<[number, number, number]>;
}

// One of the five costliest LOCATED sites across all categories.
export interface PenaltyPinOut {
  rank: number;
  category: PenaltyCategoryKey;
  index: number;
  points_est: number;
  x: number;
  y: number;
}

// The crop the metric scored: its pixel size and the x-height in pixels.
export interface PenaltyFrameOut {
  width: number;
  height: number;
  unit_px: number;
}

// GET /sources/{id}/templates/{glyph_key}/penalty-sites — the chart row
// (variant 0) only. For a script whose metric has no deduction categories
// (Kurrent, Offenbacher) `sites` is null, `reason` says why and every measured
// field is null too: the two metrics are never mixed. `stamped` is what the
// derivation stored (the „gespeichert" line); `components` is today's re-score
// the sites add up to.
export interface PenaltySitesOut {
  glyph_key: string;
  style_id: string;
  variant: number;
  metric: string | null;
  reason: string | null;
  stamped: Record<string, number> | null;
  score: number | null;
  components: Record<string, number> | null;
  applicable: Record<string, number> | null;
  frame: PenaltyFrameOut | null;
  centerline: Array<Array<[number, number]>> | null;
  sites: Record<PenaltyCategoryKey, PenaltyCategoryOut> | null;
  pins: PenaltyPinOut[];
}

// Render subset served by the public write endpoints (GET …/write/glyphs):
// exactly what the "as written" surfaces (WrittenGlyph/WrittenWord/WrittenSheet)
// draw — template-frame silhouettes + centerlines in writing order, resolved
// widths, lineature guides, and the §4 connection metadata for word
// composition. The admin /diagnostic payload (DiagnosticData) is a superset,
// so admin callers can hand their payload to the same renderers.
export interface GlyphRenderData {
  // Set on batch items so the client can key the response; absent on payloads
  // embedded in admin responses.
  glyph_key?: string;
  anchors_template: Array<[number, number]>;
  half_widths_template: number[];
  // Preferred silhouette: per pen-stroke a list of rings (exterior + holes)
  // from the backend capsule union — render all rings of one stroke as a
  // single path with fill-rule evenodd. Falls back to outline_polygons.
  outline_paths?: Array<Array<Array<[number, number]>>>;
  // Legacy ribbon fallbacks — only present on admin /diagnostic payloads.
  outline_polygon?: Array<[number, number]>;
  outline_polygons?: Array<Array<[number, number]>>;
  // One centerline polyline per pen-stroke, in writing order, running down the
  // spine of the matching silhouette. Drives the animated "as written" reveal.
  centerlines_template?: Array<Array<[number, number]>>;
  template_guides: { baseline: number; midband: number; ascender: number; descender: number };
  // Connection points for word composition (architektur.md §4): the renderer
  // places each glyph along the baseline and draws the Übergang from glyph A's
  // `exit_pt` to glyph B's `entry`. `xy` is in the same template frame as
  // `anchors_template`. Optional for back-compat with older payloads.
  entry?: EndPointOut;
  exit_pt?: EndPointOut;
  advance?: number | null;
}

// GET …/write/glyphs?keys=… — batch render payloads; keys without a canonical
// land in `missing` instead of failing the batch.
export interface WriteGlyphsOut {
  glyphs: GlyphRenderData[];
  missing: string[];
}

// One stroke/connector of a composed word, in the composed word frame (y up),
// in writing order. A glyph stroke carries filled silhouette `rings`; a
// connector carries a constant `stroke_width` — except under a broad-nib
// style, where generated strokes ship their swept-nib silhouette as `rings`
// too (rings win: an item with rings is filled, never stroked). Both carry
// the `centerline` the renderer sweeps its reveal mask along (`mask_width`
// wide). `lift` = a pen lift precedes this item (short pause); `diacritic`
// marks the deferred floating marks (i-dot, u-bow, umlaut) flushed after the
// word body.
export interface DrawItemOut {
  centerline: Array<[number, number]>;
  // One stroke's silhouette rings (exterior + holes, drawn evenodd).
  rings?: Array<Array<[number, number]>>;
  stroke_width?: number;
  mask_width: number;
  lift: boolean;
  diacritic?: boolean;
}

// GET …/write/word?text=… — the whole word/line composed server-side
// (core.shaping + core.compose): shaping, placement and the generated
// Übergänge in one cacheable request; the client only animates the items.
export interface ComposedWordOut {
  text: string;
  items: DrawItemOut[];
  bounds: { min_x: number; max_x: number; min_y: number; max_y: number };
  // Lineature levels (from the first rendered glyph; all share the style ratio).
  guides: GlyphRenderData['template_guides'] | null;
  // glyph_keys that could not be placed (no canonical) — surfaced so callers
  // can flag the letters; closed-set ligatures already decomposed server-side.
  missing: string[];
}

export interface DiagnosticData extends GlyphRenderData {
  crop_size: { w: number; h: number };
  skeleton_polyline_px: Array<[number, number]>;
  anchors_px: Array<[number, number]>;
  half_widths_px: number[];
  // First polygon, kept for older clients (identical to outline_polygons[0]).
  outline_polygon: Array<[number, number]>;
  // One filled outline polygon per pen-stroke — a pen lift is a real gap, not a
  // bar bridging the two strokes.
  outline_polygons: Array<Array<[number, number]>>;
  baseline_y_crop: number;
  midband_y_crop: number;
  slant_deg: number;
  // Anchor indices sitting exactly on detected within-stroke reversal corners
  // (Umkehrpunkte) — rendered with distinct markers. Optional for back-compat.
  corner_anchors?: number[];
}

// Image-space quality of a template vs its crop (served by GET .../quality).
// One of two shapes depending on the style's metric, sharing the headline keys:
//   - Kurrent (core/quality.py::template_quality_metrics): geo_rmse_px, width_tv_*, waviness_ratio
//   - Sütterlin (core/quality_suetterlin.py::suetterlin_quality_metrics): naturalness, gate, components
// The metric-specific fields are optional; presence of `naturalness` discriminates.
export interface QualityData {
  iou: number;
  dice: number;
  chamfer_mean_px: number;
  chamfer_p95_px: number;
  pred_area_px: number;
  ink_area_px: number;
  // Aggregate 0–100 (higher better) and its complement (lower better).
  score: number;
  loss: number;
  n_samples: number;
  // Kurrent (pressure/Schwellzug) metric only.
  geo_rmse_px?: number;
  width_tv_rendered_px?: number;
  width_tv_ink_px?: number;
  waviness_ratio?: number;
  // Sütterlin (Gleichzug) naturalness metric only.
  gate?: number;
  naturalness?: number;
  geo_db_rmse_px?: number;
  components?: {
    smoothness: number;
    verticality: number;
    corner: number;
    collinearity: number;
    retrace: number;
    coverage: number;
    naturalness: number;
  };
}

// Item of GET /sources/{id}/templates/quality — the score the derivation
// stamped onto the row (trace_meta.quality), i.e. the quality AT AUTHORING
// TIME, not a re-score with today's metric. Cheap for a whole alphabet exactly
// because nothing is recomputed; the per-glyph QualityComparison below is the
// one that re-derives. Null for rows traced before the metric existed.
// The list covers EVERY variant of the style. A derived Laufform row (variant
// 100) inherits the chart row's trace_meta, so it repeats the chart form's
// score — filter to variant 0 unless you mean exactly that.
export interface TemplateQualityOut {
  glyph_key: string;
  variant: number;
  quality: QualityData | null;
}

// GET .../quality payload: what the DB holds vs what a fresh re-derivation
// with the current pipeline code would achieve (dry run, nothing written).
export interface QualityComparison {
  stored: QualityData;
  candidate: QualityData | null;
  candidate_refine: Record<string, unknown> | null;
}

// One variant of the POST .../trace-preview dry run: a DiagnosticData-shaped
// render payload (WrittenGlyph consumes it directly) plus its quality score
// and the crop-pixel silhouette (per-stroke rings) for the comparison/overlay.
export interface WrittenPreviewData extends DiagnosticData {
  quality?: QualityData | null;
  refine?: Record<string, unknown> | null;
  // Per pen-stroke a list of rings (exterior + holes, evenodd) in crop pixels —
  // drawn beside / over the crop image in the wizard's Optimieren step.
  silhouette_px?: Array<Array<Array<[number, number]>>>;
}

// POST .../trace-preview payload: the drawn Weg derived once raw (measured
// only) and once optimized — nothing written; the wizard compares both.
export interface TracePreviewOut {
  raw: WrittenPreviewData;
  refined: WrittenPreviewData;
}

export interface FitMeta {
  // Residual-based verdict (geo RMSE within tolerance) — what the UI shows.
  converged: boolean;
  // Mirror of `converged` kept for older payload consumers.
  success: boolean;
  // Raw scipy stop status — debugging only; it anti-correlates with quality.
  optimizer_success: boolean;
  message: string;
  iterations: number;
  n_evaluations: number;
  geo_rmse_px: number;
  geo_rmse_px_initial: number;
  width_rmse_px: number;
  // Skeleton→template distance: high values mean parts of the original ink
  // are not covered by the fitted template.
  coverage_rmse_px: number;
  reg_energy: number;
  max_anchor_delta: number;
  lambda_reg: number;
  width_weight: number;
  coverage_weight: number;
  n_samples: number;
}

export interface FitData {
  glyph: string;
  advance: number;
  anchors: Array<[number, number]>;
  half_widths: number[];
  entry: EndPointOut;
  exit_pt: EndPointOut;
  fit: FitMeta;
  half_widths_px: number[];
  crop_size: { w: number; h: number };
  skeleton_polyline_px: Array<[number, number]>;
  fitted_polyline_px: Array<[number, number]>;
  canonical_polyline_px: Array<[number, number]>;
  // Index of each pen-stroke's first sample in the polylines, so the overlay can
  // draw separate strokes instead of bridging a pen lift. [0] => one stroke.
  polyline_stroke_starts: number[];
  // Filled silhouette of the fit in crop pixels: per pen-stroke a list of
  // rings (exterior + holes, evenodd) — overlay on the crop to judge whether
  // the fitted ink covers the original.
  fitted_outline_px?: Array<Array<Array<[number, number]>>>;
  placement: { x_origin_px: number; baseline_y_px: number; unit_px: number };
}

// ------------------------------------------------------------------ Eigenhand
//
// The own-hand capture chain's bookkeeping (api/routers/eigenhand.py). German
// field names appear where the project's own counting units do (`belege`,
// `erstbeleg`, `ausbau`, `quoten`) and where a value is Kartei data rather
// than an invented identifier (`belegt` · `unterwegs` · `geplant`).

export interface EigenhandHands {
  hands: string[];
  styles: string[];
}

export interface EigenhandKey {
  key: string;
  belege: number;
  planned: number;
}

export interface EigenhandBucket {
  covered: number;
  possible: number;
  belege: number;
  keys: EigenhandKey[];
}

export interface EigenhandJoin {
  item: string;
  belege: number;
  planned: number;
}

/**
 * One local step the server can see is due — the Übergabekarte's data.
 *
 * `id` names the rule in `core/eigenhand/faellig.py`, `befehl` is the command
 * as it has to be typed, `params` are the numbers the German copy
 * interpolates. What is English is the CONTENT that is code — the rule ids and
 * the command strings; the field names stay the ones the eigenhand payloads
 * use (`faellig`, `quoten`, `pfade`), because this file is hand-synced with
 * `api/schemas.py`. The copy lives in the locale keyed by `id`
 * (`sections/admin/eigenhand/uebergabe.ts`), so a rule this bundle does not
 * know renders no card rather than a blank one.
 */
export interface EigenhandFaellig {
  id: string;
  befehl: string;
  params: Record<string, string | number>;
}

export interface EigenhandBestand {
  hand: string;
  style: string;
  strips: { total: number; belegt: number; unterwegs: number; geplant: number };
  fassungen: { angenommen: number; verworfen: number; zurueckgezogen: number };
  sheets: { printed: number; last: string | null };
  glyphs: Record<string, EigenhandBucket>;
  joins: { covered: number; possible: number; belege: number; rows: EigenhandJoin[] };
  quoten: {
    items: number;
    erstbeleg: number;
    erstbeleg_share: number;
    erstbeleg_weighted: number;
    soll_belege: number;
    ausbau: number;
    ausbau_share: number;
    ausbau_weighted: number;
  } | null;
  queue: string[];
  redo: string[];
  /** The local steps that are due for this hand, in the order they run. */
  faellig: EigenhandFaellig[];
  /** The hand's own pen — median half width in x-heights, `null` while nothing is measured. */
  nib_median: number | null;
  /** How many measured Fassungen that median rests on. */
  nib_readings: number;
}

export interface EigenhandPrintRequest {
  hand: string;
  style?: string;
  sheets?: number;
  rows?: number;
  repeat?: number;
  strips?: string[];
  hints?: boolean;
  date?: string;
}

export interface EigenhandPrinted {
  hand: string;
  style: string;
  sheets: Array<{ sheet: string; strips: string[]; bytes: number }>;
}

// A hand's STANDING setup — nib, ink, paper, capture device. Typed once and
// read back by every import: they are photometric parameters of a whole
// campaign, and a change mid-campaign splits the corpus into cohorts.
export interface EigenhandSetup {
  hand: string;
  style: string;
  label: string | null;
  feder: string | null;
  tinte: string | null;
  papier: string | null;
  geraet: string | null;
  note: string | null;
  updated_at: string | null;
}

// Every hand's standing setup at once (GET /eigenhand/setups). Mirrors
// EigenhandSetupsOut in api/schemas.py.
export interface EigenhandSetupList {
  setups: EigenhandSetup[];
}

// One word box of a strip with the coverage items its word carries — what
// lets the view walk from a glyph or join cell to the written words holding
// it. `index` is the box's position in the row, the address of a word crop.
export interface EigenhandStripBox {
  index: number;
  word: string;
  items: string[];
  // Where the box sits in the stored strip — [x0, y0, x1, y1] in strip pixels,
  // derived server-side from the printed Bogen layout with the same arithmetic
  // the word-crop route cuts with. It is what places a Streifen-Pfad over a
  // WORD crop: the stored registration is the STRIP's frame, a crop's frame is
  // that minus this rectangle. `null` for a Bogen printed before the cut
  // geometry existed.
  rect_px?: number[] | null;
  // The PRINTED ruling of the box in those same strip pixels — NOMINAL, where
  // the writer was asked to write rather than where the hand wrote. It is the
  // frame the strip editor draws in for a box that carries no Bahn yet (and
  // labels „Saat"); a box WITH one uses the Bahn's own stored registration.
  nominal_baseline_row?: number | null;
  nominal_xh_px?: number | null;
}

// One written word's followed pen path — the Streifen-Pfad of one box. The
// strokes live in the word's own units (baseline 0, midband 1, x from the
// word's origin), which is the SAME frame `WordInstanceOut.strokes` uses, so
// one overlay component draws both surfaces. `registration_px` maps them into
// the STRIP's pixels: px = (u·xh_px + tx, baseline_row + ty − v·xh_px).
//
// `verfahren` + `erzeugt_am` are the provenance the card shows; `flecken_n` is
// the size of the Fleckenmaske the path was followed under, so a later brush
// edit reads as „Maske geändert" instead of drawing an old path over corrected
// pixels.
export interface EigenhandPfadRegistration {
  tx: number;
  ty: number;
  baseline_row: number;
}

// Since Streifen-Pfad format 2 an entry may also say that a box carries NO
// path, and why: the four situations that used to be one indistinguishable
// state „kein Eintrag" (`grund`), plus the letter boundaries of a path as a
// checked field with their provenance. A row written under format 1 answers
// `null` for all four — the list is one list, and a reader tells the two kinds
// apart by `status`, never by an empty `strokes`.
export type EigenhandPfadStatus = 'ok' | 'skipped';
export type EigenhandPfadGrund = 'not_selected' | 'no_geometry' | 'unauthored' | 'gave_up' | 'other';
export type EigenhandPfadSpanHerkunft = 'auto' | 'authored';

export interface EigenhandPfadSpan {
  stroke: number;
  slot: number;
  first: number;
  last: number;
  herkunft: EigenhandPfadSpanHerkunft;
}

export interface EigenhandPfad {
  box_index: number;
  word: string;
  status: EigenhandPfadStatus | null;
  grund: EigenhandPfadGrund | null;
  detail: string | null;
  strokes: number[][][];
  letter_spans: EigenhandPfadSpan[] | null;
  // Null on a SKIP only: a box refused before anything was registered has
  // neither frame nor scale. Anything that draws a path takes the narrowed
  // `EigenhandBahn` instead of checking twice (`eigenhand/pfadBahnen.ts`).
  registration_px: EigenhandPfadRegistration | null;
  xh_px: number | null;
  verfahren: string;
  konfiguration: Record<string, unknown>;
  meta: Record<string, unknown>;
  erzeugt_am: string | null;
  flecken_n: number | null;
}

// `pfade: null` means nobody has followed this Fassung yet — NOT the same as
// an empty list („followed, nothing found"), the same distinction the
// Fleckenmaske draws.
export interface EigenhandPfadList {
  hand: string;
  strip: string;
  fassung: string;
  format: number;
  pfade: EigenhandPfad[] | null;
  boxes: EigenhandStripBox[];
}

// A Bahn list together with the `ETag` the same answer carried — the token a
// per-box write echoes in `If-Match`. Paired in one value rather than left to
// the caller to keep side by side, because a token belonging to another
// reading is worse than none: it turns every save into a 412 or, if it happens
// to be the newer one, writes over a list nobody looked at. `etag` is null only
// where an intermediary dropped the header; a save then has nothing to send and
// the caller re-reads rather than writing blind.
export interface EigenhandPfadListWithEtag {
  list: EigenhandPfadList;
  etag: string | null;
}

// Die Tintentreue — „folgt der Bahn die Tinte?" per word box, DERIVED on read
// from the sensors the follower stored (`core/eigenhand/tintentreue.py`).
// Three measured steps and ONE grey state: grey is the absence of a
// measurement, not a fourth step, so it carries its reason in `grund` („kein
// Eintrag" · „übersprungen: …" · „von Hand gezeichnet" · „Maske geändert" ·
// „Format 1 — unvollständig gemessen" · „unvollständig gemessen"). Where a
// step WAS measured, `grund` is the name of the sensor that decided it.
//
// No scalar travels, on purpose — a step, the naming sensor and the raw
// readings. `vorlaeufig` says the thresholds are still the borrowed ones (no
// blind round on this hand yet), and a surface has to say so rather than imply
// a calibration that has not happened.
export type EigenhandTintentreueStufe = 'folgt' | 'folgt teils' | 'folgt nicht' | 'nicht beurteilt';

// `stufe` is null where the sensor has no reading OR no bound — told apart by
// `wert`, and neither counts as green. `soll` is filled for the Absetzer only.
export interface EigenhandTintentreueSensor {
  name: string;
  wert: number | null;
  soll: number | null;
  gruen: number | null;
  gelb: number | null;
  stufe: number | null;
}

export interface EigenhandTintentreue {
  stufe: EigenhandTintentreueStufe;
  grund: string;
  gemessen: boolean;
  sensor: string | null;
  sensoren: EigenhandTintentreueSensor[];
  format: number;
  schwellen_stand: string;
  vorlaeufig: boolean;
}

// A Fassung gets a COUNTER („3 von 4 Kästen folgen"), never an Ampelfarbe of
// its own (author decision E, 2026-09-20) — a second verdict beside the
// Streifen-Befund over the same Fassung is exactly what was refused. Counted
// over ALL boxes of the Fassung, never over the ones a filter left standing.
export interface EigenhandKastenzaehler {
  kaesten: number;
  gemessen: number;
  folgt: number;
  von_hand: number;
}

// One word box's STATE — everything but the Bahn itself. `verfahren`,
// `erzeugt_am` and `flecken_n` are null where the box carries no entry;
// `status`/`grund`/`detail` additionally where the row was written under
// Streifen-Pfad format 1, which had no Skip-Eintrag.
//
// `absetzer_soll` is the number of joined runs the script writes this word in
// — BODY runs only, no Markenzüge, which is what a surface labels „Absetzer
// (Körper)". Server-side so the editor's target and the Absetzer sensor cannot
// disagree. `stale` says the entry was followed under a Fleckenmaske of a
// different size than the Fassung carries today, and `offen` whether the box
// is still Nachfahr-work (the rule lives in `api/routers/eigenhand.py`).
//
// `letter_spans_n` counts the stored letter boundaries, `letter_spans_authored_n`
// those the author corrected by hand — counts of SPANS, not of letters.
// Optional because app and API deploy separately: an API one release behind
// answers without them, and the reader then says „none" rather than `NaN`.
export interface EigenhandPfadBox {
  box_index: number;
  word: string;
  absetzer_soll: number;
  status: EigenhandPfadStatus | null;
  grund: EigenhandPfadGrund | null;
  detail: string | null;
  verfahren: string | null;
  erzeugt_am: string | null;
  flecken_n: number | null;
  letter_spans_n?: number;
  letter_spans_authored_n?: number;
  stale: boolean;
  offen: boolean;
  tintentreue: EigenhandTintentreue;
}

export interface EigenhandPfadFassung {
  strip: string;
  fassung: string;
  sheet: string;
  row_index: number;
  // The ROW's own marker, never the constant this API writes.
  format: number;
  // False says nobody has followed this Fassung — not the same as „followed
  // and this box got nothing".
  gefolgt: boolean;
  zaehler: EigenhandKastenzaehler;
  kaesten: EigenhandPfadBox[];
}

// Which word boxes of one hand are in which state, hand-wide and without a
// single point of a Bahn on the wire (GET /eigenhand/pfade/{hand}). The points
// stay behind the per-Fassung read, one Fassung at a time.
export interface EigenhandPfadBoxes {
  hand: string;
  fassungen: EigenhandPfadFassung[];
}

// One circle of a Fleckenmaske — millimetres from the strip crop's own
// top-left corner, never page coordinates. `quelle` says who put it there:
// `auto` the detector at import time, `hand` the workbench's brush. The mask
// is DATA — the filed strip keeps every byte it was captured with, and the
// server paints local paper into these circles on read.
export type EigenhandFleckQuelle = 'auto' | 'hand';

export interface EigenhandFleck {
  x_mm: number;
  y_mm: number;
  r_mm: number;
  quelle: EigenhandFleckQuelle;
}

// One stored strip — metadata only. The pixels come from the image route,
// which is admin-gated and uncacheable (reserved own-hand dataset).
export interface EigenhandStrip {
  strip: string;
  fassung: string;
  sheet: string;
  row_index: number;
  width_px: number;
  height_px: number;
  dpi: number;
  crop_origin_mm: number[];
  sha256: string;
  bytes: number;
  words: string[];
  boxes: EigenhandStripBox[];
  befund?: EigenhandBefund | null;
  // `null` where nobody has looked at this Fassung yet — which is NOT the same
  // as an empty list („looked, nothing to erase").
  flecken?: EigenhandFleck[] | null;
}

// One Fassung's Streifen-Befund — a SUGGESTION, never a status. Everything
// here is derived server-side from the stored measurement (`core/eigenhand/
// befund.py`): `rang` is the Fassung's place among the accepted Fassungen of
// its strip, `abgeloest_von` the later one that scores better. The nested
// readings stay loose records because they are numbers for a tooltip, not a
// contract the view branches on; `vorschlag` and `grund` are what it shows.
export type EigenhandVorschlag = 'sauber' | 'brauchbar' | 'neu schreiben';

export interface EigenhandBefund {
  vorschlag: EigenhandVorschlag;
  grund: string;
  guete: number;
  nib: Record<string, number | string | null>;
  unstetigkeit: Record<string, number | null>;
  kringel: Record<string, unknown>;
  duktus: Record<string, number>;
  deckung: Record<string, number>;
  lesbarkeit: Record<string, number>;
  rang: number | null;
  von: number | null;
  abgeloest_von: string | null;
}

export interface EigenhandStripList {
  hand: string;
  strips: EigenhandStrip[];
}

// The listing's filter: a word (case-insensitive substring) and/or an item —
// a bare glyph key (`a`, every position), a positioned one (`a@medial`) or a
// join (`a>b`). Mirrors the query parameters of GET /eigenhand/strips/{hand}.
export interface EigenhandStripFilter {
  wort?: string;
  item?: string;
}

// --- /statistik: the three public tiles (api/routers/stats.py) -------------
// Hand-synced with the Pydantic models: VisitorsResponse in
// api/plausible_visitors.py, MachineReadersResponse in
// api/machine_reads_query.py, SharedLinksResponse in api/shared_links.py.
// Every answer carries a `status`; only `ok` carries numbers. The page never
// trusts these shapes blindly — sections/statistik/readers.ts reads them
// tolerantly (an older or newer API, a foreign body), because each tile has
// to load and fail on its own (docs/proposals/statistik-seite.md §7).

export type StatsStatus = 'ok' | 'not_configured' | 'unavailable';

// One day of the Plausible site's time zone (`timezone`, not UTC).
// `engaged` null = not counted: before `engaged_since`, or the engaged query
// failed — never the same as 0.
export type VisitorPoint = {
  date: string;
  visitors: number;
  visits: number;
  engaged: number | null;
};

// Sums over the COUNTED days only; both add up DAILY unique visitors.
export type VisitorTotals = {
  engaged: number;
  visitors: number;
  counted_days: number;
};

export type VisitorsResponse = {
  status: StatsStatus;
  days: number;
  timezone: string;
  engaged_since: string;
  points: VisitorPoint[];
  totals: VisitorTotals;
  generated_at: string;
};

// One UTC day: verified, served, live reads by audience; `unverified` is the
// same reads by a named vendor without a verdict, never part of the three.
export type MachineReaderPoint = {
  date: string;
  for_person: number;
  index_training: number;
  search: number;
  unverified: number;
};

export type MachineReaderTotals = {
  for_person: number;
  index_training: number;
  search: number;
  unverified: number;
};

export type MachineReadersResponse = {
  status: StatsStatus;
  days: number;
  points: MachineReaderPoint[];
  totals: MachineReaderTotals;
  generated_at: string;
};

export type SharedLinksDay = {
  date: string;
  verified: number;
  unverified: number;
};

export type SharedLinksPlatform = {
  platform: string;
  verified: number;
  unverified: number;
};

export type SharedLinksPage = {
  page: string;
  route: string;
  verified: number;
  unverified: number;
};

// `verified` is the main number, `unverified` stands beside it and is never
// added in. `platforms`/`pages` list only entries with a verified fetch.
export type SharedLinksResponse = {
  status: StatsStatus;
  window_days: number;
  verified: number;
  unverified: number;
  days: SharedLinksDay[];
  platforms: SharedLinksPlatform[];
  pages: SharedLinksPage[];
  generated_at: string;
};
