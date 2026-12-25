"""Public write-path endpoints — the render data the letter/word writer needs.

The public writer used to consume the admin /diagnostic endpoint, which re-runs
the image pipeline (chart load + binarize + skeletonize, ~0.2 s CPU) per request
and ships ~half admin-only overlay ballast. This router serves ONLY the render
subset, straight from the stored template rows — no chart I/O — and sets cache
headers so browser + edge absorb repeat traffic
(docs/proposals/schreibsystem-und-wortbench.md, Phase A). Read-only, no admin
gate — same visibility as /diagnostic.

Every route here passes the in-process rate limiter (`api/rate_limit.py`,
applied as middleware so it covers every method including HEAD). The two
`/word` routes pass a SECOND, much narrower bucket first: they are the one
public read whose cost the CALLER sets, and a unique text misses every cache by
construction. The batch and single glyph reads are bounded by the authored
inventory and only meet the wide budget.
"""

import logging
import unicodedata

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from api.dependencies import require_db, require_source
from api.glyph_svg import glyph_svg, word_svg
from api.http import BROWSER_ONLY_CACHE, CACHE_CONTROL, NO_STORE
from api.rendering import render_payload_cached, resolve_render_context
from core.compose import compose_word
from core.database import (
    LAUFFORM_VARIANT,
    GlyphPairRepository,
    Source,
    Template,
    TemplateRepository,
    template_render_row,
)
from core.rounding import round_wire_numbers
from core.shaping import decompose_ligature_slot, glyph_keys_of, shape_text


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/sources/{source_id}/write", tags=["write"])

# A word/sheet needs one entry per UNIQUE glyph key — the full Tafel is ~30,
# the /federprobe input is capped at 48 chars, so 80 bounds any legitimate use.
MAX_BATCH_KEYS = 80

# /word input bound: comfortably above the /federprobe cap (48) and the
# Schriftkunde specimen, small enough to bound compose CPU per request.
MAX_TEXT_LEN = 160


def _template_render_entry(t: Template) -> dict:
    """Row dict plus the identity fields the payload memo keys on."""
    return {"row": template_render_row(t), "id": t.id, "updated_at": t.updated_at}


def _cached_payload(entry: dict, glyph_key: str, ctx) -> dict:
    """Memoised render payload for one pre-dereferenced template entry.

    The returned dict is SHARED across requests (api.rendering payload cache)
    — callers copy before annotating and never mutate it or its children.
    """
    return render_payload_cached(entry["row"], glyph_key, entry["id"], entry["updated_at"], ctx)


def _geometry_response(content: dict) -> Response:
    """Serialize a render/compose payload directly, bypassing FastAPI's
    jsonable_encoder walk — pure overhead over these already-JSON-safe dicts
    of plain floats/lists (~100k numbers per word batch).

    `JSONResponse` is the stdlib encoder, on purpose. orjson did this until
    2026-12, when its serializer turned out to be able to write past its own
    buffer, with no fixed release (GHSA-x24x-6cph-g679, GHSA-gxwc-9pfr-x84p).
    The bytes are the same for a rounded payload. The encoder is slower, 0.8 ms
    more for `lesen` and about 19 ms more at 100k numbers, each time less than
    the rounding walk below: together 80 ms for the largest batches, so every
    route calls this in the threadpool, where the event loop waits a third of
    that at a time.

    A non-finite number is a 500 instead of a `null` the edge would keep for a
    day. An `HTTPException` and not the bare `ValueError`: the handler for
    unhandled errors sits outside the CORS middleware, so the browser would see
    a network error and retry a request that cannot succeed.

    The payload is put back on the documented 4-decimal contract here, at the
    serialisation boundary and nowhere else (`core.rounding`): the pipeline
    rounds what it stores, but composition multiplies those inputs apart again,
    so a third of `/write/word`'s numbers carried float64 noise below the
    contract's own resolution — 46,440 identity / 13,864 gzip bytes for `lesen`
    against 30,570 / 10,840 rounded. `core/compose.py`, the golden parity
    fixture and the word-sample score (which reads the composition, not the
    wire payload) stay untouched; `/write/glyphs` was already inside the
    contract except for the fluent widening's two values, and moved by 24 bytes
    in 61,064.
    """
    try:
        return JSONResponse(round_wire_numbers(content), headers={"Cache-Control": CACHE_CONTROL})
    except ValueError as exc:
        logger.exception("a render payload could not be serialised")
        raise HTTPException(
            status.HTTP_500_INTERNAL_SERVER_ERROR, detail="internal server error", headers={"Cache-Control": NO_STORE}
        ) from exc


@router.get("/glyphs")
async def get_write_glyphs(
    keys: str = Query(..., description="comma-separated glyph_keys, e.g. 'l,e,longs'"),
    variant: int = Query(0, ge=0, le=999, description=f"template variant; {LAUFFORM_VARIANT} = the Laufform row"),
    source: Source = Depends(require_source),
    db: AsyncSession = Depends(require_db),
):
    """Batch render payloads — one round trip for a whole word or Tafel.

    Keys without a canonical land in `missing` instead of failing the batch:
    the client renders what exists and falls back per slot (ligature decompose,
    "not yet curated" notice).

    `variant` selects WHICH stored form is rendered. The default 0 is the
    authored chart ductus every public surface writes with; the admin letter
    view also asks for `LAUFFORM_VARIANT` to show the derived running form
    beside it. A variant a glyph has no row for behaves exactly like an unknown
    key — it lands in `missing`, so asking for the Laufform of a letter that
    never got one is an empty answer, not an error.
    """
    requested = [k for k in dict.fromkeys(k.strip() for k in keys.split(",")) if k]
    if not requested:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail="keys must name at least one glyph_key")
    if len(requested) > MAX_BATCH_KEYS:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail=f"at most {MAX_BATCH_KEYS} keys per request")

    ctx = await resolve_render_context(source, db)
    templates = await TemplateRepository(db).get_many(source.style_id, requested, variant=variant, render_only=True)
    # Dereference the ORM rows into plain dicts ON the event loop — touching a
    # session-bound instance from the threadpool is not thread-safe (an
    # expired/deferred attribute would lazy-load off-loop).
    entries = {t.glyph_key: _template_render_entry(t) for t in templates}
    missing = [k for k in requested if k not in entries]

    # Silhouette/centerline sampling is pure numpy but adds up over ~30 glyphs —
    # keep it off the event loop like the diagnostic does (cache misses only;
    # hits are dict lookups).
    def compute() -> list[dict]:
        out: list[dict] = []
        for key in requested:
            entry = entries.get(key)
            if entry is None:
                continue
            # Shallow copy: the memoised payload is shared across requests.
            out.append({**_cached_payload(entry, key, ctx), "glyph_key": key})
        return out

    glyphs = await run_in_threadpool(compute)
    return await run_in_threadpool(_geometry_response, {"glyphs": glyphs, "missing": missing})


async def compose_word_payload(text: str, source: Source, db: AsyncSession, *, provenance: bool = False) -> dict:
    """Shape + fetch templates + approved pair overrides + compose ONE text.

    The single server-side word-composition path: /write/word serves it to the
    public writer and the admin specimen-score endpoint re-runs it with
    ``provenance=True`` — so a score always judges exactly the composition the
    writer draws, overrides included. ``text`` is expected pre-normalised.
    """
    ctx = await resolve_render_context(source, db)

    repo = TemplateRepository(db)
    slots = shape_text(text)
    keys = glyph_keys_of(slots)
    entries: dict[str, dict] = {
        t.glyph_key: _template_render_entry(t) for t in await repo.get_many(source.style_id, keys, render_only=True)
    }
    # Ligature fallback (one extra query at most, only when something is missing).
    if any(s.ligature and s.key and s.key not in entries for s in slots):
        expanded = []
        for s in slots:
            if s.ligature and s.key and s.key not in entries:
                expanded.extend(decompose_ligature_slot(s) or [s])
            else:
                expanded.append(s)
        slots = expanded
        keys = glyph_keys_of(slots)
        extra = [k for k in keys if k not in entries]
        for t in await repo.get_many(source.style_id, extra, render_only=True):
            entries[t.glyph_key] = _template_render_entry(t)

    # Approved pair overrides for this text's adjacent joined pairs (redesign
    # R3): one query for the whole word; no rows → the generator path stays
    # byte-identical.
    adjacent: list[tuple[str, str]] = []
    for a, b in zip(slots, slots[1:], strict=False):
        if a.key and b.key and a.joins and b.joins and not a.space and not b.space:
            adjacent.append((a.key, b.key))
    pair_overrides = await GlyphPairRepository(db).approved_for_pairs(source.style_id, adjacent)

    # Laufform variant rows (templates LAUFFORM_VARIANT — the median running
    # forms derived from the specimen words): compose renders them for glyphs
    # in a flowing run; no rows → chart behaviour, byte-identical.
    laufform_entries: dict[str, dict] = {
        t.glyph_key: _template_render_entry(t)
        for t in await repo.get_many(source.style_id, keys, variant=LAUFFORM_VARIANT, render_only=True)
    }

    # Render geometry + composition are pure numpy/python — off the event loop.
    # The memoised payloads are shared across requests; compose_word reads
    # them without mutating (pinned by the golden parity fixture).
    def compute() -> dict:
        payloads = {key: (_cached_payload(entries[key], key, ctx) if key in entries else None) for key in keys}
        laufform = {key: _cached_payload(entry, key, ctx) for key, entry in laufform_entries.items()}
        return compose_word(
            slots,
            payloads,
            pen=ctx.pen,
            pair_overrides=pair_overrides,
            provenance=provenance,
            laufform_by_key=laufform or None,
        )

    return await run_in_threadpool(compute)


@router.get("/word")
async def get_write_word(
    text: str = Query(..., description="the word or line to write (NFC-normalised, trimmed, ≤160 chars)"),
    source: Source = Depends(require_source),
    db: AsyncSession = Depends(require_db),
):
    """Compose a whole word/line server-side — ONE cacheable request per text.

    Shaping (long-s rule, closed ligature set, positions), glyph placement and
    the generated Übergänge all run in Python (core.shaping + core.compose, the
    single composition source of truth); the client only animates the returned
    draw items in order. A closed-set ligature without a canonical decomposes
    into its letters server-side, mirroring the old client fallback; whatever
    still has no template lands in ``missing`` and composes as a gap.
    """
    return await _word_json(text, source, db)


async def _word_json(text: str, source: Source, db: AsyncSession) -> Response:
    """The `/word` answer — shared by the query form and the path form."""
    normalized = _normalized_text(text)
    composed = await compose_word_payload(normalized, source, db)
    return await run_in_threadpool(_geometry_response, {"text": normalized, **composed})


def _normalized_text(text: str) -> str:
    """The `/word` input contract, shared by the JSON and the SVG read."""
    normalized = unicodedata.normalize("NFC", text).strip()
    if not normalized:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, detail="text must contain at least one non-space character"
        )
    if len(normalized) > MAX_TEXT_LEN:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, detail=f"text is limited to {MAX_TEXT_LEN} characters"
        )
    return normalized


@router.get("/word.svg")
async def get_write_word_svg(
    text: str = Query(..., description="the word or line to write (NFC-normalised, trimmed, ≤160 chars)"),
    source: Source = Depends(require_source),
    db: AsyncSession = Depends(require_db),
):
    """The composed word as an SVG image — the same draw items `/word`
    returns, drawn on the script's ruling (api/glyph_svg.py::word_svg).

    For clients that cannot run the SPA: an assistant asked to show a word in
    Sütterlin fetches this. Letters without a canonical compose as gaps and are
    named in the JSON's `missing`; a text with nothing to draw at all is a 404
    that lists them, not an empty picture.
    """
    return await _word_svg_response(text, source, db)


async def _word_svg_response(text: str, source: Source, db: AsyncSession) -> Response:
    """The `/word.svg` answer — shared by the query form and the path form."""
    normalized = _normalized_text(text)
    composed = await compose_word_payload(normalized, source, db)
    if not composed.get("items"):
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail=f"nothing to write for {normalized!r}: no canonical for {', '.join(composed.get('missing') or [])}",
        )
    svg = await run_in_threadpool(word_svg, composed, name=f"{normalized} — {source.title}")
    return Response(content=svg, media_type="image/svg+xml", headers={"Cache-Control": BROWSER_ONLY_CACHE})


# The PATH form of the two word reads: the same answers as `/word?text=…` and
# `/word.svg?text=…`, with the text as a path segment instead of a query
# parameter. It exists because query strings get lost between an agent and
# this API — a strict AI fetch client (Claude's web_fetch, 2026-09-18)
# normalises an unseen URL to the closest one it has already seen and drops
# the query; cache-key normalisation and corporate proxies do the same. The
# server then answers a correct 422 (`text` missing) that such a client shows
# only as a status code, so the failure is silent. A path carries the text
# through all of that. `/write/word/{text}.svg` is declared BEFORE the JSON
# form for the same reason the glyph routes are: a `{text}` segment would
# otherwise swallow `lesen.svg` as the text "lesen.svg". The price of that
# order is that a text ENDING in `.svg` cannot be asked for as JSON here —
# `/word/report.svg` is the picture of "report" — and a text containing a
# slash cannot travel this way at all (a `{text}` segment stops at `/`, and
# the ASGI server decodes `%2F` before routing). Both stay with the query
# form, which is the documented contract; the path form is the fallback for
# clients that lose the query, not a second complete API.
@router.get("/word/{text}.svg")
async def get_write_word_svg_by_path(
    text: str, source: Source = Depends(require_source), db: AsyncSession = Depends(require_db)
):
    """`/word.svg?text=…` with the text as the last path segment — for clients
    that drop query strings. Same input contract, same picture, same 404."""
    return await _word_svg_response(text, source, db)


@router.get("/word/{text}")
async def get_write_word_by_path(
    text: str, source: Source = Depends(require_source), db: AsyncSession = Depends(require_db)
):
    """`/word?text=…` with the text as the last path segment — for clients
    that drop query strings. Same input contract, same payload."""
    return await _word_json(text, source, db)


async def _single_glyph_payload(glyph_key: str, source: Source, db: AsyncSession) -> dict:
    """The memoised render payload of ONE glyph — 404 when no canonical is
    traced yet. Shared across requests: callers copy before annotating."""
    template = await TemplateRepository(db).get(source.style_id, glyph_key, render_only=True)
    if template is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"no canonical for {glyph_key!r}")
    ctx = await resolve_render_context(source, db)
    entry = _template_render_entry(template)
    return await run_in_threadpool(_cached_payload, entry, glyph_key, ctx)


# Declared BEFORE the plain single-glyph route: a `{glyph_key}` segment would
# otherwise swallow `e.svg` as the key "e.svg" and answer 404.
@router.get("/glyphs/{glyph_key}.svg")
async def get_write_glyph_svg(
    glyph_key: str, source: Source = Depends(require_source), db: AsyncSession = Depends(require_db)
):
    """The written form of one glyph as an SVG image — the same silhouettes
    the JSON payload carries, drawn on the script's ruling (api/glyph_svg.py).

    For clients that cannot run the SPA: an assistant asked what a letter
    looks like can fetch this and show it, where the JSON is a number list.
    404 when no canonical is traced yet, like the JSON read.
    """
    payload = await _single_glyph_payload(glyph_key, source, db)
    svg = await run_in_threadpool(glyph_svg, payload, name=f"{glyph_key} — {source.title}")
    return Response(content=svg, media_type="image/svg+xml", headers={"Cache-Control": BROWSER_ONLY_CACHE})


@router.get("/glyphs/{glyph_key}")
async def get_write_glyph(
    glyph_key: str, source: Source = Depends(require_source), db: AsyncSession = Depends(require_db)
):
    """Render payload for one glyph — 404 when no canonical is traced yet."""
    payload = await _single_glyph_payload(glyph_key, source, db)
    # Shallow copy before annotating — the memoised payload is shared.
    return await run_in_threadpool(_geometry_response, {**payload, "glyph_key": glyph_key})
