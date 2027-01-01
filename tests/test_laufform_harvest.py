"""Tests for the Laufform harvest (`tools.laufform.harvest`, issue #278 Stage B).

Everything here runs WITHOUT the frozen fixtures, a DB or the network: a
synthetic `WordCase` whose ink is rasterised from a known path plus a
stand-in `WordDeriveResult` (the pattern of `tests/test_pairlab_chain.py`)
feed the real harvest, and `iter_fixture_word_cases` / `derive_word` are
monkeypatched on the module so the fixture loader is never touched.

Two halves:

* the **pure** pieces of the chain path — the run narrowing, the gate cascade,
  the pen-run assembly across a seam, the wire-cap guard and the px → word-unit
  transform — each on hand-built data, so a gate can be exercised without
  having to talk the optimiser into producing a degenerate connector; and
* the **slot path's byte identity**: `GOLDEN_SLOT_PATH` was captured from the
  harvest BEFORE the Stage-B restructure and is asserted unchanged. The slot
  path is what has produced every stored Laufform row so far — the refactor
  must not have moved a single digit of it.
"""

from __future__ import annotations

import json
import urllib.request
from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image, ImageDraw

from core.compose import _endpoint_tangent
from core.extract import skeleton_and_width
from core.shaping import GlyphSlot
from tools.laufform import harvest as harvest_mod
from tools.laufform.harvest import (
    MAX_ANCHOR_SPIKE_RATIO,
    MAX_STROKE_POINTS,
    MAX_WORD_STROKES,
    CaseHarvest,
    HarvestOptions,
    _chainable_runs,
    _is_diacritic,
    _px_to_word_units,
    anchor_spike_ratio,
    assemble_word_strokes,
    cap_word_strokes,
    harvest_case,
    letter_gate,
)
from tools.pairlab.analyze import _generate_connector
from tools.pairlab.anchors import STRANDED_STEP_RATIO, repair_stranded_anchors
from tools.pairlab.chain import ChainSegment, ChainWordFit
from tools.wordlab.cases import WordCase
from tools.wordlab.derive import WordDeriveResult


XH = 40.0
BASELINE_ROW = 110.0
X_ORIGIN = 30.0
ADVANCE = 1.6
REGISTRATION = {"tx": X_ORIGIN, "ty": 0.0, "baseline_row": BASELINE_ROW}


# ------------------------------------------------------- a synthetic specimen


def _slot(key: str | None = "a", *, space: bool = False, joins: bool = True) -> GlyphSlot:
    return GlyphSlot(key=key, text=key or " ", position="medial", ligature=False, space=space, joins=joins)


def _letter_anchors(k: int = 6) -> np.ndarray:
    """The one template letter: an arc whose first anchor sits at x = 0, so the
    placement offset the harvest recovers is exactly the item's first x."""
    t = np.linspace(0.0, 1.0, k)
    return np.column_stack([0.9 * t, 0.15 + 0.55 * np.sin(np.pi * t)])


def _rasterise(polyline_units: np.ndarray, *, width_px: int = 5):
    px = X_ORIGIN + polyline_units[:, 0] * XH
    py = BASELINE_ROW - polyline_units[:, 1] * XH
    w = int(px.max() + 3 * XH)
    h = int(BASELINE_ROW + 1.5 * XH)
    img = Image.new("L", (w, h), 0)
    ImageDraw.Draw(img).line([(float(a), float(b)) for a, b in zip(px, py, strict=True)], fill=255, width=width_px)
    skel, width_map = skeleton_and_width(np.asarray(img) > 127)
    return skel, width_map, (h, w)


def _synthetic_word(shifts: list[tuple[float, float]], *, k: int = 6, width_px: int = 5):
    """`(case, result)` for a run of `len(shifts)` letters.

    The COMPOSITION places the same template every `ADVANCE`; the INK is that
    composition displaced per slot by `shifts[i]` and joined by the production
    connector — so a fit has something real to find, and the harvest's own
    frame recovery is exercised rather than stubbed.
    """
    anchors = _letter_anchors(k)
    n = len(shifts)
    placed = [anchors + np.array([i * ADVANCE, 0.0]) for i in range(n)]
    truth = [p + np.asarray(shifts[i], dtype=float) for i, p in enumerate(placed)]
    path: list[np.ndarray] = [truth[0]]
    for i in range(n - 1):
        a_line = [tuple(p) for p in truth[i]]
        b_line = [tuple(p) for p in truth[i + 1]]
        conn = np.asarray(
            _generate_connector(
                a_line[-1], _endpoint_tangent(a_line, at_end=True), b_line[0], _endpoint_tangent(b_line, at_end=False)
            ),
            dtype=float,
        ).reshape(-1, 2)
        path.append(conn[1:-1])
        path.append(truth[i + 1])
    skel, width_map, shape = _rasterise(np.vstack(path), width_px=width_px)

    half_w = (0.5 * width_px) / XH
    case = WordCase(
        id="synthetic",
        word="a" * n,
        kind="word",
        slots=[_slot("a") for _ in range(n)],
        templates={
            "a": {
                "glyph": "a",
                "anchors": anchors.tolist(),
                "half_widths": [half_w] * k,
                "trace_meta": {"stroke_starts": [0], "corner_anchors": []},
            }
        },
        style_ratio=[1.0, 1.0, 1.0],
        width_resolver="constant",
        nib_units=half_w,
        rect=[0, 0, shape[1], shape[0]],
        baseline_y=int(BASELINE_ROW),
        midband_y=int(BASELINE_ROW - XH),
        crop=np.zeros(shape),
        skel=skel,
        width_map=width_map,
    )
    result = WordDeriveResult(
        case=case,
        payloads={"a": {"centerlines_template": [anchors.tolist()]}},
        composed={
            "missing": [],
            "items": [{"rings": [], "slot_index": i, "centerline": p.tolist()} for i, p in enumerate(placed)],
        },
        report={"loss": 0.0},
        segments=None,
        xh_px=XH,
        baseline_row=BASELINE_ROW,
        registration={"tx": X_ORIGIN, "ty": 0.0, "xh_px": XH},
    )
    return case, result


def _to_px(pts_units) -> np.ndarray:
    a = np.asarray(pts_units, dtype=float).reshape(-1, 2)
    return np.column_stack([X_ORIGIN + a[:, 0] * XH, BASELINE_ROW - a[:, 1] * XH])


def _entry(kind: str, segment: int, points_units, *, slot=None, key=None, stroke_index: int = 0) -> dict:
    return {
        "kind": kind,
        "segment_index": segment,
        "slot_index": slot,
        "key": key,
        "stroke_index": stroke_index,
        "points_px": _to_px(points_units),
    }


# ----------------------------------------------------------- the gate cascade


def test_letter_gate_passes_a_clean_letter() -> None:
    assert (
        letter_gate(
            converged_local=True,
            geo_rmse_px=1.0,
            rmse_max=2.2,
            at_bound=False,
            anchors_ok=True,
            spike_ratio=2.5,
            connector_reasons=[None, None],
        )
        == "ok"
    )


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({"converged_local": False}, "not_converged_local"),
        ({"geo_rmse_px": 9.0}, "geo_rmse"),
        ({"at_bound": True}, "at_bound"),
        ({"anchors_ok": False}, "anchor_count"),
        ({"spike_ratio": 9.0}, "anchor_spike"),
        ({"connector_reasons": [None, "backward_arc"]}, "connector_degenerate"),
    ],
)
def test_letter_gate_names_the_first_failure(kwargs: dict, expected: str) -> None:
    base = {
        "converged_local": True,
        "geo_rmse_px": 1.0,
        "rmse_max": 2.2,
        "at_bound": False,
        "anchors_ok": True,
        "spike_ratio": 2.5,
        "connector_reasons": [None, None],
    }
    assert letter_gate(**{**base, **kwargs}) == expected


def test_letter_gate_order_is_fixed() -> None:
    """A letter failing several gates reports the FIRST one, so the per-reason
    histogram counts it once and the code is stable across runs."""
    assert (
        letter_gate(
            converged_local=False,
            geo_rmse_px=9.0,
            rmse_max=2.2,
            at_bound=True,
            anchors_ok=False,
            spike_ratio=99.0,
            connector_reasons=["seam_share"],
        )
        == "not_converged_local"
    )
    # …and the two like-for-like gates are told apart rather than merged
    assert (
        letter_gate(
            converged_local=True,
            geo_rmse_px=9.0,
            rmse_max=2.2,
            at_bound=True,
            anchors_ok=True,
            spike_ratio=2.5,
            connector_reasons=[],
        )
        == "geo_rmse"
    )
    # The spike is the letter's OWN chain, a degenerate connector a neighbour's
    # damage — so a letter failing both is reported as `anchor_spike`, and the
    # docstring's promised precedence is pinned here rather than only in the
    # end-to-end path.
    assert (
        letter_gate(
            converged_local=True,
            geo_rmse_px=1.0,
            rmse_max=2.2,
            anchors_ok=True,
            at_bound=False,
            spike_ratio=9.0,
            connector_reasons=["backward_arc"],
        )
        == "anchor_spike"
    )


# ------------------------------------------------- „Anker im leeren Papier"


def _even_chain(n: int = 10, step: float = 0.1) -> np.ndarray:
    """A chain whose every step is exactly `step` — spike ratio 1.0."""
    return np.column_stack([np.arange(n, dtype=float) * step, np.zeros(n)])


def test_anchor_spike_ratio_of_an_even_chain_is_one() -> None:
    assert anchor_spike_ratio(_even_chain(), [0]) == pytest.approx(1.0)


def test_anchor_spike_ratio_of_a_real_letter_is_modest() -> None:
    """The template arc steps unevenly (fast at the ends, slow over the
    shoulder) and must stay far below the gate — an honest fit pays nothing."""
    assert 1.0 <= anchor_spike_ratio(_letter_anchors(), [0]) < MAX_ANCHOR_SPIKE_RATIO


def test_anchor_spike_ratio_flags_an_out_and_back_needle() -> None:
    """The measured failure form: ONE anchor leaves the stroke and returns one
    step later, every other anchor sitting cleanly on the line."""
    chain = _even_chain()
    chain[5, 1] += 1.0
    assert anchor_spike_ratio(chain, [0]) > MAX_ANCHOR_SPIKE_RATIO
    # …and the chain it was cut from is untouched
    assert anchor_spike_ratio(_even_chain(), [0]) == pytest.approx(1.0)


def test_the_repair_drives_the_harvest_statistic_back_to_an_even_chain() -> None:
    """The repair (`tools.pairlab.anchors`) against the harvest's own ruler.

    The geometry of `repair_stranded_anchors` is pinned in
    `tests/test_anchor_repair.py`; what belongs HERE is that the two agree —
    the interpolated anchor is exactly what `anchor_spike_ratio` stops seeing.
    """
    chain = _even_chain()
    chain[5, 1] += 1.0
    fixed, repaired = repair_stranded_anchors(chain, [0])
    assert repaired == [5]
    assert fixed[5] == pytest.approx(0.5 * (chain[4] + chain[6]))
    assert anchor_spike_ratio(fixed, [0]) == pytest.approx(1.0)
    # every other anchor is untouched — a repair is a local statement
    assert np.array_equal(np.delete(fixed, 5, axis=0), np.delete(chain, 5, axis=0))
    # …and a real letter's uneven-but-honest spacing is no defect at all: the
    # arc steps fast at the ends and slow over the shoulder, and pays nothing.
    assert repair_stranded_anchors(_letter_anchors(), [0])[1] == []


def test_the_repair_ratio_is_the_measured_shape_not_the_gate_threshold() -> None:
    """`STRANDED_STEP_RATIO` asks "is this ONE anchor a lone excursion",
    `MAX_ANCHOR_SPIKE_RATIO` asks "is this occurrence unusable" — different
    questions, so a repair must fire well before the gate does."""
    assert STRANDED_STEP_RATIO < MAX_ANCHOR_SPIKE_RATIO
    chain = _even_chain()
    step = float(np.hypot(*(chain[1] - chain[0])))
    # Sideways by exactly what makes each neighbouring step 4x the median: over
    # the repair rule, comfortably under the gate.
    chain[5, 1] += float(np.sqrt((4.0 * step) ** 2 - step**2))
    assert STRANDED_STEP_RATIO < anchor_spike_ratio(chain, [0]) < MAX_ANCHOR_SPIKE_RATIO
    assert repair_stranded_anchors(chain, [0])[1] == [5]


def test_a_pen_lift_is_not_a_discontinuity() -> None:
    """The case that would otherwise reject every multi-stroke glyph (i, u, sz,
    t, ae): the hand lifts and sets down a whole x-height away, which is a jump
    of exactly the needle's magnitude but no discontinuity of the LINE."""
    body = _even_chain(5)
    dot = _even_chain(4) + np.array([0.2, 1.0])
    chain = np.vstack([body, dot])
    assert anchor_spike_ratio(chain, [0, 5]) == pytest.approx(1.0)
    # read as ONE stroke the very same geometry is over the gate — the
    # exclusion is what separates a pen lift from a broken fit
    assert anchor_spike_ratio(chain, [0]) > MAX_ANCHOR_SPIKE_RATIO


def test_anchor_spike_ratio_at_the_threshold_boundary() -> None:
    """Eight steps of 1 and one of 8: median 1, largest 8, ratio exactly 8.0.
    The gate is `> MAX_ANCHOR_SPIKE_RATIO`, so this one is still accepted."""
    chain = np.column_stack([np.array([0.0, 1, 2, 3, 4, 5, 6, 7, 8, 16]), np.zeros(10)])
    assert anchor_spike_ratio(chain, [0]) == pytest.approx(MAX_ANCHOR_SPIKE_RATIO)
    assert not anchor_spike_ratio(chain, [0]) > MAX_ANCHOR_SPIKE_RATIO
    chain[-1, 0] += 0.5  # a hair over
    assert anchor_spike_ratio(chain, [0]) > MAX_ANCHOR_SPIKE_RATIO


def test_anchor_spike_ratio_of_a_chain_with_nothing_to_judge() -> None:
    assert anchor_spike_ratio(np.zeros((0, 2)), [0]) == 0.0
    assert anchor_spike_ratio(np.array([[0.0, 0.0]]), [0]) == 0.0
    # every anchor its own stroke: no step lies WITHIN one
    assert anchor_spike_ratio(_even_chain(3), [0, 1, 2]) == 0.0
    # a chain that stands still and then jumps is the failure itself
    standstill = np.array([[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [1.0, 0.0]])
    assert anchor_spike_ratio(standstill, [0]) == float("inf")
    assert anchor_spike_ratio(np.zeros((4, 2)), [0]) == 0.0


def test_the_slot_path_rejects_an_anchor_in_blank_paper(monkeypatch: pytest.MonkeyPatch) -> None:
    """End to end: a fit that passes convergence and `--rmse-max` but carries a
    needle is no measurement of the hand — it becomes neither an occurrence nor
    a median, and the diag row says by how much it was over."""
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    real_fit = harvest_mod.fit_template_to_instance

    def with_a_needle(*args, **kwargs):
        fr = real_fit(*args, **kwargs)
        fr.anchors = fr.anchors.copy()
        fr.anchors[2, 1] += 6.0  # six x-heights off the stroke and back
        return fr

    monkeypatch.setattr(harvest_mod, "fit_template_to_instance", with_a_needle)
    out = harvest_case(case, HarvestOptions(path="slot", rmse_max=3.0))

    assert [r["gate"] for r in out.diag_rows] == ["anchor_spike", "anchor_spike"]
    assert all(r["accepted"] is False for r in out.diag_rows)
    assert all(r["anchor_spike_ratio"] > MAX_ANCHOR_SPIKE_RATIO for r in out.diag_rows)
    assert out.occurrences == []
    assert out.fits_by_key == {}
    assert out.word_record is None
    # over the gate the occurrence is REJECTED exactly as before the repair
    # existed — a rejected fit is never repaired into acceptance
    assert all("n_repaired" not in r for r in out.diag_rows)


def test_a_clean_slot_fit_reports_its_spike_ratio(monkeypatch: pytest.MonkeyPatch) -> None:
    """The same case without the needle passes and still carries the number, so
    a run can read how much air the ACCEPTED fits had, not only the rejected."""
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    out = harvest_case(case, HarvestOptions(path="slot", rmse_max=3.0))

    assert [r["gate"] for r in out.diag_rows] == ["ok", "ok"]
    assert all(1.0 <= r["anchor_spike_ratio"] <= MAX_ANCHOR_SPIKE_RATIO for r in out.diag_rows)
    assert len(out.occurrences) == 2
    # no stranding → nothing repaired: the stored anchors are the fitted ones
    # byte for byte (`GOLDEN_SLOT_PATH` pins the exact digits) and absence of
    # the measurements key is the signal.
    assert [r["n_repaired"] for r in out.diag_rows] == [0, 0]
    assert all("repaired_anchors" not in o["measurements"] for o in out.occurrences)


def test_the_slot_path_repairs_a_sub_gate_spike(monkeypatch: pytest.MonkeyPatch) -> None:
    """A needle between the repair detector (3x) and the gate (8x): the
    occurrence is ACCEPTED — the gate judged the unrepaired geometry, and the
    stored spike ratio stays that number — while what it contributes onward
    (stored anchors, medians) carries the interpolated anchor, logged. The
    stored word TRACE keeps showing what the fit actually did."""
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    real_fit = harvest_mod.fit_template_to_instance

    def with_a_sub_gate_needle(*args, **kwargs):
        fr = real_fit(*args, **kwargs)
        fr.anchors = fr.anchors.copy()
        fr.anchors[2, 1] += 1.4  # ~4.4x the median step: over 3.0, under the 8.0 gate
        return fr

    monkeypatch.setattr(harvest_mod, "fit_template_to_instance", with_a_sub_gate_needle)
    out = harvest_case(case, HarvestOptions(path="slot", rmse_max=3.0))

    assert [r["gate"] for r in out.diag_rows] == ["ok", "ok"]
    assert [r["n_repaired"] for r in out.diag_rows] == [1, 1]
    # the stored spike ratio is the UNREPAIRED number
    assert all(3.0 < r["anchor_spike_ratio"] <= MAX_ANCHOR_SPIKE_RATIO for r in out.diag_rows)
    for occ in out.occurrences:
        assert occ["measurements"]["repaired_anchors"] == [2]
        stored = np.asarray(occ["anchors"], dtype=float)
        # the repaired anchor sits on the chord between its unflagged
        # neighbours (centering is a translation, which preserves the relation)
        assert stored[2] == pytest.approx(0.5 * (stored[1] + stored[3]), abs=2e-4)
    # the medians read the repaired arrays, not the needle
    assert all(fitted[2, 1] < 1.0 for fitted in out.fits_by_key["a"])
    # …but the word TRACE stays UNREPAIRED: the needle is still visible in the
    # inspection layer (template body tops out near y = 0.7 word units)
    assert len(out.word_record["strokes"]) == 2
    assert all(max(p[1] for p in s) > 1.5 for s in out.word_record["strokes"])


# --------------------------------------------------------------- run cutting


def test_chainable_runs_cuts_at_a_slot_without_a_window() -> None:
    """An unauthored letter cannot be a chain segment — and `fit_word_chain`
    would refuse the whole run over it, so the run is cut there instead."""
    case, _ = _synthetic_word([(0.0, 0.0)] * 4)
    assert _chainable_runs(case, {0: {}, 1: {}, 2: {}, 3: {}}) == [[0, 1, 2, 3]]
    assert _chainable_runs(case, {0: {}, 1: {}, 3: {}}) == [[0, 1], [3]]
    assert _chainable_runs(case, {}) == []


def test_chainable_runs_respects_the_word_runs() -> None:
    """A space still breaks the run — `_chainable_runs` only narrows."""
    case, _ = _synthetic_word([(0.0, 0.0)] * 3)
    case.slots.insert(1, _slot(None, space=True))
    grids = {0: {}, 2: {}, 3: {}}
    assert _chainable_runs(case, grids) == [[0], [2, 3]]


# ------------------------------------------------------------ pen assembly


def test_assemble_welds_the_seam_and_keeps_the_diacritic_apart() -> None:
    """`last body stroke → connector → first body stroke` is ONE pen run with
    the shared seam sample dropped; a dot and an interior pen lift are not."""
    body_a = [(0.2, 0.2), (0.6, 0.7), (1.0, 0.3)]
    dot = [(0.5, 1.4), (0.6, 1.45)]
    conn = [(1.0, 0.3), (1.3, 0.35), (1.6, 0.3)]
    body_b0 = [(1.6, 0.3), (2.0, 0.7)]
    body_b1 = [(2.1, 0.9), (2.4, 0.4)]
    entries = [
        _entry("letter", 0, body_a, slot=0, key="i", stroke_index=0),
        _entry("letter", 0, dot, slot=0, key="i", stroke_index=1),
        _entry("connector", 1, conn),
        _entry("letter", 2, body_b0, slot=1, key="n", stroke_index=0),
        _entry("letter", 2, body_b1, slot=1, key="n", stroke_index=1),
    ]
    strokes = assemble_word_strokes(entries, traced_slots={0, 1}, xh=XH, registration=REGISTRATION)

    assert len(strokes) == 3
    spine, dot_out, lift = strokes
    # 3 + (3 - 1) + (2 - 1): both seam samples deduplicated
    assert len(spine) == 3 + 2 + 1
    assert spine[0] == pytest.approx([0.2, 0.2], abs=1e-3)
    assert spine[-1] == pytest.approx([2.0, 0.7], abs=1e-3)
    # no repeated sample anywhere along the welded run
    assert not any(np.allclose(a, b) for a, b in zip(spine[:-1], spine[1:], strict=True))
    assert len(dot_out) == 2 and dot_out[0] == pytest.approx([0.5, 1.4], abs=1e-3)
    assert len(lift) == 2 and lift[0] == pytest.approx([2.1, 0.9], abs=1e-3)


def test_assemble_drops_an_unfitted_letter_and_its_connectors() -> None:
    """A letter the chain never fitted has no geometry to show, and the
    connectors on either side go with it — they would dangle into a letter that
    is not there. That (and only that) is an honest fragment."""
    entries = [
        _entry("letter", 0, [(0.2, 0.2), (1.0, 0.3)], slot=0, key="a", stroke_index=0),
        _entry("connector", 1, [(1.0, 0.3), (1.6, 0.3)]),
        _entry("letter", 2, [(1.6, 0.3), (2.4, 0.4)], slot=1, key="b", stroke_index=0),
        _entry("connector", 3, [(2.4, 0.4), (3.0, 0.4)]),
        _entry("letter", 4, [(3.0, 0.4), (3.8, 0.5)], slot=2, key="c", stroke_index=0),
    ]
    strokes = assemble_word_strokes(entries, traced_slots={0, 2}, xh=XH, registration=REGISTRATION)
    assert len(strokes) == 2
    assert [len(s) for s in strokes] == [2, 2]
    assert strokes[0][0] == pytest.approx([0.2, 0.2], abs=1e-3)
    assert strokes[1][0] == pytest.approx([3.0, 0.4], abs=1e-3)


def test_assemble_lifts_after_a_restart_capital() -> None:
    """Korb #5 (Säbel S→ä): after a restart-class capital the writer sets the
    pen down fresh near the baseline (Grundlinie). The run must end at the capital's body
    and the connector's retrace prefix (its descent to the lowest point) never
    enters the trace — only the fresh set-down (Ansatz) rising into the next letter."""
    body_s = [(0.2, 0.2), (0.8, 1.6), (1.4, 1.8)]
    conn = [(1.4, 1.8), (1.45, 1.0), (1.5, 0.05), (1.7, 0.25), (1.9, 0.5)]
    body_a = [(1.9, 0.5), (2.4, 0.6)]
    entries = [
        _entry("letter", 0, body_s, slot=0, key="S", stroke_index=0),
        _entry("connector", 1, conn),
        _entry("letter", 2, body_a, slot=1, key="ae", stroke_index=0),
    ]
    strokes = assemble_word_strokes(entries, traced_slots={0, 1}, xh=XH, registration=REGISTRATION, restart_slots={0})
    assert len(strokes) == 2
    cap, ansatz = strokes
    assert cap[-1] == pytest.approx([1.4, 1.8], abs=1e-3)  # ends at the capital's ductus end
    assert ansatz[0] == pytest.approx([1.5, 0.05], abs=1e-3)  # the fresh set-down at the baseline turn
    assert ansatz[-1] == pytest.approx([2.4, 0.6], abs=1e-3)  # welded into the next letter

    # Without the restart classification the same geometry stays one pen run.
    welded = assemble_word_strokes(entries, traced_slots={0, 1}, xh=XH, registration=REGISTRATION)
    assert len(welded) == 1


def test_is_diacritic_mirrors_the_chain_rule() -> None:
    """First stroke never, a later stroke floating entirely above the midband
    always (`chain._letter_cut_anchors`' rule on a polyline)."""
    high = _entry("letter", 0, [(0.5, 1.4), (0.6, 1.5)], slot=0, key="i", stroke_index=1)
    assert _is_diacritic(high, XH, REGISTRATION)
    assert not _is_diacritic({**high, "stroke_index": 0}, XH, REGISTRATION)
    touching = _entry("letter", 0, [(0.5, 1.4), (0.6, 0.9)], slot=0, key="i", stroke_index=1)
    assert not _is_diacritic(touching, XH, REGISTRATION)
    assert not _is_diacritic(_entry("connector", 1, [(0.5, 1.4), (0.6, 1.5)]), XH, REGISTRATION)


# ------------------------------------------------------------ frame + caps


def test_px_to_word_units_round_trips() -> None:
    units = np.array([[0.0, 0.0], [1.5, 1.0], [3.25, -0.4]])
    px = _to_px(units)
    back = _px_to_word_units(px[:, 0], px[:, 1], XH, REGISTRATION)
    assert back == pytest.approx(units, abs=1e-4)
    # the baseline maps to y = 0 and the midband to y = 1 by construction
    assert _px_to_word_units(np.array([X_ORIGIN]), np.array([BASELINE_ROW]), XH, REGISTRATION)[0] == pytest.approx(
        [0.0, 0.0]
    )
    assert _px_to_word_units(np.array([X_ORIGIN]), np.array([BASELINE_ROW - XH]), XH, REGISTRATION)[0] == pytest.approx(
        [0.0, 1.0]
    )


def test_cap_word_strokes_downsamples_a_long_run(capsys: pytest.CaptureFixture) -> None:
    long_run = [[float(i) * 1e-3, 0.0] for i in range(MAX_STROKE_POINTS + 500)]
    out = cap_word_strokes([long_run], label="x")
    assert len(out) == 1
    assert len(out[0]) == MAX_STROKE_POINTS
    assert out[0][0] == long_run[0] and out[0][-1] == long_run[-1]  # endpoints kept
    assert "downsampled" in capsys.readouterr().out


def test_cap_word_strokes_keeps_the_longest_runs(capsys: pytest.CaptureFixture) -> None:
    strokes = [[[0.0, 0.0]] * (2 + i) for i in range(MAX_WORD_STROKES + 5)]
    out = cap_word_strokes(strokes, label="x")
    assert len(out) == MAX_WORD_STROKES
    assert [len(s) for s in out] == sorted(len(s) for s in out)  # writing order preserved
    assert min(len(s) for s in out) > 2  # the shortest ones went
    assert "keeping" in capsys.readouterr().out


def test_cap_word_strokes_is_a_no_op_below_the_caps(capsys: pytest.CaptureFixture) -> None:
    strokes = [[[0.0, 0.0], [1.0, 1.0]], [[2.0, 0.0], [3.0, 1.0]]]
    assert cap_word_strokes(strokes) == strokes
    assert capsys.readouterr().out == ""


# ------------------------------------------------- the chain path end to end


def _segment(kind: str, *, slot=None, key=None, converged_local=True, geo_rmse_px=0.5, anchors=None, points=None):
    return ChainSegment(
        kind=kind,
        slot_index=slot,
        key=key,
        anchor_slice=(0, 0),
        sample_slice=(0, 0),
        fitted_anchors=anchors,
        polyline_px=_to_px(points if points is not None else [(0.0, 0.0), (1.0, 0.5)]),
        geo_rmse_px=geo_rmse_px,
        cov_rmse_px=0.6,
        n_cov=20,
        cov_rmse_local_px=0.6,
        n_cov_local=20,
        converged=True,
        converged_local=converged_local,
        max_anchor_delta=0.1,
    )


def _fake_chain_fit(
    case,
    *,
    bad_connector: bool = False,
    bad_letter: int | None = None,
    needle_letter: int | None = None,
    sub_needle_letter: int | None = None,
) -> ChainWordFit:
    """A three-letter chain with hand-built geometry — the only way to put a
    KNOWN degenerate connector in front of the gate cascade."""
    anchors = np.asarray(case.templates["a"]["anchors"], dtype=float)
    bodies = [[(0.2 + i * ADVANCE, 0.3), (0.6 + i * ADVANCE, 0.7), (1.0 + i * ADVANCE, 0.3)] for i in range(3)]
    healthy = [[(1.0 + i * ADVANCE, 0.3), (1.4 + i * ADVANCE, 0.25), (1.8 + i * ADVANCE, 0.3)] for i in range(2)]
    # A long straight diagonal running BACKWARDS through the left letter — the
    # §5c failure verbatim, which `connector_qc` calls `backward_arc`.
    connectors = [list(healthy[0]), list(healthy[1])]
    if bad_connector:
        connectors[0] = [(1.0, 0.3), (0.6, 0.0), (0.2, -0.3)]

    segments: list[ChainSegment] = []
    entries: list[dict] = []
    for i in range(3):
        fitted = anchors + np.array([0.01, 0.0])
        if needle_letter == i:
            # „Anker im leeren Papier": one anchor out of the stroke and back.
            fitted = fitted.copy()
            fitted[2] = fitted[2] + np.array([0.0, 6.0])
        if sub_needle_letter == i:
            # A SUB-gate needle (~4.4x the median step): over the repair
            # detector's 3.0, under the gate's `MAX_ANCHOR_SPIKE_RATIO`.
            fitted = fitted.copy()
            fitted[2] = fitted[2] + np.array([0.0, 1.4])
        segments.append(
            _segment("letter", slot=i, key="a", anchors=fitted, points=bodies[i], converged_local=bad_letter != i)
        )
        entries.append(_entry("letter", 2 * i, bodies[i], slot=i, key="a"))
        if i < 2:
            # writing order: L C L C L — letters at the even positions
            segments.append(_segment("connector", points=connectors[i]))
            entries.append(_entry("connector", 2 * i + 1, connectors[i]))
    assert [s.kind for s in segments] == ["letter", "connector", "letter", "connector", "letter"]
    return ChainWordFit(
        case=case,
        slots=[0, 1, 2],
        segments=segments,
        slot_shift_units={0: (0.0, 0.0), 1: (0.0, 0.0), 2: (0.0, 0.0)},
        slot_at_bound={0: False, 1: False, 2: False},
        global_shift_units=(0.0, 0.0),
        cut_indices=[(5, 0), (5, 0)],
        connector_units=[np.asarray(c, dtype=float) for c in connectors],
        stroke_polylines_px=entries,
        converged=True,
        converged_local=bad_letter is None,
        fit_meta={"n_params": 100, "seconds": 0.5},
    )


def _run_chain(monkeypatch: pytest.MonkeyPatch, **fit_kwargs) -> CaseHarvest:
    case, result = _synthetic_word([(0.0, 0.0)] * 3)
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    monkeypatch.setattr(harvest_mod, "fit_word_chain", lambda c, run, **kw: _fake_chain_fit(case, **fit_kwargs))
    return harvest_case(case, HarvestOptions(path="chain", rmse_max=2.2))


def test_chain_path_accepts_every_clean_letter(monkeypatch: pytest.MonkeyPatch) -> None:
    out = _run_chain(monkeypatch)
    assert [r["gate"] for r in out.diag_rows] == ["ok", "ok", "ok"]
    assert len(out.occurrences) == 3
    assert len(out.fits_by_key["a"]) == 3
    assert out.word_record is not None
    assert out.word_record["measurements"]["fit_path"] == "chain"
    assert out.word_record["measurements"]["run_slots"] == [[0, 1, 2]]
    # the whole run is ONE pen path: three letters and the two joins between them
    assert len(out.word_record["strokes"]) == 1
    assert out.word_record["measurements"]["traced_slots"] == [0, 1, 2]
    assert out.word_record["measurements"]["fitted_slots"] == [0, 1, 2]
    assert all(o["measurements"]["fit_path"] == "chain" for o in out.occurrences)
    # no stranding → nothing repaired, and absence of the key is the signal
    assert [r["n_repaired"] for r in out.diag_rows] == [0, 0, 0]
    assert all("repaired_anchors" not in o["measurements"] for o in out.occurrences)


def test_the_chain_path_rejects_an_anchor_in_blank_paper(monkeypatch: pytest.MonkeyPatch) -> None:
    """The gate has to sit on the path that actually produced the data.

    Every stored occurrence of the Sütterlin harvest carries
    `fit_path == "chain"` (245 of 245) — the slot path wrote none of them. A
    spike check that lives only in `_harvest_case_slots` therefore rejects
    nothing in production, however well calibrated it is, which is exactly how
    the capital S in „Sprünge" reached the Laufform with an anchor twelve
    pixels from the nearest ink.
    """
    out = _run_chain(monkeypatch, needle_letter=1)
    assert [r["gate"] for r in out.diag_rows] == ["ok", "anchor_spike", "ok"]
    # It reaches neither the occurrence layer nor the Laufform medians.
    assert len(out.occurrences) == 2
    assert len(out.fits_by_key["a"]) == 2
    assert out.word_record["measurements"]["fitted_slots"] == [0, 2]
    # …but it stays in the INSPECTION layer: the chain path separates what was
    # solved from what was accepted precisely so a gated letter remains visible
    # to the admin instead of silently vanishing from the trace.
    assert out.word_record["measurements"]["traced_slots"] == [0, 1, 2]
    # The run says how far over it was, on every fitted row.
    ratios = [r["anchor_spike_ratio"] for r in out.diag_rows]
    assert ratios[1] > harvest_mod.MAX_ANCHOR_SPIKE_RATIO
    assert all(r <= harvest_mod.MAX_ANCHOR_SPIKE_RATIO for r in (ratios[0], ratios[2]))
    # …and over the gate nothing is repaired: rejection exactly as before —
    # a rejected fit is never repaired into acceptance.
    assert [r["n_repaired"] for r in out.diag_rows] == [0, 0, 0]
    assert all("repaired_anchors" not in o["measurements"] for o in out.occurrences)


def test_the_chain_path_repairs_a_sub_gate_spike(monkeypatch: pytest.MonkeyPatch) -> None:
    """The production path's half of the same rule: a sub-gate needle passes
    the gate (which judged the UNREPAIRED geometry) and is then interpolated
    over before the occurrence and the medians see it — logged in
    `measurements` and the diag row, absent everywhere untouched."""
    out = _run_chain(monkeypatch, sub_needle_letter=1)

    assert [r["gate"] for r in out.diag_rows] == ["ok", "ok", "ok"]
    assert [r["n_repaired"] for r in out.diag_rows] == [0, 1, 0]
    # the stored spike ratio is the UNREPAIRED number
    ratios = [r["anchor_spike_ratio"] for r in out.diag_rows]
    assert 3.0 < ratios[1] <= MAX_ANCHOR_SPIKE_RATIO

    occ = {o["measurements"]["slot"]: o for o in out.occurrences}
    assert occ[1]["measurements"]["repaired_anchors"] == [2]
    assert "repaired_anchors" not in occ[0]["measurements"]
    assert "repaired_anchors" not in occ[2]["measurements"]
    stored = np.asarray(occ[1]["anchors"], dtype=float)
    # the repaired anchor sits on the chord between its unflagged neighbours
    # (centering is a translation, which preserves the relation)
    assert stored[2] == pytest.approx(0.5 * (stored[1] + stored[3]), abs=2e-4)
    # the medians read the repaired array, not the needle (template body tops
    # out near y = 0.7; the needle would sit near 2.1)
    assert out.fits_by_key["a"][1][2, 1] < 1.0


def test_a_degenerate_connector_rejects_both_adjacent_letters(monkeypatch: pytest.MonkeyPatch) -> None:
    """The seam is a shared parameter — a runaway connector has already been
    paid for out of the two letters' own tails, so they go with it."""
    out = _run_chain(monkeypatch, bad_connector=True)
    gates = [r["gate"] for r in out.diag_rows]
    assert gates == ["connector_degenerate", "connector_degenerate", "ok"]
    assert [r["conn_reason"] for r in out.diag_rows][:1] == ["backward_arc"]
    assert [o["measurements"]["slot"] for o in out.occurrences] == [2]
    assert len(out.fits_by_key["a"]) == 1
    # …but the TRACE still shows what the chain solved, all three letters of it
    record = out.word_record
    assert record["measurements"]["fitted_slots"] == [2]
    assert record["measurements"]["traced_slots"] == [0, 1, 2]
    assert len(record["strokes"]) == 1


def test_one_failing_letter_leaves_the_rest_of_the_run(monkeypatch: pytest.MonkeyPatch) -> None:
    """The chain is one solve, but the gate is per letter: a capital that did
    not converge must not cost the letters after it."""
    out = _run_chain(monkeypatch, bad_letter=0)
    assert [r["gate"] for r in out.diag_rows] == ["not_converged_local", "ok", "ok"]
    assert [o["measurements"]["slot"] for o in out.occurrences] == [1, 2]
    record = out.word_record
    assert record["measurements"]["gates"] == {"0": "not_converged_local", "1": "ok", "2": "ok"}
    assert record["measurements"]["unfitted_slots"] == [0]
    assert record["measurements"]["traced_slots"] == [0, 1, 2]
    # the run is one continuous pen path — the rejected letter is FLAGGED, not
    # cut out (3 body samples each, 3 per connector, both seams deduplicated)
    assert len(record["strokes"]) == 1
    assert len(record["strokes"][0]) == 3 + (3 - 1) + (3 - 1) + (3 - 1) + (3 - 1)


def test_a_failing_middle_letter_keeps_the_pen_path_whole(monkeypatch: pytest.MonkeyPatch) -> None:
    """The regression this file exists for: a letter whose gate bites in the
    MIDDLE of a run used to take its two connectors with it and leave three
    fragments where the hand drew one line. The gate decides what becomes a
    measurement, not what the trace shows."""
    out = _run_chain(monkeypatch, bad_letter=1)
    assert [r["gate"] for r in out.diag_rows] == ["ok", "not_converged_local", "ok"]

    # the occurrence layer is untouched: the wobbly letter is still no statistic
    assert [o["measurements"]["slot"] for o in out.occurrences] == [0, 2]
    assert len(out.fits_by_key["a"]) == 2

    record = out.word_record
    assert record["measurements"]["fitted_slots"] == [0, 2]
    assert record["measurements"]["unfitted_slots"] == [1]
    assert record["measurements"]["traced_slots"] == [0, 1, 2]
    assert record["measurements"]["gates"] == {"0": "ok", "1": "not_converged_local", "2": "ok"}
    assert record["measurements"]["converged_local"] == {"0": True, "1": False, "2": True}

    # ONE body stroke, not three, and the seams are still deduplicated ACROSS
    # the formerly dropped letter
    assert len(record["strokes"]) == 1
    spine = record["strokes"][0]
    assert len(spine) == 3 + (3 - 1) + (3 - 1) + (3 - 1) + (3 - 1)
    assert not any(np.allclose(a, b) for a, b in zip(spine[:-1], spine[1:], strict=True))
    assert spine[0] == pytest.approx([0.2, 0.3], abs=1e-3)
    assert spine[-1] == pytest.approx([0.2 + 2 * ADVANCE + 0.8, 0.3], abs=1e-3)


def test_chain_path_on_real_ink(monkeypatch: pytest.MonkeyPatch) -> None:
    """The unstubbed wiring: grid windows → `fit_word_chain` → gates →
    occurrences + a welded word record, on rasterised ink of a known shape."""
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    out = harvest_case(case, HarvestOptions(path="chain", rmse_max=2.5))

    assert [r["gate"] for r in out.diag_rows] == ["ok", "ok"]
    assert len(out.occurrences) == 2
    assert len(out.word_record["strokes"]) == 1  # letter → connector → letter
    anchors = np.asarray(case.templates["a"]["anchors"], dtype=float)
    for occ in out.occurrences:
        fitted = np.asarray(occ["anchors"], dtype=float)
        assert fitted.shape == anchors.shape
        # centered: the median offset against the chart row is gone
        assert np.max(np.abs(np.median(fitted - anchors, axis=0))) < 1e-3
    meta = out.word_record["measurements"]
    assert meta["cut_indices"] == [[[5, 0]]]
    assert meta["converged_local"] == {"0": True, "1": True}
    assert meta["n_params"] > 0


def test_the_shared_trace_half_produces_exactly_what_the_harvest_stores(monkeypatch: pytest.MonkeyPatch) -> None:
    """`chain_word_strokes` is the harvest's own first half, not a sibling of it.

    The trace bench's `chain` candidate runs THIS function
    (`docs/proposals/tintenfolger.md` §2.4), so a baseline it measures has to be
    byte-for-byte the pen path the harvest would write into `word_instances` —
    the moment the two are separate implementations, the bench grades a
    candidate nobody ships.
    """
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    opts = HarvestOptions(path="chain", rmse_max=2.5)
    stored = harvest_case(case, opts).word_record

    strokes, meta = harvest_mod.chain_word_strokes(case, result, opts)
    assert strokes == stored["strokes"]
    assert meta["registration"]["baseline_row"] == BASELINE_ROW and meta["xh"] == XH
    assert meta["run_slots"] == stored["measurements"]["run_slots"]
    assert meta["cut_indices"] == stored["measurements"]["cut_indices"]
    assert meta["traced_slots"] == stored["measurements"]["traced_slots"]
    assert meta["n_params"] == stored["measurements"]["n_params"]
    assert meta["seconds"] > 0.0  # wall clock — the one field two runs may differ on
    # …and the grading half reads the solves it returns rather than re-solving:
    # one `fit_word_chain` per run of joined slots, no second pass.
    assert [r.slots for r in meta["runs"]] == [[0, 1]]
    assert all(r.fit is not None for r in meta["runs"])


# ------------------------------------------------- the mark refit (A1, opt-in)


def test_the_mark_refit_is_off_by_default_and_the_chain_path_never_reaches_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """Measure A1 (tintenfolger.md §7.3) is strictly opt-in.

    The stored trace IS the trace bench's `chain` baseline, so the default path
    must not merely produce the same numbers — it must not run the new code at
    all. A refit that raises on sight proves that stronger statement.
    """
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)

    def _must_not_be_called(*args, **kwargs):  # pragma: no cover - the assertion is that it is not
        raise AssertionError("the mark refit ran although HarvestOptions.mark_refit is False")

    monkeypatch.setattr(harvest_mod, "refit_word_marks", _must_not_be_called)

    assert HarvestOptions().mark_refit is False
    strokes, meta = harvest_mod.chain_word_strokes(case, result, HarvestOptions(path="chain", rmse_max=2.5))
    assert meta["mark_refit"] is None
    assert harvest_case(case, HarvestOptions(path="chain", rmse_max=2.5)).word_record["strokes"] == strokes


def test_turning_the_mark_refit_on_leaves_a_word_without_marks_untouched(monkeypatch: pytest.MonkeyPatch) -> None:
    """The wiring end to end: the flag reaches the refit, and a word whose ductus
    has no diacritic at all comes back byte-identical with an empty report."""
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)

    baseline, _ = harvest_mod.chain_word_strokes(case, result, HarvestOptions(path="chain", rmse_max=2.5))
    strokes, meta = harvest_mod.chain_word_strokes(
        case, result, HarvestOptions(path="chain", rmse_max=2.5, mark_refit=True)
    )
    assert strokes == baseline
    assert meta["mark_refit"] == {
        "marks": 0,
        "moved": 0,
        "refused": 0,
        "reasons": {},
        "median_shift_units": None,
        "max_shift_units": None,
        "rows": [],
    }


def test_the_mark_refit_sees_the_whole_word_and_the_specimen_ink(monkeypatch: pytest.MonkeyPatch) -> None:
    """What A1 is handed decides what it can do wrong.

    The body claim has to cover EVERY solved run — a mark of one run must not be
    pulled onto ink another run's letter already accounts for — and the ink it
    reads is the case's own frozen skeleton in the frame the polylines live in.
    """
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    real = harvest_mod.refit_word_marks
    seen: dict = {}

    def _spy(entries_by_run, **kwargs):
        seen.update(kwargs, runs=len(entries_by_run), entries=[len(e) for e in entries_by_run])
        return real(entries_by_run, **kwargs)

    monkeypatch.setattr(harvest_mod, "refit_word_marks", _spy)
    _, meta = harvest_mod.chain_word_strokes(case, result, HarvestOptions(path="chain", mark_refit=True))

    assert seen["runs"] == len(meta["run_slots"]) == 1
    assert seen["entries"][0] == len(meta["runs"][0].fit.stroke_polylines_px)
    assert seen["skeleton"] is case.skel
    assert seen["xh"] == XH
    assert seen["registration"] == REGISTRATION


def test_an_unscorable_case_yields_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    case, result = _synthetic_word([(0.0, 0.0), (0.0, 0.0)])
    case.scorable = False
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    for path in ("slot", "chain"):
        out = harvest_case(case, HarvestOptions(path=path))
        assert out == CaseHarvest({}, [], None, [])


def test_a_failed_composition_yields_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    case, result = _synthetic_word([(0.0, 0.0), (0.0, 0.0)])
    result.report = {"failed": True}
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    assert harvest_case(case, HarvestOptions(path="chain")).occurrences == []
    result.report = {"loss": 0.0}
    result.composed["missing"] = ["a"]
    assert harvest_case(case, HarvestOptions(path="slot")).occurrences == []


# ------------------------------------------------ the slot path, byte for byte

# Captured from `harvest("suetterlin", 1, 3.0)` on the two-letter synthetic case
# below, BEFORE the Stage-B restructure split the per-word loop into
# `harvest_case`. Every stored Laufform row and every stored occurrence came out
# of this path; the restructure is allowed to add a path, never to move it.
GOLDEN_SLOT_PATH = json.loads("""
{"drafts": {"a": {"anchors": [[-0.0076, 0.1467], [0.1741, 0.4759], [0.3637, 0.6722], [0.5368, 0.672],
 [0.7241, 0.4748], [0.9092, 0.1481]], "n_occurrences": 2}},
 "occurrences": [
  {"glyph_key": "a", "glyph": "a", "position": "medial", "variant": 0, "y0": 83, "y1": 104, "x0": 32, "x1": 68,
   "anchors": [[-0.0018, 0.1546], [0.1715, 0.4783], [0.3641, 0.6736], [0.5375, 0.6712], [0.7218, 0.4728],
    [0.9126, 0.1404]], "half_widths": [],
   "measurements": {"specimen_id": "synthetic", "slot": 0, "prev_key": null, "next_key": "a",
    "shift_xh": [-0.0009, 0.0003], "registration_px": [2.0, 0.0], "geo_rmse_px": 0.48, "xh_px": 40.0}},
  {"glyph_key": "a", "glyph": "a", "position": "medial", "variant": 0, "y0": 81, "y1": 102, "x0": 92, "x1": 128,
   "anchors": [[-0.0134, 0.1388], [0.1767, 0.4736], [0.3633, 0.6708], [0.5362, 0.6728], [0.7264, 0.4768],
    [0.9058, 0.1557]], "half_widths": [],
   "measurements": {"specimen_id": "synthetic", "slot": 1, "prev_key": "a", "next_key": null,
    "shift_xh": [0.0008, 0.0008], "registration_px": [-2.0, -2.0], "geo_rmse_px": 0.45, "xh_px": 40.0}}],
 "word_records": [
  {"kind": "word", "specimen_id": "synthetic", "word": "aa", "slots": ["a", "a"],
   "strokes": [[[0.0473, 0.1549], [0.2205, 0.4786], [0.4131, 0.6739], [0.5865, 0.6715], [0.7708, 0.4731],
     [0.9617, 0.1407]],
    [[1.5374, 0.1896], [1.7276, 0.5243], [1.9141, 0.7216], [2.087, 0.7236], [2.2773, 0.5275], [2.4567, 0.2065]]],
   "provenance": "traced",
   "measurements": {"registration_px": {"tx": 30.0, "ty": 0.0, "baseline_row": 110}, "xh_px": 40.0,
    "fitted_slots": [0, 1], "unfitted_slots": [], "geo_rmse_px_by_slot": {"0": 0.48, "1": 0.45}}}]}
""")


def test_slot_path_is_byte_identical_to_the_pre_stage_b_harvest(monkeypatch: pytest.MonkeyPatch) -> None:
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "iter_fixture_word_cases", lambda **kw: iter([case]))
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)

    drafts, occurrences, word_records, diag_rows = harvest_mod.harvest("suetterlin", 1, 3.0)
    assert {"drafts": drafts, "occurrences": occurrences, "word_records": word_records} == GOLDEN_SLOT_PATH
    # the diagnostics are new, and additive: they say nothing the old path did not do
    assert [(r["slot"], r["gate"], r["accepted"]) for r in diag_rows] == [(0, "ok", True), (1, "ok", True)]


def test_harvest_pools_over_cases_in_input_order(monkeypatch: pytest.MonkeyPatch) -> None:
    """The medians must not depend on `--jobs`: `pool.map` yields in input
    order, and the accumulation is the same loop either way."""
    case_a, result_a = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    case_b, result_b = _synthetic_word([(0.02, -0.02)])
    case_b.id = "synthetic-b"
    results = {"synthetic": result_a, "synthetic-b": result_b}
    monkeypatch.setattr(harvest_mod, "iter_fixture_word_cases", lambda **kw: iter([case_a, case_b]))
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: results[c.id])

    drafts, occurrences, word_records, _ = harvest_mod.harvest("suetterlin", 1, 3.0)
    assert drafts["a"]["n_occurrences"] == 3
    assert [o["measurements"]["specimen_id"] for o in occurrences] == ["synthetic", "synthetic", "synthetic-b"]
    assert [w["specimen_id"] for w in word_records] == ["synthetic", "synthetic-b"]


# ------------------------------------------ the loop-aware repair (LF14, opt-in)


def _looped_row() -> dict:
    """A chart row whose single stroke crosses itself once — a counter and a tail."""
    t = np.linspace(0.0, 2.0 * np.pi, 40)
    pts = np.column_stack([0.3 * np.sin(2.0 * t), 0.3 * np.cos(t)])
    return {"anchors": pts.tolist(), "half_widths": [0.05] * len(pts), "trace_meta": {"stroke_starts": [0]}}


def test_the_loop_ranges_are_skipped_entirely_while_the_switch_is_off() -> None:
    """The geometry costs a rendered centerline plus an O(n²) crossing walk, so
    a loop-blind harvest must not pay for it — and must not import an opinion
    about the row either."""
    assert harvest_mod.chart_loop_ranges(_looped_row(), False) == ()


def test_the_loop_ranges_of_a_self_crossing_row_are_found_and_memoised() -> None:
    ranges = harvest_mod.chart_loop_ranges(_looped_row(), True)
    assert ranges, "a figure-eight row closes a loop"
    assert all(0 <= a < b <= 40 for a, b in ranges)
    # Same row, same answer — and the memo is keyed on the ROW, so a different
    # one cannot inherit it (a second fixture root in one process would).
    assert harvest_mod.chart_loop_ranges(_looped_row(), True) == ranges
    straight = {"anchors": [[x, 0.0] for x in np.linspace(0.0, 1.0, 12)], "half_widths": [0.05] * 12}
    assert harvest_mod.chart_loop_ranges(straight, True) == ()


def test_the_harvest_ships_loop_blind_and_the_flag_reaches_the_repair(monkeypatch: pytest.MonkeyPatch) -> None:
    """The switch changes what the harvest MEASURES, so it follows the K-C
    pattern: off by default, and the option is what carries it down."""
    assert HarvestOptions().loop_aware_repair is False
    seen: list[dict] = []

    def spy(anchors, stroke_starts, ranges=None, *, loop_aware=False):
        # The TRACE repair (K-B) calls with `stroke_starts=None` on assembled
        # word strokes; only the OCCURRENCE repair carries anchor ranges, and it
        # is the only one this switch may reach.
        seen.append({"occurrence": stroke_starts is not None, "ranges": ranges, "loop_aware": loop_aware})
        return anchors, []

    case, result = _synthetic_word([(0.06, 0.0)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    monkeypatch.setattr(harvest_mod, "repair_stranded_anchors", spy)
    harvest_case(case, HarvestOptions(path="chain", rmse_max=2.5))
    occurrence = [call for call in seen if call["occurrence"]]
    assert occurrence and all(c["loop_aware"] is False and c["ranges"] == () for c in occurrence)
    assert all(c["loop_aware"] is False and c["ranges"] is None for c in seen if not c["occurrence"])

    seen.clear()
    harvest_case(case, HarvestOptions(path="chain", rmse_max=2.5, loop_aware_repair=True))
    occurrence = [call for call in seen if call["occurrence"]]
    assert occurrence and all(c["loop_aware"] is True for c in occurrence)
    # …and the trace repair stays loop-blind whatever the option says.
    assert all(c["loop_aware"] is False for c in seen if not c["occurrence"])


# ----------------------------------------- the chart seed (LF15, the fixed point)


def _with_rows(case, rows: dict[str, dict]):
    """The same case composing against a candidate running-form map."""
    return replace(case, laufform=rows)


def _row(dx: float) -> dict:
    """A running-form row that moves the composition — the feedback's carrier."""
    return {"anchors": (_letter_anchors() + np.array([dx, 0.0])).tolist()}


def _seed_spy(monkeypatch: pytest.MonkeyPatch, result, *, shift_per_row: float = 0.0):
    """Patch `derive_word` so the composition DEPENDS on the case's rows.

    That dependency is the thing under test: production's `derive_word` composes
    the word from the running forms, so a chain seeded on the composition reads
    the rows the harvest is about to write. Here one row shifts the composed
    placement by `shift_per_row`, and the list of cases it was called with says
    which composition the seed actually used.
    """
    seen: list = []

    def derive(c):
        seen.append(c)
        if not c.laufform or not shift_per_row:
            return result
        shift = shift_per_row * len(c.laufform)
        moved = [
            {**item, "centerline": (np.asarray(item["centerline"], dtype=float) + np.array([shift, 0.0])).tolist()}
            for item in result.composed["items"]
        ]
        return replace(result, composed={**result.composed, "items": moved})

    monkeypatch.setattr(harvest_mod, "derive_word", derive)
    return seen


def test_the_chart_seed_is_the_default_and_leaves_every_other_seed_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    """The default is the chart seed (A38), and `composed`/`grid` never even
    reach the re-derivation — naming one reproduces a pre-`sep06` round."""
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    seen = _seed_spy(monkeypatch, result, shift_per_row=0.5)
    rows = _with_rows(case, {"a": _row(0.2)})

    assert HarvestOptions().chain_seed == harvest_mod.DEFAULT_CHAIN_SEED == "chart"
    for seed in ("composed", "grid"):
        seeded_case, seeded_result = harvest_mod._seed_composition(rows, result, HarvestOptions(chain_seed=seed))
        assert seeded_case is rows and seeded_result is result
    assert seen == []


def test_the_chart_seed_composes_without_the_running_forms(monkeypatch: pytest.MonkeyPatch) -> None:
    """The one thing it changes: the seeding composition sees no rows."""
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    seen = _seed_spy(monkeypatch, result, shift_per_row=0.5)
    rows = _with_rows(case, {"a": _row(0.2)})

    seeded_case, seeded_result = harvest_mod._seed_composition(rows, result, HarvestOptions(chain_seed="chart"))
    assert [c.laufform for c in seen] == [{}]
    assert seeded_case.laufform == {} and seeded_case.templates is rows.templates
    assert seeded_result.composed["items"] == result.composed["items"]


def test_a_root_without_running_forms_is_untouched_by_the_chart_seed(monkeypatch: pytest.MonkeyPatch) -> None:
    """No rows, no loop — the switch must then be a literal no-op, not a re-derive."""
    case, result = _synthetic_word([(0.06, 0.0)])
    seen = _seed_spy(monkeypatch, result, shift_per_row=0.5)
    seeded_case, seeded_result = harvest_mod._seed_composition(case, result, HarvestOptions(chain_seed="chart"))
    assert seeded_case is case and seeded_result is result and seen == []


def test_two_harvest_iterations_converge_under_the_chart_seed(monkeypatch: pytest.MonkeyPatch) -> None:
    """The fixed point, as two iterations of the real chain half.

    §14 „Laufform LF15": with the composed seed the solve STARTS on a
    composition built from the rows the harvest is about to replace — the two
    seeded compositions below differ by half an x-height. Under the chart seed
    they are one composition, so two iterations on two different maps give one
    pen path: „converged in one step", and there is no step 2 to run.

    What this cannot pin is the other half — that a moved seed also moves the
    SOLVED path. On this two-letter synthetic the ink is a strong enough
    attractor to pull both starts into the same basin; on the plates it is not
    (0.0025-0.0283 xh per row, LF14). That difference is measured in the
    journal, not asserted here.
    """
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    _seed_spy(monkeypatch, result, shift_per_row=0.5)
    first = _with_rows(case, {"a": _row(0.2)})
    second = _with_rows(case, {"a": _row(-0.2), "b": _row(0.1)})
    opts_composed = HarvestOptions(path="chain", rmse_max=2.5, chain_seed="composed")
    opts_chart = HarvestOptions(path="chain", rmse_max=2.5, chain_seed="chart")

    # What `harvest_case` hands the chain today: one composition per row map.
    assert harvest_mod.derive_word(first).composed["items"] != harvest_mod.derive_word(second).composed["items"]
    seeded = [harvest_mod._seed_composition(rows, result, opts_chart)[1] for rows in (first, second)]
    assert seeded[0].composed["items"] == seeded[1].composed["items"]

    chart_first, _ = harvest_mod.chain_word_strokes(first, result, opts_chart)
    chart_second, _ = harvest_mod.chain_word_strokes(second, result, opts_chart)
    assert chart_first == chart_second
    # …and it is the chart-only harvest itself, so the iteration has no step 2.
    assert chart_first == harvest_mod.chain_word_strokes(case, result, opts_composed)[0]


def test_a_named_seed_on_the_slot_path_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """The guard the sentinel default exists for.

    The slot path ignores the seed, so NAMING one there is a user error worth
    a message — and it stays one now that the default is no longer the string
    a caller would have typed. The refusal has to fire on `composed` too:
    since A38 that is a deliberate choice and not what the tool would do.
    """
    for seed in ("chart", "composed", "grid"):
        monkeypatch.setattr("sys.argv", ["harvest", "--path", "slot", "--chain-seed", seed])
        with pytest.raises(SystemExit) as exc:
            harvest_mod.main()
        assert "only applies to --path chain" in str(exc.value)


def test_apply_still_refuses_an_overlaid_run(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """`--apply` writes the DEFAULT harvest — a candidate map is a measurement.

    Reached before any fixture root is read, which is why it can be tested
    without one: the guards run between `parse_args` and `announce_roots`.
    """
    card = tmp_path / "karte.json"
    card.write_text("{}", encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["harvest", "--apply", "--laufform", str(card)])
    with pytest.raises(SystemExit) as exc:
        harvest_mod.main()
    assert "--apply writes the DEFAULT harvest only" in str(exc.value)


# ------------------------------------------------- which follower lays the trace
#
# A45 (2026-09-12) made the Tintenpfad the default follower of the stored word
# trace. These four pin what that switch may and may not do: the chain stand
# stays byte-identical, the Tintenpfad stand replaces the STROKES and nothing
# else, a decode that fails falls back instead of losing the word, and an
# `--apply` run has to name its follower rather than inherit a moved default.


def _chain_harvest(monkeypatch: pytest.MonkeyPatch, **opts) -> CaseHarvest:
    case, result = _synthetic_word([(0.0, 0.0)] * 3)
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    monkeypatch.setattr(harvest_mod, "fit_word_chain", lambda c, run, **kw: _fake_chain_fit(case))
    return harvest_case(case, HarvestOptions(path="chain", rmse_max=2.2, **opts))


def _fake_follow(strokes: list, *, status: str = "ok", spans=((0, 0, 3),)) -> object:
    def follow_case(case, weights):  # noqa: ANN001, ANN202 — the follower's own signature
        if status != "ok":
            return {"status": status, "detail": "nothing decoded", "strokes": [], "meta": {}}
        return {
            "status": "ok",
            "detail": "",
            "strokes": strokes,
            "registration_px": {"tx": 1.0, "ty": 2.0, "baseline_row": 3},
            "xh_px": 40.0,
            "meta": {
                "fit_path": "tintenpfad",
                "letter_spans": [list(map(list, spans))],
                "tintenpfad": {
                    "runs": 1,
                    "paper_lifts": 0,
                    "jumps": 2,
                    "hairpins": 0,
                    "ink_unvisited_share": 0.04,
                    "decode_cost": 12.5,
                },
            },
        }

    return follow_case


def test_the_chain_follower_leaves_the_stored_trace_exactly_as_it_was(monkeypatch: pytest.MonkeyPatch) -> None:
    """`--follower chain` is the pre-A45 harvest, byte for byte.

    The switch is asserted from the outside: a chain-stand record carries no
    trace of the Tintenpfad at all — not the follower name, not the spans —
    and its strokes are literally what `chain_word_strokes` emitted.
    """
    monkeypatch.setattr("tools.pairlab.tintenpfad.follow_case", _fake_follow([[[0.0, 0.0], [1.0, 1.0]]]))
    out = _chain_harvest(monkeypatch, follower="chain")
    record = out.word_record
    assert record is not None
    assert "follower" not in record["measurements"] and "letter_spans" not in record["measurements"]
    assert record["measurements"]["fit_path"] == "chain"
    case, result = _synthetic_word([(0.0, 0.0)] * 3)
    monkeypatch.setattr(harvest_mod, "fit_word_chain", lambda c, run, **kw: _fake_chain_fit(case))
    expected, meta = harvest_mod.chain_word_strokes(case, result, HarvestOptions(path="chain", follower="chain"))
    assert record["strokes"] == expected
    assert record["measurements"]["registration_px"]["baseline_row"] == int(meta["registration"]["baseline_row"])


def test_the_tintenpfad_follower_replaces_the_strokes_and_nothing_else(monkeypatch: pytest.MonkeyPatch) -> None:
    """The adopted default: the STROKES are the Tintenpfad's, the occurrences,
    the gates and the per-slot verdicts are still the fit's. The letter spans of
    the decode travel with the record — they are what a later harvest would cut
    the occurrences on, once the author decides that question (§7.11)."""
    path = [[[0.0, 0.0], [1.0, 0.5], [2.0, 0.0]]]
    monkeypatch.setattr("tools.pairlab.tintenpfad.follow_case", _fake_follow(path))
    chain_only = _chain_harvest(monkeypatch, follower="chain")
    out = _chain_harvest(monkeypatch, follower="tintenpfad")
    record = out.word_record
    assert record is not None
    assert record["strokes"] == path
    assert record["measurements"]["follower"] == "tintenpfad"
    # The record says who laid its strokes in BOTH fields: a consumer that
    # reads `fit_path` alone (the tracebench candidate, the word fixtures)
    # must not read the decoder's path as a chain fit.
    assert record["measurements"]["fit_path"] == "tintenpfad"
    assert record["measurements"]["letter_spans"] == [[[0, 0, 3]]]
    assert record["measurements"]["registration_px"] == {"tx": 1.0, "ty": 2.0, "baseline_row": 3}
    # Only the counters an inspection view needs — never the whole diagnostic block.
    assert record["measurements"]["tintenpfad"] == {
        "runs": 1,
        "paper_lifts": 0,
        "jumps": 2,
        "hairpins": 0,
        "ink_unvisited_share": 0.04,
    }
    # What the harvest MEASURES is untouched: same occurrences, same gates.
    # `fit_path` is deliberately NOT in this list — it belongs to the strokes,
    # and the strokes moved.
    assert out.occurrences == chain_only.occurrences
    assert all(o["measurements"]["fit_path"] == "chain" for o in out.occurrences)
    assert [r["gate"] for r in out.diag_rows] == [r["gate"] for r in chain_only.diag_rows]
    for key in ("fitted_slots", "unfitted_slots", "traced_slots", "gates"):
        assert record["measurements"][key] == chain_only.word_record["measurements"][key]


def test_a_word_the_tintenpfad_cannot_decode_falls_back_to_the_fit(monkeypatch: pytest.MonkeyPatch) -> None:
    """A per-word verdict, never a lost word: the record is then the chain's,
    down to the byte, and says nothing about a follower that laid nothing."""
    monkeypatch.setattr("tools.pairlab.tintenpfad.follow_case", _fake_follow([], status="skipped"))
    fallen_back = _chain_harvest(monkeypatch, follower="tintenpfad")
    chain_only = _chain_harvest(monkeypatch, follower="chain")
    assert fallen_back.word_record == chain_only.word_record


def test_the_follower_switch_replaces_a_trace_and_never_creates_one(monkeypatch: pytest.MonkeyPatch) -> None:
    """The other half of the same invariant: where the FIT laid no pen path
    there is no word record, whichever follower is asked for. Otherwise a
    moved default would start storing rows for words the fit gave up on."""
    monkeypatch.setattr("tools.pairlab.tintenpfad.follow_case", _fake_follow([[[0.0, 0.0], [1.0, 1.0]]]))
    monkeypatch.setattr(harvest_mod, "chain_word_strokes", lambda case, result, opts: ([], _empty_chain_meta()))
    assert _chain_harvest(monkeypatch, follower="tintenpfad").word_record is None
    assert _chain_harvest(monkeypatch, follower="chain").word_record is None


def _slot_harvest(monkeypatch: pytest.MonkeyPatch, **opts) -> CaseHarvest:
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    return harvest_case(case, HarvestOptions(path="slot", rmse_max=3.0, **opts))


def test_the_slot_path_takes_the_follower_switch_too(monkeypatch: pytest.MonkeyPatch) -> None:
    """The slot path is the one `--apply` writes from, so its branch of the
    switch is the one production meets — and it obeys the same rule: the
    STROKES become the Tintenpfad's, the occurrences and the gates do not move,
    and a decode that fails leaves the slot fit's record untouched."""
    path = [[[0.0, 0.0], [1.0, 0.5], [2.0, 0.0]]]
    monkeypatch.setattr("tools.pairlab.tintenpfad.follow_case", _fake_follow(path))
    slot_only = _slot_harvest(monkeypatch, follower="chain")
    swapped = _slot_harvest(monkeypatch, follower="tintenpfad")

    assert slot_only.word_record["strokes"] != path
    assert "follower" not in slot_only.word_record["measurements"]
    assert "fit_path" not in slot_only.word_record["measurements"]
    assert swapped.word_record["strokes"] == path
    assert swapped.word_record["measurements"]["follower"] == "tintenpfad"
    assert swapped.word_record["measurements"]["fit_path"] == "tintenpfad"
    assert swapped.word_record["measurements"]["letter_spans"] == [[[0, 0, 3]]]
    # What the harvest MEASURES is identical on both sides of the switch.
    assert swapped.occurrences == slot_only.occurrences
    assert swapped.fits_by_key.keys() == slot_only.fits_by_key.keys()
    assert [r["gate"] for r in swapped.diag_rows] == [r["gate"] for r in slot_only.diag_rows]
    for key in ("fitted_slots", "unfitted_slots", "geo_rmse_px_by_slot"):
        assert swapped.word_record["measurements"][key] == slot_only.word_record["measurements"][key]

    monkeypatch.setattr("tools.pairlab.tintenpfad.follow_case", _fake_follow([], status="failed"))
    assert _slot_harvest(monkeypatch, follower="tintenpfad").word_record == slot_only.word_record


def test_an_unknown_follower_is_refused_by_name() -> None:
    """Not inferred: a typo would otherwise read as "not tintenpfad" and harvest
    the chain's trace under a name nobody asked for."""
    with pytest.raises(SystemExit, match="--follower must be one of"):
        harvest_mod.harvest("suetterlin", 1, 2.2, follower="tintenfpad")


def _empty_chain_meta() -> dict:
    """`chain_word_strokes`' meta for a word whose runs all failed."""
    return {
        "runs": [],
        "grids": {},
        "registration": REGISTRATION,
        "xh": XH,
        "traced_slots": [],
        "run_slots": [],
        "cut_indices": [],
        "n_params": 0,
        "seconds": 0.0,
        "mark_refit": None,
    }


def test_an_apply_run_has_to_name_its_follower(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """The default FLIPPED with A45 and `--apply` writes the stored traces, so
    a routine re-harvest may not carry a changed trace into production because
    a default moved under it.

    The named side is checked against the overlay guard, which sits one line
    ABOVE this one: naming a follower lets the run reach that refusal instead of
    this one — and the test stops there rather than starting a real harvest.
    """
    monkeypatch.setattr("sys.argv", ["harvest", "--apply"])
    with pytest.raises(SystemExit) as exc:
        harvest_mod.main()
    assert "name --follower explicitly" in str(exc.value)
    card = tmp_path / "karte.json"
    card.write_text("{}", encoding="utf-8")
    for follower in harvest_mod.FOLLOWER_CHOICES:
        monkeypatch.setattr("sys.argv", ["harvest", "--apply", "--follower", follower, "--laufform", str(card)])
        with pytest.raises(SystemExit) as exc:
            harvest_mod.main()
        assert "--apply writes the DEFAULT harvest only" in str(exc.value)


# ------------------------------- the occurrence source (A48, opt-in measurement)
#
# The correspondence itself is pinned on synthetic geometry in
# `tests/test_saatkorrespondenz.py`. What these tests ask is the other half:
# does the HARVEST use it where it says it does, reject where it cannot, and
# stay exactly itself when the switch is at its default.


def _decoded(case, *, gap_slot: int | None = None, dx: float = 0.11) -> dict[int, dict]:
    """A stand-in for `tintenpfad_occurrence_anchors`: every slot covered and
    displaced by `dx`, except `gap_slot`, which comes back short of anchors."""
    anchors = np.asarray(case.templates["a"]["anchors"], dtype=float)
    out: dict[int, dict] = {}
    for i in range(len(case.slots)):
        moved = anchors + np.array([i * ADVANCE + dx, 0.0])
        entry: dict = {"covered": len(anchors), "total": len(anchors), "slice_resid": 3.5e-15}
        if i == gap_slot:
            entry["covered"] = len(anchors) - 2
        else:
            entry["anchors"] = moved
            entry["px"] = _to_px(moved)
        out[i] = entry
    return out


@pytest.mark.parametrize("path", ["slot", "chain"])
def test_the_default_occurrence_source_never_asks_the_decoder(monkeypatch: pytest.MonkeyPatch, path: str) -> None:
    """`--occurrences fit` is the delivered stand: the Tintenpfad is not even
    consulted, so the arm cannot move a number of it by existing."""
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)

    def refuse(*_args, **_kwargs):
        raise AssertionError("the fit path must not call the correspondence")

    monkeypatch.setattr(harvest_mod, "tintenpfad_occurrence_anchors", refuse)
    out = harvest_case(case, HarvestOptions(path=path, rmse_max=3.0))
    assert len(out.occurrences) == 2
    assert all(o["measurements"].get("fit_path") in (None, "chain") for o in out.occurrences)
    assert all("corr_covered" not in r for r in out.diag_rows)


@pytest.mark.parametrize("path", ["slot", "chain"])
def test_the_switch_takes_the_anchors_from_the_correspondence(monkeypatch: pytest.MonkeyPatch, path: str) -> None:
    """With the switch on, the stored anchors are the DECODED ones — centred the
    same way, labelled `tintenpfad`, never repaired — and the diagnostics carry
    the coverage of the accepted row, not only of the rejected ones."""
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    decoded = _decoded(case)
    monkeypatch.setattr(harvest_mod, "tintenpfad_occurrence_anchors", lambda *a, **k: decoded)
    out = harvest_case(case, HarvestOptions(path=path, rmse_max=3.0, occurrences="tintenpfad"))

    assert len(out.occurrences) == 2
    anchors = np.asarray(case.templates["a"]["anchors"], dtype=float)
    for slot_index, occ in enumerate(out.occurrences):
        source = decoded[slot_index]["anchors"]
        want = source - np.median(source - anchors, axis=0)
        assert np.abs(np.asarray(occ["anchors"], dtype=float) - want).max() < 1e-4
        assert occ["measurements"]["fit_path"] == "tintenpfad"
        assert occ["measurements"]["corr_slice_resid"] == pytest.approx(3.5e-15)
        assert "repaired_anchors" not in occ["measurements"]
    assert [r["gate"] for r in out.diag_rows] == ["ok", "ok"]
    assert all(r["corr_covered"] == r["corr_total"] for r in out.diag_rows)


@pytest.mark.parametrize("path", ["slot", "chain"])
def test_an_uncovered_anchor_rejects_the_slot_under_its_own_name(monkeypatch: pytest.MonkeyPatch, path: str) -> None:
    """A row the correspondence cannot cover COMPLETELY is no occurrence — and
    the rejection carries its own gate plus the counts that say how wide the
    gap was, so two missing anchors never read like twenty."""
    case, result = _synthetic_word([(0.06, 0.0), (-0.04, 0.03)])
    monkeypatch.setattr(harvest_mod, "derive_word", lambda c: result)
    decoded = _decoded(case, gap_slot=0)
    monkeypatch.setattr(harvest_mod, "tintenpfad_occurrence_anchors", lambda *a, **k: decoded)
    out = harvest_case(case, HarvestOptions(path=path, rmse_max=3.0, occurrences="tintenpfad"))

    assert [r["gate"] for r in out.diag_rows] == ["tintenpfad_gap", "ok"]
    gap = out.diag_rows[0]
    assert gap["accepted"] is False
    assert (gap["corr_covered"], gap["corr_total"]) == (len(case.templates["a"]["anchors"]) - 2, 6)
    assert gap["corr_slice_resid"] == pytest.approx(3.5e-15)
    # the letter's own FIT was fine: the rejection is about the correspondence
    assert gap["geo_rmse_px"] <= 3.0
    assert [o["measurements"]["slot"] for o in out.occurrences] == [1]
    assert list(out.fits_by_key) == ["a"] and len(out.fits_by_key["a"]) == 1


def test_apply_refuses_the_measured_occurrence_source(monkeypatch: pytest.MonkeyPatch) -> None:
    """A48 is a measured ARM, so `--apply` must not write its anchors.

    The third of the writing guards, beside the seeded/overlaid run and the
    named follower: these anchors have never been judged, and `--apply` would
    put them into every flowing render.

    No `--follower` is named anywhere here on purpose. The A48 guard sits one
    line ABOVE the follower one, so the arm trips it while the DEFAULT source
    falls through to the follower refusal — which both keeps the default's
    check honest (it is the SOURCE being refused, not `--apply` as such) and
    stops every case at a guard instead of starting a real harvest.
    """
    for source in harvest_mod.OCCURRENCE_CHOICES:
        monkeypatch.setattr("sys.argv", ["harvest", "--apply", "--occurrences", source])
        with pytest.raises(SystemExit) as exc:
            harvest_mod.main()
        if source == harvest_mod.DEFAULT_OCCURRENCES:
            assert "name --follower explicitly" in str(exc.value)
        else:
            assert f"--occurrences {source} is a measurement arm (A48)" in str(exc.value)
            assert "it is not writable" in str(exc.value)


def test_a_batch_no_request_could_carry_stops_the_apply_before_its_first_write(monkeypatch):
    """`--apply` writes the drafts, then each replace-batch in one request; a
    batch above the platform's cap would be refused only after the drafts
    landed. The batches are built and measured first."""
    import api.body_limit as body_limit  # noqa: PLC0415

    small = harvest_mod.batch_body([{"glyph_key": "a"}], "h", "H")
    assert json.loads(small)["replace"] is True
    monkeypatch.setattr(body_limit, "PLATFORM_MAX_BODY_BYTES", len(small))
    harvest_mod.refuse_oversized_batches({"instances": small})
    with pytest.raises(SystemExit, match="nothing written: word-instances"):
        harvest_mod.refuse_oversized_batches({"instances": small, "word-instances": small + b" "})


def test_every_write_names_itself(monkeypatch: pytest.MonkeyPatch) -> None:
    """The edge refuses urllib's default agent before the API sees the call."""
    agents: list[str | None] = []

    def _urlopen(request: urllib.request.Request, **_: object):
        agents.append(request.get_header("User-agent"))
        return nullcontext(SimpleNamespace(status=200, read=lambda: b"{}"))

    monkeypatch.setattr(urllib.request, "urlopen", _urlopen)
    harvest_mod.apply_batch("instances", b"{}", "https://api.example", "source", "token")
    harvest_mod.apply_drafts({"a": {}}, "https://api.example", "source", "token")
    assert agents == [harvest_mod.USER_AGENT] * 2
