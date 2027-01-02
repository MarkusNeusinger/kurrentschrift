"""The corner sensor on paths whose corners are known by construction."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from tools.tracebench import corners
from tools.tracebench.corners import COUNTS, corner_points, corner_row, inventory, totals


HALF_PEN = 0.05
# Up, down, up: two tips, at (0.3, 1) and (0.6, 0).
ZIGZAG = [[[0.0, 0.0], [0.3, 1.0], [0.6, 0.0], [0.9, 1.0]]]


def test_a_corner_is_found_where_the_pen_turns_and_a_bow_is_not_one() -> None:
    found = corner_points(ZIGZAG)
    assert len(found) == 2
    assert np.abs(found - [[0.3, 1.0], [0.6, 0.0]]).max() < 0.05
    angle = np.linspace(0.0, np.pi, 50)
    bow = np.column_stack([0.3 * np.cos(angle), 0.3 * np.sin(angle)])
    assert len(corner_points([bow.tolist()])) == 0


def test_a_path_scored_against_itself_misses_nothing() -> None:
    row = corner_row(ZIGZAG, ZIGZAG, HALF_PEN)
    assert tuple(row) == COUNTS
    assert (row["corners"], row["matched"], row["own"]) == (2, 2, 2)
    assert row["missed"] == row["missed_narrow"] == row["missed_wide"] == row["off"] == row["foreign"] == 0


def test_a_tip_cut_off_by_more_than_half_a_pen_is_missed() -> None:
    cut = [[[0.0, 0.0], [0.27, 0.9], [0.33, 0.9], [0.6, 0.0], [0.9, 1.0]]]
    row = corner_row(cut, ZIGZAG, HALF_PEN)
    assert row["missed"] == row["missed_narrow"] == row["missed_wide"] == 1
    # The same cut is no miss for a pen that still covers the tip…
    assert corner_row(cut, ZIGZAG, 0.15)["missed"] == 0
    # …and the distance, a tenth, lies between the narrow and the wide reading.
    near = corner_row(cut, ZIGZAG, 0.1)
    assert (near["missed_narrow"], near["missed_wide"]) == (1, 0)


def test_passing_a_tip_is_not_turning_there() -> None:
    """The path overshoots the tip by a fifth: it covers the hand's corner on its
    way, so nothing is missed — but its own corner is in the wrong place."""
    over = [[[0.0, 0.0], [0.3, 1.0], [0.33, 1.2], [0.36, 1.0], [0.6, 0.0], [0.9, 1.0]]]
    row = corner_row(over, ZIGZAG, HALF_PEN)
    assert row["missed"] == 0
    assert row["matched"] == 1
    assert row["off"] == 1


def test_a_tip_the_hand_never_made_is_foreign() -> None:
    straight = [[[0.0, 0.0], [1.0, 0.0]]]
    row = corner_row(ZIGZAG, straight, HALF_PEN)
    # One of the two lies on the hand's line, the other far off it.
    assert (row["corners"], row["own"], row["foreign"], row["off"]) == (0, 2, 2, 1)
    assert corner_row(straight, straight, HALF_PEN)["own"] == 0


def test_an_empty_or_tiny_stroke_has_no_corner() -> None:
    assert corner_points([[], [[0.0, 0.0], [0.05, 0.0]]]).shape == (0, 2)


def test_a_word_that_drops_out_is_named_with_its_reason(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fewer words miss fewer corners: a word lost on one side would read as a gain."""
    frame = SimpleNamespace(trace_to_bench=lambda strokes, *_: strokes)
    trace = SimpleNamespace(strokes=ZIGZAG, registration_px={}, xh_px=30.0)
    reference = SimpleNamespace(entries={i: SimpleNamespace(frame=frame, row=trace) for i in "abcd"})
    good = SimpleNamespace(ok=True, strokes=ZIGZAG, registration_px={}, xh_px=30.0)
    bad = SimpleNamespace(ok=False, status="error", detail="one-point stroke")
    monkeypatch.setattr(corners, "file_provider", lambda _: lambda *__: {"a": good, "b": bad, "d": good})
    monkeypatch.setattr(corners, "pen_half_units", lambda *_: dict.fromkeys("abc", HALF_PEN))
    rows, unread = inventory(Path("arm.json"), reference, list("abcd"))
    assert list(rows) == ["a"] and totals(rows)["corners"] == 2
    assert unread == {
        "b": "error: one-point stroke",
        "c": "no row in the candidate file",
        "d": "no pen width in the fixtures",
    }
