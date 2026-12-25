"""Snapshot templates + frozen word-scoring references for the word bench.

Mirrors tools/glyphbench/export_fixtures.py: this is the ONLY module in the
package that touches the DB — read-only SELECTs — and it freezes everything a
bench run scores against, so an experiment on the composer cannot move the
goalposts. Frozen per word: the crop (from the committed page bytes + the
words.json sidecar), the binarized scoring mask, the skeleton + EDT width map,
and the SHAPED SLOTS (so a later shaping change is a deliberate re-baseline,
not a silent input shift). Frozen per source: the template rows the words need
and the source-pooled Gleichzug nib.

Sidecar entries may carry (all optional, additive):
  id     — unique fixture key; defaults to the word text. Required in practice
           for repeated words on the plate ("und" appears three times).
  kind   — "word" (default) or "pair" (isolated letter-pair joins, Abb. 20).
           Falls back to "pair" for entries on a pairs-* page.
  set    — explicit fixture-set name for entries that must NOT join the
           default sets (e.g. "abb22" for the Schülerschrift plate: same
           norm, DIFFERENT writer — never averaged into the same-hand
           headline). Defaults to "words"/"pairs" by kind.
  slots  — explicit slot list [{key, text, position, ligature?}] overriding
           shape_text, for pairs whose isolated drawing does not match
           word-context shaping.

Each set freezes into its own SIBLING root (``<source_id>``,
``<source_id>-pairs``, ``<source_id>-<set>``) with its own manifest, so
exporting one set never regenerates another and headline numbers never mix.

Entries needing a template that is not authored yet freeze with
``scorable: false`` — the runner skips and reports them instead of drowning
the headline in 1.0s (a missing capital is an authoring gap, not a
composition failure; a template that exists but composes badly still scores).

Fixture layout (gitignored — regenerate at will):

    fixtures/<style_id>/<source_id>[-<set>]/   # words -> <source_id>, pairs/custom -> suffixed
      manifest.json            # export stamp, set, page sha256s, style ratio/resolver, pooled nib, word index
      templates.json           # glyph_key -> template row (anchors, half_widths, trace_meta, entry, exit_pt, advance)
      templates_laufform.json  # glyph_key -> LAUFFORM_VARIANT row (median running forms) — may be empty
      pair_instances.json      # the MEASURED joins of this set (handmodell H2) — may be empty
      word_instances.json      # the STORED word traces of this set (authored + traced) — may be empty
      <id>/
        word.json              # id, text, kind, rect, lineature, frozen slots, scorable
        crop.png               # grayscale crop (excludes applied) — overlay background
        ref_mask.png           # FROZEN binarized scoring reference
        ref_skel.npz           # FROZEN skeleton (bool) + EDT half-width map (float32)

The MEASURED joins of the same specimens (`pair_instances`, filled by
tools/pairlab/harvest.py from THESE fixture cases, so the slot spaces coincide)
freeze alongside as ``pair_instances.json`` — the reference for the bench's
report-only "gemessen vs. komponiert" columns. It is frozen like every other
artifact: re-exporting it is a deliberate re-baseline of those columns.
``--only pair-instances`` writes JUST that file into the EXISTING fixture
roots, so an older fixture set can gain the artifact without regenerating (and
thereby re-baselining) the frozen crops, masks, slots and templates.

The STORED word traces of the same specimens (`word_instances` — the harvest's
chain-path fits plus the admin's manual re-tracings) freeze alongside as
``word_instances.json``: the ``authored`` rows are the tracebench reference
set (docs/proposals/tintenfolger.md), the ``traced`` rows travel as context.
Each row is held against the sidecar entry it will be drawn over — a
registration that no longer matches the committed rect/lineature (a rect
edited under a stored trace, the #334/#336 class) is stamped ``frame_stale``
instead of dropped. ``--only word-instances`` refreshes just this artifact,
``--only instances`` refreshes both instance artifacts in one pass.

Usage:
    uv run python -m tools.wordbench.export_fixtures [--source suetterlin-1922]
        [--set words|pairs|<custom set like abb22>|all] [--out tools/wordbench/fixtures]
        [--only pair-instances|word-instances|instances]
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import re
import statistics
from collections import Counter
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from dotenv import load_dotenv
from PIL import Image

from core.extract import binarize_adaptive, skeleton_and_width
from core.shaping import GlyphSlot, decompose_ligature_slot, glyph_keys_of, shape_text
from core.word_metric import TY_RANGE_PX, clear_excluded, despeckle


if TYPE_CHECKING:
    from core.database.models import Template


DEFAULT_SOURCE_ID = "suetterlin-1922"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent / "fixtures"
REPO_ROOT = Path(__file__).resolve().parents[2]


def _template_dict(t: Template) -> dict:
    return {
        "glyph_key": t.glyph_key,
        "glyph": t.glyph,
        "advance": t.advance,
        "entry": t.entry,
        "exit_pt": t.exit_pt,
        "anchors": t.anchors,
        "half_widths": t.half_widths,
        "trace_meta": t.trace_meta,
        "updated_at": t.updated_at.isoformat() if t.updated_at else None,
    }


def load_page(path: Path) -> np.ndarray:
    """Page image as float grayscale in [0, 1] (same convention as core.chart)."""
    return np.asarray(Image.open(path).convert("L"), dtype=np.float64) / 255.0


# Mask hygiene (despeckle + component-wise exclude clearing) moved to
# core.word_metric so the admin score endpoint builds the exact same
# reference; the jul05 painted-border lesson is documented there.


def _kind(w: dict) -> str:
    return w.get("kind") or ("pair" if w["page"].startswith("pairs") else "word")


def _set_name(w: dict) -> str:
    """Fixture set of a sidecar entry: explicit ``set`` or the kind default.

    ``all`` is reserved for the runner's aggregate mode — a fixture set named
    that way could never be run explicitly. The name becomes a single fixture
    directory component (``<source>-<set>``); the runner and wordlab discover
    roots with a one-level ``*/manifest.json`` glob, so a name with a path
    separator or whitespace would export into an undiscoverable nested path —
    reject it as a path-unsafe token instead.
    """
    name = w.get("set") or ("pairs" if _kind(w) == "pair" else "words")
    if name == "all":
        raise SystemExit(f"sidecar entry {_entry_id(w)!r} uses the reserved set name 'all'")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", name):
        raise SystemExit(
            f"sidecar entry {_entry_id(w)!r} has a path-unsafe set name {name!r} "
            "(allowed: letters, digits, '.', '_', '-')"
        )
    return name


def _root_name(source_id: str, set_name: str) -> str:
    return source_id if set_name == "words" else f"{source_id}-{set_name}"


def _entry_id(w: dict) -> str:
    return w.get("id", w["word"])


# The measured-join artifact stays LEAN: only the QC flags a consumer needs to
# filter on travel with the geometry (the full dissection QC lives in the DB).
PAIR_MEASUREMENT_KEYS = ("fit_ok", "gen_chamfer")


def pair_instances_payload(rows: list[dict], kinds: set[str], specimen_ids: set[str]) -> dict:
    """The frozen measured joins of ONE fixture set (handmodell H2).

    Filters the source's `pair_instances` rows down to this set — matching the
    set's ``kind``(s) AND a specimen id the set actually froze, because a
    custom set (the abb22 Schülerschrift) shares the ``word`` kind with the
    default set and must never leak into it. ``hand_id`` reports the modal
    hand of the selected rows: statistics are a property of the writer, so a
    consumer can see at a glance which hand the reference belongs to.
    """
    selected = sorted(
        (r for r in rows if r["kind"] in kinds and r["specimen_id"] in specimen_ids),
        key=lambda r: (r["specimen_id"], r["slot"]),
    )
    hands = Counter(r["hand_id"] for r in selected if r.get("hand_id"))
    return {
        "hand_id": hands.most_common(1)[0][0] if hands else None,
        "rows": [
            {
                "left_key": r["left_key"],
                "right_key": r["right_key"],
                "kind": r["kind"],
                "specimen_id": r["specimen_id"],
                "slot": r["slot"],
                "geometry": r["geometry"],
                "measurements": {
                    k: (r.get("measurements") or {})[k]
                    for k in PAIR_MEASUREMENT_KEYS
                    if k in (r.get("measurements") or {})
                },
            }
            for r in selected
        ],
    }


# The frozen word-trace artifact stays LEAN too: the FRAME (without it the
# strokes are meaningless numbers) plus the one label saying which fitter
# produced a `traced` row. The harvest's per-slot auto-fit QC (fitted_slots,
# gates, geo_rmse_px_by_slot, run_slots, cut_indices, …) is deliberately
# dropped — the word editor already drops it when a row is re-traced as
# `authored`, so keeping it would make the two provenances structurally
# different exactly where a consumer treats them the same.
WORD_MEASUREMENT_KEYS = ("registration_px", "xh_px", "fit_path")

# Frame gate — the #334/#336 failure class (a sidecar rect edited under a
# stored trace) made a machine check: a row's registration must still describe
# the committed rect/lineature it will be drawn over. `baseline_row + ty` may
# sit at most TY_RANGE_PX off the sidecar baseline — the score grid's vertical
# search range, which is exactly what an authored row's folded-in ty inherited.
# `xh_px` is stored round(…, 2) over integer lineature rows, so anything past
# half a pixel is a moved lineature, not rounding noise.
FRAME_BASELINE_TOL_PX = float(TY_RANGE_PX)
FRAME_XH_TOL_PX = 0.51


def _frame_stale_reason(measurements: dict, entry: dict | None) -> str | None:
    """Why a stored trace no longer fits its reference entry — None when it does."""
    if entry is None:
        return "no reference entry"
    registration = measurements.get("registration_px") or {}
    xh = measurements.get("xh_px")
    if "baseline_row" not in registration or xh is None:
        return "no stored registration"
    baseline = float(registration["baseline_row"]) + float(registration.get("ty") or 0.0)
    expected_baseline = float(entry["baseline_y"] - entry["y0"])
    if abs(baseline - expected_baseline) > FRAME_BASELINE_TOL_PX:
        return f"baseline_row {baseline:g} vs expected {expected_baseline:g}±{FRAME_BASELINE_TOL_PX:g}"
    expected_xh = float(entry["baseline_y"] - entry["midband_y"])
    if abs(float(xh) - expected_xh) > FRAME_XH_TOL_PX:
        return f"xh_px {float(xh):g} vs expected {expected_xh:g}±{FRAME_XH_TOL_PX:g}"
    return None


def word_instances_payload(
    rows: list[dict], kinds: set[str], specimen_ids: set[str], entries_by_id: dict[str, dict]
) -> dict:
    """The frozen stored word traces of ONE fixture set (handmodell H1 / Werkbank W3).

    Same set filter and modal-hand rule as `pair_instances_payload` — and the
    same leak guard: a custom set (abb22) shares the ``word`` kind with the
    default set and must never travel with it. Every row of the set freezes,
    ``authored`` (the manually re-traced tracebench reference set) and
    ``traced`` (harvest fits) alike; consumers filter on ``provenance``. Each
    row is held against the sidecar entry it will be drawn over (the frame
    gate): a stale registration is stamped ``frame_stale`` with its reason,
    never dropped, so a consumer excludes-and-counts it.
    """
    selected = sorted(
        (r for r in rows if r["kind"] in kinds and r["specimen_id"] in specimen_ids),
        key=lambda r: (r["kind"], r["specimen_id"]),
    )
    hands = Counter(r["hand_id"] for r in selected if r.get("hand_id"))
    out_rows = []
    for r in selected:
        measurements = r.get("measurements") or {}
        row = {
            "kind": r["kind"],
            "specimen_id": r["specimen_id"],
            "word": r["word"],
            "slots": r["slots"],
            "provenance": r["provenance"],
            "strokes": r["strokes"],
            "measurements": {k: measurements[k] for k in WORD_MEASUREMENT_KEYS if k in measurements},
        }
        stale = _frame_stale_reason(measurements, entries_by_id.get(r["specimen_id"]))
        if stale:
            row["frame_stale"] = stale
        out_rows.append(row)
    return {"hand_id": hands.most_common(1)[0][0] if hands else None, "rows": out_rows}


def _shape_entry(w: dict, have: set[str]) -> list[GlyphSlot]:
    """Frozen slots for one sidecar entry: explicit override or shape_text with
    the ligature-decompose fallback against the current template inventory."""
    if "slots" in w:
        return [
            GlyphSlot(
                key=s["key"],
                text=s.get("text", w["word"]),
                position=s.get("position"),
                ligature=bool(s.get("ligature", False)),
                space=False,
            )
            for s in w["slots"]
        ]
    slots = shape_text(w["word"])
    if any(s.ligature and s.key and s.key not in have for s in slots):
        slots = [
            d
            for s in slots
            for d in ((decompose_ligature_slot(s) or [s]) if s.ligature and s.key and s.key not in have else [s])
        ]
    return slots


def load_sidecar_entries(source_id: str, which: str) -> list[dict]:
    """The `words.json` entries of one set — with the exporter's own guards.

    Shared with the API-backed sibling (`fetch_fixtures.py`) so both freeze the
    same entries under the same set names and the same duplicate-id rule.
    """
    sidecar_path = REPO_ROOT / "data" / "sources" / source_id / "words.json"
    if not sidecar_path.exists():
        raise SystemExit(f"no word sidecar at {sidecar_path}")
    sidecar = json.loads(sidecar_path.read_text())
    entries = [w for w in sidecar["words"] if which == "all" or _set_name(w) == which]
    if not entries:
        known = sorted({_set_name(w) for w in sidecar["words"]})
        raise SystemExit(f"no {which!r} entries in {sidecar_path} (sets present: {known})")
    id_counts = Counter(_entry_id(w) for w in sidecar["words"])
    dupes = [i for i, n in id_counts.items() if n > 1]
    if dupes:
        raise SystemExit(f"duplicate sidecar ids {sorted(dupes)} — give repeated words an explicit 'id'")
    return entries


def freeze_entry(entry_dir: Path, w: dict, page: np.ndarray, slots: list[dict], missing: list[str]) -> dict:
    """Freeze ONE sidecar entry: crop, scoring mask, skeleton and `word.json`.

    The whole image side of an export lives here — binarise the UNPAINTED crop,
    clear the excludes component-wise, despeckle, skeletonise — so the DB-backed
    exporter and the API-backed `fetch_fixtures.py` produce byte-identical
    references instead of two pipelines that can drift apart. Returns the
    manifest index row for the entry.
    """
    entry_dir.mkdir(parents=True, exist_ok=True)
    crop = page[w["y0"] : w["y1"], w["x0"] : w["x1"]].copy()
    rects = [
        (ex0 - w["x0"], ey0 - w["y0"], ex1 - w["x0"], ey1 - w["y0"]) for ex0, ey0, ex1, ey1 in w.get("exclude", [])
    ]
    # Binarise the UNPAINTED crop (a painted-white exclude would leave a
    # fake ink line along its border — see clear_excluded), then remove
    # the foreign ink component-wise and despeckle the rest.
    mask = despeckle(clear_excluded(binarize_adaptive(crop), rects))
    # The saved crop is the human/overlay view: paint the excludes out.
    for x0, y0, x1, y1 in rects:
        crop[max(0, y0) : max(0, y1), max(0, x0) : max(0, x1)] = 1.0
    skel, width_map = skeleton_and_width(mask)

    entry_id = _entry_id(w)
    (entry_dir / "word.json").write_text(
        json.dumps(
            {
                "id": entry_id,
                "word": w["word"],
                "kind": _kind(w),
                "page": w["page"],
                "rect": [w["x0"], w["y0"], w["x1"], w["y1"]],
                "baseline_y": w["baseline_y"],
                "midband_y": w["midband_y"],
                "slots": slots,
                "missing_at_export": missing,
                "scorable": not missing,
            },
            ensure_ascii=False,
        )
    )
    Image.fromarray((np.clip(crop, 0.0, 1.0) * 255).astype(np.uint8), mode="L").save(entry_dir / "crop.png")
    Image.fromarray((mask * 255).astype(np.uint8), mode="L").save(entry_dir / "ref_mask.png")
    np.savez_compressed(entry_dir / "ref_skel.npz", skel=skel, width_map=width_map.astype(np.float32))
    return {
        "id": entry_id,
        "word": w["word"],
        "kind": _kind(w),
        "page": w["page"],
        "missing_at_export": missing,
        "scorable": not missing,
    }


def _write_set_artifact(fixture_root: Path, filename: str, payload: dict) -> int:
    """Freeze one set-level artifact — ATOMICALLY.

    An ``--only`` refresh overwrites the artifact of an existing fixture root;
    a half-written file would leave the set with a frozen reference that
    silently no longer parses. Write beside it, then rename in one step.
    """
    path = fixture_root / filename
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False))
    os.replace(tmp, path)
    return len(payload["rows"])


def _write_pair_instances(fixture_root: Path, pair_rows: list[dict], kinds: set[str], ids: set[str]) -> int:
    """Freeze one set's measured joins (see `_write_set_artifact`)."""
    return _write_set_artifact(fixture_root, "pair_instances.json", pair_instances_payload(pair_rows, kinds, ids))


def _write_word_instances(
    fixture_root: Path, word_rows: list[dict], kinds: set[str], ids: set[str], entries_by_id: dict[str, dict]
) -> tuple[int, int, int]:
    """Freeze one set's stored word traces. Returns (authored, traced, frame-stale)."""
    payload = word_instances_payload(word_rows, kinds, ids, entries_by_id)
    _write_set_artifact(fixture_root, "word_instances.json", payload)
    rows = payload["rows"]
    authored = sum(1 for r in rows if r["provenance"] == "authored")
    stale = sum(1 for r in rows if "frame_stale" in r)
    return authored, len(rows) - authored, stale


# The two instance artifacts an existing root can gain without a re-baseline;
# ``instances`` refreshes both in one pass (a tracebench round wants the word
# traces and the operator would forget the joins).
ONLY_CHOICES = ("pair-instances", "word-instances", "instances")


def _frozen_gate_entries(fixture_root: Path, ids: set[str]) -> dict[str, dict]:
    """The frame-gate reference for an ``--only`` refill: the ROOT'S OWN frozen entries.

    A refill drops fresh rows into an EXISTING root, so the frame each row must
    fit is the frozen crop the consumer will draw it over — not today's
    sidecar. At full-export time the two coincide (the root is written from the
    sidecar in the same pass); at refill time they can differ, which is exactly
    the #334/#336 staleness the gate exists to stamp: a rect widened AFTER the
    root froze leaves the re-registered DB row stale relative to the old crop.
    """
    entries: dict[str, dict] = {}
    for entry_id in ids:
        try:
            data = json.loads((fixture_root / entry_id / "word.json").read_text())
        except (OSError, ValueError):
            continue  # no frozen entry -> the gate's "no reference entry" reason
        entries[entry_id] = {"y0": data["rect"][1], "baseline_y": data["baseline_y"], "midband_y": data["midband_y"]}
    return entries


def _refresh_instance_artifacts(
    only: str, entries: list[dict], style_root: Path, source_id: str, pair_rows: list[dict], word_rows: list[dict]
) -> None:
    """The ``--only`` branch, shared verbatim with `fetch_fixtures.py`.

    Refreshes JUST the requested instance artifact(s) inside EXISTING fixture
    roots — an older set gains them without re-freezing (and thereby
    re-baselining) crops, masks, slots and templates.
    """
    for set_name in sorted({_set_name(w) for w in entries}):
        set_entries = [w for w in entries if _set_name(w) == set_name]
        fixture_root = style_root / _root_name(source_id, set_name)
        if not fixture_root.exists():
            print(f"skip {set_name}: no fixture root at {fixture_root} — run a full export first")
            continue
        kinds = {_kind(w) for w in set_entries}
        ids = {_entry_id(w) for w in set_entries}
        if only in ("pair-instances", "instances"):
            written = _write_pair_instances(fixture_root, pair_rows, kinds, ids)
            print(f"wrote {written} measured joins to {fixture_root / 'pair_instances.json'}")
        if only in ("word-instances", "instances"):
            authored, traced, stale = _write_word_instances(
                fixture_root, word_rows, kinds, ids, _frozen_gate_entries(fixture_root, ids)
            )
            print(
                f"wrote {authored + traced} word traces to {fixture_root / 'word_instances.json'} "
                f"({authored} authored, {traced} traced, {stale} frame-stale)"
            )


async def export(source_id: str, out_dir: Path, which: str, only: str | None = None) -> None:
    entries = load_sidecar_entries(source_id, which)

    # Imported here, after load_dotenv(): the connection module reads env at import time.
    from core.database.connection import get_db_context
    from core.database.models import LAUFFORM_VARIANT
    from core.database.repositories import (
        PairInstanceRepository,
        SourceRepository,
        StyleRepository,
        TemplateRepository,
        WordInstanceRepository,
    )

    async with get_db_context() as session:
        source = await SourceRepository(session).get(source_id)
        if source is None:
            raise SystemExit(f"source {source_id!r} not found")
        # The measured joins of this source (handmodell H2) — read-only, like
        # everything else here; filtered per set on write.
        pair_rows = [
            {
                "left_key": p.left_key,
                "right_key": p.right_key,
                "kind": p.kind,
                "specimen_id": p.specimen_id,
                "slot": p.slot,
                "hand_id": p.hand_id,
                "geometry": p.geometry,
                "measurements": p.measurements or {},
            }
            for p in await PairInstanceRepository(session).list(source_id=source_id)
        ]
        # The stored word traces of this source (handmodell H1 / Werkbank W3) —
        # authored rows are the tracebench reference set, traced rows context.
        word_rows = [
            {
                "kind": i.kind,
                "specimen_id": i.specimen_id,
                "word": i.word,
                "slots": list(i.slots),
                "provenance": i.provenance,
                "strokes": i.strokes,
                "hand_id": i.hand_id,
                "measurements": i.measurements or {},
            }
            for i in await WordInstanceRepository(session).list(source_id=source_id)
        ]
        if only:
            # Additive refresh of an EXISTING fixture set: nothing else is
            # touched, so the frozen crops/masks/slots/templates — and with
            # them every headline number — stay exactly as exported.
            _refresh_instance_artifacts(only, entries, out_dir / source.style_id, source_id, pair_rows, word_rows)
            return
        style = await StyleRepository(session).get(source.style_id)
        repo = TemplateRepository(session)

        # Shape every entry, apply the ligature-decompose fallback against the
        # CURRENT template inventory, and freeze the resulting slots.
        shaped: dict[str, list[dict]] = {}
        needed: dict[str, dict[str, None]] = {}
        for w in entries:
            keys = glyph_keys_of(shape_text(w["word"]))
            have = {t.glyph_key for t in await repo.get_many(source.style_id, keys)}
            slots = _shape_entry(w, have)
            shaped[_entry_id(w)] = [asdict(s) for s in slots]
            for k in glyph_keys_of(slots):
                needed.setdefault(_set_name(w), {}).setdefault(k)

        all_keys = list({k: None for keys in needed.values() for k in keys})
        templates = {t.glyph_key: _template_dict(t) for t in await repo.get_many(source.style_id, all_keys)}
        # The median running forms (LAUFFORM_VARIANT rows) freeze alongside the
        # chart templates: production compose selects them per flowing run
        # (write.py laufform_by_key), so the bench must measure the same state.
        laufform = {
            t.glyph_key: _template_dict(t)
            for t in await repo.get_many(source.style_id, all_keys, variant=LAUFFORM_VARIANT)
        }
        # Source-pooled Gleichzug nib, frozen at export (api.rendering computes
        # the same live; freezing keeps bench numbers stable across re-traces).
        profiles = await repo.half_widths_for_source(source.style_id, source_id)
        nibs = [statistics.median(hw) for hw in profiles if hw]
        constant_nib_units = float(statistics.mean(nibs)) if nibs else None

    pages: dict[str, np.ndarray] = {}
    page_shas: dict[str, str] = {}
    for w in entries:
        page = w["page"]
        if page not in pages:
            page_path = REPO_ROOT / "data" / "sources" / source_id / page
            pages[page] = load_page(page_path)
            page_shas[page] = hashlib.sha256(page_path.read_bytes()).hexdigest()

    for set_name in sorted(needed):
        kind_entries = [w for w in entries if _set_name(w) == set_name]
        if not kind_entries:
            continue
        fixture_root = out_dir / source.style_id / _root_name(source_id, set_name)
        fixture_root.mkdir(parents=True, exist_ok=True)
        kind_templates = {k: templates[k] for k in needed[set_name] if k in templates}
        (fixture_root / "templates.json").write_text(json.dumps(kind_templates, ensure_ascii=False))
        kind_laufform = {k: laufform[k] for k in needed[set_name] if k in laufform}
        (fixture_root / "templates_laufform.json").write_text(json.dumps(kind_laufform, ensure_ascii=False))
        n_measured = _write_pair_instances(
            fixture_root, pair_rows, {_kind(w) for w in kind_entries}, {_entry_id(w) for w in kind_entries}
        )
        n_authored, n_traced, n_stale = _write_word_instances(
            fixture_root,
            word_rows,
            {_kind(w) for w in kind_entries},
            {_entry_id(w) for w in kind_entries},
            {_entry_id(w): w for w in kind_entries},
        )

        index = []
        for w in kind_entries:
            entry_id = _entry_id(w)
            slots = [GlyphSlot(**s) for s in shaped[entry_id]]
            missing = [k for k in glyph_keys_of(slots) if k not in templates]
            index.append(freeze_entry(fixture_root / entry_id, w, pages[w["page"]], shaped[entry_id], missing))

        manifest = {
            "exported_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "source_id": source_id,
            "style_id": source.style_id,
            "set": set_name,
            "page_sha256": {p: s for p, s in page_shas.items() if any(w["page"] == p for w in kind_entries)},
            "style_ratio": source.style_ratio or (style.default_style_ratio if style else None),
            "width_resolver": style.width_resolver if style else None,
            "constant_nib_units": constant_nib_units,
            "laufform_keys": sorted(kind_laufform),
            "words": index,
        }
        (fixture_root / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
        unscorable = [w for w in index if not w["scorable"]]
        print(
            f"exported {len(index)} {set_name} to {fixture_root} "
            f"({len(unscorable)} unscorable, {len(kind_laufform)} laufform keys, {n_measured} measured joins, "
            f"{n_authored} authored + {n_traced} traced word traces, {n_stale} frame-stale)"
        )
        if unscorable:
            print(f"  missing templates: {[(w['id'], w['missing_at_export']) for w in unscorable]}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", default=DEFAULT_SOURCE_ID, help="source id (default: suetterlin-1922)")
    parser.add_argument(
        "--set", dest="which", default="words", help="sidecar set to freeze (words | pairs | a custom set name | all)"
    )
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR, help="fixtures output dir")
    parser.add_argument(
        "--only",
        choices=ONLY_CHOICES,
        help="refresh JUST the measured joins and/or stored word traces in the EXISTING fixture roots "
        "('instances' = both) — an older set gains them without re-freezing (and thereby re-baselining) "
        "crops, masks, slots and templates",
    )
    args = parser.parse_args()

    # Before any core.database import — env is read at import time. This
    # checkout's .env only: a bare load_dotenv() walks up past a git worktree
    # into the main checkout's.
    load_dotenv(REPO_ROOT / ".env")
    asyncio.run(export(args.source, args.out, args.which, only=args.only))


if __name__ == "__main__":
    main()
