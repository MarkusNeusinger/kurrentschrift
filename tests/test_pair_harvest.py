"""The pair harvest importer (redesign R3 Erstbefüllung): geometry construction.

Pure-math coverage — the fixture-driven dissection itself needs the gitignored
wordbench fixtures and stays a local tool; what CI pins is the PairGeometry
construction (splice, clipping, baseline-lock correction, downsampling), that
a harvested entry passes the admin API's schema validation, which measurements
an occurrence row carries, and what a run writes.
"""

import json
import urllib.request
from contextlib import nullcontext
from types import SimpleNamespace

import numpy as np
import pytest

from api.schemas import GlyphPairIn, PairInstanceItem
from core.shaping import GlyphSlot
from tools.pairlab import harvest
from tools.pairlab.analyze import _coupling_heights, _to_px
from tools.pairlab.harvest import (
    COUPLING_KEYS,
    MAX_CONNECTOR_POINTS,
    connector_points,
    harvest_geometry,
    occurrences_body,
)
from tools.wordbench.run import _slot_overrides


def test_touching_letters_yield_direct_segment() -> None:
    pts = connector_points((0.5, 1.0), (1.5, 0.6), np.zeros((0, 2)))
    assert pts == [[0.0, 0.0], [1.0, -0.4]]


def test_real_stroke_is_spliced_and_clipped() -> None:
    real = np.array([[0.4, 1.0], [0.75, 0.8], [1.0, 0.7], [1.6, 0.6]])  # first/last outside
    pts = connector_points((0.5, 1.0), (1.5, 0.6), real)
    assert pts[0] == [0.0, 0.0]
    assert pts[-1] == [1.0, -0.4]
    # Only the strictly-between real points survive (plus the two endpoints).
    assert len(pts) == 4


def test_end_dy_correction_is_spread_by_progress() -> None:
    real = np.array([[1.0, 0.8]])
    pts = connector_points((0.5, 1.0), (1.5, 0.6), real, end_dy=0.2)
    assert pts[0] == [0.0, 0.0]  # start never moves
    assert pts[-1][1] == -0.2  # -0.4 specimen delta + 0.2 baseline-lock correction
    # The midpoint (x-progress 0.5) picks up half the correction; smoothing has
    # already averaged the raw y before the shear applies.
    mid = pts[1]
    assert abs(mid[0] - 0.5) < 1e-6
    assert abs(mid[1] - (-0.2 + 0.1)) < 0.06


def test_long_strokes_downsample_with_endpoints_kept() -> None:
    xs = np.linspace(0.51, 1.49, 400)
    real = np.column_stack([xs, np.full_like(xs, 0.8)])
    pts = connector_points((0.5, 1.0), (1.5, 0.6), real)
    assert len(pts) == MAX_CONNECTOR_POINTS
    assert pts[0] == [0.0, 0.0]
    assert pts[-1] == [1.0, -0.4]


def test_harvested_entry_passes_api_schema() -> None:
    geometry = {
        "offset": [0.42, -0.03],
        "connector": connector_points((0.5, 1.0), (0.92, 0.97), np.array([[0.7, 0.9]])),
    }
    validated = GlyphPairIn(geometry=geometry, provenance="harvested", specimen_id="Bi")
    assert validated.approved is False


# ------------------------------------------- coupling measurements (issue #274)


def _trace(exit_y: float, entry_y: float, *, converged: bool) -> SimpleNamespace:
    return SimpleNamespace(
        exit_xy=(1.0, exit_y),
        exit_deg=10.0,
        entry_xy=(0.0, entry_y),
        entry_deg=20.0,
        tail_stub_delta=0.0,
        head_stub_delta=0.0,
        converged=converged,
    )


def _dissection(**overrides) -> SimpleNamespace:
    """A stand-in for `JoinDissection` with the fields the harvest reads, xh 20 px
    and the baseline on row 40 — the real thing needs the gitignored fixtures."""
    letter = {"ddx_px": 0.0, "ddy_px": 0.0, "at_bound": False, "resid_after": 0.05}
    skel = np.zeros((60, 80), dtype=bool)
    skel[30, 20:50] = True
    fields = {
        "case": SimpleNamespace(id="wenn", kind="word", skel=skel),
        "result": SimpleNamespace(xh_px=20.0, registration={"tx": 0.0, "ty": 2.0}, baseline_row=40.0),
        "slot_a": 1,
        "a": SimpleNamespace(base="n", **letter),
        "b": SimpleNamespace(base="e", **letter),
        "exit_px": (20.0, 30.0),
        "entry_px": (50.0, 30.0),
        "exit_deg": 0.0,
        "entry_deg": 0.0,
        "gen_chamfer": 0.1,
        "real_px": np.array([[25.0, 30.0], [35.0, 30.0], [45.0, 30.0]]),
        "real_exit_deg": 0.0,
        "real_entry_deg": 0.0,
        "real_depart_y": 0.6,
        "real_arrive_y": 0.7,
        "tail_adapt": 0.0,
        "head_adapt": 0.3,
        "a_trace": _trace(0.5, 0.1, converged=True),
        "b_trace": _trace(0.2, 0.8, converged=False),
    }
    return SimpleNamespace(**{**fields, **overrides})


def test_coupling_heights_read_both_ends_in_the_registered_frame() -> None:
    """A stroke that leaves A at 0.20 and climbs to B at 0.62, drawn into the
    crop by the metric's own mapping: both heights must come back, in that
    order, with the word's vertical registration undone."""
    stroke = _to_px([[0.0, 0.2], [0.3, 0.35], [0.6, 0.62]], xh=20.0, tx=3.0, ty=2.5, baseline_row=40.0)
    assert _coupling_heights(stroke, xh=20.0, ty=2.5, baseline_row=40.0) == pytest.approx((0.2, 0.62))


def test_touching_letters_have_no_coupling_height() -> None:
    assert _coupling_heights(np.zeros((0, 2)), xh=20.0, ty=2.5, baseline_row=40.0) == (None, None)


def test_an_occurrence_row_carries_the_coupling_measurements() -> None:
    """All six under their `summary_row` names, a measured 0 included, with the
    two convergence flags that say which `target_*` height to trust."""
    qc = harvest_geometry(_dissection())["qc"]
    assert {key: qc[key] for key in COUPLING_KEYS} == {
        "tail_adapt": 0.0,
        "head_adapt": 0.3,
        "real_depart_y": 0.6,
        "real_arrive_y": 0.7,
        "target_exit_y": 0.5,  # A's trace end …
        "target_entry_y": 0.8,  # … and B's trace start, not the other two ends
    }
    assert (qc["a_trace_converged"], qc["b_trace_converged"], qc["trace_converged"]) == (True, False, False)


def test_unmeasured_coupling_heights_are_left_out_not_nulled() -> None:
    touching = _dissection(real_px=np.zeros((0, 2)), real_depart_y=None, real_arrive_y=None, b_trace=None)
    qc = harvest_geometry(touching)["qc"]
    assert not {"real_depart_y", "real_arrive_y", "target_entry_y"} & qc.keys()
    assert qc["target_exit_y"] == 0.5 and qc["tail_adapt"] == 0.0


def _occurrence() -> dict:
    return {**harvest_geometry(_dissection()), "left_key": "n", "right_key": "e"}


def test_occurrence_batch_hands_the_measurements_to_the_api() -> None:
    body = json.loads(occurrences_body([_occurrence()], "hand", "Hand", replace=False))
    item = PairInstanceItem(**body["items"][0])
    assert set(COUPLING_KEYS) <= item.measurements.keys()
    assert item.specimen_id == "wenn" and item.slot == 1


# --------------------------------------------------------- what a run writes


def _run_main(monkeypatch: pytest.MonkeyPatch, tmp_path, *flags: str) -> list[str]:
    """`main` over one synthetic occurrence, with both writers replaced by a log
    and the gitignored fixture roots, which CI does not have, never looked up."""
    written: list[str] = []
    occurrence = _occurrence()
    monkeypatch.setattr(harvest, "_root_for", lambda *_: tmp_path)
    monkeypatch.setattr(harvest, "announce_roots", lambda *_: None)
    monkeypatch.setattr(harvest, "_load_dotenv", lambda: None)
    monkeypatch.setattr(harvest, "harvest_all", lambda *_: ({("n", "e"): occurrence}, [occurrence]))
    monkeypatch.setattr(harvest, "apply_drafts", lambda *_: written.append("glyph_pairs"))
    monkeypatch.setattr(harvest, "apply_occurrences", lambda *_: written.append("pair_instances"))
    monkeypatch.setenv("ADMIN_TOKEN", "test")
    monkeypatch.setattr("sys.argv", ["harvest", "--out", str(tmp_path / "out.json"), *flags])
    harvest.main()
    return written


def test_no_drafts_writes_the_occurrences_and_nothing_else(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    """A draft is an upsert that takes a stored override's approval away, so a
    statistics refresh needs a way to leave `glyph_pairs` alone."""
    flags = ("--apply", "--store-occurrences")
    assert _run_main(monkeypatch, tmp_path, *flags) == ["glyph_pairs", "pair_instances"]
    assert _run_main(monkeypatch, tmp_path, *flags, "--no-drafts") == ["pair_instances"]


@pytest.mark.parametrize("flags", [("--no-drafts",), ("--no-drafts", "--store-occurrences", "--approve", "n:e")])
def test_no_drafts_refuses_a_contradictory_run(monkeypatch: pytest.MonkeyPatch, tmp_path, flags) -> None:
    with pytest.raises(SystemExit) as stop:
        _run_main(monkeypatch, tmp_path, "--apply", *flags)
    assert stop.value.code == 2


def test_every_write_names_itself(monkeypatch: pytest.MonkeyPatch) -> None:
    """The edge refuses urllib's default agent before the API sees the call."""
    agents: list[str | None] = []

    def _urlopen(request: urllib.request.Request, **_: object):
        agents.append(request.get_header("User-agent"))
        return nullcontext(SimpleNamespace(status=200, read=lambda: b"{}"))

    monkeypatch.setattr(urllib.request, "urlopen", _urlopen)
    harvest.apply_occurrences(b"{}", "https://api.example", "source", "token")
    harvest.apply_drafts({("n", "e"): _occurrence()}, "https://api.example", "source", "token", set())
    assert agents == [harvest.USER_AGENT] * 2


# ------------------------------------------------------------- slot overrides


def _slot(key: str, position: str | None) -> GlyphSlot:
    return GlyphSlot(key=key, text=key[0], position=position, ligature=False, space=False)


def test_slot_overrides_map_bases_onto_raw_slot_keys() -> None:
    # Frozen pre-R2 fixture slots carry position suffixes; the harvest file is
    # keyed by bare registry bases — the mapping must reunite them per word.
    slots = [_slot("B-initial", "initial"), _slot("i-final", "final")]
    geometry = {"offset": [0.4, 0.0], "connector": [[0.0, 0.0], [0.4, 0.0]]}
    mapped = _slot_overrides(slots, {("B", "i"): geometry})
    assert mapped == {("B-initial", "i-final"): geometry}
    # Bare post-R2 slots map through unchanged.
    slots = [_slot("B", None), _slot("i", None)]
    assert _slot_overrides(slots, {("B", "i"): geometry}) == {("B", "i"): geometry}
    # No override for the pair -> empty mapping.
    assert _slot_overrides(slots, {("D", "u"): geometry}) == {}
