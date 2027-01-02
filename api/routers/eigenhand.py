"""Eigenhand endpoints — the own-hand Bestand and the Bogen printer.

The capture chain is local: scans, crops and Fassung images are the reserved
own-hand dataset and never leave the author's machine
(docs/proposals/eigenhand-erfassung.md §8). Its BOOKKEEPING is not: which
Streifen exist how often, and which Bögen were printed, live in the shared DB
(``eigenhand_sheets`` / ``eigenhand_fassungen``, migration 0024) — the owner's
call on 2026-08-23, and the reason this view works on the deployed site at all.
The strip ids resolve to words through the committed plan
(``core/eigenhand/streifen.json``), so nothing about the pixels is needed to
count what a hand already covers.

* ``GET /eigenhand/hands`` — the hands that have rows, plus the styles.
* ``GET /eigenhand/bestand/{hand}`` — strips, Fassungen, Bögen, which glyphs
  and joins are written out of how many the plan can produce (capitals, digits
  and signs included), and the print queue.
* ``POST /eigenhand/sheets`` — print the next Bogen or a stack: ONE selection
  for the whole job (the pages continue the queue, no strip on two sheets),
  every Bogen recorded as its own row. A job always starts at the front of the
  queue — a printed-but-unwritten Bogen holds nothing back (owner, 2026-08-26).
* ``GET /eigenhand/sheets/{hand}/{sheet}/pdf`` — the Bogen, re-rendered from
  its stored layout (the bytes follow from the geometry, not the other way
  round).
* ``GET /eigenhand/stacks/{hand}/pdf?sheets=B0007,B0008`` — several recorded
  Bögen as ONE PDF, one page each, re-rendered the same way.
* ``GET /eigenhand/sheets/{hand}/{sheet}/layout`` — that layout, for the local
  ingest run that registers a scan against it.
* ``POST /eigenhand/fassungen`` — the local Siebung pushing its verdicts up.
* ``GET /eigenhand/archive/{hand}`` — the hand's bookkeeping as rows, for the
  archive run and the restore check (strip hashes, never strip bytes).
* ``GET|PUT /eigenhand/setups[/{hand}]`` — the hand's standing nib/ink/paper.
* ``GET|PUT /eigenhand/uebergangsraum`` — the Soll universe (weights ∪ pool
  items, with provenance), one hand-independent row; pushed whole by
  ``tools.eigenhand.universe --push``, idempotent on a content hash.
* ``GET|PUT /eigenhand/strips/…`` — the written strip itself, and any single
  word cut out of it.
* ``PATCH /eigenhand/strips/{hand}/{strip}/{fassung}/flecken`` — the
  Fleckenmaske: the printer's toner specks as circles, painted out on read and
  never in the filed bytes (proposal §7.4).
* ``GET|PUT /eigenhand/strips/{hand}/{strip}/{fassung}/pfade`` — the
  Streifen-Pfad: the followed pen path per written word, stored as data beside
  the image and loaded only when the view asks for it (proposal §7.5). A box
  whose stored path was drawn by HAND is never replaced by a followed one: the
  whole push is refused with 409 unless it carries ``?replace_authored=true``.
* ``PATCH /eigenhand/strips/{hand}/{strip}/{fassung}/pfade/{box}`` — ONE box's
  Bahn, drawn by hand in the workbench. The only door a path can come through
  from the browser, and the reason the read and the full push now carry an
  ``ETag``: this write merges into a list somebody else may have replaced in
  the meantime, so it demands the token of the list it was drawn on
  (``If-Match``, 412 on conflict).
* ``GET /eigenhand/pfade/{hand}`` — the same paths' STATE, hand-wide and
  without a single point on the wire: which word boxes carry which Bahn, what
  the Tintentreue says about each, and which of them are still work
  (``?nur=offen``).

The strips are the one place where own-hand PIXELS do travel (owner, 2026-08-24)
— so that the workbench can show a written Streifen the way it shows a chart
crop. They stay admin-gated and uncacheable, and the private ARCHIVE stays the
master copy: every stored row carries the sha256 its archived file has, which is
what makes „repo + archive restores everything" a check rather than a hope.

Compute is shared with the terminal chain (``core/eigenhand``), so the admin
view and ``python -m tools.eigenhand.report`` cannot disagree about one hand.
Since the author's decision of 2026-08-25 that includes the Soll: the
Übergangsraum weight table — a DERIVED aggregate of consult-only corpora,
never the corpora themselves — is pushed up by ``tools.eigenhand.universe
--push`` (``PUT /eigenhand/uebergangsraum``), and with it the server shows the
Erstbeleg- and Ausbau-Quote and ranks repetition candidates by weighted Soll
gain, exactly like the terminal. Without the row (a fresh DB) it still answers
everything but the Quoten, and says so.

Uploading scans is deliberately NOT here (owner, 2026-08-23): ingest needs the
file on disk, and the Siebung is already a local HTML review page.

Admin-gated in full — the reads too, because a Bestand is the reserved
dataset's inventory.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import io
import json
import logging
import unicodedata
from datetime import date as date_cls
from functools import lru_cache
from typing import Annotated, Any, Literal
from urllib.parse import quote

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession

from api.auth import require_admin
from api.dependencies import require_db
from api.schemas import (
    EigenhandArchiveOut,
    EigenhandBefundOut,
    EigenhandBestandOut,
    EigenhandFleckenIn,
    EigenhandFleckenOut,
    EigenhandHandsOut,
    EigenhandKastenzaehlerOut,
    EigenhandPfadBoxesOut,
    EigenhandPfadBoxOut,
    EigenhandPfadeIn,
    EigenhandPfadeOut,
    EigenhandPfadFassungOut,
    EigenhandPfadIn,
    EigenhandSetupIn,
    EigenhandSetupOut,
    EigenhandSetupsOut,
    EigenhandSheetImportIn,
    EigenhandSheetIn,
    EigenhandSheetsOut,
    EigenhandStripBoxOut,
    EigenhandStripIn,
    EigenhandStripListOut,
    EigenhandStripOut,
    EigenhandSyncIn,
    EigenhandSyncOut,
    EigenhandTintentreueOut,
    EigenhandUebergangsraumIn,
    EigenhandUebergangsraumOut,
    EigenhandUebergangsraumStoreOut,
)
from core.database import EigenhandRepository
from core.eigenhand import bogen, coverage, crop, flecken, geometry
from core.eigenhand.befund import (
    BEFUND_FORMAT,
    befund_index,
    body_runs_expected,
    hand_nib,
    kringel_catalogue,
    measure_plane,
)
from core.eigenhand.bestand import bestand as build_bestand
from core.eigenhand.faellig import faellig
from core.eigenhand.flecken import FLECKEN_FORMAT
from core.eigenhand.ids import STYLE_IDS, is_fassung_id, is_hand_id, is_sheet_id, is_strip_id, style_of_hand
from core.eigenhand.pfad import (
    AUTHORED,
    FIELD_PATH,
    FIELD_SPANS,
    SUPPORTED_FORMATS,
    authored_spans,
    check_paths,
    displaced_authored,
    frames_of_row,
    pfad_etag,
)
from core.eigenhand.plan import load_plan, shaping_form_of, words_of
from core.eigenhand.tintentreue import GRUND_VON_HAND, STUFEN, Tintentreue, tintentreue, zaehler


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/eigenhand", tags=["eigenhand"], dependencies=[Depends(require_admin)])

# A strip is one A4 row at 300 DPI — measured ~200–370 KB. The cap is generous
# enough for 600 DPI Kurrent (Schwellzug hairlines, proposal §6) and small
# enough that a mis-pointed upload cannot push a scan of a whole page into a
# row that is supposed to hold one strip.
MAX_STRIP_BYTES = 8 * 1024 * 1024

# The pixels are the reserved dataset: no shared cache, no disk cache, no
# revalidation. `private` alone would still let the browser keep a copy.
STRIP_CACHE_CONTROL = "private, no-store"


def _checked_hand(hand: str) -> str:
    """A hand id is a row key here and a directory name locally — same shape."""
    if not is_hand_id(hand):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            detail=(
                f"hand id {hand!r} must be a plain `<schreiber>-<stil>` name (lowercase ASCII, digits "
                f"and dashes) ending in a known style ({', '.join(STYLE_IDS)}), e.g. mn-suetterlin"
            ),
        )
    return hand


def _checked_sheet(sheet: str) -> str:
    if not is_sheet_id(sheet):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"sheet id {sheet!r} must be a plain `B<nnnn>`")
    return sheet


def _guard(call, *args, **kwargs):
    """Run shared compute and turn its CLI-style refusals into 400s.

    ``core.eigenhand`` refuses bad input with ``SystemExit`` — right for the
    terminal, fatal for a server: SystemExit is a BaseException and would
    travel straight past the exception middleware.
    """
    try:
        return call(*args, **kwargs)
    except SystemExit as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/hands", response_model=EigenhandHandsOut)
async def list_hands(db: AsyncSession = Depends(require_db)) -> EigenhandHandsOut:
    """The hands that already have rows, plus the styles a new one may use."""
    return EigenhandHandsOut(hands=await EigenhandRepository(db).hands(), styles=list(STYLE_IDS))


@router.get("/bestand/{hand}", response_model=EigenhandBestandOut)
async def read_bestand(hand: str, queue: int = 9, db: AsyncSession = Depends(require_db)) -> EigenhandBestandOut:
    """Everything the hand holds — Ist against what the strip plan can produce.

    The pen is derived here rather than inside `bestand()`, the same way the
    strip listing derives its Befunde: it is a MEASUREMENT over the Fassungen,
    not a count against the plan. It has to come off the Kartei for a second
    reason — the stored strip IMAGES are an opt-in upload (`tools.eigenhand.sync
    --mit-streifen`), so a figure read from those would call a fully measured
    hand unmeasured for as long as its pixels stay in the private archive.

    The due list (`faellig`) rides along for the opposite reason: it is the same
    subject, read at the same moment, and a route of its own would be a second
    request to keep in sync with every reload of this one. Both extra reads are
    deliberately the deferred ones — `hand_setup` is one small row, `strips_of`
    carries neither the PNG nor the `pfade` column.
    """
    _checked_hand(hand)
    repo = EigenhandRepository(db)
    kartei = await repo.kartei(hand, style_of_hand(hand) or "")
    soll = await _stored_soll(repo)
    nib = hand_nib(kartei)
    setup = await repo.hand_setup(hand)
    stored = {(row.strip, row.fassung) for row in await repo.strips_of(hand)}
    data = _guard(build_bestand, load_plan(), kartei, max(1, min(queue, 50)), soll)
    due = faellig(kartei, setup=setup is not None, stored=stored, soll=soll is not None)
    return EigenhandBestandOut.model_validate(
        {**data, "faellig": due, "nib_median": nib.units, "nib_readings": nib.readings}
    )


async def _stored_soll(repo: EigenhandRepository) -> tuple[dict[str, float], dict[str, int]] | None:
    """The Soll model from the stored Übergangsraum row, or None before the first push.

    One derivation on both surfaces: the row holds the COMPLETE table (corpus
    weights ∪ pool items at 0), so `coverage.soll_from_weights` yields the
    same targets `tools.eigenhand.pool.soll_model` yields locally.
    """
    row = await repo.uebergangsraum()
    return coverage.soll_from_weights(row.items) if row is not None else None


def _uebergangsraum_sha256(body: EigenhandUebergangsraumIn) -> str:
    """The content hash the push is idempotent on — canonical JSON, provenance included."""
    content = body.model_dump(mode="json")
    return hashlib.sha256(json.dumps(content, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _uebergangsraum_out(row) -> EigenhandUebergangsraumOut:
    return EigenhandUebergangsraumOut(
        name=row.name,
        format=row.format,
        en_weight=row.en_weight,
        min_count=row.min_count,
        min_word_len=row.min_word_len,
        corpora=dict(row.corpora),
        words_used=dict(row.words_used),
        corpus_items=row.corpus_items,
        pool_sha256=row.pool_sha256,
        item_count=row.item_count,
        items=dict(row.items),
        sha256=row.sha256,
        updated_at=row.updated_at.isoformat() if row.updated_at else None,
    )


@router.get("/uebergangsraum", response_model=EigenhandUebergangsraumOut)
async def read_uebergangsraum(db: AsyncSession = Depends(require_db)) -> EigenhandUebergangsraumOut:
    """The stored Soll universe with its provenance — 404 before the first push.

    Served whole (items included): the archive run needs every number, and the
    Werkbank reads the provenance off the same answer.
    """
    row = await EigenhandRepository(db).uebergangsraum()
    if row is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail="no Übergangsraum stored yet — push it: uv run python -m tools.eigenhand.universe --push",
        )
    return _uebergangsraum_out(row)


@router.put("/uebergangsraum", response_model=EigenhandUebergangsraumStoreOut)
async def put_uebergangsraum(
    body: EigenhandUebergangsraumIn, db: AsyncSession = Depends(require_db)
) -> EigenhandUebergangsraumStoreOut:
    """Store the Soll universe — whole, idempotent, replaced only by a different build.

    The table is one indivisible build (every target is scaled against its own
    maximum), so this is the one eigenhand write that REPLACES rather than
    appends: the same content again is a no-op, a different build takes the
    row over — the previous build is derivable from corpus + pool and sits in
    the archive snapshot the operating recipe takes before a push. Never a
    partial update: a filtered table would silently rescale every Soll.
    """
    for item in body.items:
        if not coverage.is_item_key(item):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"{item!r} is not a coverage item key")
    digest = _uebergangsraum_sha256(body)
    repo = EigenhandRepository(db)
    existing = await repo.uebergangsraum(body.name)
    if existing is not None and existing.sha256 == digest:
        return EigenhandUebergangsraumStoreOut(name=body.name, stored=False, replaced=False, sha256=digest)
    await repo.store_uebergangsraum(
        name=body.name,
        format=body.format,
        en_weight=body.en_weight,
        min_count=body.min_count,
        min_word_len=body.min_word_len,
        corpora=body.corpora,
        words_used=body.words_used,
        corpus_items=body.corpus_items,
        pool_sha256=body.pool_sha256,
        items=body.items,
        sha256=digest,
    )
    await db.commit()
    return EigenhandUebergangsraumStoreOut(name=body.name, stored=True, replaced=existing is not None, sha256=digest)


@router.post("/sheets", response_model=EigenhandSheetsOut, status_code=status.HTTP_201_CREATED)
async def print_sheets(body: EigenhandSheetIn, db: AsyncSession = Depends(require_db)) -> EigenhandSheetsOut:
    """Compose the next Bogen or a whole stack in ONE selection, then record every Bogen as its own row.

    The queue is walked once for the job (`compose_stack`): the pages continue
    it among themselves, ids are minted consecutively, and the job starts at
    the queue's front — a printed-but-unwritten Bogen holds nothing back.
    """
    hand = _checked_hand(body.hand)
    style = body.style or style_of_hand(hand)
    if style not in geometry.PRESETS:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"unknown style {style!r}")
    if body.sheets > 1 and body.strips:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, detail="`strips` names the rows of ONE Bogen — print a stack without it"
        )
    for strip in body.strips or []:
        if not is_strip_id(strip):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"strip id {strip!r} must be a plain `S<nnnn>`")

    plan = load_plan()
    repo = EigenhandRepository(db)
    # One Kartei read, one selection for the whole stack: the pages continue
    # the queue among themselves, and the job starts at the queue's front.
    # The same Soll the Bestand's queue shows: the printed Bogen and the
    # displayed queue must never disagree about which strip comes next.
    kartei = await repo.kartei(hand, style)
    soll = await _stored_soll(repo)
    stack = _guard(
        bogen.compose_stack,
        plan=plan,
        kartei=kartei,
        hand=hand,
        style=style,
        date=body.date or date_cls.today().isoformat(),
        sheets=body.sheets,
        rows=body.rows,
        repeat=body.repeat,
        strips=body.strips,
        hints=body.hints,
        soll=soll,
    )
    printed = []
    for composed in stack["sheets"]:
        await repo.add_sheet(
            hand=hand,
            style=style,
            sheet=composed["sheet"],
            printed_on=composed["layout"]["provenance"]["date"],
            strips=composed["strips"],
            layout=composed["layout"],
            sha256=composed["layout_sha256"],
        )
        printed.append({"sheet": composed["sheet"], "strips": composed["strips"], "bytes": len(composed["pdf"])})
    await db.commit()
    return EigenhandSheetsOut(hand=hand, style=style, sheets=printed)


@router.get("/stacks/{hand}/pdf")
async def read_stack_pdf(hand: str, sheets: str, db: AsyncSession = Depends(require_db)) -> Response:
    """Several recorded Bögen as ONE PDF — one page each, re-rendered from their layouts.

    `sheets` is a comma-separated list of ids in page order (the order the
    print job returned them). Every id must be recorded for this hand; a
    missing one is a 404 for the whole request, not a shorter document.
    """
    ids = [part.strip() for part in sheets.split(",") if part.strip()]
    if not ids:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="`sheets` names at least one Bogen")
    if len(ids) > 20:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="a stack holds at most 20 Bögen")
    layouts = [(await _sheet_row(hand, sheet, db)).layout for sheet in ids]
    pdf = _guard(bogen.render_stack_pdf, layouts)
    name = ids[0] if len(ids) == 1 else f"{ids[0]}-{ids[-1]}"
    return Response(
        pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{hand}-{name}.pdf"', "Cache-Control": "no-store"},
    )


@router.put("/sheets/{hand}/{sheet}", status_code=status.HTTP_201_CREATED)
async def import_sheet(
    hand: str, sheet: str, body: EigenhandSheetImportIn, db: AsyncSession = Depends(require_db)
) -> dict:
    """Register a Bogen that was printed locally, so both surfaces mint one id space.

    Sheet ids come from whichever Kartei composed the Bogen. Pushing the local
    ones up is what keeps the server from handing out an id the paper on the
    desk already carries. Idempotent: the same layout again is a no-op, a
    DIFFERENT layout under the same id is a conflict, never an overwrite — the
    layout is the contract a scan was registered against.
    """
    _checked_hand(hand)
    _checked_sheet(sheet)
    # The layout arrives from the client and then BECOMES the record: the PDF
    # is re-rendered from it and a scan is registered against it. So it has to
    # be the layout of THIS Bogen — same check tools/eigenhand/apply.py makes
    # locally before it files a row into a hand ("refusing to file into the
    # wrong hand"). Without it a PUT on B0001 could store a layout claiming
    # another hand, and every later read would answer with that.
    named = (body.layout.get("hand"), body.layout.get("sheet"), body.layout.get("style"))
    if named != (hand, sheet, body.style):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            detail=(
                f"layout is for {named[0]}/{named[1]} ({named[2]}), not {hand}/{sheet} ({body.style}) — "
                "refusing to record a Bogen under the wrong id"
            ),
        )
    rows = [row.get("strip") for row in body.layout.get("rows", [])]
    if rows != list(body.strips):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, detail=f"strips {body.strips} do not match the layout's rows {rows}"
        )
    # Derived, never trusted: the hash is what the idempotency and the conflict
    # below turn on, so a client could otherwise declare two different layouts
    # identical (or one layout different from itself).
    digest = bogen.layout_digest(body.layout)
    # A Kartei written before the digest became canonical still declares the
    # old spelling's hash (insertion order, the way `layout.json` was written
    # then). The body carries that order, so the legacy digest is reproducible
    # here — accept both, so a rollout never strands a local Kartei.
    legacy = hashlib.sha256((json.dumps(body.layout, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest()
    if body.layout_sha256 not in (digest, legacy):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            detail=f"layout_sha256 {body.layout_sha256[:10]}… does not match the layout ({digest[:10]}…)",
        )

    repo = EigenhandRepository(db)
    existing = await repo.sheet(hand, sheet)
    if existing is not None:
        # Compared over the STORED layout re-serialised canonically, not over
        # the `layout_sha256` column: rows written before the digest was made
        # order-independent carry the old spelling's hash, and JSONB hands the
        # layout back with its keys reordered anyway. Same geometry = same Bogen.
        stored = bogen.layout_digest(existing.layout)
        if stored != digest:
            raise HTTPException(
                status.HTTP_409_CONFLICT, detail=f"{sheet} is already recorded with a different layout ({stored[:10]}…)"
            )
        return {"sheet": sheet, "imported": False}
    await repo.add_sheet(
        hand=hand,
        style=body.style,
        sheet=sheet,
        printed_on=body.printed_on,
        strips=body.strips,
        layout=body.layout,
        sha256=digest,
    )
    await db.commit()
    return {"sheet": sheet, "imported": True}


@router.get("/sheets/{hand}/{sheet}/pdf")
async def read_sheet_pdf(hand: str, sheet: str, db: AsyncSession = Depends(require_db)) -> Response:
    """The Bogen itself, re-rendered from its stored layout — same bytes, every time."""
    row = await _sheet_row(hand, sheet, db)
    pdf = _guard(bogen.render_pdf, row.layout)
    return Response(
        pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{hand}-{sheet}.pdf"',
            # Never cached: this is a working document, and an operator who
            # reprints must not get the browser's older copy.
            "Cache-Control": "no-store",
        },
    )


@router.get("/sheets/{hand}/{sheet}/layout")
async def read_sheet_layout(hand: str, sheet: str, db: AsyncSession = Depends(require_db)) -> dict:
    """The layout sidecar — what a local ingest run registers the scan against."""
    row = await _sheet_row(hand, sheet, db)
    return row.layout


async def _sheet_row(hand: str, sheet: str, db: AsyncSession):
    _checked_hand(hand)
    _checked_sheet(sheet)
    row = await EigenhandRepository(db).sheet(hand, sheet)
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"Bogen {sheet} of {hand} is not recorded")
    return row


@router.post("/fassungen", response_model=EigenhandSyncOut)
async def record_fassungen(body: EigenhandSyncIn, db: AsyncSession = Depends(require_db)) -> EigenhandSyncOut:
    """Record the Siebung's verdicts — idempotent per printed row, never overwriting.

    The local chain owns the judging (the pixels are there); this is the push
    that makes the counts visible in the admin view. A row already judged is
    skipped when the verdict matches and refused when it conflicts — the same
    rule as `tools/eigenhand/apply.py`, so a re-run of a sync is safe and a
    contradiction is loud.

    Every verdict has to name a row that was actually PRINTED: the Bogen must
    be recorded for this hand, the row index must exist on it, and the strip
    must be the one that row carried. A Fassung IS a Beleg — it moves the
    Bestand and marks a Streifen `belegt` — so a verdict for a Bogen nobody
    printed would inflate the counts out of thin air. Push the sheets first
    (`tools.eigenhand.sync` does, in that order).

    A pushed Streifen-Befund must name the format THIS server derives verdicts
    with. The measurement is computed locally and interpreted here (`core
    .eigenhand.befund`), so a newer tool pushed at an older API would store
    numbers this code reads under different semantics — silently, and forever,
    because the stored row carries no second chance. Same refusal as
    `api/routers/lesarten.py`'s fold check, and for the same reason: the SERVER
    holds the contract, not the tool that could be an old copy.

    The Fleckenmaske travels along and follows one direction only: a NEW row
    takes the local list, an existing row takes it only if it has none yet.
    Once a mask exists the server's copy is the master — the author's brush
    lives in the workbench, and a re-run of the local sync must never undo an
    erased speck. `tools.eigenhand.pull --flecken` is the way back down.
    """
    hand = _checked_hand(body.hand)
    repo = EigenhandRepository(db)
    recorded = skipped = filled = 0
    sheets: dict[str, list[str]] = {}
    for item in body.fassungen:
        if not is_strip_id(item.strip) or not is_fassung_id(item.fassung) or not is_sheet_id(item.sheet):
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, detail=f"malformed ids in {item.strip}/{item.fassung} on {item.sheet}"
            )
        if item.befund is not None and item.befund.get("format") != BEFUND_FORMAT:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                detail=(
                    f"this API reads Befund format {BEFUND_FORMAT}, "
                    f"{item.strip}/{item.fassung} says {item.befund.get('format')!r} — "
                    "deploy the matching API before pushing, or re-measure with this one"
                ),
            )
        if item.flecken is not None and item.flecken_format != FLECKEN_FORMAT:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                detail=(
                    f"this API reads Fleckenmaske format {FLECKEN_FORMAT}, "
                    f"{item.strip}/{item.fassung} says {item.flecken_format!r} — "
                    "deploy the matching API before pushing"
                ),
            )
        if item.sheet not in sheets:
            row = await repo.sheet(hand, item.sheet)
            if row is None:
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND,
                    detail=(
                        f"Bogen {item.sheet} is not recorded for {hand} — register the printed sheet first "
                        "(PUT /eigenhand/sheets/{hand}/{sheet}), then push its verdicts"
                    ),
                )
            sheets[item.sheet] = row
        printed = list(sheets[item.sheet].strips)
        if item.row_index >= len(printed):
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                detail=f"{item.sheet} has {len(printed)} rows — there is no row {item.row_index}",
            )
        if printed[item.row_index] != item.strip:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                detail=f"{item.sheet} row {item.row_index} carried {printed[item.row_index]}, not {item.strip}",
            )
        existing = await repo.fassung_for_row(hand, item.sheet, item.row_index)
        if existing is not None:
            if existing.status != item.status:
                raise HTTPException(
                    status.HTTP_409_CONFLICT,
                    detail=(
                        f"{item.sheet} row {item.row_index} is already recorded as {existing.status} "
                        f"({existing.strip}/{existing.fassung}) — conflicting verdict, withdraw it explicitly"
                    ),
                )
            # The one thing a re-push may still add to a recorded row: its FIRST
            # Fleckenmaske. Only when the row has none — once a mask exists the
            # server's copy is the master, because the author's brush lives in
            # the workbench and a re-run of the local sync must never undo it.
            # `is not None`, not truthiness: an EMPTY list is a reading („looked,
            # nothing to erase"), and a restore that carries one back must not
            # leave the row open to being re-filled with stale automatic circles.
            if existing.flecken is None and item.flecken is not None:
                existing.flecken = _checked_flecken(item.flecken, sheets[item.sheet].layout, item.row_index)
                filled += 1
            skipped += 1
            continue
        await repo.record_fassung(
            hand=hand,
            strip=item.strip,
            fassung=item.fassung,
            sheet=item.sheet,
            row_index=item.row_index,
            attempt=item.attempt,
            attempts=item.attempts,
            status=item.status,
            reason=item.reason,
            note=item.note,
            png_sha256=item.png_sha256,
            filed_on=item.filed_on,
            feder=item.feder,
            tinte=item.tinte,
            papier=item.papier,
            geraet=item.geraet,
            befund=item.befund,
            flecken=(
                _checked_flecken(item.flecken, sheets[item.sheet].layout, item.row_index)
                if item.flecken is not None
                else None
            ),
        )
        recorded += 1
    await db.commit()
    return EigenhandSyncOut(hand=hand, recorded=recorded, skipped=skipped, flecken_filled=filled)


@router.get("/archive/{hand}", response_model=EigenhandArchiveOut)
async def read_archive(hand: str, db: AsyncSession = Depends(require_db)) -> EigenhandArchiveOut:
    """One hand's bookkeeping as rows — for the archive run and its restore check.

    Everything the `eigenhand_*` tables hold for this hand except the strip
    BYTES: the setup, every Bogen with its layout, every verdict, and every
    stored strip's metadata with its sha256. The images stay where they belong
    — in the private archive — and the hashes here are what a restore compares
    against, so „repo + archive brings it all back" is a check and not a hope.
    """
    _checked_hand(hand)
    repo = EigenhandRepository(db)
    setup = await repo.hand_setup(hand)
    sheets = await repo.sheets_of(hand)
    style = setup.style if setup else (sheets[0].style if sheets else style_of_hand(hand) or "")
    return EigenhandArchiveOut(
        hand=hand,
        style=style,
        setup=_setup_out(setup) if setup else None,
        sheets=[
            {
                "sheet": row.sheet,
                "style": row.style,
                "printed_on": row.printed_on,
                "strips": list(row.strips),
                "layout": row.layout,
                "layout_sha256": row.layout_sha256,
            }
            for row in sheets
        ],
        fassungen=[
            {
                "strip": row.strip,
                "fassung": row.fassung,
                "sheet": row.sheet,
                "row_index": row.row_index,
                "attempt": row.attempt,
                "attempts": row.attempts,
                "status": row.status,
                "reason": row.reason,
                "note": row.note,
                "png_sha256": row.png_sha256,
                "filed_on": row.filed_on,
                "feder": row.feder,
                "tinte": row.tinte,
                "papier": row.papier,
                "geraet": row.geraet,
                "befund": row.befund,
                "flecken": row.flecken,
            }
            for row in await repo.fassungen_of(hand)
        ],
        strips=[_strip_out(row) for row in await repo.strips_of(hand)],
    )


# --------------------------------------------------------------- standing setup


@router.get("/setups", response_model=EigenhandSetupsOut)
async def list_setups(db: AsyncSession = Depends(require_db)) -> EigenhandSetupsOut:
    """Every hand's standing nib/ink/paper — what a new session writes with."""
    return EigenhandSetupsOut(setups=[_setup_out(row) for row in await EigenhandRepository(db).hand_setups()])


@router.get("/setups/{hand}", response_model=EigenhandSetupOut)
async def read_setup(hand: str, db: AsyncSession = Depends(require_db)) -> EigenhandSetupOut:
    """One hand's standing setup — `ingest` reads it instead of asking again."""
    _checked_hand(hand)
    row = await EigenhandRepository(db).hand_setup(hand)
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"{hand} has no standing setup recorded yet")
    return _setup_out(row)


@router.put("/setups/{hand}", response_model=EigenhandSetupOut)
async def write_setup(hand: str, body: EigenhandSetupIn, db: AsyncSession = Depends(require_db)) -> EigenhandSetupOut:
    """Type the setup once. Every later Fassung records the values it really used.

    An update is deliberately a plain overwrite rather than a new cohort row:
    the standing setup answers „what do I reach for now", and the historical
    truth lives per Fassung, where a mid-campaign change shows up as a visible
    break in the data instead of a reconstruction.
    """
    _checked_hand(hand)
    style = body.style or style_of_hand(hand)
    if style not in geometry.PRESETS:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"unknown style {style!r}")
    repo = EigenhandRepository(db)
    await repo.upsert_hand_setup(hand, style, **body.model_dump(exclude={"style"}))
    await db.commit()
    # Re-read rather than serialise the committed instance: `created_at` and
    # `updated_at` are server-side defaults, so the in-session object would have
    # to lazy-load them — which is exactly the IO an async session refuses to
    # do implicitly.
    return _setup_out(await repo.hand_setup(hand))


def _setup_out(row) -> EigenhandSetupOut:
    return EigenhandSetupOut(
        hand=row.hand,
        style=row.style,
        label=row.label,
        feder=row.feder,
        tinte=row.tinte,
        papier=row.papier,
        geraet=row.geraet,
        note=row.note,
        updated_at=row.updated_at.isoformat() if row.updated_at else None,
    )


# ---------------------------------------------------------------- strip images


@router.get("/strips/{hand}", response_model=EigenhandStripListOut)
async def list_strips(
    hand: str,
    strip: str | None = None,
    wort: str | None = None,
    item: str | None = None,
    db: AsyncSession = Depends(require_db),
) -> EigenhandStripListOut:
    """Which strips a hand has stored — metadata only, never the pixels.

    The words come from the committed plan rather than from the row, so a
    listing says what is on a strip without loading a single byte of image.
    Every box carries its coverage items, and the listing can be narrowed to
    the strips that hold a word (`wort`, case-insensitive substring) or an
    item (`item`: a bare glyph key for every position, `a@medial`, `a>b`) —
    the view's way from a cell of the coverage grid to the written evidence.
    The match is at strip level; which boxes match is left to the caller,
    who has every box's items.

    Every box also carries its `rect_px` — where it sits in the stored strip —
    derived here from the printed Bogen layout with the same arithmetic the
    word-crop route cuts with. It is what lets the view lay a Streifen-Pfad
    over a single word crop: the stored path's registration is the STRIP's
    frame, and a crop's frame is that minus this rectangle.

    Every row also carries its Streifen-Befund, DERIVED here from the stored
    measurements of the WHOLE hand (`core.eigenhand.befund`): the rank of a
    Fassung is its place among the accepted Fassungen of its strip, and the
    pen it is called thin or thick against is this hand's own median — neither
    of which a single row can know about itself. That is also why nothing of
    it is stored: both change the moment a new Fassung arrives.
    """
    _checked_hand(hand)
    if strip is not None and not is_strip_id(strip):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"strip id {strip!r} must be a plain `S<nnnn>`")
    if item is not None and not coverage.is_item_filter(item):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, detail=f"item {item!r} must be a glyph key, `key@position` or `key>key`"
        )
    # Plain lower(), not casefold(): the view does the same simple mapping
    # (`toLowerCase()`) on its side, and a folding variant (ß → ss) would let
    # the server list a strip in which the view then finds no matching box.
    needle = wort.lower() if wort else None
    plan = load_plan()
    repo = EigenhandRepository(db)
    rows = await repo.strips_of(hand, strip)
    style = style_of_hand(hand) or ""
    kartei = await repo.kartei(hand, style) if rows else {}
    befunde = befund_index(kartei) if rows else {}
    masken = flecken.flecken_index(kartei) if rows else {}
    # ONE sheet query for the whole listing rather than one per strip: the box
    # rectangles all come out of the printed layouts, and a hand with a few
    # waves behind it has far more strips than Bögen.
    layouts = {sheet.sheet: sheet.layout for sheet in await repo.sheets_of(hand)} if rows else {}
    out = []
    for row in rows:
        stated = _strip_out(row, plan, befunde, masken, layouts)
        if needle is not None and not any(needle in box.word.lower() for box in stated.boxes):
            continue
        if item is not None and not any(coverage.matches_item(item, box.items) for box in stated.boxes):
            continue
        out.append(stated)
    return EigenhandStripListOut(hand=hand, strips=out)


def _strip_out(
    row, plan: dict | None = None, befunde: dict | None = None, masken: dict | None = None, layouts: dict | None = None
) -> EigenhandStripOut:
    """One strip row as the API states it — metadata, words, never the bytes."""
    words = words_of(plan, row.strip) if plan and row.strip in plan["strips"] else []
    found = (befunde or {}).get(row.strip, {}).get(row.fassung)
    maske = (masken or {}).get(row.strip, {}).get(row.fassung)
    frames = _box_frames(row, layouts)
    return EigenhandStripOut(
        strip=row.strip,
        fassung=row.fassung,
        sheet=row.sheet,
        row_index=row.row_index,
        width_px=row.width_px,
        height_px=row.height_px,
        dpi=row.dpi,
        crop_origin_mm=list(row.crop_origin_mm or []),
        sha256=row.sha256,
        bytes=row.bytes,
        words=words,
        boxes=[
            _box_out(frames, index, word, coverage.word_items(shaping_form_of(plan, word)))
            for index, word in enumerate(words)
        ],
        befund=EigenhandBefundOut(**found.as_dict()) if found else None,
        flecken=maske,
    )


def _box_frames(row, layouts: dict | None) -> list[dict] | None:
    """Where every word box of a stored strip sits in it, or None.

    None wherever the geometry is not there — a Bogen printed before the cut
    geometry existed, a strip filed without its crop origin, or a listing that
    was not given the layouts at all (the archive read, which states rows and
    not pictures). A missing rectangle costs the crop overlay and nothing else,
    which is why it is an absence rather than a refusal.
    """
    layout = (layouts or {}).get(row.sheet)
    rows = (layout or {}).get("rows") or []
    if not 0 <= row.row_index < len(rows):
        return None
    return frames_of_row(rows[row.row_index], list(row.crop_origin_mm or []), row.width_px, row.height_px)


def _frame_of(frames: list[dict] | None, index: int, word: str) -> dict | None:
    """The box's printed frame — only where the PRINTED box carries the same word.

    The words come from the frozen plan and the rectangles from the Bogen that
    was printed from it, so the two agree by construction. Checked anyway: if
    they ever did not, the mismatch would silently hand box n the rectangle of
    a different word, and a path would be drawn over the wrong ink — the exact
    failure the path validation refuses on the way in.
    """
    if not frames or index >= len(frames) or frames[index].get("word") != word:
        return None
    return frames[index]


def _box_out(frames: list[dict] | None, index: int, word: str, items: list[str]) -> EigenhandStripBoxOut:
    """One word box as the API states it: where it sits, and on which ruling.

    Both come from the same `frame_for_box` call, so a reader can never get a
    rectangle from one Bogen and a baseline from another.
    """
    frame = _frame_of(frames, index, word)
    return EigenhandStripBoxOut(
        index=index,
        word=word,
        items=items,
        rect_px=None if frame is None else frame["rect_px"],
        nominal_baseline_row=None if frame is None else frame["baseline_row"],
        nominal_xh_px=None if frame is None else frame["xh_px"],
    )


@router.get("/strips/{hand}/{strip}/{fassung}")
async def read_strip(
    hand: str,
    strip: str,
    fassung: str,
    wort: str | None = None,
    box: int | None = None,
    pad_mm: float = 1.0,
    lineatur: str = "mit",
    flecken_param: str = Query("ohne", alias="flecken"),
    db: AsyncSession = Depends(require_db),
) -> Response:
    """The stored strip as PNG — whole, or cut down to one word.

    A word crop needs no storage of its own: the row remembers where its crop
    started in mm, the sheet's layout says where the word's box sits, and the
    pixel width gives the scale. `wort` names the word, `box` its index in the
    row — the index is what disambiguates a word that appears twice.

    `lineatur=ohne` serves a DERIVED view: a strip filed in colour comes back
    as its blue plane with every still-cyan pixel lifted to paper
    (`crop.without_rulings`) — the printed rulings gone, the ink kept. A
    greyscale strip comes back as it is: there is no colour to separate on.

    The Fleckenmaske is applied by DEFAULT (`flecken=ohne` — the strip without
    its specks), because a printer speck is nobody's ink and showing it is
    never the point. `flecken=mit` serves the raw bytes, which is what the
    workbench's „roh" toggle asks for while the brush is out.

    The stored bytes are never touched by either; both views are computed on
    request (two-channel doctrine).
    """
    _checked_hand(hand)
    _checked_strip(strip)
    _checked_fassung(fassung)
    if lineatur not in ("mit", "ohne"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="lineatur must be `mit` or `ohne`")
    if flecken_param not in ("mit", "ohne"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="flecken must be `mit` or `ohne`")
    repo = EigenhandRepository(db)
    row = await repo.strip(hand, strip, fassung)
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"{hand} has no stored strip {strip}/{fassung}")
    png = row.png
    filename = f"{hand}-{strip}-{fassung}"
    if flecken_param == "ohne":
        judged = await repo.fassung(hand, strip, fassung)
        circles = (judged.flecken if judged else None) or []
        if circles:
            # Before the cut: the circles are millimetres from the STRIP's own
            # corner. The scale is the stored dpi — the resolution the page was
            # rectified to, which is what the crop was taken at; deriving it
            # from the Schnittband instead would need the sheet's layout for a
            # view that has no other use for it, and the two agree to well
            # under the smallest brush over a whole strip.
            png = await run_in_threadpool(crop.without_flecken, png, circles, row.dpi / 25.4)
    if wort is not None or box is not None:
        layout_row = await _layout_row(hand, row.sheet, row.row_index, db)
        word_box = _guard(crop.find_box, layout_row, wort, box)
        rect = _guard(
            crop.word_box_px,
            word_box,
            row.crop_origin_mm or [],
            row.width_px,
            row.height_px,
            layout_row.get("cut_mm") or [],
            max(0.0, min(pad_mm, 10.0)),
        )
        # Decode + re-encode is CPU-bound — off the event loop, like the chart
        # crops (api/routers/chart.py).
        png = await run_in_threadpool(crop.cut_png, png, rect)
        filename = f"{filename}-{word_box.get('word', 'wort')}"
    if lineatur == "ohne":
        png = await run_in_threadpool(crop.without_rulings, png)
        filename = f"{filename}-ohne-lineatur"
    return Response(
        content=png,
        media_type="image/png",
        headers={"Content-Disposition": _disposition(f"{filename}.png"), "Cache-Control": STRIP_CACHE_CONTROL},
    )


def _disposition(name: str) -> str:
    """`Content-Disposition` for a filename that may not be Latin-1.

    Header values are encoded as Latin-1, so a word carrying a typographic
    quote or apostrophe would raise UnicodeEncodeError and turn the crop into a
    500 — and the frozen strip plan carries exactly those (`„wohl“`, `don’t`).
    So the plain `filename=` gets an ASCII fallback and the real name travels in
    RFC 5987 `filename*=`, which every current browser prefers.
    """
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode() or "streifen.png"
    ascii_name = ascii_name.replace('"', "").replace("\\", "")
    return f"inline; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(name, safe='')}"


@router.put("/strips/{hand}/{strip}/{fassung}", status_code=status.HTTP_201_CREATED)
async def write_strip(
    hand: str, strip: str, fassung: str, body: EigenhandStripIn, db: AsyncSession = Depends(require_db)
) -> dict:
    """Store one strip image — pushed by `tools.eigenhand.sync --mit-streifen`.

    Every stored strip has to belong to a Fassung that was judged on a Bogen
    that was printed: same „no ghost rows" rule as the verdicts above, one step
    further, because pixels without a verdict would be an image nothing in the
    Bestand accounts for. The declared sha256 is VERIFIED against the bytes
    (it is the archive's identity for this file — a wrong one would break the
    restore check silently), and where the Fassung already recorded a hash, the
    two must be the same file.

    Idempotent: the same bytes again are a no-op, different bytes under the
    same id are a conflict. Overwriting is never right — the strip is the
    reserved dataset's primary evidence.
    """
    _checked_hand(hand)
    _checked_strip(strip)
    _checked_fassung(fassung)
    if not is_sheet_id(body.sheet):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"sheet id {body.sheet!r} must be a plain `B<nnnn>`")

    png = _decoded_png(body.png_base64)
    digest = hashlib.sha256(png).hexdigest()
    if digest != body.sha256:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            detail=f"sha256 {body.sha256[:10]}… does not match the uploaded bytes ({digest[:10]}…)",
        )

    repo = EigenhandRepository(db)
    verdict = await repo.fassung_for_row(hand, body.sheet, body.row_index)
    if verdict is None or (verdict.strip, verdict.fassung) != (strip, fassung):
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail=(
                f"no Fassung {strip}/{fassung} recorded for {hand} on {body.sheet} row {body.row_index} — "
                "push the Siebung's verdicts first (POST /eigenhand/fassungen), then the strips"
            ),
        )
    if verdict.png_sha256 and verdict.png_sha256 != digest:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            detail=(
                f"{strip}/{fassung} was recorded with png_sha256 {verdict.png_sha256[:10]}… — "
                f"these bytes are a different file ({digest[:10]}…)"
            ),
        )

    # Metadata only: this compares hashes, and reading the PNG to do it would
    # pull ~350 KB off the DB for every already-stored strip on a sync re-run.
    existing = await repo.strip_meta(hand, strip, fassung)
    if existing is not None:
        if existing.sha256 != digest:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                detail=f"{strip}/{fassung} is already stored with different bytes ({existing.sha256[:10]}…)",
            )
        return {"strip": strip, "fassung": fassung, "stored": False}

    # The stored dimensions are the crop's scale — a listing that disagrees
    # with the pixels would cut word crops in the wrong place, silently.
    width_px, height_px = await run_in_threadpool(_png_size, png)
    if (width_px, height_px) != (body.width_px, body.height_px):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            detail=f"declared {body.width_px}×{body.height_px} px, image is {width_px}×{height_px}",
        )

    await repo.add_strip(
        hand=hand,
        strip=strip,
        fassung=fassung,
        sheet=body.sheet,
        row_index=body.row_index,
        png=png,
        width_px=width_px,
        height_px=height_px,
        dpi=body.dpi,
        crop_origin_mm=[float(v) for v in body.crop_origin_mm],
        sha256=digest,
        bytes=len(png),
    )
    await db.commit()
    return {"strip": strip, "fassung": fassung, "stored": True}


def _cut_mm(layout: dict, row_index: int) -> list[float]:
    """The Schnittband of one printed row — the rectangle a Fleckenmaske lives in.

    Refused rather than approximated: the mask's coordinates are millimetres
    from the strip's own corner, so without the cut there is nothing to bound
    them against, and a page-sized stand-in would accept a circle far outside
    the strip and store it forever (Copilot review, PR #568).
    """
    rows = layout.get("rows") or []
    cut = (rows[row_index].get("cut_mm") if 0 <= row_index < len(rows) else None) or []
    if len(cut) < 4:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=(
                f"row {row_index} of this Bogen has no Schnittband (`cut_mm`) — it was printed before the cut "
                "geometry existed, so a Fleckenmaske cannot be placed in it; reprint the Bogen"
            ),
        )
    return [float(value) for value in cut[:4]]


def _checked_flecken(circles, layout: dict, row_index: int) -> list[dict]:
    """A pushed or painted mask, validated against the strip it claims to mask.

    The SAME check on both write paths — the workbench's brush and the sync's
    push. A circle that only the editor endpoint bounded would let a malformed
    local list walk in through the other door (Copilot review, PR #568).
    """
    x0, y0, x1, y1 = _cut_mm(layout, row_index)
    try:
        return flecken.check_circles([circle.model_dump() for circle in circles], width_mm=x1 - x0, height_mm=y1 - y0)
    except ValueError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)) from exc


def _remeasured(png: bytes, layout_row: dict, crop_origin_mm: list[float], circles: list[dict], style: str) -> dict:
    """The Streifen-Befund of a stored strip, read through a changed mask.

    A hand edit changes the ink the Befund sees — adding a missed speck removes
    a body run, taking a false circle back puts one in — so a stored reading
    would go stale the moment the brush is used, and the workbench ranks the
    Fassungen by exactly that reading (Copilot review, PR #568). It is the same
    measurement `apply` makes, through the same entry point
    (`befund.measure_plane`) on the same plane (`crop.working_plane`), so the
    number cannot depend on who read it.
    """
    plane = crop.working_plane(png)
    scale = crop.px_per_mm(plane.shape[1], layout_row.get("cut_mm") or [])
    catalogue, quelle = kringel_catalogue(style)
    return measure_plane(
        plane,
        layout_row,
        crop_origin_mm,
        px_per_mm=scale,
        flecken=circles,
        catalogue=catalogue,
        catalogue_quelle=quelle,
    )


@router.patch("/strips/{hand}/{strip}/{fassung}/flecken", response_model=EigenhandFleckenOut)
async def write_flecken(
    hand: str, strip: str, fassung: str, body: EigenhandFleckenIn, db: AsyncSession = Depends(require_db)
) -> EigenhandFleckenOut:
    """Replace one Fassung's Fleckenmaske — the workbench's round brush, saved.

    The one write in the capture chain that does NOT come from the local
    terminal: erasing a printer speck is an eye judgement made on the image,
    and the image is in the workbench. It is also the one that must never
    reach the pixels — the strip stays the filed bytes, and this stores
    circles that are applied on read (`crop.without_flecken`). Undoing a
    mistake is therefore always possible: send the list without that circle.

    A FULL replacement, deliberately: the brush both adds and removes, so a
    merge would have to guess what a missing circle meant. Refused (422) when
    a circle sits outside the printed Schnittband it claims to mask or carries
    a radius outside the brush's range — a coordinate mix-up that silently
    clamped would erase somewhere the author never clicked.

    The Streifen-Befund is RE-MEASURED against the new mask wherever the strip's
    pixels are stored: the Befund reads ink, the mask changes which ink there
    is, and the workbench ranks a strip's Fassungen by exactly that reading. A
    reading that cannot be taken costs the field and never the write — the mask
    is what the author came to save.

    The mask hangs off the FASSUNG, not off the stored image: a Fassung can be
    judged (and its specks noted) before its pixels are ever pushed up, and the
    local `meta.json` keys it the same way.
    """
    _checked_hand(hand)
    _checked_strip(strip)
    _checked_fassung(fassung)
    repo = EigenhandRepository(db)
    judged = await repo.fassung(hand, strip, fassung)
    if judged is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail=f"no Fassung {strip}/{fassung} recorded for {hand} — a mask needs the row it belongs to",
        )
    # The bounds are the row's printed Schnittband, whether or not its pixels
    # were ever uploaded: that rectangle IS the strip, and it is the one the
    # circles are measured from.
    layout_row = await _layout_row(hand, judged.sheet, judged.row_index, db)
    circles = _checked_flecken(body.flecken, {"rows": [layout_row]}, 0)
    judged.flecken = circles

    stored = await repo.strip(hand, strip, fassung)
    if stored is not None:
        try:
            judged.befund = await run_in_threadpool(
                _remeasured,
                stored.png,
                layout_row,
                list(stored.crop_origin_mm or []),
                circles,
                style_of_hand(hand) or "",
            )
        except Exception as exc:  # noqa: BLE001 — a reading must never cost the write
            logger.warning("Befund not re-measurable for %s %s/%s: %s", hand, strip, fassung, exc)
    await db.commit()
    return EigenhandFleckenOut(strip=strip, fassung=fassung, flecken=circles)


# ------------------------------------------------------------ Streifen-Pfade


async def _pfad_row(hand: str, strip: str, fassung: str, db: AsyncSession, *, for_update: bool = False):
    """The stored strip a path belongs to — paths loaded, pixels left behind.

    `for_update` is what the two WRITE doors pass, and it closes the other half
    of the lost-update problem: `If-Match` covers the long window between a
    caller's read and its write (minutes, in the editor), the row lock covers
    the short one inside a single request — two writes that both carry the
    token the row had a moment ago would otherwise both pass the check and the
    second would overwrite the first. The lock is a no-op on SQLite, so the
    HTTP suites read the same as before.
    """
    _checked_hand(hand)
    _checked_strip(strip)
    _checked_fassung(fassung)
    row = await EigenhandRepository(db).strip_pfade(hand, strip, fassung, for_update=for_update)
    if row is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail=(
                f"{hand} has no stored strip {strip}/{fassung} — a path is followed on the ink, so the "
                "image has to be up here first (tools.eigenhand.sync --mit-streifen)"
            ),
        )
    return row


def _pfad_boxes(row, plan: dict, layout_row: dict) -> list[EigenhandStripBoxOut]:
    """The row's word boxes with their rectangles — where a path may be placed."""
    words = words_of(plan, row.strip) if row.strip in plan["strips"] else []
    frames = frames_of_row(layout_row, list(row.crop_origin_mm or []), row.width_px, row.height_px)
    return [
        _box_out(frames, index, word, coverage.word_items(shaping_form_of(plan, word)))
        for index, word in enumerate(words)
    ]


# What a refusal calls the two pieces of hand work one box can hold. The FIELD
# names are the contract (`core.eigenhand.pfad`); these are the words the
# operator reads at the terminal, and they say what has to be pushed back.
_DISPLACED_FIELDS = {FIELD_PATH: "the hand-drawn Bahn", FIELD_SPANS: "the hand-corrected letter boundaries"}


def _checked_pfad_format(pfad_format: int) -> int:
    """The format a push declares, held against what this image can read.

    The 409 fires on an UNSUPPORTED format only — the API reads and accepts
    every `SUPPORTED_FORMATS` and keeps storing what was pushed, which is the
    first half of the lockstep (`docs/proposals/admin-redesign.md` §6.3). One
    function for both write doors, so the full push and the per-box write can
    never end up admitting different numbers.
    """
    if pfad_format not in SUPPORTED_FORMATS:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            detail=(
                f"this API reads Streifen-Pfad format(s) {', '.join(str(known) for known in SUPPORTED_FORMATS)}, "
                f"the push says {pfad_format} — deploy the matching API before pushing, or re-follow with this one"
            ),
        )
    return pfad_format


def _pfad_precondition(if_match: str | None, current: str) -> None:
    """Hold a write against the list it was made on — the lost-update guard.

    A Bahn list is written from two doors: the terminal replaces the whole row,
    the browser answers one box. Between either writer's read and its write the
    other one can land, and without a token the second would write onto a list
    that no longer exists and take the first with it. BOTH doors therefore
    demand the token — 428 when a write does not say at all, rather than a
    silent write that looks safe (`docs/proposals/admin-redesign.md` §6.4, V20:
    an ETag on the ANSWER alone protects nothing, only the condition on the
    write path does).

    The terminal's window is the older of the two and the one the archive
    hand-off named: `tools.eigenhand.sync --from <snapshot>` reads a Fassung,
    merges the archived boxes into what is up there and pushes the whole list
    back. Anything that landed in between was inside that window. Both tools
    now echo the token of their own read (`tools/eigenhand/apiclient.py`), so
    demanding it here closes the window instead of documenting it.

    `*` is refused on purpose. HTTP reads it as „any current representation“,
    which is precisely the „I did not look“ this guard exists to catch, and a
    client that may send it has no guard at all.

    A WEAK validator of the same digest is accepted (`W/"…"`). Cloudflare
    weakens a strong entity tag whenever it re-encodes a response, and these
    answers are gzipped at the origin and leave through that zone — a token a
    caller echoes exactly as it was handed to it would then never match, and
    every save would 412 for a reason nobody could see from here. The value is
    a content digest and this is an application lock rather than an HTTP cache
    validator, so the weakened form of the same digest says exactly as much as
    the strong one: this caller read THIS list.

    Neither refusal says what the stored token IS. It would be the obvious
    courtesy and it would hand the guard away: a client could write blind,
    collect the token from the 428, resend — and land exactly the unseen
    overwrite this exists to stop. The token is earned by reading the list,
    which is the whole point of demanding it.
    """
    if if_match is None:
        raise HTTPException(
            status.HTTP_428_PRECONDITION_REQUIRED,
            detail=(
                "this write lands on a stored list, so it needs the `If-Match` token of the list it was made "
                "on — read the Fassung's paths and echo the `ETag` that read answered with. If the read carried "
                "no `ETag` at all, something between here and there is stripping it"
            ),
        )
    if current in {token.strip().removeprefix("W/") for token in if_match.split(",")}:
        return
    raise HTTPException(
        status.HTTP_412_PRECONDITION_FAILED,
        detail=(
            f"the stored paths have moved on since this was read (`If-Match: {if_match}`) — read the Fassung "
            "again and make the write on the list that is there now. `*` is not accepted here: it would say "
            "„whatever is stored“, which is the lost update this check exists to refuse"
        ),
    )


@router.get("/strips/{hand}/{strip}/{fassung}/pfade", response_model=EigenhandPfadeOut)
async def read_pfade(
    hand: str, strip: str, fassung: str, response: Response, db: AsyncSession = Depends(require_db)
) -> EigenhandPfadeOut:
    """The Streifen-Pfade of one Fassung — loaded on demand, like the pixels.

    Deliberately its own route rather than a field of the strip listing: a path
    is a few thousand points per word, and the listing's question („which rows
    does this hand hold") never needs one. The column is deferred for the same
    reason (`EigenhandRepository._STRIP_META_ONLY`).

    `pfade: null` says nobody has followed this Fassung; an empty list says it
    was followed and nothing came back. The word boxes travel along with their
    rectangles, so the view can place a path over a single word crop without a
    second read.

    `private, no-store` like the image itself: a path is DERIVED from the
    reserved own-hand pixels and stays behind the same gate.

    `format` is the ROW's own marker (`pfade_format`, 0032), never this image's
    `PFAD_FORMAT`: a read that answered from the constant would relabel every
    stored path the day the constant moves, and a reader would then apply the
    new format's semantics to entries written under the old one.

    The `ETag` is the token a per-box write has to echo — an application lock
    over the stored cell, not a cache validator, which is why it stands beside
    `no-store` rather than against it (`core.eigenhand.pfad.pfad_etag`). It is
    what the editor reads the list FOR: whoever draws a box has to be able to
    say which list they drew it on.
    """
    row = await _pfad_row(hand, strip, fassung, db)
    layout_row = await _layout_row(hand, row.sheet, row.row_index, db)
    response.headers["Cache-Control"] = STRIP_CACHE_CONTROL
    response.headers["ETag"] = pfad_etag(row.pfade, row.pfade_format)
    return EigenhandPfadeOut(
        hand=hand,
        strip=strip,
        fassung=fassung,
        format=row.pfade_format,
        pfade=row.pfade,
        boxes=_pfad_boxes(row, load_plan(), layout_row),
    )


@router.put("/strips/{hand}/{strip}/{fassung}/pfade", response_model=EigenhandPfadeOut)
async def write_pfade(
    hand: str,
    strip: str,
    fassung: str,
    body: EigenhandPfadeIn,
    response: Response,
    replace_authored: bool = False,
    if_match: Annotated[str | None, Header()] = None,
    db: AsyncSession = Depends(require_db),
) -> EigenhandPfadeOut:
    """Store the followed pen paths of one Fassung — a FULL replacement.

    Pushed by `tools.eigenhand.pfad --apply`, which follows the ink offline
    (`tools.pairlab.tintenpfad`) and sends the result up: the API image does not
    ship `tools`, so the server can never compute a path itself and this is the
    only door it comes through.

    A full replace, like the Fleckenmaske: a follower run produces the whole
    row at once, and merging would have to guess what a missing box meant.

    And that full replace is what makes the AUTHORED rule necessary (409): a
    box the author drew by hand is ground truth, a followed path is a
    derivation, and a push that merely omits the box would delete the drawing
    just as thoroughly as one that overwrites it. Refused whole rather than
    skipped per box — unlike the plate twin (`put_word_instances`), this
    response has no `skipped` channel, so a silent skip would leave the
    operator believing the run was stored as followed. `tools.eigenhand.pfad`
    merges around such a box by itself and never provokes the refusal;
    `?replace_authored=true` is the only way past, it is set by a terminal
    flag, and no browser code sends it — giving up hand work stays an explicit
    act at the keyboard rather than a fourth `force` button in the workbench
    (author decision Q4 (i), 2026-09-18). Authored over authored passes: that
    is the author correcting his own trace.

    Since format 2 that rule compares FIELDS, not boxes: a box can hold the
    author's own Bahn and, separately, letter boundaries he corrected by hand.
    The boundaries are not a reason to lock the box — an ordinary re-follow
    passes as long as it brings them back — and keeping the `verfahren` is no
    longer enough to drop them unnoticed. Each refusal names which of the two
    would be lost.

    Refused (422) when a path names a box this printed row does not have, a
    word the printed box and the frozen plan do not carry, a stroke outside the
    template-unit range, or a registration that does not lie on THIS strip —
    the one error that would otherwise draw a plausible-looking path over the
    wrong ink and keep doing it forever.

    The format is declared by the client and checked here, the same way a
    pushed Befund is: the SERVER holds the contract, and a tool pushed at an
    API that does not know its shape would otherwise store numbers this code
    reads under different semantics. The 409 therefore fires on an UNSUPPORTED
    format only — the API reads and accepts every `SUPPORTED_FORMATS` and keeps
    storing what was pushed, which is the first half of the lockstep
    (`docs/proposals/admin-redesign.md` §6.3). What passed is STAMPED onto the
    row (`pfade_format`, 0032) instead of being forgotten: the row, not the
    deployed constant, is what a later read answers with, so a Fassung followed
    under 1 and one pushed under 2 live side by side without either lying.

    `If-Match` is DEMANDED here, not merely honoured (V20, §6.4 „Speichern"):
    a token on the answer alone protects nothing, only the condition on the
    write path does. This door carries the older of the two windows — the
    restore reads a Fassung, merges its archived boxes into what is up there
    and pushes the whole list back, and everything that landed in between was
    inside that read-then-replace gap. Both tools echo the token of their own
    read for it (`tools/eigenhand/apiclient.py`), so the requirement closes the
    window rather than breaking the chain. The response carries the new token
    either way, which is what lets a tool push a whole strip without re-reading
    between Fassungen.
    """
    _checked_pfad_format(body.format)
    row = await _pfad_row(hand, strip, fassung, db, for_update=True)
    _pfad_precondition(if_match, pfad_etag(row.pfade, row.pfade_format))
    pushed = [item.model_dump(mode="json") for item in body.pfade]
    displaced = [] if replace_authored else displaced_authored(row.pfade, pushed)
    if displaced:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            detail=(
                f"{strip}/{fassung} carries work of the author's own hand a followed push would take away: "
                f"{', '.join(f'box {index} ({_DISPLACED_FIELDS[field]})' for index, field in displaced)}. Push "
                "again keeping it (tools.eigenhand.pfad merges around it by itself), or, to give it up, with "
                "?replace_authored=true"
            ),
        )
    layout_row = await _layout_row(hand, row.sheet, row.row_index, db)
    plan = load_plan()
    words = words_of(plan, row.strip) if row.strip in plan["strips"] else None
    try:
        checked = check_paths(pushed, layout_row, row.width_px, row.height_px, words, body.format)
    except ValueError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)) from exc
    row.pfade = checked
    row.pfade_format = body.format
    await db.commit()
    response.headers["Cache-Control"] = STRIP_CACHE_CONTROL
    response.headers["ETag"] = pfad_etag(checked, row.pfade_format)
    return EigenhandPfadeOut(
        hand=hand,
        strip=strip,
        fassung=fassung,
        format=row.pfade_format,
        pfade=checked,
        boxes=_pfad_boxes(row, plan, layout_row),
    )


@router.patch("/strips/{hand}/{strip}/{fassung}/pfade/{box}", response_model=EigenhandPfadeOut)
async def write_pfad_box(
    hand: str,
    strip: str,
    fassung: str,
    box: int,
    body: EigenhandPfadIn,
    response: Response,
    if_match: Annotated[str | None, Header()] = None,
    db: AsyncSession = Depends(require_db),
) -> EigenhandPfadeOut:
    """Store ONE word box's Bahn, drawn by hand — the workbench's write door.

    The first point in the chain at which a Bahn can come into existence from
    the browser, and everything the earlier rounds built stands behind it: the
    archive chain so a drawing can be filed before anything may overwrite it,
    the stored format marker so an entry is read under the semantics it was
    written in, the field-level authored rule so a re-follow cannot take the
    author's letter boundaries away. This route is the reason those exist.

    A PATCH rather than a full push, because the editor knows one box and has
    no business restating the rest of the row: it would send back a list it
    read minutes ago and overwrite whatever landed since. The write merges the
    one entry into the stored list, and the window that merge opens is closed
    by `If-Match` — the token of the list the box was drawn on, 412 if the
    stored list has moved on, 428 if the write does not say at all. The same
    token the read and the full push now answer with.

    `verfahren` is STAMPED here, never read from the body: this door exists for
    the author's own hand, and a followed path arriving through it would be
    ground truth nothing could ever be told apart from a drawing. A body that
    claims another provenance is refused rather than re-labelled — the refusal
    names the full push as the way a derivation gets stored. One derivation
    does come in here: `pfad --messen` sends a drawing back with its sensor
    readings in the free-form `meta`. The strokes are still the author's, so
    the stamp stays true.

    `displaced_authored` is deliberately NOT applied here, and it looks like an
    omission, so: that rule guards the author's work against a FOLLOWER RUN,
    and there is no follower on this path. Every entry it can store is stamped
    `authored`, and the rule lets an answer by hand through for both fields by
    design — „the author correcting his own trace" — so calling it would refuse
    nothing while reading like a guard. What protects the work here is the
    token above (nothing is overwritten unseen), the stamp (nothing derived
    gets in) and `check_paths`, which refuses an authored skip outright, so an
    empty entry cannot take a drawing's place. The follower's door, where the
    rule does bite, is unchanged.

    One consequence of that, stated because it is a loss and not an oversight:
    THE BOUNDARIES BELONG TO THE BAHN. A save replaces the box's entry whole,
    so a body without `letter_spans` gives up the ones the author corrected
    there — the same rule the full push applies to an answer by hand, and the
    reason it is right is that a corrected boundary describes the strokes it
    was drawn on. The duty this puts on the editor: when the strokes are
    unchanged, resend the stored spans with them.

    The declared format has to be the one the row is stamped with as long as
    the row holds entries: a per-box write must not re-label its NEIGHBOURS,
    and the stamp is a statement about every entry in the cell. On a row that
    holds none, the write sets it — that is the first entry deciding what the
    list is.

    422 comes from `check_paths` over the one-element list, so the box rules
    live in one place and this route cannot refuse by a second, drifting copy.
    """
    _checked_pfad_format(body.format)
    row = await _pfad_row(hand, strip, fassung, db, for_update=True)
    _pfad_precondition(if_match, pfad_etag(row.pfade, row.pfade_format))
    if body.pfad.box_index != box:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"the path in the body answers box {body.pfad.box_index}, the address says box {box}",
        )
    if body.pfad.verfahren != AUTHORED:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=(
                f"this route stores the author's own hand, so it stamps `verfahren: {AUTHORED!r}` — a path made "
                f"{body.pfad.verfahren!r} is a derivation and goes through the full push "
                "(PUT …/pfade), which is where the rules for one exist"
            ),
        )
    stored = list(row.pfade or [])
    if stored and body.format != row.pfade_format:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            detail=(
                f"this Fassung's paths are stored as Streifen-Pfad format {row.pfade_format}, the write declares "
                f"{body.format} — one box cannot re-label the {len(stored)} beside it. Re-follow the row under the "
                "format you want (tools.eigenhand.pfad --apply), then draw the box"
            ),
        )
    layout_row = await _layout_row(hand, row.sheet, row.row_index, db)
    plan = load_plan()
    words = words_of(plan, row.strip) if row.strip in plan["strips"] else None
    entry = {**body.pfad.model_dump(mode="json"), "verfahren": AUTHORED}
    try:
        checked = check_paths([entry], layout_row, row.width_px, row.height_px, words, body.format)
    except ValueError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)) from exc
    merged = sorted(
        [item for item in stored if item.get("box_index") != box] + checked, key=lambda item: item["box_index"]
    )
    row.pfade = merged
    row.pfade_format = body.format
    await db.commit()
    response.headers["Cache-Control"] = STRIP_CACHE_CONTROL
    response.headers["ETag"] = pfad_etag(merged, row.pfade_format)
    return EigenhandPfadeOut(
        hand=hand,
        strip=strip,
        fassung=fassung,
        format=row.pfade_format,
        pfade=merged,
        boxes=_pfad_boxes(row, plan, layout_row),
    )


# ------------------------------------------------- the paths' state, hand-wide


@lru_cache(maxsize=1024)
def _absetzer_soll(word: str) -> int:
    """How many joined runs the script writes this word in — BODY runs only.

    Cached because the frozen plan holds a few hundred words and this read asks
    every one of them once per Fassung, while `shape_word` behind it is the
    same pure function of the same string every time.
    """
    return body_runs_expected(word)


def _maske_n(masken: dict, row) -> int | None:
    """How large the Fassung's Fleckenmaske is TODAY, or None where none was taken.

    None rather than 0: „nobody has looked" is not „nothing to erase", and a 0
    would call every entry followed under a real mask stale.
    """
    maske = (masken.get(row.strip) or {}).get(row.fassung)
    return None if maske is None else len(maske)


def _stale(entry: dict[str, Any] | None, maske_n: int | None) -> bool:
    """Whether this entry was followed under a mask of a different size."""
    if entry is None or maske_n is None:
        return False
    flecken_n = entry.get("flecken_n")
    return isinstance(flecken_n, int) and not isinstance(flecken_n, bool) and flecken_n != maske_n


def _offen(urteil: Tintentreue) -> bool:
    """Whether this word box is still Nachfahr-work.

    Exactly two states are DONE, and everything else is open: a Bahn the
    sensors call `folgt`, and one the author drew by hand that nothing has
    measured yet — that is ground truth, and the grey it carries is the missing
    measurement rather than a defect. Open therefore covers a box with no entry
    at all, every Skip-Eintrag whatever its `grund` (the `grund` says where the
    work goes — „unauthored" to the plate, „gave_up" to the tracing surface —
    not whether there is any; `tintentreue` greys a skip as „übersprungen: …"
    before it reads a sensor, so this holds by the rule and not by luck), both
    worse steps, and the grey states that ask for a re-follow („Maske
    geändert", „Format 1 — unvollständig gemessen", „unvollständig gemessen").

    A hand-drawn Bahn the tool HAS measured and found wanting stays open, and
    deliberately so: that is a finding about the author's own trace, and the
    one box nobody else can correct is the last one to hide.
    """
    return urteil.stufe != STUFEN[0] and urteil.grund != GRUND_VON_HAND


def _pfad_box(
    entry: dict[str, Any] | None, *, index: int, word: str, hand: str, pfade_format: int, maske_n: int | None
) -> tuple[EigenhandPfadBoxOut, Tintentreue]:
    """One word box as state — the verdict comes back along for the counter."""
    urteil = tintentreue(entry, hand=hand, pfade_format=pfade_format, maske_n=maske_n)
    stated = entry or {}
    spans = stated.get(FIELD_SPANS)
    box = EigenhandPfadBoxOut(
        box_index=index,
        word=word,
        absetzer_soll=_absetzer_soll(word),
        status=stated.get("status"),
        grund=stated.get("grund"),
        detail=stated.get("detail"),
        verfahren=stated.get("verfahren"),
        erzeugt_am=stated.get("erzeugt_am"),
        flecken_n=stated.get("flecken_n"),
        letter_spans_n=len(spans) if isinstance(spans, list) else 0,
        letter_spans_authored_n=len(authored_spans(stated)),
        stale=_stale(entry, maske_n),
        offen=_offen(urteil),
        tintentreue=EigenhandTintentreueOut(**urteil.as_dict()),
    )
    return box, urteil


def _pfad_fassung(
    row, plan: dict, *, hand: str, maske_n: int | None, offen_only: bool
) -> EigenhandPfadFassungOut | None:
    """One Fassung's boxes with their counter, or None where a filter emptied it.

    Which boxes EXIST comes from the frozen plan, exactly as in the strip
    listing: the plan is the strip's identity, and a box with no stored entry
    is the state the list is there to show. The counter is taken before the
    filter — „3 von 4 Kästen folgen" answers the Fassung, not the query.
    """
    words = words_of(plan, row.strip) if row.strip in plan["strips"] else []
    entries: dict[int, dict[str, Any]] = {}
    for entry in row.pfade or []:
        # Everything in this column went through `check_paths`, so the shape is
        # sound — read defensively anyway: this is the one route that walks
        # EVERY stored path of a hand, and a single odd cell would otherwise
        # take the whole listing down rather than one box.
        index = entry.get("box_index") if isinstance(entry, dict) else None
        if isinstance(index, int) and not isinstance(index, bool):
            entries[index] = entry
    kaesten: list[EigenhandPfadBoxOut] = []
    urteile: list[Tintentreue] = []
    for index, word in enumerate(words):
        box, urteil = _pfad_box(
            entries.get(index), index=index, word=word, hand=hand, pfade_format=row.pfade_format, maske_n=maske_n
        )
        kaesten.append(box)
        urteile.append(urteil)
    gezaehlt = zaehler(urteile)
    if offen_only:
        kaesten = [box for box in kaesten if box.offen]
        if not kaesten:
            return None
    return EigenhandPfadFassungOut(
        strip=row.strip,
        fassung=row.fassung,
        sheet=row.sheet,
        row_index=row.row_index,
        format=row.pfade_format,
        gefolgt=row.pfade is not None,
        zaehler=EigenhandKastenzaehlerOut(**gezaehlt.as_dict()),
        kaesten=kaesten,
    )


@router.get("/pfade/{hand}", response_model=EigenhandPfadBoxesOut)
async def read_pfad_boxes(
    hand: str, response: Response, nur: Literal["offen"] | None = None, db: AsyncSession = Depends(require_db)
) -> EigenhandPfadBoxesOut:
    """Which word boxes of one hand are in which state — no Bahn on the wire.

    „Welche Kästen dieser Hand tragen welchen Zustand" is one question, and
    answering it through the per-Fassung path read costs one request per
    (strip, Fassung) and drags a few thousand points per word along for numbers
    nobody asked for. This is that question as one answer: per box its
    provenance, its Skip-Eintrag where it has one, the Tintentreue with the
    sensor that names it, the Absetzer-Soll and whether it is still work. The
    points stay where they are, one Fassung at a time, behind
    `GET /eigenhand/strips/{hand}/{strip}/{fassung}/pfade`.

    The projection runs in PYTHON over the rows, never as a JSONB operator: the
    HTTP suites run on SQLite, and a rule that only the shared Postgres can
    evaluate is a rule no test here can hold. The rows are STREAMED for it
    (`EigenhandRepository.strips_with_pfade`), because „meta-only" has to hold
    in the process as well as on the wire — a hand's worth of Bahnen
    materialised at once to produce a few numbers per box would make the cheap
    read the expensive one. Each row is folded and dropped, so what stays
    resident is one batch. The Fleckenmasken are fetched BEFORE the stream
    opens: a second query on the same connection while a server-side cursor is
    open is not a thing to rely on.

    `?nur=offen` narrows it to the boxes that still want work (`_offen`), and
    drops a Fassung that has none left. The Fassung's counter is taken BEFORE
    that — author decision E of 2026-09-20 gives a Fassung a counter and never
    a colour, and a counter that moved with the filter would answer a different
    question on every click.

    `private, no-store` like the paths themselves: this is a projection of the
    reserved own-hand pixels, one abstraction layer up. The gate stamps the
    same header (`api.auth.require_admin`), and it is repeated here because
    what a route promises should be readable in the route.
    """
    _checked_hand(hand)
    repo = EigenhandRepository(db)
    plan = load_plan()
    style = style_of_hand(hand) or ""
    masken = flecken.flecken_index(await repo.kartei(hand, style))
    fassungen = []
    async for row in repo.strips_with_pfade(hand):
        stated = _pfad_fassung(row, plan, hand=hand, maske_n=_maske_n(masken, row), offen_only=nur == "offen")
        if stated is not None:
            fassungen.append(stated)
    response.headers["Cache-Control"] = STRIP_CACHE_CONTROL
    return EigenhandPfadBoxesOut(hand=hand, fassungen=fassungen)


def _checked_strip(strip: str) -> str:
    if not is_strip_id(strip):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"strip id {strip!r} must be a plain `S<nnnn>`")
    return strip


def _checked_fassung(fassung: str) -> str:
    if not is_fassung_id(fassung):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"Fassung id {fassung!r} must be a plain `F<nn>`")
    return fassung


def _decoded_png(encoded: str) -> bytes:
    """Base64 in, PNG bytes out — refusing anything that is not one."""
    try:
        png = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="png_base64 is not valid base64") from exc
    if len(png) > MAX_STRIP_BYTES:
        raise HTTPException(
            status.HTTP_413_CONTENT_TOO_LARGE, detail=f"strip is {len(png)} bytes — the limit is {MAX_STRIP_BYTES}"
        )
    if not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="the uploaded bytes are not a PNG")
    return png


def _png_size(png: bytes) -> tuple[int, int]:
    from PIL import Image, UnidentifiedImageError

    try:
        with Image.open(io.BytesIO(png)) as image:
            return image.size
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="the uploaded PNG could not be read") from exc


async def _layout_row(hand: str, sheet: str, row_index: int, db: AsyncSession) -> dict:
    """The layout row a strip was cut from — the word boxes a crop needs."""
    row = await EigenhandRepository(db).sheet(hand, sheet)
    if row is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail=f"Bogen {sheet} of {hand} is not recorded — its layout is what a word crop is cut against",
        )
    rows = row.layout.get("rows", [])
    if not 0 <= row_index < len(rows):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"{sheet} has no row {row_index}")
    return rows[row_index]
