"""The readings of a hand-drawn Bahn (`tools.eigenhand.measure`, V21).

Three things are pinned here. The drawing's reading of the two decode counts —
which strands a Bahn travels, and which of its lifts the composition does not
sanction — on synthetic strands where the right answer is known. That the
strands are the FOLLOWER's own, built by the same code on the same ink-evidence
case, so a measured drawing and a followed Bahn are held against one ink. And
that a measurement counts as whole exactly where the traffic light can grade
it. The wiring into `pfad --messen` is tested beside the other modes, in
`tests/test_eigenhand_pfad.py::TestMessen`.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image, ImageDraw

from core.eigenhand import tintentreue
from core.eigenhand.pfad import AUTHORED, FIELD_PATH, PFAD_FORMAT
from tools.eigenhand import measure
from tools.wordlab.cases import WordCase


def _strand(points: list[list[float]]) -> SimpleNamespace:
    """A strand as far as the readings look at one: its points and its length."""
    pts = np.asarray(points, dtype=float)
    return SimpleNamespace(points=pts, length=float(np.hypot(*np.diff(pts, axis=0).T).sum()))


def _golden_word(text: str) -> tuple[WordCase, dict]:
    """A word box written in the composer's own hand, and the payloads it was composed from.

    The ink is the golden parity fixture's composition drawn with a round pen,
    so it needs no plate, no fixture root and no scan — plus one faint smear
    above the word, the kind of foreign ink the evidence case exists to drop.
    """
    from core.compose import compose_word
    from core.extract import binarize_adaptive, skeleton_and_width
    from core.shaping import shape_text
    from core.word_metric import despeckle

    golden = json.load(gzip.open(Path(__file__).parent / "fixtures" / "compose_golden.json.gz"))["words"]
    payloads = next(word["payloads"] for word in golden if word["text"] == text)
    slots = shape_text(text)
    items = compose_word(slots, payloads, provenance=True)["items"]
    lines = [np.asarray(item["centerline"], dtype=float) for item in items if len(item.get("centerline") or []) >= 2]
    xh, margin, baseline, oversample, radius = 48, 40, 144, 4, 3
    x0 = min(line[:, 0].min() for line in lines)
    width = int((max(line[:, 0].max() for line in lines) - x0) * xh) + 2 * margin
    height = 5 * xh
    page = Image.new("L", (width * oversample, height * oversample), 255)
    pen = ImageDraw.Draw(page)
    for line in lines:
        points = [(((x - x0) * xh + margin) * oversample, (baseline - y * xh) * oversample) for x, y in line]
        pen.line(points, fill=25, width=2 * radius * oversample, joint="curve")
        for x, y in points:
            r = radius * oversample
            pen.ellipse((x - r, y - r, x + r, y + r), fill=25)
    crop = np.asarray(page.resize((width, height), Image.Resampling.LANCZOS), dtype=float) / 255.0
    crop[20:26, 60:120] = 0.85
    mask = despeckle(binarize_adaptive(crop))
    skel, width_map = skeleton_and_width(mask)
    case = WordCase(
        id=text,
        word=text,
        kind="word",
        slots=slots,
        templates={key: {} for key in payloads},
        style_ratio=[1, 1, 1],
        width_resolver="constant",
        nib_units=0.07,
        rect=[0, 0, width, height],
        baseline_y=baseline,
        midband_y=baseline - xh,
        crop=crop,
        skel=skel,
        width_map=width_map,
        mask=mask,
    )
    return case, payloads


# Two parallel strokes 40 px apart, each 100 px long — at xh = 40 px the
# tolerance is 4 px, so neither can be travelled by riding the other.
LEFT = _strand([[10.0, float(y)] for y in range(0, 101)])
RIGHT = _strand([[50.0, float(y)] for y in range(0, 101)])


class TestDensify:
    def test_no_step_is_longer_than_asked_and_the_vertices_stay(self):
        dense = measure.densify([[0.0, 0.0], [10.0, 0.0], [10.0, 3.0]], step_px=0.5)
        assert np.hypot(*np.diff(dense, axis=0).T).max() <= 0.5 + 1e-9
        for vertex in ([0.0, 0.0], [10.0, 0.0], [10.0, 3.0]):
            assert np.hypot(*(dense - vertex).T).min() < 1e-9

    def test_a_single_point_comes_back_as_it_went_in(self):
        assert measure.densify([[3.0, 4.0]]).tolist() == [[3.0, 4.0]]


class TestUnvisitedShare:
    def test_a_bahn_along_one_of_two_equal_strokes_leaves_half_the_ink(self):
        drawn = [np.array([[11.0, 0.0], [11.0, 100.0]])]  # a pixel beside the skeleton, on the ink
        assert measure.unvisited_share([LEFT, RIGHT], drawn, tol_px=4.0) == 0.5

    def test_a_bahn_along_both_leaves_nothing(self):
        drawn = [np.array([[10.0, 0.0], [10.0, 100.0]]), np.array([[50.0, 100.0], [50.0, 0.0]])]
        assert measure.unvisited_share([LEFT, RIGHT], drawn, tol_px=4.0) == 0.0

    def test_crossing_a_strand_does_not_travel_it(self):
        # The case proximity alone gets wrong: a Bahn that passes over a stroke
        # for a moment comes within any tolerance of it.
        across = [np.array([[0.0, 50.0], [60.0, 50.0]])]
        assert measure.unvisited_share([LEFT, RIGHT], across, tol_px=4.0) == 1.0

    def test_sparse_pointer_samples_still_ride_the_strand_between_them(self):
        # The editor stores pointer samples, not a pixel chain; the strand
        # pixels between two of them are ridden all the same.
        drawn = [np.array([[10.0, 0.0], [10.0, 50.0], [10.0, 100.0]])]
        assert measure.unvisited_share([LEFT], drawn, tol_px=4.0) == 0.0

    def test_no_ink_skeleton_is_no_reading_rather_than_the_best_one(self):
        # 0 is the best share there is; „nothing to measure against" is not a
        # reading at all, and the follower gives up on such a box.
        assert measure.unvisited_share([], [np.array([[0.0, 0.0], [1.0, 1.0]])], tol_px=4.0) is None

    def test_a_bahn_with_no_samples_travels_nothing(self):
        assert measure.unvisited_share([LEFT], [], tol_px=4.0) == 1.0


class TestLifts:
    @pytest.mark.parametrize(
        ("runs", "seed_lifts", "expected"),
        [
            (1, 0, 0),  # one run, a word the script joins whole
            (2, 1, 0),  # body + i-dot, where the seed lifts for the dot too
            (3, 1, 1),  # one lift the composition does not sanction
            (1, 2, 0),  # the hand joined where the seed lifts: zero, never negative
        ],
    )
    def test_only_the_lifts_the_composition_does_not_sanction_count(self, runs, seed_lifts, expected):
        assert measure.lifts_beyond_seed(runs, seed_lifts) == expected


class TestDrawnReadings:
    def test_the_block_carries_every_key_the_follower_stores(self):
        # The projection `pfad.STORED_SENSORS` is a fixed list; a key missing
        # here would reach the database as absent and read as never measured.
        from tools.eigenhand.pfad import FOLLOWER_SENSORS

        readings = measure.drawn_readings([LEFT, RIGHT], [np.array([[10.0, 0.0], [10.0, 100.0]])], 40.0, 0)
        assert set(readings) == set(FOLLOWER_SENSORS)

    def test_the_decoder_events_are_null_not_zero(self):
        # A drawing has no decode, so it has no strand changes and no priced
        # retrace turns — „none happened" and „nothing counted them" must not
        # look alike (`core.eigenhand.tintentreue.Rohzahlen`).
        readings = measure.drawn_readings([LEFT], [np.array([[10.0, 0.0], [10.0, 100.0]])], 40.0, 0)
        assert readings["jumps"] is None and readings["hairpins"] is None
        assert (readings["runs"], readings["strands"], readings["paper_lifts"]) == (1, 1, 0)
        assert readings["ink_unvisited_share"] == 0.0


class TestTheFollowersInk:
    def test_the_strands_are_the_followers_own_on_the_same_ink(self, monkeypatch):
        # `ink_and_seed` builds the strands through `strands_of` and the
        # sub-pixel rail on the ink-evidence case — the calls `follow_word`
        # makes. The composition is stubbed (a synthetic crop has no plate
        # behind it); the ink is real.
        import tools.pairlab.tintenpfad as follower
        import tools.wordlab.derive as derive
        from core.extract import binarize_adaptive, skeleton_and_width
        from core.word_metric import despeckle
        from tools.pairlab.tintenpfad import TintenpfadWeights

        crop = np.ones((120, 160))
        crop[20:100, 38:42] = 0.1  # two stems, 60 px apart
        crop[20:100, 98:102] = 0.1
        mask = despeckle(binarize_adaptive(crop))
        skel, width_map = skeleton_and_width(mask)
        case = SimpleNamespace(crop=crop, mask=mask, skel=skel, width_map=width_map)
        monkeypatch.setattr(
            derive, "derive_word", lambda _case: SimpleNamespace(report={}, registration={"tx": 0.0}, xh_px=40.0)
        )
        monkeypatch.setattr(follower, "seed_samples", lambda *_a: SimpleNamespace(stroke=np.array([0, 0, 1, 1])))

        strands, seed_lifts, xh = measure.ink_and_seed(case, TintenpfadWeights())
        assert (seed_lifts, xh) == (1, 40.0)
        assert len(strands) == 2
        left_stem = [np.array([[40.0, 20.0], [40.0, 100.0]])]
        readings = measure.drawn_readings(strands, left_stem, xh, seed_lifts)
        assert readings["ink_unvisited_share"] == pytest.approx(0.5, abs=0.05)
        # One run against a seed that lifts once: nothing unsanctioned.
        assert readings["paper_lifts"] == 0

    def test_a_followed_bahn_measures_as_the_follower_measured_it(self, monkeypatch):
        # The claim the whole mode stands on, without a stub in the arithmetic:
        # the real follower walks real ink, its own strokes are then measured
        # as if the author had drawn them, and the readings agree. `üben`
        # because its composition lifts twice (the umlaut dots) — a word in one
        # run would agree on the Absetzer whatever became of the seed's lifts.
        import tools.pairlab.tintenpfad as follower
        import tools.wordlab.derive as derive
        from tools.eigenhand import pfad as tool

        case, payloads = _golden_word("üben")
        monkeypatch.setattr(derive, "payloads_for", lambda _case: payloads)
        monkeypatch.setattr(derive, "laufform_payloads_for", lambda _case: {})
        railed: list[list] = []
        rail = follower.refine_strands

        def _recorded(strands, *args, **kwargs):
            answer = rail(strands, *args, **kwargs)
            railed.append([np.array(strand.points) for strand in strands])
            return answer

        monkeypatch.setattr(follower, "refine_strands", _recorded)
        weights = follower.TintenpfadWeights(**tool.KONFIGURATION)
        info = follower.follow_case(case, weights)
        assert info["status"] == "ok", info["detail"]
        strands, seed_lifts, strand_xh = measure.ink_and_seed(case, weights)

        # The same strands, point for point: evidence case and sub-pixel rail
        # both. The crop carries a faint smear the evidence case drops, so
        # strands taken from the plain skeleton would be one too many.
        followed, measured = railed
        assert len(followed) == len(measured) == len(strands)
        assert all(np.array_equal(a, b) for a, b in zip(followed, measured, strict=True))

        drawn = [tool._crop_px(stroke, info["registration_px"], info["xh_px"]) for stroke in info["strokes"]]
        readings = measure.drawn_readings(strands, drawn, strand_xh, seed_lifts)
        own = info["meta"]["tintenpfad"]
        assert seed_lifts == own["seed_lifts"] == 2
        for key in ("runs", "strands", "paper_lifts", "ink_unvisited_share"):
            assert readings[key] == own[key], key

    def test_a_failed_composition_is_no_measurement(self, monkeypatch):
        import tools.wordlab.derive as derive
        from tools.pairlab.tintenpfad import TintenpfadWeights

        monkeypatch.setattr(
            derive, "derive_word", lambda _case: SimpleNamespace(report={"failed": True}, registration={}, xh_px=0.0)
        )
        assert measure.ink_and_seed(SimpleNamespace(), TintenpfadWeights()) is None


class TestAWholeMeasurement:
    """`unread` against the light: what counts as whole here is what gets a colour there."""

    WHOLE = {
        "runs": 1,
        "strands": 1,
        "jumps": None,
        "hairpins": None,
        "paper_lifts": 0,
        "ink_unvisited_share": 0.0,
        "paper_excursion_xh": 0.0,
        "aiou": 0.9,
    }

    @staticmethod
    def _light(readings: dict) -> tintentreue.Tintentreue:
        entry = {
            "box_index": 0,
            "word": "lesen",
            "status": "ok",
            FIELD_PATH: [[[0.0, 0.0], [1.0, 0.0]]],
            "verfahren": AUTHORED,
            "meta": {tintentreue.META_BLOCK: readings},
            "flecken_n": 0,
        }
        return tintentreue.tintentreue(entry, hand="mn-suetterlin", pfade_format=PFAD_FORMAT, maske_n=0)

    def test_the_decoder_events_are_not_owed(self):
        # Null for good on a drawing, and no bound reads them today — were they
        # required, no drawing could ever be measured.
        assert measure.unread(self.WHOLE) == []
        assert self._light(self.WHOLE).gemessen

    @pytest.mark.parametrize("key", measure.REQUIRED_READINGS)
    def test_each_required_reading_costs_the_colour_when_it_is_missing(self, key):
        # Zero is a reading, null is none: the light goes grey for it, and the
        # block would still count as „measured" to the skip rule.
        half = {**self.WHOLE, key: None}
        assert measure.unread(half) == [key]
        light = self._light(half)
        assert (light.stufe, light.grund) == (tintentreue.STUFE_UNGEMESSEN, tintentreue.GRUND_UNVOLLSTAENDIG)

    def test_an_ink_without_a_strand_has_no_whole_measurement(self):
        readings = measure.drawn_readings([], [np.array([[10.0, 0.0], [10.0, 100.0]])], 40.0, 0)
        assert measure.unread({**self.WHOLE, **readings}) == [tintentreue.KEY_UNBESUCHT]


def test_the_provenance_names_the_producer_and_the_origin():
    block = measure.measurement_block("2026-09-25", {"mask_labels": True})
    assert block["measured_by"] == measure.MEASURED_BY == "messen"
    assert block["measured_at"] == "2026-09-25"
    assert block["origin"] == "authored"
    assert block["input"] == {"mask_labels": True}
    assert block["travelled"] == {"tolerance_xh": measure.VISIT_TOLERANCE_XH, "share": measure.TRAVELLED_SHARE}
