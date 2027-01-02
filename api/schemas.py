"""Pydantic wire types — request/response bodies for the FastAPI routers."""

from datetime import datetime
from typing import Annotated, Any, Literal, get_args

from pydantic import BaseModel, ConfigDict, Field

from core.eigenhand.pfad import MAX_SLOT, PFAD_FORMAT


# Anchor-count bound, shared by BboxIn / TraceRequest / ResampleRequest: below 4
# the resampler breaks (single-sample linspace / negative counts), far above it
# the anchor JSONB and the SVG renderers blow up. 1000 is generous headroom over
# the ~50 norm (see core.pipeline.DEFAULT_N_ANCHORS).
NAnchors = Annotated[int, Field(ge=4, le=1000)]


# ----------------------------------------------------------------------- Style / Hand


class StyleOut(BaseModel):
    """A script family / base template (Grundvorlage): Kurrent, Sütterlin, Offenbacher."""

    id: str
    name: str
    width_resolver: str
    default_slant_deg: float
    default_style_ratio: list[float]
    description: str | None = None
    # Whether a teaching-chart source exists for this style yet (only then can
    # the admin author templates against it). Kurrent (Loth 1866) is authorable;
    # Sütterlin/Offenbacher exist as rows but have no chart bytes yet.
    authorable: bool = False


class QuizWordOut(BaseModel):
    """A reading-drill word: the clean answer form plus form-similar distractors.

    `fugen` is the optional render form with a `|` morpheme marker (round
    Schluss-s in compounds); `note` glosses dated/rare words in the reveal.
    """

    word: str
    distractors: list[str]
    # Constrained to the two seeded tags (mirrors app/src/lib/api/types.ts).
    era: Literal["modern", "historic"]
    note: str | None = None
    fugen: str | None = None


class LesartSwapOut(BaseModel):
    """One differing letter between the guess and a reading."""

    index: int
    from_: str = Field(alias="from")
    to: str

    model_config = ConfigDict(populate_by_name=True)


class LesartReadingOut(BaseModel):
    """A real word the guess could be read as: same length, every differing
    letter a documented look-alike. `bank` marks the project's own curated
    words (quiz bank); `cost` sums the look-alike distances (1 per documented
    pair)."""

    word: str
    bank: bool
    cost: int
    swaps: list[LesartSwapOut]


class LesartDictionaryOut(BaseModel):
    """Which vocabulary build answers: its source label and size. `stale` is
    true when the build was bucketed by an older look-alike fold than the one
    the read now folds a guess with (`core.lesarten.key_marker`) — the words
    are still there, but a guess whose bucket the newer pair changed cannot
    reach them until `tools.lesarten.sync` has loaded a fresh generation."""

    source: str
    forms: int
    sha256: str
    stale: bool = False
    updated_at: datetime | None = None


class LesartenOut(BaseModel):
    """GET /lesarten?text=… — the readings of one guessed word."""

    text: str
    readings: list[LesartReadingOut]
    # None while no vocabulary has been loaded (a dev checkout, a fresh DB).
    dictionary: LesartDictionaryOut | None = None


class LesartGenerationIn(BaseModel):
    """Open a new vocabulary generation — the source label and the content
    hash of the build about to be loaded (tools.lesarten.sync)."""

    source: str = Field(min_length=1, max_length=200)
    sha256: str = Field(min_length=64, max_length=64)


class LesartGenerationOut(BaseModel):
    generation: int


class LesartFormsIn(BaseModel):
    """One batch of words for a generation: [word, bank] pairs. The server
    computes every bucket key itself (core.lesarten.lesart_key), so the tool
    and the query can never disagree on the key."""

    # No driver bound applies here any more: the repository pages its
    # `INSERT … ON CONFLICT DO NOTHING` into statements that stay under
    # asyncpg's 32 767 bind parameters, whatever a batch's size. What is left
    # is request size and time — 20 000 words are ~400 KB of JSON and load in
    # well under a second, far inside Cloudflare's 100 s origin timeout — so
    # the tool's batch stays 20 000 and this bound stays its ceiling.
    words: list[tuple[str, bool]] = Field(max_length=20_000)


class LesartFormsOut(BaseModel):
    generation: int
    inserted: int
    total: int


class HandOut(BaseModel):
    """One writer."""

    id: str
    style_id: str | None = None
    label: str
    era: str | None = None
    note: str | None = None


# ----------------------------------------------------------------------- Source


class ChartSize(BaseModel):
    w: int
    h: int


class SourceOut(BaseModel):
    id: str
    style_id: str
    hand_id: str | None = None
    kind: str
    title: str
    license: str
    chart_path: str
    chart_size: ChartSize
    # Resolved: the per-source override if set, else the style default.
    style_ratio: list[float]
    slant_deg: float
    attribution: str | None = None
    origin_url: str | None = None
    note: str | None = None


class PenOut(BaseModel):
    """The source-pooled writing instrument, flattened (`core.widths.PenStyle`).

    `pressure` carries only `hairline_half` (the pooled Haarstrich half-width);
    `broad_nib` only the three `nib_*` fields (Bandzugfeder calibration). A
    `constant` style has no pen — the pooled Gleichzug nib is its own scalar.
    """

    kind: str
    hairline_half: float | None = None
    nib_width_units: float | None = None
    nib_angle_deg: float | None = None
    nib_edge_fraction: float | None = None


class RenderContextOut(BaseModel):
    """Everything the render path resolves for one source before it draws
    (`api.rendering.RenderContext`), at FULL float precision.

    Admin-gated: the pooled nib/pen is measured geometry pooled over every
    authored template of the source (quellen-und-rechte.md §5), and the public
    surfaces need none of it — they consume the finished `/write` payloads,
    where the numbers are rounded to the 4 decimals the renderer draws at. This
    read exists for the tooling that must REPRODUCE a render bit-for-bit
    offline (`tools/wordbench/fetch_fixtures.py`): a 5th-decimal nib difference
    flips knife-edge ink-clearance decisions and jitters glyph placement, so
    the readback off a rounded payload is not precise enough.
    """

    style_id: str
    style_ratio: list[float]
    slant_deg: float
    width_resolver: str
    # Pooled Gleichzug nib (constant styles only), unrounded; null otherwise or
    # when nothing is traced for the source yet.
    constant_nib_units: float | None = None
    pen: PenOut | None = None


class WordSampleOut(BaseModel):
    """One connected-writing specimen (word or letter pair) from a source's
    `words.json` sidecar — metadata only; the crop bytes come from the sibling
    `/word-samples/{sample_id}/crop` endpoint. `baseline_y`/`midband_y` are
    crop-local pixels so a client can register an engine-written overlay
    (scale = baseline_y − midband_y px per x-height)."""

    id: str
    word: str
    kind: Literal["word", "pair"]
    sample_set: str | None = None  # sidecar `set` tag, e.g. a plate by another writer
    width: int
    height: int
    baseline_y: int
    midband_y: int
    # The sample's rect on the plate page, `[x0, y0, x1, y1]` in PAGE pixels.
    # Occurrence rows (`instances`) store their boxes in page pixels too, so a
    # client needs this origin to place a letter box inside the crop
    # (crop-local = page − rect[:2]). Public like the rest: this is PD-plate
    # measurement metadata from the committed sidecar, not learned data.
    rect: list[int] = Field(min_length=4, max_length=4)
    # The specimen's own ink is clipped — a cut-off i-dot, a last letter running
    # off the plate — so it can never be traced by hand. It stays a specimen
    # (the intact part is still measurable); the flag only takes it out of the
    # manual tracing to-do list, where it would otherwise sit forever as an
    # unreachable "still open".
    incomplete: bool = False
    # The sidecar's per-entry prose: why the row is flagged, or a reading
    # caveat ("reads on, not vn"). Shown as the flag's tooltip in the admin.
    note: str | None = None


# ------------------------------------------------------------------ Glyph pair


class PairGeometry(BaseModel):
    """Stored override geometry of ONE letter join (redesign R3, proposal B).

    Template units (baseline = 0, midband = 1), both parts relative to the
    LEFT glyph's exit point: `offset` is where the right glyph's entry lands
    (`[dx, dy]`; the composer currently applies the horizontal part),
    `connector` is the join's centerline drawn verbatim instead of the
    generated Übergang."""

    offset: list[float] = Field(min_length=2, max_length=2)
    connector: list[list[float]] = Field(min_length=2, max_length=500)

    def model_post_init(self, __context: Any) -> None:
        for pt in self.connector:
            if len(pt) != 2:
                raise ValueError("connector points must be [x, y] pairs")
            if not all(abs(float(v)) <= 20.0 for v in pt):
                raise ValueError("connector coordinates out of range (template units)")
        if not all(abs(float(v)) <= 20.0 for v in self.offset):
            raise ValueError("offset out of range (template units)")


class GlyphPairIn(BaseModel):
    """Body of `PUT /sources/{id}/pairs/{left_key}/{right_key}`."""

    geometry: PairGeometry
    provenance: Literal["harvested", "authored"]
    # The words.json sample a harvest fitted (e.g. an Abb.-20 pair id).
    specimen_id: str | None = None
    # Freigabe: only approved rows reach the composer.
    approved: bool = False
    variant: int = 0

    def model_post_init(self, __context: Any) -> None:
        # A harvested row without its specimen pointer would be untraceable —
        # the whole point of harvesting is citing the same-hand evidence.
        if self.provenance == "harvested" and not (self.specimen_id or "").strip():
            raise ValueError("harvested pairs must cite their specimen_id")


class GlyphPairOut(BaseModel):
    left_key: str
    right_key: str
    variant: int
    geometry: PairGeometry
    provenance: str
    provenance_source_id: str | None = None
    specimen_id: str | None = None
    approved: bool


# ---------------------------------------------------- Occurrences (handmodell)


class HandIn(BaseModel):
    """The writer a batch of occurrences belongs to (get-or-create).

    `style_id` is taken from the source server-side — a hand is registered
    under the style it was observed writing."""

    id: str = Field(min_length=1, max_length=64)
    label: str = Field(min_length=1, max_length=255)
    era: str | None = Field(default=None, max_length=64)
    note: str | None = None


class InstanceItem(BaseModel):
    """One glyph occurrence: the per-occurrence M4 fit from a specimen word.

    `anchors` are the fitted anchors CENTERED onto the chart template ("shapes,
    not placements" — the median over them is the Laufform); the rigid
    placement remainder and all fit context (specimen id, slot, neighbours,
    RMSE) live in `measurements`. Crop region in page pixels of the source."""

    glyph_key: str = Field(min_length=1, max_length=32)
    glyph: str = Field(min_length=1, max_length=8)
    position: Literal["initial", "medial", "final"]
    variant: int = 0
    y0: int
    y1: int
    x0: int
    x1: int
    anchors: list[tuple[float, float]] = Field(min_length=4, max_length=4096)
    # Widths are not re-fitted per occurrence (the template prior carries them);
    # an empty list is the honest default.
    half_widths: list[float] = Field(default_factory=list)
    measurements: dict[str, Any] = Field(default_factory=dict)


class InstanceBatchIn(BaseModel):
    """Body of `PUT /sources/{id}/instances` — a harvest run's occurrence rows."""

    hand: HandIn
    # True wipes the source's stored occurrences first (a full re-harvest);
    # False upserts on (glyph, position, variant, y0, x0).
    replace: bool = False
    items: list[InstanceItem] = Field(min_length=1, max_length=5000)


class InstanceOut(BaseModel):
    glyph_key: str
    glyph: str
    position: str
    variant: int
    hand_id: str | None = None
    y0: int
    y1: int
    x0: int
    x1: int
    anchors: list[list[float]]
    half_widths: list[float]
    measurements: dict[str, Any]


class BatchStoreOut(BaseModel):
    hand_id: str
    stored: int
    deleted: int = 0
    # Identities whose stored row is authored (manual admin work) — a traced
    # batch never overwrites them; they are reported instead.
    skipped: int = 0


class PairInstanceItem(BaseModel):
    """One observed letter join: the dissected transition, not the letters.

    `geometry` shares PairGeometry's frame (connector relative to the left
    exit + placement offset) so occurrences compare directly with `glyph_pairs`
    overrides; `measurements` carries the dissection QC, how much of the two
    letters the join re-shapes (`tail_adapt`, `head_adapt`), the coupling
    heights off the ink (`real_*`) and the letters' own stroke ends in the
    ductus fits (`target_*`). A key the dissection could not measure is absent,
    never 0 — the write contract is
    `tools/pairlab/harvest.py::harvest_geometry`."""

    left_key: str = Field(min_length=1, max_length=32)
    right_key: str = Field(min_length=1, max_length=32)
    # 'word' | 'pair': the word plates and the Abb.-20 pair drills are separate
    # id namespaces of one source — kind completes the occurrence identity.
    kind: Literal["word", "pair"] = "word"
    specimen_id: str = Field(min_length=1, max_length=64)
    slot: int = Field(ge=0)
    geometry: PairGeometry
    measurements: dict[str, Any] = Field(default_factory=dict)


class PairInstanceBatchIn(BaseModel):
    """Body of `PUT /sources/{id}/pair-instances`."""

    hand: HandIn
    replace: bool = False
    items: list[PairInstanceItem] = Field(min_length=1, max_length=5000)


class PairInstanceOut(BaseModel):
    left_key: str
    right_key: str
    kind: str
    specimen_id: str
    slot: int
    hand_id: str | None = None
    geometry: PairGeometry
    measurements: dict[str, Any]


class WordInstanceItem(BaseModel):
    """One traced word occurrence — the full learning template's ductus side.

    `strokes` is the pen path in the word's registration frame (template
    units, baseline = 0, midband = 1, x from the word origin): one polyline
    per pen-down stretch. `traced` rows come from the harvest and carry the
    path of whichever follower laid them — since the author's decision A45 of
    2026-09-12 that is the Tintenpfad's whole-word path by default, so a
    letter's strokes and its joins can sit in ONE polyline. Which follower it
    was is never guessed: `measurements.fit_path` names it on every row and
    `measurements.follower` accompanies it on a follower-laid one. A
    `fit_path: "chain"` row keeps the older semantics — fitted per-letter
    strokes, joins only in pair_instances. `authored` rows are manual admin
    traces and survive every re-harvest."""

    kind: Literal["word", "pair"] = "word"
    specimen_id: str = Field(min_length=1, max_length=64)
    word: str = Field(min_length=1, max_length=64)
    slots: list[str] = Field(min_length=1, max_length=64)
    strokes: list[list[list[float]]] = Field(min_length=1, max_length=128)
    provenance: Literal["traced", "authored"] = "traced"
    measurements: dict[str, Any] = Field(default_factory=dict)

    def model_post_init(self, __context: Any) -> None:
        for stroke in self.strokes:
            if len(stroke) < 2 or len(stroke) > 4096:
                raise ValueError("each stroke needs 2..4096 points")
            for pt in stroke:
                if len(pt) != 2:
                    raise ValueError("stroke points must be [x, y] pairs")
                if not all(abs(float(v)) <= 100.0 for v in pt):
                    raise ValueError("stroke coordinates out of range (template units)")


class WordInstanceBatchIn(BaseModel):
    """Body of `PUT /sources/{id}/word-instances`."""

    hand: HandIn
    replace: bool = False
    items: list[WordInstanceItem] = Field(min_length=1, max_length=500)


class WordInstanceOut(BaseModel):
    """One stored word trace, with the day it was last written.

    `updated_at` is the second half of a trace's provenance: `provenance` says
    WHO drew it (the harvest, or the author's own hand in the editor), the
    timestamp says WHEN — which is what makes a line the workbench draws over a
    plate readable as evidence rather than as an undated overlay. The column has
    existed since the table did; it simply never reached the wire."""

    kind: str
    specimen_id: str
    word: str
    slots: list[str]
    strokes: list[list[list[float]]]
    provenance: str
    hand_id: str | None = None
    measurements: dict[str, Any]
    updated_at: str | None = None


class AggregateOut(BaseModel):
    """One per-hand aggregate (§12 layer 2, Stufenplan H1).

    `cluster_center` is the per-anchor median of the hand's occurrences — the
    running form in normalised template coordinates (baseline = 0, midband = 1)
    — and `hull.anchor_mad` its per-anchor, per-axis spread in the same units.
    `mean_stats` pools the layer-1 measurements (fit RMSE in px, x-height in px,
    position histogram, distinct specimens).

    `laufform_anchors` is what the engine CURRENTLY writes for this glyph in a
    flowing run (the stored template variant 100), and `laufform_dev_xh` the
    mean anchor distance between it and the median above — the H1 Prüfstein as
    a plain read rather than a side effect of a rebuild. Both are null where the
    comparison has no meaning: a non-base variant (never a Laufform source), a
    glyph with no stored running form yet, or a differing anchor count."""

    glyph_key: str
    glyph: str
    variant: int
    cluster_center: list[list[float]]
    hull: dict[str, Any]
    mean_stats: dict[str, Any]
    n_instances: int
    laufform_anchors: list[list[float]] | None = None
    laufform_dev_xh: float | None = None


class AggregateKeySummary(BaseModel):
    """One rebuilt key in the rebuild report.

    `laufform_dev_xh` is the H1 Prüfstein: the mean anchor distance between the
    recomputed median and the stored Laufform (template variant 100) in
    x-height units; None when there is no such row or its anchor count
    differs."""

    glyph_key: str
    variant: int
    n_instances: int
    laufform_dev_xh: float | None = None


class AggregateRebuildOut(BaseModel):
    """Result of `POST /hands/{hand_id}/aggregates/rebuild`.

    `deleted` counts the hand's previous aggregate rows (the rebuild replaces
    wholesale), `skipped` the occurrences left out per reason (`anchor_shape`,
    `below_min_n`)."""

    hand_id: str
    stored: int
    deleted: int
    skipped: dict[str, int]
    keys: list[AggregateKeySummary]


class AggregateApplyKeySummary(BaseModel):
    """One glyph whose Laufform row was derived from the stored aggregate.

    `laufform_dev_xh` is measured BEFORE the write — the distance the apply
    just closed (None when no Laufform row existed yet or its anchor count
    differed); `created` separates a first write from an update."""

    glyph_key: str
    variant: int
    n_instances: int
    laufform_dev_xh: float | None = None
    created: bool


class AggregateApplySkip(BaseModel):
    """One aggregate the apply left alone, with the reason.

    Reasons: `laufform_variant` / `non_base_variant` (only base-variant
    aggregates may feed the derived row — never itself), `no_base_template`
    (the chart ductus prior is missing), `anchor_count` (aggregate and chart
    row disagree, so the topology would not carry over) and
    `below_min_occurrences` (fewer occurrences than the median needs to reject
    a bad anchor — see `core.aggregate.LAUFFORM_MIN_OCCURRENCES`) and
    `anchor_spike` (the row gate, messjournal.md §14 LF8: the median
    carries an anchor spike — „Anker im leeren Papier", the harvest's own
    reason code — over `core.laufform.LAUFFORM_SPIKE_RATIO_MAX`) and
    `head_deviation` (the head gate, §14 LF9: the median's first stroke lands
    more than `core.laufform.LAUFFORM_HEAD_DEVIATION_MAX` degrees away from the
    chart's landing direction) and `foreign_hand` (the Eigner-Regel: the running
    form of this style is not this hand's to write — the row is stamped with
    another hand, or the style's plate is registered to one).

    `n_instances` is filled for `below_min_occurrences`, where the count IS the
    reason, `spike_ratio` / `spike_max` for `anchor_spike`, `head_deviation` /
    `head_max` for the `head_deviation` reason, `owner_hand_id` for
    `foreign_hand` (null when the registration names no single owner, so the
    report says the reason without inventing a name); the other reasons leave
    them null rather than repeating a number that played no part in the
    decision."""

    glyph_key: str
    variant: int
    reason: str
    n_instances: int | None = None
    spike_ratio: float | None = None
    spike_max: float | None = None
    head_deviation: float | None = None
    head_max: float | None = None
    owner_hand_id: str | None = None


class AggregateApplyOut(BaseModel):
    """Result of `POST /hands/{hand_id}/aggregates/apply-laufform` (Stufenplan
    H1): the stored aggregates written into the style's Laufform rows
    (templates variant 100). Unlike the rebuild this DOES affect rendering,
    which is why it is a separate, deliberate step.

    `excluded` names the glyph keys a `glyph_keys` selection left out — the
    request's own doing, not the endpoint's judgement, hence its own list
    beside `skipped` (which stays the "could not" report). Empty whenever the
    request named no selection at all."""

    hand_id: str
    style_id: str
    applied: list[AggregateApplyKeySummary]
    skipped: list[AggregateApplySkip]
    excluded: list[str] = []


class PairAggregateOut(BaseModel):
    """One per-hand pair aggregate (§12 layer 2, Stufenplan H2).

    The natural transition's distribution, in the same frame as a `glyph_pairs`
    override (template units relative to the LEFT glyph's exit):
    `offset_center` is the median placement offset, `connector_center` the
    per-point median of the arc-length-resampled connector centerlines, and
    `hull` their per-axis spread (`offset_mad`, `connector_mad`). `mean_stats`
    pools the dissection QC (generated + harvested chamfer, ink-gap share, the
    word-plate/pair-drill histogram, distinct specimens) and, as
    `{median, mad, n}` each, the coupling heights, the fitted stroke ends and
    the letters' adaptation lengths — their `n` is the count behind that ONE
    number."""

    left_key: str
    right_key: str
    offset_center: list[float]
    connector_center: list[list[float]]
    hull: dict[str, Any]
    mean_stats: dict[str, Any]
    n_instances: int


class PairAggregateKeySummary(BaseModel):
    """One rebuilt pair in the pair-rebuild report.

    `gen_chamfer_mean` is the audit number: the mean distance (x-height units)
    between the GENERATED connector and the specimen skeleton, measured at
    harvest time — „gemessen vs. komponiert" per pair. None when the stored
    occurrences carry no such measurement."""

    left_key: str
    right_key: str
    n_instances: int
    gen_chamfer_mean: float | None = None


class PairAggregateRebuildOut(BaseModel):
    """Result of `POST /hands/{hand_id}/pair-aggregates/rebuild`.

    `deleted` counts the hand's previous pair-aggregate rows (the rebuild
    replaces wholesale), `skipped` the occurrences left out per reason
    (`fit_bad`, `geometry`, `below_min_n`)."""

    hand_id: str
    stored: int
    deleted: int
    skipped: dict[str, int]
    pairs: list[PairAggregateKeySummary]


# ------------------------------------------------------- Work items (Werkbank)


# The stages of the writing path a complaint can be caused by
# (`docs/proposals/optimierungs-werkbank.md` §3), listed in the triage order §5
# prescribes: chart ductus first, an override only ever last. Closing an item
# picks exactly one — a closed vocabulary keeps "which stage causes the most
# complaints" a query instead of a reading task. `not_reproducible` is the
# honest outcome when the complaint could not be observed at all.
# `landmark_detector` is the one stage that names no step of the writing path:
# it closes a Landmarken-Linse complaint where the LETTER turned out to be
# right and the detector wrong (a crossing it does not see, a Kringel it
# classifies past the plate). It sits last before `not_reproducible` because
# the triage order still applies — ask whether the authored ductus is wrong
# before blaming the sensor that reads it.
WorkItemStage = Literal[
    "chart_ductus",
    "laufform",
    "join_rule",
    "composition",
    "pair_override",
    "word_trace",
    "landmark_detector",
    "not_reproducible",
]
WORK_ITEM_STAGES: tuple[str, ...] = get_args(WorkItemStage)

# The row's life cycle: filed -> understood -> closed, plus the two exits.
# 'open' is also where a misunderstood item lands again when the admin rejects
# the session's restatement; 'returned' means the missing piece is the author's
# ground truth (§5.6), so the item stays on the human's side of the table.
WorkItemStatus = Literal["open", "ack", "done", "returned"]


class WorkItemIn(BaseModel):
    """Body of `POST /sources/{id}/work-items` — one filed optimization task.

    `kind` names the marked level and decides which target columns are
    required: 'letter' needs `glyph_key`, 'pair' needs both `left_key` and
    `right_key`, 'word' needs the `word` text or the `specimen_id` it was seen
    in. Registry validation of the glyph keys happens in the router (same
    contract as the occurrence writes).

    'note' is the fourth kind and the only one with no target at all: a general
    small thing — a UI wrinkle, a wording slip, a "look at this later" — that is
    too small for a GitHub issue and belongs to no glyph. Its whole content is
    the `note`, which is therefore the one field it requires.

    'landmark' is the fifth: a complaint about one DETECTED structure of a
    letter — „hier fehlt eine Kreuzung", „der Kringel ist falsch klassiert",
    „hier ist keine Ecke". It carries the same `glyph_key` as a letter item,
    because that is where a session goes to look; which landmark is meant, and
    with which numbers, is the first line of the `note`, written by the lens
    itself (`docs/proposals/optimierungs-werkbank.md` §8). No column of its own:
    the landmark layer is DERIVED from the row the `glyph_key` names, so a
    second key would be a second name for the same thing."""

    kind: Literal["letter", "pair", "word", "note", "landmark"]
    glyph_key: str | None = Field(default=None, min_length=1, max_length=32)
    left_key: str | None = Field(default=None, min_length=1, max_length=32)
    right_key: str | None = Field(default=None, min_length=1, max_length=32)
    word: str | None = Field(default=None, min_length=1, max_length=64)
    # Where the issue was seen — the words.json namespace, like the occurrences,
    # plus one namespace that is not a plate at all: 'strip' is a written word
    # BOX of the author's own hand, addressed `S0041/F02#2` (Vorgabe V7 of
    # `docs/proposals/admin-redesign.md`). It needs no migration — the column is
    # `String(16)` without a CHECK — and no new `kind`: a complaint about a
    # written word is a word item wherever the word was written.
    specimen_kind: Literal["word", "pair", "strip"] | None = None
    specimen_id: str | None = Field(default=None, min_length=1, max_length=64)
    note: str = ""

    def model_post_init(self, __context: Any) -> None:
        # An item whose target is ambiguous is unworkable — the whole point of
        # the Auftragskorb is that a session can act on the row alone.
        if self.kind in ("letter", "landmark") and not self.glyph_key:
            raise ValueError(f"a {self.kind} item needs glyph_key")
        # The landmark's identity and its numbers ride in the note's first line
        # (§8): an item that does not say WHICH landmark is unworkable, exactly
        # like a target-less note.
        if self.kind == "landmark" and not self.note.strip():
            raise ValueError("a landmark item needs note text naming the landmark")
        if self.kind == "pair" and not (self.left_key and self.right_key):
            raise ValueError("a pair item needs left_key and right_key")
        if self.kind == "word" and not (self.word or self.specimen_id):
            raise ValueError("a word item needs word or specimen_id")
        # A note has no target column to fall back on: an empty one would be an
        # unreadable row nobody can act on.
        if self.kind == "note" and not self.note.strip():
            raise ValueError("a note item needs note text")
        # The specimen reference is only unambiguous as a pair: an id without
        # its namespace (word plates vs Abb.-20 drills) may point at nothing.
        if (self.specimen_id is None) != (self.specimen_kind is None):
            raise ValueError("specimen_id and specimen_kind must be given together")


class WorkItemUpdate(BaseModel):
    """Body of `PATCH /work-items/{item_id}` (or its source-scoped twin) —
    partial update; omitted fields stay untouched.

    This is where the §5 protocol is carried out, and the router enforces the
    two transitions instead of trusting the doctrine:

    - `status='ack'` — the session restates the task in its own words
      (`understanding`) and says whether it could reproduce it (`reproduced`).
      Both are required; the admin sees the restatement in the Auftragskorb and
      can reject it, which puts the row back to 'open'.
    - `status='done'` / `'returned'` — requires the earlier `understanding`, a
      `stage` from the vocabulary and a non-empty `resolution`. An item can
      therefore never be closed by a session that never said what it understood.
    """

    note: str | None = None
    status: WorkItemStatus | None = None
    understanding: str | None = None
    reproduced: Literal["yes", "no", "partly"] | None = None
    stage: WorkItemStage | None = None
    resolution: str | None = None


class WorkItemOut(BaseModel):
    id: int
    # The owning chart source — carried on every row so the source-free
    # `GET /work-items` round-start read stays actionable on its own.
    source_id: str
    kind: str
    glyph_key: str | None = None
    left_key: str | None = None
    right_key: str | None = None
    word: str | None = None
    specimen_kind: str | None = None
    specimen_id: str | None = None
    note: str
    status: str
    understanding: str | None = None
    reproduced: str | None = None
    stage: str | None = None
    resolution: str | None = None
    acked_at: datetime | None = None
    closed_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


# ----------------------------------------------------------------------- Bbox


class MaskStroke(BaseModel):
    """One freeform eraser stroke (German: Radierer): a brush polyline + radius.

    `points` are (x, y) in chart-pixel coords; `radius` is the brush radius in
    chart px. The crop pipeline rasterises these and blanks the covered pixels.
    The fixed-length tuple + positive radius reject malformed payloads with 422
    instead of letting `crop_with_mask` 500 on a bad index.
    """

    points: list[tuple[float, float]]
    radius: float = Field(default=4.0, gt=0)


class Patch(BaseModel):
    """One crop patch (German: eingesetzte Zelle): a donor rect + destination.

    `src` is `[x0, y0, x1, y1]` (the donor region on the same chart), `dst` is
    `[x, y]` (its top-left in the crop), all chart-pixel coords. The crop pipeline
    composites the donor by darken, so only its ink lands. Lets a glyph with no
    own cell borrow another's strokes (e.g. ü/ö taking the umlaut from ä). The
    fixed-length tuples reject malformed payloads with 422 instead of letting
    `crop_with_mask` 500 on a bad index.
    """

    src: tuple[float, float, float, float]
    dst: tuple[float, float]


class GuideConfig(BaseModel):
    """Practice-sheet-style guide lines (Hilfslinien) drawn over a glyph crop.

    Mirrors the worksheet rulers in `app/src/lib/lineatur.ts`: the horizontal
    four-line system (baseline/waist/ascender/descender — baseline and waist
    come from the bbox calibration, the outer two are toggled per glyph) plus
    one or more positionable, angled main lines (slant). Letters like m/n/u need
    several individually-placed slants, hence `slant_xs` (a list of baseline
    crossings; they all share `slant_deg`). Kept here (not on the Source)
    because placement is per glyph; reused later to draw letters and to render
    explanatory diagrams.
    """

    model_config = ConfigDict(extra="ignore")

    # Main-line angle in degrees from the horizontal baseline, matching
    # `Source.slant_deg` (90° = upright; Kurrent um 1900 ~60-70°, the Loth
    # 1866 chart measures ~50°). null => derive from the source slant.
    slant_deg: float | None = None
    # Chart-x where the (first/only) main line crosses baseline_y; kept for
    # backward compat as the single-line fallback when `slant_xs` is unset.
    slant_x: float | None = None
    # Baseline crossings of the slant guide lines (each individually draggable in
    # the wizard). null (never set) => the wizard falls back to a single line at
    # `slant_x`; an explicit empty list means the user removed every line (0 lines
    # is allowed). All lines share `slant_deg`.
    slant_xs: list[float] | None = None
    # Whether the ascender/descender rulers apply to this glyph.
    show_ascender: bool = True
    show_descender: bool = True
    # NOTE: `entry_coupling`/`exit_coupling` used to live here. The coupling
    # height a neighbour joins at is decided by the composer's class rule
    # (`core/compose.py::HIGH_COUPLE_BASES` — round bodies couple high, arcade
    # letters low through the baseline garland), never by a stored label, so the
    # two authored fields were read by nothing. `extra="ignore"` above keeps an
    # older client's payload valid; stored `guides` JSON is left as it is.


class BboxIn(BaseModel):
    """Body of `PUT /sources/{id}/bboxes/{glyph_key}`."""

    model_config = ConfigDict(extra="ignore")

    y0: int
    y1: int
    x0: int
    x1: int
    mask_strokes: list[MaskStroke] = Field(default_factory=list)
    # Manual ink brush (German: Tinten-Pinsel): the eraser's positive twin, same
    # {points, radius} shape (reuses MaskStroke), painted as ink before
    # binarisation. Replace-semantics like mask_strokes (the client resends the
    # full list each save).
    ink_strokes: list[MaskStroke] = Field(default_factory=list)
    # Crop patches (German: eingesetzte Zelle): donor regions from elsewhere on the
    # same chart composited into the crop before binarisation, for glyphs with no
    # own cell (e.g. ü/ö borrowing ä's umlaut). Replace-semantics like ink_strokes
    # — the client holds the full list and resends it on every bbox save.
    patches: list[Patch] = Field(default_factory=list)
    baseline_y: int
    midband_y: int
    # Bounded via the shared `NAnchors` type. Optional like `guides`/`locked`: an
    # omitted value preserves the stored count instead of silently rewriting it
    # on every bbox edit.
    n_anchors: NAnchors | None = None
    # Optional so an omitted `guides` (older clients, scripts, a plain bbox
    # save) is distinguishable from an explicit value: PUT then preserves the
    # stored guides instead of resetting them. See put_bbox.
    guides: GuideConfig | None = None
    # Manual "done" marker (German: gesperrt): the glyph is finished and should
    # not be edited. Optional so an omitted value preserves the stored flag,
    # like `guides`. See put_bbox.
    locked: bool | None = None
    # Per-glyph speck auto-fill (German: Lücken füllen): max enclosed-hole area
    # (px²) to swallow before skeletonisation; 0 = off. Optional so an omitted
    # value preserves the stored setting, like `locked`. See put_bbox.
    fill_holes_max_area: int | None = Field(default=None, ge=0, le=10000)


class BboxOut(BboxIn):
    glyph_key: str
    # Always materialised on the way out (see _to_out), so the response keeps
    # concrete values even though the request body may omit them.
    n_anchors: int
    guides: GuideConfig
    locked: bool
    fill_holes_max_area: int


class BboxStatusOut(BaseModel):
    """Item of `GET /sources/{id}/bboxes/status` — flags + layout scalars only.

    The public quiz gates its vocabulary on locked per glyph_key, and the
    public Tafel additionally lays its "as written" sheet out from the crop
    rectangle + baseline; the full BboxOut list drags every mask/ink/patch
    JSONB blob over the wire for those scalars. This is the slim public
    read (pairs with TemplateSummary's has_data).
    """

    glyph_key: str
    locked: bool
    x0: int
    x1: int
    y0: int
    y1: int
    baseline_y: int


# ----------------------------------------------------------------------- Template


class StrokePoint(BaseModel):
    """One sample from the stylus capture.

    `pen_up` marks the last sample of a stroke before the pen is lifted (German:
    Absetzen); the next point starts a new stroke. Absent/false means the stroke
    continues — so a legacy single-stroke path needs no markers at all.
    """

    x: float
    y: float
    pressure: float | None = None
    t: float | None = None
    pen_up: bool = False


class EndPointOut(BaseModel):
    """One end of a stroke: where the pen lands/leaves and in which direction.

    Rows authored before the coupling label was dropped still carry a
    `coupling` key in their stored JSON — Pydantic ignores it by default, and
    nothing reads it (the coupling height is the composer's class rule).
    """

    xy: list[float]
    tangent_deg: float


class LaufformUpsert(BaseModel):
    """Body of `PUT /sources/{id}/templates/{glyph_key}/laufform` — the median
    running form (templates LAUFFORM_VARIANT) derived from the specimen words. The
    anchor list must match the chart row's anchor count exactly: the chart
    cell stays the ductus prior (stroke order, crossings), only the geometry
    comes from the written words."""

    anchors: list[tuple[float, float]] = Field(min_length=4, max_length=4096)
    # Number of clean specimen occurrences behind the median — provenance.
    n_occurrences: int = Field(ge=1)


class TraceRequest(BaseModel):
    """Body of `POST /sources/{id}/templates/{glyph_key}/trace`."""

    glyph: str
    raw_path: list[StrokePoint]
    # Same bounds as BboxIn.n_anchors; None falls back to the stored bbox value.
    n_anchors: NAnchors | None = None
    variant: int = 0
    # A locked glyph (Bbox.locked) rejects writes unless this is set — the lock
    # used to be a UI-only contract; the flag makes overriding it an explicit,
    # deliberate decision (e.g. the diagnostics' "re-derive" button).
    force: bool = False


class ResampleRequest(BaseModel):
    """Body of `POST /sources/{id}/templates/{glyph_key}/resample`.

    `n_anchors=None` means "re-derive this template from its raw_path with the
    CURRENT pipeline code and its current recommended anchor density"
    (DEFAULT_N_ANCHORS, bench-calibrated) — the admin's per-glyph refresh after
    pipeline improvements land. An explicit count still wins (wizard slider).
    """

    n_anchors: NAnchors | None = None
    # See TraceRequest.force — required to resample a locked glyph.
    force: bool = False


class TemplateSummary(BaseModel):
    """List item for the sidebar; `has_data` distinguishes traced vs empty."""

    glyph_key: str
    glyph: str | None = None
    variant: int = 0
    advance: float | None = None
    has_data: bool


class TemplateQualityOut(BaseModel):
    """Item of `GET /sources/{id}/templates/quality` — the score the derivation
    STAMPED onto the row, read straight out of `trace_meta.quality`.

    That is the quality AT AUTHORING TIME (the metric code as it stood when the
    glyph was traced or resampled), not a re-score with today's metric — the
    per-glyph `GET .../templates/{key}/quality` recomputes from the crop, and
    the two diverge the moment the metric changes. Cheap enough for a whole
    alphabet in one request precisely because nothing is recomputed; a letter
    whose stored score looks stale is re-scored (or resampled) there.

    `quality` is null for rows traced before the metric existed. Its shape
    depends on the style's metric (Kurrent pixel/width vs. Sütterlin Gleichzug
    naturalness, qualitaetsmetrik.md §1–§4 vs. §5), hence the open dict.

    One trap for consumers: a derived row (LAUFFORM_VARIANT) inherits the chart
    row's whole `trace_meta` via `build_laufform_canonical`, so it repeats the
    CHART form's score — nothing ever scored the median geometry against a
    crop. Read a variant != 0 score as the prior it came from, not as a verdict
    on the running form.
    """

    glyph_key: str
    variant: int = 0
    quality: dict[str, Any] | None = None


class TemplateOut(BaseModel):
    glyph_key: str
    glyph: str
    variant: int
    advance: float
    entry: EndPointOut
    exit_pt: EndPointOut
    anchors: list[list[float]]
    half_widths: list[float]
    raw_path: list[StrokePoint]
    trace_meta: dict[str, Any]
    measurements: dict[str, Any]


# ------------------------------------------------------------------- Landmarken
#
# The Landmarken-Linse (`docs/proposals/optimierungs-werkbank.md` §8): what the
# structure detectors see in one authored letter, so the author can look at it
# and file a complaint instead of taking the layer on trust. Everything is in
# TEMPLATE units (baseline 0, midband 1, y up) — the same frame the rendered
# glyph is drawn in, so a marker lands on the ink rather than near it.

# The detected structures, in the vocabulary the overlay and the Korb share.
# `retrace`/`touch`/`overlap` are the three meanings of ONE detector
# (`core.landmarks.structure_zones`); `overlap` is the merge indicator, a pass
# whose partner runs in a DIFFERENT pen stroke.
LandmarkKind = Literal["crossing", "retrace", "touch", "overlap", "lift", "corner", "loop"]
LANDMARK_KINDS: tuple[str, ...] = get_args(LandmarkKind)


class LandmarkOut(BaseModel):
    """One detected structure. `index` counts within the kind and is the handle
    a complaint names, so „Kringel #1 falsch klassiert" points at one thing.

    `numbers` carries the kind's own measured values — a crossing's angle and
    the two pen strokes that met, a loop's aperture and catalogue verdict, a
    zone's arc — flat and JSON-safe, so a filed work item can quote them and a
    session can reproduce what the author saw. `points` is the path a zone
    covers and is empty for a point landmark.
    """

    kind: LandmarkKind
    index: int
    x: float
    y: float
    numbers: dict[str, float | int | str | bool | None]
    points: list[tuple[float, float]] = []


class CatalogueLoopOut(BaseModel):
    """One row of the frozen Kringel catalogue that NO loop of this template
    could be paired with — the honest half of the loop layer.

    The `t` is the standing example: the plate holds three counters, the
    detectors find no loop on the isolated row. Showing nothing there would
    claim the letter has no Kringel, so the rows travel out unmatched instead.
    """

    loop: int
    size_class: str
    state: str
    d0_plate: float | None = None
    occurrences: int | None = None
    with_counter: int | None = None


class TemplateLandmarksOut(BaseModel):
    """The landmarks of ONE stored row — the chart ductus or the Laufform."""

    variant: int
    strokes: int
    n_anchors: int
    landmarks: list[LandmarkOut]
    # The raster-free ductus loop finder's anchor ranges (`core.aggregate
    # .loop_ranges`, #552). Empty where it sees no loop at all, which is a
    # finding rather than a gap — it has no range for the `t` or for parts of
    # the capitals.
    loop_ranges: list[tuple[int, int]]
    unmatched_catalogue: list[CatalogueLoopOut]


class KringelCatalogueOut(BaseModel):
    """Which catalogue answered — or why none did.

    A catalogue is read off ONE hand with ONE pen, so it is applied to that
    style only (`core.landmarks`, same rule as `tools.tracebench.kringel
    .kringel_by_word`). On a mismatch or an unreadable file the loops still come
    back, with `state` „unbekannt" instead of a guessed verdict.
    """

    available: bool
    style: str | None = None
    root: str | None = None
    pen_half_width_units: float | None = None


class GlyphLandmarksOut(BaseModel):
    """Response of `GET /sources/{id}/templates/{glyph_key}/landmarks`."""

    glyph_key: str
    style_id: str
    catalogue: KringelCatalogueOut
    rows: list[TemplateLandmarksOut]


# ---------------------------------------------------------------- Abzugs-Linse
#
# Where the Gleichzug metric takes its points off (`core.quality_localize`,
# qualitaetsmetrik.md §5). Unlike the Landmarken above, everything here is in
# CROP PIXELS — the frame the metric measured in: x right, y down, the pixel in
# column c and row r centred on (c, r). An overlay over the crop image (pixel c
# spans [c, c+1]) draws a point at (x + 0.5, y + 0.5) and a cell run as the
# rect (x, y, width, 1). Marks drawn on the written glyph instead would sit
# beside the scored ink: the renderer widens round bodies (`_fluent_widen`).

# The six deductions, keyed like the metric's `components`.
PenaltyCategoryKey = Literal["smoothness", "verticality", "corner", "collinearity", "retrace", "coverage"]


class PenaltyPathOut(BaseModel):
    """A named polyline of a site — a run, a fitted line, an approach, a whisker.

    `values` (when present) runs along `points`: the per-sample share of a
    Glätte segment or a Geo run, the signed x-deviation of a Senkrechte run.
    """

    role: str
    points: list[tuple[float, float]]
    values: list[float] = []


class PenaltySiteOut(BaseModel):
    """One Abzugsstelle — or, with `x`/`y` null, the honest part without a place.

    `value` is the site's part of its category's number, apportioned to four
    places so the parts add up to that number exactly. `exact` says whether it
    is the literal term (Ecken, Kreuzungsflucht, Doppelzug) or a proportional
    share (Glätte, Senkrechte, Deckungslücke). `points_est` is the linearised
    score cost, for ranking and detail only. `cells` are pixel runs
    `[x, y, width]`. `index` is the handle a complaint names; a corner site
    ALSO carries `numbers.anchor`, which is what joins it to a Landmarken
    corner (positional indices of the two lists differ).
    """

    index: int
    kind: str
    value: float
    share: float
    exact: bool
    points_est: float
    x: float | None = None
    y: float | None = None
    numbers: dict[str, float | int | str | bool | None]
    paths: list[PenaltyPathOut] = []
    cells: list[tuple[int, int, int]] = []


class PenaltyCategoryOut(BaseModel):
    """One deduction category: the metric's number and the sites it splits into.

    `value` is the component as the metric computed it today (not the stamp);
    `applicable` false means „nicht anwendbar", never a measured 0. `in_sync`
    false means the localizer disagreed with the metric and hands the whole
    value back as one unlocated site rather than a wrong map — with `numbers`,
    `parts` and `context_*` empty, since they came from the same disagreeing
    recomputation. `parts` splits Deckungslücke into Dice · Chamfer · Geo;
    `context_*` is drawn around the sites (the Glätte corner windows, the
    Doppelzug zone).
    """

    value: float
    applicable: bool
    in_sync: bool
    exact: bool
    points_est: float
    sites: list[PenaltySiteOut]
    numbers: dict[str, float | int | str | bool | None] = {}
    parts: dict[str, float] = {}
    context_paths: list[PenaltyPathOut] = []
    context_cells: list[tuple[int, int, int]] = []


class PenaltyPinOut(BaseModel):
    """One of the five costliest located sites across all categories."""

    rank: int
    category: PenaltyCategoryKey
    index: int
    points_est: float
    x: float
    y: float


class PenaltyFrameOut(BaseModel):
    """The crop the metric scored: its pixel size and the x-height in pixels."""

    width: int
    height: int
    unit_px: float


class PenaltySitesOut(BaseModel):
    """Response of `GET /sources/{id}/templates/{glyph_key}/penalty-sites`.

    The chart row (variant 0) only — a Laufform row's stored score is a copy of
    the chart row's, and nothing ever measured it against a crop. For a script
    whose metric has no deduction categories (Kurrent, Offenbacher: the
    pixel/width metric of qualitaetsmetrik.md §1–§4) `sites` is null and
    `reason` says why (`no_components`), with every measured field null too —
    the two metrics are never mixed. `stamped` is the component dict the
    derivation stored (`trace_meta.quality`), for the „gespeichert: …" line;
    `components` is today's re-score the sites add up to.
    """

    glyph_key: str
    style_id: str
    variant: int = 0
    metric: str | None = None
    reason: str | None = None
    stamped: dict[str, Any] | None = None
    score: float | None = None
    components: dict[str, float] | None = None
    applicable: dict[str, int] | None = None
    frame: PenaltyFrameOut | None = None
    centerline: list[list[tuple[float, float]]] | None = None
    sites: dict[PenaltyCategoryKey, PenaltyCategoryOut] | None = None
    pins: list[PenaltyPinOut] = []


# ----------------------------------------------------------------------- Eigenhand
#
# The own-hand capture chain's admin surface. German field names appear where
# the project's own counting units do (`belege`, `erstbeleg`, `ausbau`,
# `quoten`) and where a value is Kartei DATA rather than an invented
# identifier (`belegt` · `unterwegs` · `geplant`, `angenommen` · `verworfen` ·
# `zurueckgezogen`) — glossar.md holds all of them.


class EigenhandHandsOut(BaseModel):
    """Which hands already have rows, and which styles a new one may use."""

    hands: list[str]
    styles: list[str]


class EigenhandKeyOut(BaseModel):
    """One glyph_key of the plan: how often written, how often planned."""

    key: str
    belege: int
    planned: int


class EigenhandBucketOut(BaseModel):
    """One glyph class (klein · gross · ligatur · ziffer · zeichen)."""

    covered: int
    possible: int
    belege: int
    keys: list[EigenhandKeyOut]


class EigenhandJoinOut(BaseModel):
    item: str
    belege: int
    planned: int


class EigenhandJoinsOut(BaseModel):
    covered: int
    possible: int
    belege: int
    rows: list[EigenhandJoinOut]


class EigenhandQuotenOut(BaseModel):
    """Erstbeleg- and Ausbau-Quote — only where an Übergangsraum table exists."""

    items: int
    erstbeleg: int
    erstbeleg_share: float
    erstbeleg_weighted: float
    soll_belege: int
    ausbau: int
    ausbau_share: float
    ausbau_weighted: float


class EigenhandStripsOut(BaseModel):
    total: int
    belegt: int
    unterwegs: int
    geplant: int


class EigenhandFassungenOut(BaseModel):
    angenommen: int
    verworfen: int
    zurueckgezogen: int


class EigenhandSheetsCountOut(BaseModel):
    printed: int
    last: str | None = None


class EigenhandFaelligOut(BaseModel):
    """One local step the server can see is due — the Übergabekarte's data.

    `id` names the rule in `core.eigenhand.faellig`, `befehl` is the command as
    it has to be typed, `params` are the numbers the German copy interpolates.
    What is English on purpose is the CONTENT that is code — the rule ids and
    the command strings (§5.0: „Terminal-BEFEHLE bleiben englisch"); the field
    names keep this router's German domain vocabulary, beside `faellig`,
    `quoten`, `fassungen`, `pfade` and `flecken`. The copy itself stays in the
    SPA's locale keyed by `id`, so a rule this server does not know renders no
    card.
    """

    id: str
    befehl: str
    params: dict[str, str | int] = {}


class EigenhandBestandOut(BaseModel):
    """Everything one hand holds — Ist against what the strip plan can produce."""

    hand: str
    style: str
    strips: EigenhandStripsOut
    fassungen: EigenhandFassungenOut
    sheets: EigenhandSheetsCountOut
    glyphs: dict[str, EigenhandBucketOut]
    joins: EigenhandJoinsOut
    quoten: EigenhandQuotenOut | None = None
    queue: list[str]
    redo: list[str]
    # The local steps that are due for this hand, in the order they run. Empty
    # is the normal answer, and it is the whole point: the cards are invisible
    # while nothing waits at the machine.
    faellig: list[EigenhandFaelligOut] = []
    # The hand's own pen, measured rather than counted: the median half width
    # over its accepted Fassungen, in x-heights. `null` while nothing of this
    # hand has been measured — a surface has to state that, because an
    # unmeasured pen is not a hairline. `nib_readings` says how many Fassungen
    # the median rests on.
    nib_median: float | None = None
    nib_readings: int = 0


class EigenhandSheetIn(BaseModel):
    """Print request — the CLI's flags, with the same meaning."""

    hand: str
    style: str | None = None
    sheets: Annotated[int, Field(ge=1, le=20)] = 1
    rows: Annotated[int, Field(ge=1, le=20)] | None = None
    repeat: Annotated[int, Field(ge=1, le=8)] = 1
    strips: list[str] | None = None
    hints: bool = True
    date: str | None = None


class EigenhandSheetOut(BaseModel):
    sheet: str
    strips: list[str]
    bytes: int


class EigenhandSheetsOut(BaseModel):
    hand: str
    style: str
    sheets: list[EigenhandSheetOut]


class EigenhandSheetImportIn(BaseModel):
    """A Bogen printed LOCALLY, registered so the server stops re-minting its id."""

    style: str
    printed_on: str
    strips: list[str]
    layout: dict[str, Any]
    layout_sha256: str


class EigenhandFleck(BaseModel):
    """One circle of a Fleckenmaske — millimetres from the strip crop's corner.

    The mask is DATA: the filed strip is never modified, `crop.without_flecken`
    paints local paper into these circles on read. `quelle` says who put it
    there — `auto` the detector at import time, `hand` the workbench's brush.

    Neither `In` nor `Out`: a circle has the same shape in both directions, and
    naming it for one of them would make the other read like a mistake.

    The bounds here are a sanity net only. What actually binds is checked
    against the strip the mask belongs to (`core.eigenhand.flecken
    .check_circles`): the centre has to lie inside that strip and the radius
    within the brush's range, which no wire type can know on its own.
    """

    x_mm: Annotated[float, Field(ge=0, le=1000)]
    y_mm: Annotated[float, Field(ge=0, le=1000)]
    r_mm: Annotated[float, Field(gt=0, le=100)]
    quelle: Literal["auto", "hand"] = "hand"


class EigenhandFleckenIn(BaseModel):
    """A Fleckenmaske as the workbench saves it — a FULL replacement of the list.

    Full replace, not a patch of single circles: the brush both adds and
    removes, and a merge would have to guess which of the two a missing circle
    was. The view holds the whole list anyway.
    """

    flecken: list[EigenhandFleck]


class EigenhandFleckenOut(BaseModel):
    strip: str
    fassung: str
    flecken: list[EigenhandFleck]


class EigenhandFassungIn(BaseModel):
    """One judged row, pushed up by the local Siebung — verdict only, no pixels."""

    strip: str
    fassung: str
    sheet: str
    row_index: Annotated[int, Field(ge=0, le=99)]
    attempt: Annotated[int, Field(ge=1, le=99)] = 1
    attempts: Annotated[int, Field(ge=1, le=99)] = 1
    status: Literal["angenommen", "verworfen", "zurueckgezogen"]
    reason: str | None = None
    note: str | None = None
    png_sha256: str | None = None
    filed_on: str | None = None
    # The EFFECTIVE setup of this row, denormalised on purpose: a Fassung has
    # to say out of itself what it was written with, and the day the nib really
    # changes, the break is visible in the data instead of reconstructed.
    feder: str | None = None
    tinte: str | None = None
    papier: str | None = None
    geraet: str | None = None
    # The Streifen-Befund's MEASUREMENT, computed locally where the pixels are.
    # Numbers only — the suggestion, its reason and the rank are derived on
    # read, so nothing that can go stale is ever stored.
    befund: dict[str, Any] | None = None
    # The Fleckenmaske as the local detector found it. Pushed only to FILL a
    # row that has none — the server's list is the master the moment a hand
    # edit exists, and a re-push of the automatic list must never undo it.
    # `null` is „nobody has looked yet", an EMPTY list „looked, nothing to
    # erase"; the two are not the same and the fill rule turns on it.
    flecken: list[EigenhandFleck] | None = None
    # Which detector wrote that list, checked like the Befund's format: a newer
    # tool pushed at an older API would otherwise store circles this code reads
    # under different semantics — silently, and forever.
    flecken_format: int | None = None


class EigenhandSyncIn(BaseModel):
    hand: str
    fassungen: list[EigenhandFassungIn]


class EigenhandSyncOut(BaseModel):
    hand: str
    recorded: int
    skipped: int
    # How many already-recorded rows got their first Fleckenmaske out of this
    # push. Reported separately from `recorded`: nothing was judged, an
    # existing row merely gained a reading it did not have.
    flecken_filled: int = 0


class EigenhandUebergangsraumIn(BaseModel):
    """The Soll universe as `tools.eigenhand.universe --push` sends it — whole.

    `items` is the COMPLETE table (corpus items ∪ the curated pool's items at
    0.0), because every target is scaled against the table's own maximum and
    the server has no pool to union in. The rest is provenance: which corpus
    bytes (`corpora` checksums), which damping and filters, and which pool
    (`pool_sha256`) this build stands on.

    `name` is pinned: the API knows ONE universe. The column exists so a
    second corpus mix could sit beside it one day — that day brings its own
    routes; until then a different name would be a row nothing can read.
    """

    name: Literal["uebergangsraum"] = "uebergangsraum"
    format: Annotated[int, Field(ge=1)]
    en_weight: Annotated[float, Field(ge=0.0, le=1.0)]
    min_count: Annotated[int, Field(ge=0)]
    min_word_len: Annotated[int, Field(ge=1)]
    corpora: dict[str, str]
    words_used: dict[str, int]
    corpus_items: Annotated[int, Field(ge=0)]
    pool_sha256: Annotated[str, Field(min_length=64, max_length=64)]
    items: Annotated[dict[str, Annotated[float, Field(ge=0.0)]], Field(min_length=1)]


class EigenhandUebergangsraumOut(EigenhandUebergangsraumIn):
    item_count: int
    sha256: str
    updated_at: str | None = None


class EigenhandUebergangsraumStoreOut(BaseModel):
    name: str
    stored: bool  # False = the same build was already there (no-op)
    replaced: bool  # True = a different build was overwritten
    sha256: str


class EigenhandSetupIn(BaseModel):
    """A hand's STANDING setup — typed once, read back by every import.

    Nib, ink and paper are photometric parameters of a whole campaign: keeping
    them in one place is what makes „identisch weiterschreiben" a lookup rather
    than a memory exercise. `geraet` is the capture device — the same two words
    `ingest` and the CLI take: `scanner` · `kamera`.

    The lengths mirror the columns (`String(128)`): without them an over-long
    value is a Postgres `StringDataRightTruncation` — a 500 the SQLite test
    harness cannot even produce, because SQLite ignores varchar limits.
    """

    style: str | None = None
    label: Annotated[str, Field(max_length=128)] | None = None
    feder: Annotated[str, Field(max_length=128)] | None = None
    tinte: Annotated[str, Field(max_length=128)] | None = None
    papier: Annotated[str, Field(max_length=128)] | None = None
    geraet: Annotated[str, Field(max_length=128)] | None = None
    note: str | None = None


class EigenhandSetupOut(EigenhandSetupIn):
    hand: str
    style: str
    updated_at: str | None = None


class EigenhandSetupsOut(BaseModel):
    setups: list[EigenhandSetupOut]


class EigenhandStripBoxOut(BaseModel):
    """One word box of a strip, with the coverage items its word carries.

    The items are what lets the admin view walk from a glyph or a join to the
    written words that hold it — the same `coverage.word_items` the Bestand
    counts, so „belegt" in the grid and „hier zu sehen" in the gallery agree.
    `index` is the box's position in the row, the address a word crop takes.
    """

    index: int
    word: str
    items: list[str]
    # The box's pixel rectangle inside the stored strip — [x0, y0, x1, y1],
    # derived from the printed Bogen layout (`core.eigenhand.pfad.frame_for_box`)
    # exactly as the word-crop route cuts it. It is what lets the view place a
    # Streifen-Pfad over a WORD crop: the stored registration is the strip's
    # frame, and the crop's frame is that minus this rectangle. `null` for a
    # Bogen printed before the cut geometry existed — then there is no crop to
    # place anything in either.
    rect_px: list[int] | None = None
    # The PRINTED ruling of this box, in the same strip pixels: the row of the
    # Grundlinie and the x-height between Grundlinie and Mittellinie. Nominal —
    # where the writer was ASKED to write, never where the hand actually wrote
    # (`core.eigenhand.pfad`, „NOMINAL, NOT MEASURED"), which is why the names
    # say so and the editor labels it „Saat".
    #
    # It travels because a box with no stored Bahn has no frame at all, and
    # that is exactly the box the author draws by hand: the follower gave up
    # there, and its Skip-Eintrag carries neither registration nor scale. The
    # alternative was for the SPA to re-derive it from `band_mm` and `cut_mm`,
    # which would put the crop arithmetic in a second language.
    nominal_baseline_row: float | None = None
    nominal_xh_px: float | None = None


class EigenhandBefundOut(BaseModel):
    """One Fassung's verdict sheet, as the workbench shows it.

    A SUGGESTION and never a status: the tick on the paper and the Siebung stay
    the verdict. Everything here is derived on read from the stored measurement
    — including `rang` among the strip's accepted Fassungen and `abgeloest_von`,
    the later Fassung that scores better — so a rank cannot go stale and a
    replacement suggestion cannot become a retirement.
    """

    vorschlag: Literal["sauber", "brauchbar", "neu schreiben"]
    grund: str
    guete: float
    nib: dict[str, Any] = {}
    unstetigkeit: dict[str, Any] = {}
    kringel: dict[str, Any] = {}
    duktus: dict[str, Any] = {}
    deckung: dict[str, Any] = {}
    lesbarkeit: dict[str, Any] = {}
    rang: int | None = None
    von: int | None = None
    abgeloest_von: str | None = None


class EigenhandStripOut(BaseModel):
    """One stored strip — metadata only; the pixels come from the image route."""

    strip: str
    fassung: str
    sheet: str
    row_index: int
    width_px: int
    height_px: int
    dpi: float
    crop_origin_mm: list[float]
    sha256: str
    bytes: int
    words: list[str] = []
    boxes: list[EigenhandStripBoxOut] = []
    befund: EigenhandBefundOut | None = None
    # The Fleckenmaske of this Fassung, so the view can draw the circles over
    # the image it just asked for — `null` where nobody has looked yet, which
    # is not the same as an empty list („looked, nothing to erase").
    flecken: list[EigenhandFleck] | None = None


class EigenhandStripListOut(BaseModel):
    hand: str
    strips: list[EigenhandStripOut]


class EigenhandPfadRegistration(BaseModel):
    """Where a path's units sit in the STRIP's pixels — not in a word crop's.

    ``px = (u·xh_px + tx, baseline_row + ty − v·xh_px)``. The strip is the one
    image that always exists, so a crop's frame follows by subtracting its box
    rectangle; storing the crop's frame instead would make the padding part of
    the contract.
    """

    tx: float
    ty: float = 0.0
    baseline_row: float


# The three closed vocabularies of a Streifen-Pfad entry, spelled here as
# literals because that is the only thing Pydantic can type with — and pinned
# against `core.eigenhand.pfad`, which is where a push is actually refused by
# them (`tests/test_api_eigenhand.py`). Two lists that drift would refuse
# different things at the two layers, and the 422 would name the wrong one.
PfadStatus = Literal["ok", "skipped"]
PfadGrund = Literal["not_selected", "no_geometry", "unauthored", "gave_up", "other"]
PfadSpanHerkunft = Literal["auto", "authored"]


class EigenhandPfadSpan(BaseModel):
    """Where one letter starts and ends ON a path — a Span with its Herkunft.

    Sample indices INTO one stroke of the same entry (`stroke`, then `first`
    and `last` within it), plus the shaped `slot` they belong to. `herkunft`
    says who drew the boundary: `auto` the follower, `authored` the author by
    hand — and an authored one is protected per field, so an ordinary re-follow
    of the box passes without taking it away
    (`core.eigenhand.pfad.displaced_authored`).

    A format 2 field. Until then the boundaries rode in the free, unchecked
    `meta`, where nothing held them against the strokes they index.
    """

    stroke: Annotated[int, Field(ge=0, le=127)]
    # The one bound that has nothing in the entry to be held against — so it is
    # the core constant itself here, and the two layers cannot refuse different
    # slots (`stroke`, `first` and `last` are bounded by the stroke they index).
    slot: Annotated[int, Field(ge=0, le=MAX_SLOT)]
    first: Annotated[int, Field(ge=0, le=4095)]
    last: Annotated[int, Field(ge=0, le=4095)]
    herkunft: PfadSpanHerkunft


class EigenhandPfad(BaseModel):
    """One written word's followed pen path — the Streifen-Pfad of one box.

    `strokes` is one polyline per pen-down stretch in the word's own units
    (baseline 0, midband 1, x from the word's origin) — the SAME frame
    `word_instances.strokes` uses, which is what lets one overlay component
    draw the Wörter view and the Eigenhand view alike.

    `verfahren` and `erzeugt_am` are the provenance the author asked to see;
    `konfiguration` is the follower configuration it was produced with, and
    `flecken_n` the size of the Fleckenmaske it was followed under — so a later
    brush edit shows as a „Maske geändert" hint instead of silently putting an
    old path over corrected pixels.

    Since format 2 an entry may also be a SKIP: `status: "skipped"` with a
    `grund` out of the closed list and no strokes at all, which is how the four
    reasons a box carries no path stopped being one indistinguishable state
    (author decision C, 2026-09-20). That is why `strokes`, `registration_px`
    and `xh_px` are nullable here — the bounds in this class are a sanity net,
    and which of them a given entry must actually fill is decided against the
    strip and the declared format by `core.eigenhand.pfad.check_paths`.

    Neither `In` nor `Out`: a path has the same shape in both directions.
    """

    box_index: Annotated[int, Field(ge=0, le=63)]
    word: str = Field(min_length=1, max_length=64)
    status: PfadStatus | None = None
    grund: PfadGrund | None = None
    detail: str | None = Field(default=None, max_length=200)
    strokes: list[list[list[float]]] = Field(default_factory=list, max_length=128)
    letter_spans: list[EigenhandPfadSpan] | None = Field(default=None, max_length=256)
    registration_px: EigenhandPfadRegistration | None = None
    xh_px: Annotated[float, Field(gt=0, le=20000)] | None = None
    verfahren: str = Field(min_length=1, max_length=64)
    konfiguration: dict[str, Any] = Field(default_factory=dict)
    meta: dict[str, Any] = Field(default_factory=dict)
    erzeugt_am: str | None = Field(default=None, max_length=10)
    flecken_n: int | None = Field(default=None, ge=0)


class EigenhandPfadeIn(BaseModel):
    """The Streifen-Pfade of one Fassung — a FULL replacement of the list.

    Full replace, like the Fleckenmaske and for the same reason: a follower run
    produces the whole row at once, and merging would have to guess what a
    missing box meant.

    `format` is REQUIRED, and that is the duty this field carried from the day
    the stored marker landed: while the write admitted exactly ONE format, a
    default bound to `PFAD_FORMAT` could not lie, because the only value it
    could take was the only value the 409 guard let through. Now that the guard
    admits every `SUPPORTED_FORMATS`, a push naming no format would claim
    whatever this image happens to write, and `write_pfade` would stamp the row
    with it — the same mislabelling the stored marker exists to prevent, moved
    from the read to the write. So a push says which shape it is in, or it is
    not a push. Every writer in the repo names it (`tools/eigenhand/pfad.py`,
    `tools/eigenhand/sync.py`, the local seed of `/verify-frontend`).
    """

    pfade: list[EigenhandPfad]
    format: int


class EigenhandPfadIn(BaseModel):
    """ONE box's Bahn, drawn by hand — the per-box write beside the full push.

    The editor answers a single word box, so a full replacement is the wrong
    shape for it: it would have to send back every other box of the row it
    happens to have read, and any follower run that landed in between would be
    overwritten by a list the browser assembled minutes ago. The route merges
    this one entry into the stored list and takes an `If-Match` token for the
    window that opens instead (`core.eigenhand.pfad.pfad_etag`).

    `verfahren` is NOT read from here — the route stamps `authored`, because
    this door exists for the author's own hand and nothing derived may come
    through it. A body that claims another provenance is refused rather than
    quietly re-labelled: silently turning a followed path into ground truth is
    the one mistake the whole authored rule exists to prevent.

    `format` travels for the same reason it does on the full push: the SERVER
    holds the contract, and an entry stored under semantics its row does not
    declare is the mislabelling `eigenhand_strips.pfade_format` exists to stop.
    """

    pfad: EigenhandPfad
    format: int


class EigenhandPfadeOut(BaseModel):
    """What a Fassung holds — `pfade: null` means nobody has followed it yet.

    An empty list is the other answer („followed, nothing found"), the same
    NULL/empty distinction the Fleckenmaske carries. `boxes` travels along so
    the view can place a path over a single word crop without a second read.

    `format` is filled from the ROW (`eigenhand_strips.pfade_format`); the
    default here is only what an instance built without one falls back to, and
    it follows the constant so no code path can silently claim format 1 after
    the constant has moved.
    """

    hand: str
    strip: str
    fassung: str
    format: int = PFAD_FORMAT
    pfade: list[EigenhandPfad] | None = None
    boxes: list[EigenhandStripBoxOut] = []


class EigenhandTintentreueSensorOut(BaseModel):
    """One sensor of the Tintentreue with its reading and the bounds it is held to.

    The wire twin of `core.eigenhand.tintentreue.Sensorwert`, field for field.
    `stufe` is null where the sensor carries no reading OR no bound — the two
    are told apart by `wert`, and neither may quietly count as green.
    """

    name: str
    wert: float | None = None
    soll: float | None = None
    gruen: float | None = None
    gelb: float | None = None
    stufe: int | None = None


# The steps of the Tintentreue, spelled here for the same reason the path
# vocabularies are: a CLOSED set decided in `core.eigenhand.tintentreue`
# (`STUFEN` plus the grey `STUFE_UNGEMESSEN`), and a wire type saying `str`
# would let a surface branch on a step this API never sends. Three measured
# steps and ONE grey: grey is the absence of a measurement rather than a fourth
# step, which is why it carries its reason in `grund` instead of a colour.
# Pinned against the core tuple in `tests/test_api_eigenhand.py`.
TintentreueStufe = Literal["folgt", "folgt teils", "folgt nicht", "nicht beurteilt"]


class EigenhandTintentreueOut(BaseModel):
    """„Folgt der Bahn die Tinte?" for one word box — DERIVED, never stored.

    The sensors are measured offline by the follower and stored in the free
    `pfade[].meta.tintenpfad`; the verdict is a reading of them under this
    hand's dated thresholds (`core.eigenhand.tintentreue`). So a calibration
    changes every answer at once and no stored row is rewritten — the same
    split the Streifen-Befund follows („Gemessen wird gespeichert, beurteilt
    wird abgeleitet").

    No scalar on purpose: a step out of `STUFEN` (or the grey „nicht
    beurteilt"), the sensor that NAMES it, and the raw readings. `grund` is
    that sensor's name where there is one and the reason for the grey state
    otherwise — always a sentence a surface can print without a lookup table.
    `vorlaeufig` says the thresholds are still the borrowed ones, so no surface
    can imply a calibration that has not happened.
    """

    stufe: TintentreueStufe
    grund: str
    gemessen: bool
    sensor: str | None = None
    sensoren: list[EigenhandTintentreueSensorOut] = []
    format: int
    schwellen_stand: str
    vorlaeufig: bool


class EigenhandKastenzaehlerOut(BaseModel):
    """How a Fassung reports its boxes: counted, never coloured.

    Author decision E of 2026-09-20 — „3 von 4 Kästen folgen" and no traffic
    light of its own, which would be a second verdict with its own vocabulary
    beside `befund.vorschlag` over the same Fassung.

    Counted over ALL boxes of the Fassung, never over the boxes a filter left
    standing: a counter that shrank with the filter would answer a different
    question every time the list is narrowed.
    """

    kaesten: int
    gemessen: int
    folgt: int
    von_hand: int


class EigenhandPfadBoxOut(BaseModel):
    """One word box's STATE — everything but the path itself.

    What the Nachfahr-Liste needs per box, with the few thousand points of the
    Bahn left behind: where it sits, what was written there, who made the entry
    and when, and what the sensors say about it. The points come from
    `GET /eigenhand/strips/{hand}/{strip}/{fassung}/pfade`, one Fassung at a
    time, when a surface actually draws one.

    `verfahren`, `erzeugt_am` and `flecken_n` are null where the box carries no
    entry at all; `status`/`grund`/`detail` additionally where the row was
    written under Streifen-Pfad format 1, which had no Skip-Eintrag.

    `absetzer_soll` is the number of joined runs the script writes this word in
    (`core.eigenhand.befund.body_runs_expected`) — BODY runs only, no
    Markenzüge, which is what a surface labels „Absetzer (Körper)". Answered
    here rather than derived in the client so the editor's target and the
    Tintentreue's Absetzer sensor cannot disagree; for a box that has an entry
    it is the same number as that sensor's `soll`, and for one that has none it
    is the only place it exists.

    `letter_spans_n` counts the stored letter boundaries and
    `letter_spans_authored_n` those among them the author corrected by hand.
    Counts of SPANS, not of letters: one letter can hold several. They answer
    „are the letters separated yet, and by whom" without the spans themselves,
    which index samples of a Bahn this read never carries.
    """

    box_index: int
    word: str
    absetzer_soll: int
    status: PfadStatus | None = None
    grund: PfadGrund | None = None
    detail: str | None = None
    verfahren: str | None = None
    erzeugt_am: str | None = None
    flecken_n: int | None = None
    letter_spans_n: int = 0
    letter_spans_authored_n: int = 0
    # The entry was followed under a Fleckenmaske of a different size than the
    # Fassung carries today, so its numbers describe other ink than the picture
    # now shows. Stated beside the verdict and not only inside it: the verdict
    # shows one grey state at a time (a hand-drawn box greys as „von Hand
    # gezeichnet" first), while the list wants to say „erst `pfad --apply`"
    # wherever it is true.
    stale: bool = False
    # Whether this box is still Nachfahr-work. Answered server-side so the rule
    # has one home: see `api.routers.eigenhand` for what counts as done.
    offen: bool = False
    tintentreue: EigenhandTintentreueOut


class EigenhandPfadFassungOut(BaseModel):
    """One Fassung's word boxes and its counter — no colour above the box."""

    strip: str
    fassung: str
    sheet: str
    row_index: int
    # The ROW's own marker (`eigenhand_strips.pfade_format`), never this
    # image's constant — the same rule the single-Fassung read follows.
    format: int
    # Whether the column holds a list at all: false says nobody has followed
    # this Fassung, which is not the same as „followed and this box got
    # nothing" (the NULL/empty distinction `EigenhandPfadeOut` draws).
    gefolgt: bool
    zaehler: EigenhandKastenzaehlerOut
    kaesten: list[EigenhandPfadBoxOut] = []


class EigenhandPfadBoxesOut(BaseModel):
    """Which word boxes of one hand are in which state — the meta-only read.

    One answer instead of one request per (strip, Fassung), and without the
    Bahnen: a path is a few thousand points per word, and „which boxes still
    want work" never needs one of them.

    A projection of the reserved own-hand pixels, so it lives behind the same
    gate and the same `private, no-store` as the pixels themselves.
    """

    hand: str
    fassungen: list[EigenhandPfadFassungOut] = []


class EigenhandArchiveOut(BaseModel):
    """One hand's complete bookkeeping as ROWS — what an archive run files.

    The Bestand answers „how far am I"; this answers „what exactly is in the
    tables", which is a different question and the only one a restore check can
    be built on. Strips appear with their sha256 and without their bytes: the
    private archive holds the images, and matching the hashes is what turns
    „repo + archive restores everything" into something mechanical.

    TWO omissions, both deliberate. The strip BYTES, as above — and the
    Streifen-Pfade, because a path is DERIVED: strip, layout and follower are
    all in the archive already, so a restored Fassung can be followed again,
    and carrying the paths would file a second truth beside the one that can
    regenerate them (eigenhand-erfassung.md §7.5). A restore therefore brings
    back every image, verdict and mask, and no path — which is what „re-run
    `tools.eigenhand.pfad`" is for.

    One box breaks that reasoning and is not yet answered here: a path the
    author drew BY HAND (`verfahren: "authored"`) is not a derivation, nothing
    can follow it again, and the protection rule only keeps it from being
    overwritten — it does not back it up. That is Q4's archive half
    (eigenhand-erfassung.md §7.5, Phase 2).
    """

    hand: str
    style: str
    setup: EigenhandSetupOut | None = None
    sheets: list[dict[str, Any]]
    fassungen: list[dict[str, Any]]
    strips: list[EigenhandStripOut]


class EigenhandStripIn(BaseModel):
    """A strip image pushed up by `tools.eigenhand.sync --mit-streifen`.

    The PNG travels base64-encoded in JSON rather than as multipart: the whole
    capture chain speaks JSON to this API, and one encoding beats a second
    upload path for ~350 KB. `sha256` is the archive's identity for these
    bytes — the server verifies it instead of trusting it.
    """

    sheet: str
    row_index: Annotated[int, Field(ge=0, le=99)]
    png_base64: str
    width_px: Annotated[int, Field(ge=1, le=20000)]
    height_px: Annotated[int, Field(ge=1, le=20000)]
    dpi: Annotated[float, Field(gt=0, le=4800)]
    # Exactly [x, y] in millimetres. Bounded rather than free: the origin is
    # half the crop arithmetic, so a missing or malformed one would serve a
    # plausible-looking crop of the wrong part of the strip.
    crop_origin_mm: Annotated[list[float], Field(min_length=2, max_length=2)]
    sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
