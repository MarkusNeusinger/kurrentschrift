"""`tools.pairlab.tip_rule` — the Spitzenregel, pinned on ink drawn here.

A round pen is stamped along a known path, so the true tip and the true
crossing are known by construction. The follower's error is then built in by
hand — the path that turns round where the two strokes fuse, the strokes bent
towards each other at a crossing — and the rule has to take it out again.
Nothing here reads a fixture root.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

from tools.pairlab import tip_rule
from tools.pairlab.tip_rule import (
    LABEL_SUFFIX,
    Ink,
    TipRuleWeights,
    move_spans,
    passes_other_side,
    relay_row,
    relay_word,
    tip_rule_payload,
    total_turning_deg,
    true_runs,
    untrusted,
    weights_from_overrides,
    winding_number,
)
from tools.tracebench.candidates import wire_violation
from tools.tracebench.metric import resample_by_step
from tools.wordlab.cases import WordCase


PEN_HALF_PX = 2.0
SHAPE = (90, 90)


def drawn(*paths: np.ndarray, half_px: float = PEN_HALF_PX) -> dict[str, np.ndarray]:
    """What a round pen leaves along `paths`: mask, grey crop, skeleton."""
    rows, cols = np.mgrid[0 : SHAPE[0], 0 : SHAPE[1]]
    pixels = np.column_stack([cols.ravel(), rows.ravel()]).astype(float)
    line = np.vstack([resample_by_step(p, 0.25) for p in paths])
    distance = cKDTree(line).query(pixels)[0].reshape(SHAPE)
    mask = distance <= half_px
    # The grey edge the fine raster reads: full ink inside, paper outside, and
    # a linear ramp over the one pixel the edge runs through.
    crop = np.clip(distance - half_px + 0.5, 0.0, 1.0)
    return {"mask": mask, "crop": crop, "skel": skeletonize(mask)}


def off_by(path: np.ndarray, points: np.ndarray) -> np.ndarray:
    return cKDTree(resample_by_step(path, 0.1)).query(np.atleast_2d(points))[0]


# A tip at (45, 30) between two strokes that stand 30 px apart at the foot: a
# pen of 4 px fuses them over the last 6 px below it.
UP, TIP, DOWN = np.array([30.0, 75.0]), np.array([45.0, 30.0]), np.array([60.0, 75.0])
TRUE_TIP = np.vstack([UP, TIP, DOWN])
# The medial axis merges the strokes where they fuse and turns back there.
CUT_TIP = np.vstack([UP, [42.5, 37.5], [45.0, 34.5], [47.5, 37.5], DOWN])


def test_a_tip_the_medial_axis_cut_off_is_laid_back_to_where_the_pen_turned() -> None:
    assert off_by(CUT_TIP, TIP)[0] > 2 * PEN_HALF_PX
    (stroke,), _, counts = relay_word([CUT_TIP], **drawn(TRUE_TIP))
    assert counts["corners"] == 1
    assert off_by(stroke, TIP)[0] < PEN_HALF_PX / 2
    # …and it is a corner there, not a bow: one turn, close to the real one.
    assert total_turning_deg(stroke) < 200.0


def test_a_tip_keeps_the_order_and_the_ends_of_the_stroke() -> None:
    (stroke,), (origin,), _ = relay_word([CUT_TIP], **drawn(TRUE_TIP))
    assert np.hypot(*(stroke[0] - UP)) < PEN_HALF_PX
    assert np.hypot(*(stroke[-1] - DOWN)) < PEN_HALF_PX
    assert (np.diff(origin) >= -1e-9).all()
    assert origin[0] >= 0.0 and origin[-1] <= len(CUT_TIP) - 1


def test_a_crossing_bent_by_the_thinning_runs_straight_through_again() -> None:
    first = np.array([[15.0, 30.0], [75.0, 60.0]])
    second = np.array([[15.0, 60.0], [75.0, 30.0]])
    # Both strokes dragged onto the shared axis over the fused stretch.
    bent = [
        np.array([[15.0, 30.0], [37.0, 41.0], [41.0, 45.0], [49.0, 45.0], [53.0, 49.0], [75.0, 60.0]]),
        np.array([[15.0, 60.0], [37.0, 49.0], [41.0, 45.0], [49.0, 45.0], [53.0, 41.0], [75.0, 30.0]]),
    ]
    strokes, _, counts = relay_word(bent, **drawn(first, second))
    assert counts["curves"] >= 2 and counts["corners"] == 0
    for stroke, truth, wrong in zip(strokes, (first, second), bent, strict=True):
        assert off_by(truth, resample_by_step(wrong, 0.5)).max() > 1.4
        assert off_by(truth, stroke).max() < 0.7


def test_a_plain_stroke_is_left_alone() -> None:
    bow = np.array([[20.0 + t, 60.0 - 0.02 * (t - 25.0) ** 2] for t in np.linspace(0.0, 50.0, 80)])
    (stroke,), _, counts = relay_word([bow], **drawn(bow))
    assert counts["zones"] == 0
    assert off_by(bow, stroke).max() < 0.05


def test_a_stroke_shorter_than_the_rule_can_read_is_returned_as_it_is() -> None:
    dot = np.array([[40.0, 40.0], [44.0, 40.0]])
    (stroke,), _, counts = relay_word([dot], **drawn(dot))
    assert counts["zones"] == 0
    assert stroke[0] == pytest.approx(dot[0]) and stroke[-1] == pytest.approx(dot[-1])


def test_two_crossings_in_a_row_are_laid_as_two_events() -> None:
    """No trusted stroke is left between them at the usual reading, and one curve
    over both would flatten the low bow the pen wrote in between."""
    x = np.linspace(10.0, 80.0, 200)
    bow = np.column_stack([x, 45.0 - 2.0 * np.exp(-(((x - 45.0) / 5.0) ** 2))])
    left, right = 40.5, 49.5
    downs = [np.array([[at, 20.0], [at, 70.0]]) for at in (left, right)]
    bent = bow.copy()
    for at, way in ((left, 1.0), (right, -1.0)):
        bent[:, 1] += way * 1.5 * np.exp(-(((x - at) / 1.3) ** 2))
    ink = drawn(bow, *downs)
    whole, _, one = relay_word([bent, *downs], **ink, weights=TipRuleWeights(split_over=1e9))
    split, _, two = relay_word([bent, *downs], **ink)
    assert two["zones"] == one["zones"] + 1
    assert off_by(bow, bent).max() > 1.2
    assert off_by(bow, split[0]).max() < 0.5 < off_by(bow, whole[0]).max()


def test_a_hairpin_run_into_the_last_ink_is_cut_back_to_the_pens_centre() -> None:
    """Up and back down on the same line: the pen's centre turned at 30, the ink
    ends half a pen above it, and the thinned path ran on towards that edge."""
    line = np.array([[45.0, 75.0], [45.0, 30.0]])
    path = np.array([[44.9, 75.0], [45.0, 28.3], [45.1, 75.0]])
    (stroke,), (origin,), _ = relay_word([path], **drawn(line))
    assert stroke[:, 1].min() == pytest.approx(30.0, abs=0.3)
    # It still goes up and comes back: only the spur is gone.
    assert stroke[0][1] > 73.0 and stroke[-1][1] > 73.0
    assert (np.diff(origin) >= -1e-9).all()


def test_an_end_is_cut_to_the_pens_centre_but_a_thin_end_is_kept() -> None:
    line = np.array([[15.0, 45.0], [60.0, 45.0]])
    overrun = np.array([[15.0, 45.0], [61.6, 45.0]])
    (stroke,), _, _ = relay_word([overrun], **drawn(line))
    assert stroke[-1][0] == pytest.approx(60.0, abs=0.4)
    # A hairline runs out of the stroke: it is never as deep as the pen, so its
    # depth says nothing about a spur.
    hairline = np.array([[60.0, 45.0], [80.0, 45.0]])
    thick, thin = drawn(line), drawn(hairline, half_px=1.0)
    mask = thick["mask"] | thin["mask"]
    word = {"mask": mask, "crop": np.minimum(thick["crop"], thin["crop"]), "skel": skeletonize(mask)}
    (stroke,), _, _ = relay_word([np.vstack([line, hairline[1:]])], **word)
    assert stroke[-1] == pytest.approx(hairline[-1], abs=0.01)


# The ink forks round a hole: both arms are ink, and only the follower knows
# which one the pen took.
ANGLE = np.linspace(0.0, np.pi, 60)
OVER = np.column_stack([45.0 - 12.0 * np.cos(ANGLE), 45.0 - 12.0 * np.sin(ANGLE)])
UNDER = np.column_stack([45.0 - 12.0 * np.cos(ANGLE), 45.0 + 12.0 * np.sin(ANGLE)])


def test_the_other_arm_round_a_hole_is_another_side_of_the_paper() -> None:
    ring = drawn(OVER, UNDER)
    ink = Ink(ring["mask"], ring["crop"], ring["skel"])
    assert passes_other_side(OVER, UNDER, ink)
    nearly_over = np.column_stack([OVER[:, 0], OVER[:, 1] + 0.6])
    assert not passes_other_side(OVER, nearly_over, ink)


def test_a_cheaper_path_round_the_other_side_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    ring = drawn(OVER, UNDER)
    ink = Ink(ring["mask"], ring["crop"], ring["skel"])
    path = resample_by_step(OVER, 0.25)
    zone, clear = (4, len(path) - 4), (0, len(path))
    under = resample_by_step(UNDER, 0.25)[4:-4]
    monkeypatch.setattr(tip_rule, "_candidates", lambda *_: [tip_rule.Piece("curve", under, *zone)])
    # Another stroke already explains the upper arm, so the lower one costs
    # nothing and the old path still carries its surcharge.
    others = [path]
    piece, refused = tip_rule._relay(path, zone, clear, ink, TipRuleWeights(), others)
    assert piece.kind == "old" and refused == 1
    # It is the wall that keeps it there, not the price.
    monkeypatch.setattr(tip_rule, "passes_other_side", lambda *_: False)
    assert tip_rule._relay(path, zone, clear, ink, TipRuleWeights(), others)[0].kind == "curve"


def test_ink_wider_than_the_pen_is_not_trusted() -> None:
    line = np.array([[10.0, 45.0], [80.0, 45.0]])
    plain, thick = drawn(line), drawn(np.array([[40.0, 45.0], [50.0, 45.0]]), half_px=1.6 * PEN_HALF_PX)
    ink = Ink(plain["mask"] | thick["mask"], np.minimum(plain["crop"], thick["crop"]), plain["skel"])
    path = resample_by_step(line, 0.25)
    # No branch radius and no turn: what is left is the width of the ink alone.
    flag = untrusted(path, ink, 0.0, TipRuleWeights().wide_ink)
    assert flag[np.abs(path[:, 0] - 45.0) < 4.0].all()
    assert not flag[np.abs(path[:, 0] - 45.0) > 12.0].any()
    assert not untrusted(path, ink, 0.0, 1e9).any()


def test_ink_at_a_fused_tip_is_not_trusted_and_plain_ink_is() -> None:
    fused = drawn(TRUE_TIP)
    ink = Ink(fused["mask"], fused["crop"], fused["skel"])
    w = TipRuleWeights()
    path = resample_by_step(CUT_TIP, 0.25)
    flag = untrusted(path, ink, w.branch_radius, w.wide_ink)
    assert flag[np.argmin(np.hypot(*(path - [45.0, 34.5]).T))]
    assert not flag[: len(flag) // 5].any()


def test_the_pen_is_read_off_the_ink_away_from_branches() -> None:
    line = np.array([[10.0, 45.0], [80.0, 45.0]])
    word = drawn(line)
    # The mask counts the pixel the edge runs through, so the reading sits up to
    # half a pixel above the pen that drew it.
    assert PEN_HALF_PX <= Ink(**word).half_px <= PEN_HALF_PX + 0.5


def test_runs_and_winding_number() -> None:
    assert true_runs(np.array([True, True, False, True])) == [(0, 2), (3, 4)]
    square = np.array([[0.0, 0.0], [4.0, 0.0], [4.0, 4.0], [0.0, 4.0]])
    assert np.abs(winding_number(square, np.array([[2.0, 2.0], [9.0, 2.0]]))).tolist() == [1, 0]


def test_letter_spans_move_with_the_path_and_stay_gapless() -> None:
    origin = np.array([0.0, 0.4, 1.0, 1.6, 2.0, 3.0, 4.0])
    assert move_spans([[7, 0, 1], [8, 2, 4]], origin) == [[7, 0, 2], [8, 3, 6]]
    # A span the rule cut off is gone rather than empty.
    assert move_spans([[7, 0, 1], [8, 2, 4], [9, 5, 5]], origin) == [[7, 0, 2], [8, 3, 6]]


def _row_and_case() -> tuple[dict, WordCase]:
    xh, reg = 30.0, {"tx": 2.0, "ty": 1.0, "baseline_row": 75}
    units = np.column_stack([(CUT_TIP[:, 0] - reg["tx"]) / xh, (76.0 - CUT_TIP[:, 1]) / xh])
    dense = resample_by_step(units, 0.02)
    row = {
        "kind": "word",
        "specimen_id": "i",
        "word": "i",
        "registration_px": reg,
        "xh_px": xh,
        "strokes": [dense.tolist()],
        "status": "ok",
        "meta": {"letter_spans": [[[0, 0, 60], [1, 61, len(dense) - 1]]], "weights": {"resample_step_xh": 0.02}},
    }
    case = WordCase(
        id="i", word="i", kind="word", slots=[], templates={}, style_ratio=[1, 1, 1], width_resolver="constant",
        nib_units=0.05, **drawn(TRUE_TIP),
    )  # fmt: skip
    return row, case


def test_a_candidate_row_is_relaid_in_its_own_frame_and_the_input_is_untouched() -> None:
    row, case = _row_and_case()
    before = copy.deepcopy(row)
    out = relay_row(row, case, TipRuleWeights())
    assert row == before
    assert not wire_violation(out["strokes"])
    x, y = np.array(out["strokes"][0]).T
    px = np.column_stack([x * 30.0 + 2.0, 76.0 - y * 30.0])
    # Tight enough to notice a dropped `ty`, which is one pixel here.
    assert off_by(px, TIP)[0] < 0.3
    spans = out["meta"]["letter_spans"][0]
    assert [s[0] for s in spans] == [0, 1]
    assert spans[0][1] == 0 and spans[1][1] == spans[0][2] + 1 and spans[1][2] == len(px) - 1


def test_the_nested_candidate_shape_and_a_missing_meta_give_the_same_path() -> None:
    row, case = _row_and_case()
    flat = relay_row(row, case, TipRuleWeights())
    nested = {key: value for key, value in row.items() if key not in ("registration_px", "xh_px")}
    nested |= {"measurements": {"registration_px": row["registration_px"], "xh_px": row["xh_px"]}, "meta": None}
    out = relay_row(nested, case, TipRuleWeights())
    assert out["strokes"] == flat["strokes"]
    assert out["meta"] == {"tip_rule": flat["meta"]["tip_rule"]}


@pytest.mark.parametrize("ids", [["nowhere"], ["i", "nowhere"]])
def test_an_id_that_matches_no_row_stops_the_run_before_it_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, ids: list[str]
) -> None:
    row, case = _row_and_case()
    base, out = tmp_path / "base.json", tmp_path / "out.json"
    base.write_text(json.dumps({"label": "tintenpfad", "frame": "word_registration", "rows": [row]}))
    monkeypatch.setattr(tip_rule, "fixture_root_for", lambda *_, **__: tmp_path)
    monkeypatch.setattr(tip_rule, "announce_roots", lambda *_: None)
    monkeypatch.setattr(tip_rule, "iter_fixture_word_cases", lambda **kw: [case] if "i" in kw["only"] else [])
    argv = ["tip_rule", "--candidate", str(base), "--candidate-out", str(out), "--ids", *ids]
    monkeypatch.setattr("sys.argv", argv)
    with pytest.raises(SystemExit, match="nowhere"):
        tip_rule.main()
    assert not out.exists()
    monkeypatch.setattr("sys.argv", [*argv[: -len(ids)], "i"])
    tip_rule.main()
    assert [r["specimen_id"] for r in json.loads(out.read_text())["rows"]] == ["i"]


def test_the_payload_names_the_rule_and_carries_only_the_cases_it_was_given() -> None:
    row, case = _row_and_case()
    payload = {"label": "tintenpfad", "frame": "word_registration", "rows": [row, {**row, "specimen_id": "other"}]}
    out = tip_rule_payload(payload, [case], TipRuleWeights())
    assert out["label"] == f"tintenpfad{LABEL_SUFFIX}" and out["frame"] == "word_registration"
    assert [r["specimen_id"] for r in out["rows"]] == ["i"]
    assert out["tip_rule"]["corner_cost"] == TipRuleWeights().corner_cost
    # Other constants are another rule, and say so.
    other = tip_rule_payload(payload, [case], TipRuleWeights(corner_cost=2.0))
    assert other["label"] == f"tintenpfad{LABEL_SUFFIX}+corner_cost=2.0"


def test_an_unknown_or_repeated_weight_is_an_error() -> None:
    assert weights_from_overrides(["corner_cost=2", "widen=0"]).widen == (0.0,)
    with pytest.raises(SystemExit, match="NAME=VALUE"):
        weights_from_overrides(["corner_price=2"])
    with pytest.raises(SystemExit, match="given twice"):
        weights_from_overrides(["corner_cost=2", "corner_cost=3"])
