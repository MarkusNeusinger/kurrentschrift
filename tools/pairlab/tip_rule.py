"""Spitzenregel — re-lay the pen path where the medial axis is not the pen.

The Tintenpfad rides the ink's medial axis. Inside a plain stroke that axis IS
the pen's centre line. Where two strokes run into each other it is not: at a tip
the up and the down stroke fuse, the axis merges them early and the path turns
round before the pen did; at a crossing the thinning bends both strokes towards
each other. The follower is right about the ORDER there and wrong about the
PLACE, and no sensor of the Ampel reads it.

This stage runs AFTER the follower and never touches its decode. It takes the
finished strokes, marks the stretches whose medial axis cannot be trusted, and
re-lays each of them from the trusted strokes on both sides:

* **Untrusted** is a path point near a branch pixel of the skeleton, a point
  where the ink is wider than the pen, and a corner the thinning rounded off
  without a branch (a strong turn with ink left outside of it).
* **The candidates** for such a stretch are the old path, a smooth curve from
  one trusted tangent to the other (a crossing), and a corner (a tip): its point
  sits about one pen half-width inside the ink, as far out as the ink reaches
  between the two strokes, or where the two strokes meet when drawn on straight.
* **The choice** is the candidate whose pen-wide stamp matches the ink best,
  with a small price on turning and on a corner. No candidate may pass another
  side of any paper than the old path did: the route through the ink is the
  follower's, only the line inside the ink is new.

Afterwards EVERY stroke end and hairpin is cut back to about one pen half-width
inside the ink, which removes the thinning's last spur; an end whose ink never
gets that deep is thin ink and stays. Nothing is smoothed, but each stroke comes
out resampled, so no vertex of the input survives as such.

What the rule cannot do is name its own errors, add a stroke the follower
skipped, or open a loop that ran full of ink; a round top over a fused stroke
comes out slightly pointed.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run python -m tools.pairlab.tip_rule \
        --candidate cand.json --candidate-out arm.json [--set words] \
        [--expect-root <digest>] [--ids die mit …] [--jobs 2] [--weight NAME=VALUE …]

Measurement layer only: reads the frozen fixtures and a follower's candidate
file, writes another candidate file. The input file is never changed, so the
base of a round stays byte-identical. No DB, no edits to `core/`.
"""

from __future__ import annotations

import argparse
import copy
import json
import time
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, fields, replace
from functools import cached_property
from pathlib import Path
from typing import Any

import numpy as np
from scipy.ndimage import convolve, distance_transform_edt
from scipy.spatial import cKDTree

from tools.pairlab.tintenpfad import fine_edt
from tools.tracebench.metric import resample_by_step
from tools.wordbench.roots import add_expect_root_argument, announce_roots
from tools.wordlab.cases import DEFAULT_FIXTURES_DIR, WordCase, fixture_root_for, iter_fixture_word_cases


LABEL_SUFFIX = "+tip_rule"
# The working step of the geometry: the pen half-width is 2–3 px on the plate,
# so a quarter pixel resolves every window measured in it. A few guards below
# are fixed pixels or vertex counts instead; they hold at twice the plate's
# resolution as well.
STEP_PX = 0.25
# The ink is read on a raster this many times finer than the crop, whose edge
# comes from the grey (`tintenpfad.fine_edt`). Unlike the follower, which drops
# show-through ink first, this stage reads the mask as it is.
INK_UPSAMPLE = 4
# A branch pixel of the skeleton has at least this many neighbours.
BRANCH_NEIGHBOURS = 3
# The pen half-width is the median reading at least this far from any branch.
CLEAR_OF_BRANCH_PX = 6.0
CLEAR_MIN_PIXELS = 20
# Tip depths tried for a corner, as a share of the pen half-width: the centre
# of a round nib stops one half-width before the ink ends, a worn or printed
# tip a little later.
TIP_DEPTHS = (0.92, 0.78)
# A path outside the ink costs this much per share of its length — a wall.
OFF_INK_COST = 20.0
# Two paths enclose a hole only when the paper between them is this deep: a
# shallower spot is the raster's edge, not a counter.
COUNTER_MIN_PX = 1.0


@dataclass(frozen=True)
class TipRuleWeights:
    """The rule's constants, in pen half-widths unless the name says otherwise.

    The values are the ones the exploratory run of 2027-01-01 settled on over
    the nineteen development words; the round that tests the rule keeps them.
    """

    # --- what is untrusted
    branch_radius: float = 1.15  # around a branch pixel, × the ink's own half-width there
    wide_ink: float = 1.18  # ink wider than the pen by this factor is two strokes
    min_clear: float = 1.3  # a shorter trusted stretch between two zones joins them
    spur_len: float = 3.2  # half the length below which an out-and-back stretch is a spur
    # --- how a stretch is re-laid
    tangent_window: float = 4.0  # arc the trusted tangent is fitted over
    # Where a candidate may leave the trusted stroke, in half-widths beyond the zone.
    widen: tuple[float, ...] = (0.0, 1.0)
    split_over: float = 6.0  # a longer zone is also tried as several separate events
    # --- the choice
    turn_cost: float = 0.25 / 90.0  # per degree of total turning
    corner_cost: float = 1.0  # a corner must explain this much more ink than a curve
    old_cost: float = 0.15  # the medial axis is the default suspect, not the default answer
    split_gain: float = 0.1  # what splitting a zone must win
    # --- the ends
    end_depth: float = 0.85  # an end or a hairpin is cut back to this depth in the ink


def _unit(v: np.ndarray) -> np.ndarray:
    n = np.hypot(*v)
    return v / n if n > 1e-9 else np.array([1.0, 0.0])


def _signed_angle_deg(u: np.ndarray, v: np.ndarray) -> float:
    return float(np.degrees(np.arctan2(u[0] * v[1] - u[1] * v[0], u @ v)))


def _hermite(a: np.ndarray, b: np.ndarray, ta: np.ndarray, tb: np.ndarray) -> np.ndarray:
    """A cubic from `a` to `b` leaving along `ta` and arriving along `tb`."""
    length = np.hypot(*(b - a))
    n = max(3, int(length / STEP_PX) + 1)
    t = np.linspace(0.0, 1.0, n)[:, None]
    return (
        (2 * t**3 - 3 * t**2 + 1) * a
        + (t**3 - 2 * t**2 + t) * ta * length
        + (-2 * t**3 + 3 * t**2) * b
        + (t**3 - t**2) * tb * length
    )


def _line(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    n = max(2, int(np.hypot(*(b - a)) / STEP_PX) + 1)
    return a + (b - a) * np.linspace(0.0, 1.0, n)[:, None]


def true_runs(flag: np.ndarray) -> list[tuple[int, int]]:
    """Half-open `(first, past_last)` index ranges where `flag` holds."""
    edge = np.diff(np.concatenate([[0], np.asarray(flag).astype(int), [0]]))
    return list(zip(np.flatnonzero(edge == 1).tolist(), np.flatnonzero(edge == -1).tolist(), strict=True))


def _turn_at(points: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The turn in degrees at every vertex `k … n-k`, read over `k` vertices on
    each side, with the incoming and outgoing chords it was read from."""
    u = points[k:-k] - points[: -2 * k]
    v = points[2 * k :] - points[k:-k]
    norm = np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-9)
    return np.degrees(np.arccos(np.clip((u * v).sum(axis=1) / norm, -1.0, 1.0))), u, v


def total_turning_deg(points: np.ndarray) -> float:
    """Σ|direction change| along the path, read at one-pixel steps."""
    d = np.diff(resample_by_step(points, 1.0), axis=0)
    heading = np.arctan2(d[:, 1], d[:, 0])
    change = (np.diff(heading) + np.pi) % (2 * np.pi) - np.pi
    return float(np.degrees(np.abs(change).sum()))


def winding_number(polygon: np.ndarray, points: np.ndarray) -> np.ndarray:
    """How often the closed `polygon` runs round each point (0 = outside)."""
    nxt = np.roll(polygon, -1, axis=0)
    x, y = points[:, 0][:, None], points[:, 1][:, None]
    left = (nxt[:, 0] - polygon[:, 0]) * (y - polygon[:, 1]) - (x - polygon[:, 0]) * (nxt[:, 1] - polygon[:, 1])
    up = (polygon[:, 1] <= y) & (nxt[:, 1] > y) & (left > 0)
    down = (polygon[:, 1] > y) & (nxt[:, 1] <= y) & (left < 0)
    return up.sum(axis=1) - down.sum(axis=1)


class Ink:
    """One word's ink as the rule reads it: depth, pen half-width, branches."""

    def __init__(self, mask: np.ndarray, crop: np.ndarray, skel: np.ndarray) -> None:
        self.field, _ = fine_edt(mask, crop, INK_UPSAMPLE)
        self.depth = self.field.edt / INK_UPSAMPLE  # px, on the fine raster
        skel = np.asarray(skel, dtype=bool)
        rows, cols = np.nonzero(skel)
        pixels = np.column_stack([cols, rows]).astype(float)
        neighbours = convolve(skel.astype(int), np.ones((3, 3), dtype=int), mode="constant") - skel
        rows, cols = np.nonzero(skel & (neighbours >= BRANCH_NEIGHBOURS))
        self.branches = np.column_stack([cols, rows]).astype(float)
        self.branch_tree = cKDTree(self.branches) if len(self.branches) else None
        self.branch_depth = self.read(self.branches)
        half = self.read(pixels)
        clear = self.branch_distance(pixels) > CLEAR_OF_BRANCH_PX
        self.half_px = float(np.median(half[clear] if clear.sum() > CLEAR_MIN_PIXELS else half)) if len(half) else 0.0
        height, width = self.depth.shape
        self.x = (np.arange(width) + 0.5) / INK_UPSAMPLE - 0.5
        self.y = (np.arange(height) + 0.5) / INK_UPSAMPLE - 0.5

    def read(self, points: np.ndarray) -> np.ndarray:
        """Depth in the ink (px) at crop coordinates; 0 on paper."""
        pts = np.asarray(points, dtype=float).reshape(-1, 2)
        return self.field.read(pts) if len(pts) else np.zeros(0)

    def branch_distance(self, points: np.ndarray) -> np.ndarray:
        if self.branch_tree is None:
            return np.full(len(points), np.inf)
        return self.branch_tree.query(points)[0]

    @cached_property
    def _paper_depth(self) -> np.ndarray:
        return distance_transform_edt(self.depth <= 0) / INK_UPSAMPLE

    def paper_read(self, points: np.ndarray) -> np.ndarray:
        """Distance (px) from a paper point to the nearest ink."""
        height, width = self.depth.shape
        col = np.clip(np.rint((points[:, 0] + 0.5) * INK_UPSAMPLE - 0.5).astype(int), 0, width - 1)
        row = np.clip(np.rint((points[:, 1] + 0.5) * INK_UPSAMPLE - 0.5).astype(int), 0, height - 1)
        return self._paper_depth[row, col]

    def window(self, points: np.ndarray, margin_px: float) -> tuple[np.ndarray, np.ndarray]:
        """Fine-raster cells in the bounding box of `points` plus `margin_px`,
        as crop coordinates and their depth."""
        x0, x1 = np.searchsorted(self.x, [points[:, 0].min() - margin_px, points[:, 0].max() + margin_px])
        y0, y1 = np.searchsorted(self.y, [points[:, 1].min() - margin_px, points[:, 1].max() + margin_px])
        gx, gy = np.meshgrid(self.x[x0:x1], self.y[y0:y1])
        return np.column_stack([gx.ravel(), gy.ravel()]), self.depth[y0:y1, x0:x1].ravel()

    def around(self, points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The cells a re-laid stretch may touch: within about three half-widths."""
        cells, depth = self.window(points, 3.3 * self.half_px)
        near = cKDTree(points).query(cells)[0] < 3.2 * self.half_px
        return cells[near], depth[near]

    def covered(self, path: np.ndarray, cells: np.ndarray) -> np.ndarray:
        """Which cells a round pen of this width leaves ink on along `path`."""
        if not len(path):
            return np.zeros(len(cells), dtype=bool)
        return cKDTree(path).query(cells, distance_upper_bound=self.half_px * 1.02)[0] <= self.half_px


def untrusted(path: np.ndarray, ink: Ink, branch_radius: float, wide_ink: float) -> np.ndarray:
    """True where the medial axis is not the pen's centre line."""
    half = ink.half_px
    out = np.zeros(len(path), dtype=bool)
    depth = ink.read(path)
    for branch, at_branch in zip(ink.branches, ink.branch_depth, strict=True):
        out |= np.hypot(*(path - branch).T) < max(at_branch, half) * branch_radius
    # The pen's width drifts along a word (a fresh dip writes wider), so "wider
    # than the pen" is read against the clear ink just before and after.
    local = np.full(len(path), half)
    if len(path) > 200:
        clear = ink.branch_distance(path) > 2.2 * half
        reach = int(5 * half / STEP_PX)
        for i in range(0, len(path), 8):
            lo = max(0, i - reach)
            reads = depth[lo : i + reach][clear[lo : i + reach]]
            if len(reads) > reach // 2:
                local[i : i + 8] = np.clip(np.percentile(reads, 40), 0.9 * half, 1.35 * half)
    out |= depth > local * wide_ink
    # A corner the thinning rounded off without leaving a branch: a strong turn
    # with ink still standing outside of it.
    k = max(2, int(half / STEP_PX))
    if len(path) > 2 * k + 1:
        turn, u, v = _turn_at(path, k)
        outward = (
            u / np.maximum(np.linalg.norm(u, axis=1), 1e-9)[:, None]
            - v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
        )
        outward /= np.maximum(np.linalg.norm(outward, axis=1), 1e-9)[:, None]
        cut = (turn > 50.0) & (turn < 150.0) & (ink.read(path[k:-k] + outward * 1.25 * half) > 0.0)
        for i in np.flatnonzero(cut):
            out[i : i + 2 * k + 1] = True
    return out


def _tangent(stretch: np.ndarray, at_end: bool, window_px: float) -> np.ndarray:
    """Direction of a trusted stretch at its end (or start), from a quadratic
    fitted over `window_px` of arc — a straight line when the stretch is short."""
    n = max(4, int(window_px / STEP_PX))
    part = stretch[-n:] if at_end else stretch[:n]
    arc = (np.arange(len(part)) - (len(part) - 1 if at_end else 0)) * STEP_PX
    degree = 2 if len(part) * STEP_PX > 0.7 * window_px else 1
    return _unit(np.array([np.polyfit(arc, part[:, axis], degree)[-2] for axis in (0, 1)]))


@dataclass(frozen=True)
class Piece:
    """One way to lay the path between the vertices `start` and `end`."""

    kind: str  # "old" | "curve" | "corner"
    points: np.ndarray
    start: int
    end: int  # half-open: the path continues with vertex `end`
    cost: float = np.inf


def _candidates(
    path: np.ndarray, zone: tuple[int, int], clear: tuple[int, int], ink: Ink, w: TipRuleWeights
) -> list[Piece]:
    """Every new way to lay `zone`; `clear` is where the trusted strokes begin and end."""
    half, (a, b), (left, right) = ink.half_px, zone, clear
    out: list[Piece] = []
    for widen_a in w.widen:
        for widen_b in w.widen:
            start, end = a - int(widen_a * half / STEP_PX), b + int(widen_b * half / STEP_PX)
            if (widen_a and start - left < int(1.5 * half / STEP_PX)) or (
                widen_b and right - end < int(1.5 * half / STEP_PX)
            ):
                continue
            if start - left < 3 or right - end < 3:
                continue
            u = _tangent(path[left:start], True, w.tangent_window * half)
            v = _tangent(path[end:right], False, w.tangent_window * half)
            p, q = path[start - 1], path[end]
            turn = _signed_angle_deg(u, v)
            if np.hypot(*(q - p)) > 1e-6 and abs(turn) < 115.0:
                out.append(Piece("curve", _hermite(p, q, u, v), start, end))
            if abs(turn) >= 35.0:
                out += [Piece("corner", c, start, end) for c in _corners(path[start:end], p, q, u, v, turn, ink)]
    return out


def _corners(
    old: np.ndarray, p: np.ndarray, q: np.ndarray, u: np.ndarray, v: np.ndarray, turn: float, ink: Ink
) -> list[np.ndarray]:
    """Corners between a stroke arriving at `p` along `u` and one leaving `q` along `v`."""
    half = ink.half_px
    outward = _unit(u - v) if abs(turn) < 175.0 else u
    meet = None  # where the two straight continuations cross
    cross = u[0] * v[1] - u[1] * v[0]
    if abs(cross) > 0.17:
        d = q - p
        ahead = (d[0] * v[1] - d[1] * v[0]) / cross
        behind = (d[0] * u[1] - d[1] * u[0]) / cross
        if ahead > -0.5 * half and behind < 0.5 * half and abs(ahead) < 14 * half and abs(behind) < 14 * half:
            meet = p + u * ahead
    cells, depth = ink.window(np.vstack([old, p[None], q[None]]), 3.2 * half)
    cells, depth = cells[::2], depth[::2]
    near = cKDTree(old).query(cells)[0] < 2.6 * half
    out = []
    for tip_depth in TIP_DEPTHS:
        inside = cells[(depth >= tip_depth * half) & near]
        if not len(inside):
            continue
        reach = inside @ outward
        # The ink's outermost band, and in it the point closest to where the
        # two strokes are heading.
        band = inside[reach > reach.max() - 0.35 * half]
        aim = meet if meet is not None else (p + q) / 2
        tip = band[np.argmin(np.hypot(*(band - aim).T))]
        out.append(np.vstack([_hermite(p, tip, u, _unit(tip - p)), _hermite(tip, q, _unit(q - tip), v)[1:]]))
    if meet is not None and ink.read(meet)[0] > 0.5 * half:
        out.append(np.vstack([_line(p, meet), _line(meet, q)[1:]]))
    return out


def passes_other_side(old: np.ndarray, new: np.ndarray, ink: Ink) -> bool:
    """Does `new` pass another side of any paper than `old` did?

    The closed polygon out along the old stretch and back along the new one runs
    round exactly the paper the two disagree about.
    """
    loop = np.vstack([old, new[::-1]])
    cells, depth = ink.window(loop, 1.0)
    on_pixel = (np.abs(cells - np.round(cells)) < 0.2).all(axis=1)
    paper = cells[on_pixel & (depth <= 0)]
    if not len(paper):
        return False
    paper = paper[ink.paper_read(paper) >= COUNTER_MIN_PX]
    return bool(len(paper)) and bool((winding_number(loop[::2], paper) != 0).any())


def _cost(
    laid: np.ndarray,
    turning_over: np.ndarray,
    cells: np.ndarray,
    depth: np.ndarray,
    elsewhere: np.ndarray,
    ink: Ink,
    w: TipRuleWeights,
) -> float:
    """Ink left blank plus paper inked, in pen areas, plus turning and off-ink length."""
    stamped = ink.covered(laid, cells) | elsewhere
    is_ink = depth > 0
    wrong = ((is_ink & ~stamped).sum() + (stamped & ~is_ink).sum()) / INK_UPSAMPLE**2 / ink.half_px**2
    off_ink = 1.0 - (ink.read(laid) > 0.25 * ink.half_px).mean()
    return float(wrong + w.turn_cost * total_turning_deg(turning_over) + OFF_INK_COST * off_ink)


def _relay(
    path: np.ndarray,
    zone: tuple[int, int],
    clear: tuple[int, int],
    ink: Ink,
    w: TipRuleWeights,
    other_strokes: Sequence[np.ndarray],
) -> tuple[Piece, int]:
    """The best piece for one zone, and how many better ones the paper rule refused."""
    a, b = zone
    reach = int(max(w.widen) * ink.half_px / STEP_PX)
    lo, hi = max(clear[0], a - reach), min(clear[1], b + reach)
    cells, depth = ink.around(path[lo:hi])
    elsewhere = ink.covered(np.vstack([path[:lo], path[hi:], *other_strokes]), cells)

    def priced(piece: Piece, extra: float) -> Piece:
        laid = np.vstack([path[lo : piece.start], piece.points, path[piece.end : hi]])
        over = np.vstack([path[max(0, lo - 8) : lo], laid, path[hi : hi + 8]])
        return replace(piece, cost=_cost(laid, over, cells, depth, elsewhere, ink, w) + extra)

    options = [priced(Piece("old", path[a:b], a, b), w.old_cost)]
    options += [priced(c, w.corner_cost if c.kind == "corner" else 0.0) for c in _candidates(path, zone, clear, ink, w)]
    options.sort(key=lambda piece: piece.cost)
    for refused, piece in enumerate(options):
        if piece.kind == "old" or not passes_other_side(path[piece.start : piece.end], piece.points, ink):
            return piece, refused
    raise AssertionError("the old path is always an option")


def _stitch(path: np.ndarray, pieces: Sequence[Piece], first: int = 0, past: int | None = None) -> np.ndarray:
    """`path[first:past]` with every piece laid in — columns beyond x, y are
    carried: interpolated across a new piece, so a vertex keeps its origin."""
    past = len(path) if past is None else past
    parts, last = [], first
    for piece in pieces:
        points = piece.points
        if points.shape[1] < path.shape[1]:
            share = np.linspace(0.0, 1.0, len(points))[:, None]
            before, after = path[piece.start - 1, 2:], path[piece.end, 2:]
            points = np.hstack([points, before + (after - before) * share])
        parts += [path[last : piece.start], points]
        last = piece.end
    return np.vstack([*parts, path[last:past]])


def _split(
    path: np.ndarray,
    zone: tuple[int, int],
    clear: tuple[int, int],
    whole: Piece,
    ink: Ink,
    w: TipRuleWeights,
    other_strokes: Sequence[np.ndarray],
) -> tuple[list[Piece], int] | None:
    """A long zone re-laid as several separate events, when that explains the ink better.

    Two crossings in a row leave no trusted stretch between them at the usual
    reading; a tighter one finds it.
    """
    a, b = zone
    half = ink.half_px
    tight = untrusted(path[a:b], ink, 0.75, 1.35)
    tight[:2] = tight[-2:] = True
    for x, y in true_runs(~tight):
        if (y - x) * STEP_PX < 0.9 * half:
            tight[x:y] = True
    events = [(a + x, a + y) for x, y in true_runs(tight)]
    if not 2 <= len(events) <= 5:
        return None
    bounds = [clear[0], *(y for _, y in events[:-1])], [*(x for x, _ in events[1:]), clear[1]]
    narrow = replace(w, widen=(0.0,))
    laid = [
        _relay(path, event, (left, right), ink, narrow, other_strokes)
        for event, left, right in zip(events, *bounds, strict=True)
    ]
    pieces = [piece for piece, _ in laid]
    lo, hi = max(0, a - 60), min(len(path), b + 60)
    cells, depth = ink.around(path[lo:hi])
    elsewhere = ink.covered(np.vstack([path[:lo], path[hi:], *other_strokes]), cells)
    costs = [
        _cost(new, new, cells, depth, elsewhere, ink, w)
        for new in (_stitch(path, pieces, lo, hi), _stitch(path, [whole], lo, hi))
    ]
    return (pieces, sum(refused for _, refused in laid)) if costs[0] < costs[1] - w.split_gain else None


def _cut_spurs(path: np.ndarray, ink: Ink, w: TipRuleWeights) -> np.ndarray:
    """Ends and hairpins cut back to where the pen's centre can have been."""
    half = ink.half_px
    path = _resample(path)
    depth = ink.read(path[:, :2])
    floor, reach, n = w.end_depth * half, int(1.6 * half / STEP_PX), len(path)
    first, past = 0, n
    while first < reach and first < n - 2 and depth[first] < floor and depth[first + 1] >= depth[first] - 0.05:
        first += 1
    while n - past < reach and past > 2 and depth[past - 1] < floor and depth[past - 2] >= depth[past - 1] - 0.05:
        past -= 1
    # An end that never gets that deep is thin ink, not a spur: a hairline or a
    # dry nib is narrower than the pen all along, and stays as it was.
    if depth[first] < floor:
        first = 0
    if depth[past - 1] < floor:
        past = n
    if past - first > 10:
        path, depth = path[first:past], depth[first:past]
    k = max(2, int(0.6 * half / STEP_PX))
    keep = np.ones(len(path), dtype=bool)
    if len(path) > 2 * k:
        turn, _, _ = _turn_at(path[:, :2], k)
        reversal = np.cos(np.radians(turn)) < -0.8
        for x, y in true_runs(reversal):
            tip = x + int(np.argmax(turn[x:y])) + k
            lo = hi = tip
            while tip - lo < reach and lo > 1 and depth[lo] < floor:
                lo -= 1
            while hi - tip < reach and hi < len(path) - 2 and depth[hi] < floor:
                hi += 1
            if depth[lo] >= floor and depth[hi] >= floor and hi > lo:
                keep[lo + 1 : hi] = False
    return path[keep]


def _resample(path: np.ndarray, step_px: float = STEP_PX) -> np.ndarray:
    """`resample_by_step` that carries further columns along the same arc."""
    xy = resample_by_step(path[:, :2], step_px)
    if path.shape[1] == 2:
        return xy
    arc = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(path[:, :2], axis=0).T))])
    at = np.linspace(0.0, arc[-1], len(xy))
    return np.column_stack([xy, *(np.interp(at, arc, path[:, i]) for i in range(2, path.shape[1]))])


def relay_stroke(
    path: np.ndarray, ink: Ink, w: TipRuleWeights, other_strokes: Sequence[np.ndarray] = ()
) -> tuple[np.ndarray, dict[str, int]]:
    """One pen-down stroke re-laid. `path` is `(n, 2)` px, or `(n, 2 + k)` with
    `k` carried columns; `other_strokes` explain ink this stroke need not."""
    full = _resample(np.asarray(path, dtype=float))
    counts = {"zones": 0, "curves": 0, "corners": 0, "kept": 0, "refused": 0}
    half = ink.half_px
    if half <= 0.0 or len(full) * STEP_PX < 6 * half:
        return full, counts
    line = full[:, :2]
    zone_flag = untrusted(line, ink, w.branch_radius, w.wide_ink)
    for a, b in true_runs(~zone_flag):
        if a == 0 or b == len(line):
            continue
        length = (b - a) * STEP_PX
        turning = total_turning_deg(line[a:b]) if b - a > 12 else 0.0
        out_and_back = turning > 120.0 and np.hypot(*(line[b - 1] - line[a])) < half
        if length < w.min_clear * half or (length < 2 * w.spur_len * half and out_and_back):
            zone_flag[a:b] = True
    # A zone that reaches an end has no trusted stroke on its far side.
    margin = int(half / STEP_PX)
    zones = [(a, b) for a, b in true_runs(zone_flag) if a >= margin and b <= len(line) - margin]
    pieces: list[Piece] = []
    for i, zone in enumerate(zones):
        clear = (zones[i - 1][1] if i else 0, zones[i + 1][0] if i + 1 < len(zones) else len(line))
        piece, refused = _relay(line, zone, clear, ink, w, other_strokes)
        got = [piece]
        if (zone[1] - zone[0]) * STEP_PX > w.split_over * half:
            split = _split(line, zone, clear, piece, ink, w, other_strokes)
            if split is not None:
                got, refused = split
        pieces += got
        counts["refused"] += refused
    counts["zones"] = len(pieces)
    for kind, name in (("curve", "curves"), ("corner", "corners"), ("old", "kept")):
        counts[name] = sum(piece.kind == kind for piece in pieces)
    return _cut_spurs(_stitch(full, pieces), ink, w), counts


def relay_word(
    strokes_px: Sequence[np.ndarray],
    *,
    mask: np.ndarray,
    crop: np.ndarray,
    skel: np.ndarray,
    weights: TipRuleWeights | None = None,
) -> tuple[list[np.ndarray], list[np.ndarray], dict[str, Any]]:
    """Every stroke of one word re-laid, in crop px.

    Returns the new strokes, per stroke the (fractional) vertex of the old
    stroke each new vertex stands for — what a letter boundary is moved by —
    and the counts.
    """
    w = weights or TipRuleWeights()
    ink = Ink(mask, crop, skel)
    old = [np.asarray(s, dtype=float).reshape(-1, 2) for s in strokes_px]
    dense = [resample_by_step(s, STEP_PX) for s in old]
    strokes, origins = [], []
    total = {"zones": 0, "curves": 0, "corners": 0, "kept": 0, "refused": 0}
    for i, stroke in enumerate(old):
        tagged = np.column_stack([stroke, np.arange(len(stroke), dtype=float)])
        new, counts = relay_stroke(tagged, ink, w, [d for j, d in enumerate(dense) if j != i])
        strokes.append(new[:, :2])
        origins.append(new[:, 2])
        for key, value in counts.items():
            total[key] += value
    return strokes, origins, {**total, "pen_half_px": round(ink.half_px, 3)}


def move_spans(spans: Sequence[Sequence[int]], origin: np.ndarray) -> list[list[int]]:
    """`[[slot, first, last], …]` of an old stroke on the re-laid one.

    A new vertex belongs to the span its origin vertex lies in, so the spans
    stay a gapless cover in writing order; one the rule cut off disappears.
    """
    at = np.rint(np.asarray(origin)).astype(int)
    out = []
    for slot, first, last in spans:
        held = np.flatnonzero((at >= first) & (at <= last))
        if len(held):
            out.append([int(slot), int(held[0]), int(held[-1])])
    return out


def relay_row(row: dict[str, Any], case: WordCase, weights: TipRuleWeights) -> dict[str, Any]:
    """One candidate-file row with the rule applied; the input row is not changed."""
    # Both shapes the bench's file provider reads: nested under `measurements` or flat.
    nested = row.get("measurements") or {}
    reg = nested.get("registration_px", row.get("registration_px"))
    xh = float(nested.get("xh_px", row.get("xh_px")))
    base = float(reg["baseline_row"]) + float(reg.get("ty", 0.0))
    px = [
        np.column_stack([s[:, 0] * xh + float(reg["tx"]), base - s[:, 1] * xh])
        for s in (np.asarray(stroke, dtype=float).reshape(-1, 2) for stroke in row["strokes"])
    ]
    strokes, origins, counts = relay_word(px, mask=case.mask, crop=case.crop, skel=case.skel, weights=weights)
    out = copy.deepcopy(row)
    step = float(((row.get("meta") or {}).get("weights") or {}).get("resample_step_xh") or 0.02) * xh
    tagged = [_resample(np.column_stack([s, o]), step) for s, o in zip(strokes, origins, strict=True)]
    out["strokes"] = [
        np.round(np.column_stack([(t[:, 0] - float(reg["tx"])) / xh, (base - t[:, 1]) / xh]), 4).tolist()
        for t in tagged
    ]
    meta = out["meta"] = out.get("meta") or {}
    if meta.get("letter_spans"):
        meta["letter_spans"] = [move_spans(s, t[:, 2]) for s, t in zip(meta["letter_spans"], tagged, strict=True)]
    meta["tip_rule"] = counts
    return out


def _relay_job(job: tuple[dict[str, Any], WordCase, TipRuleWeights]) -> dict[str, Any]:
    return relay_row(*job)


def tip_rule_payload(
    payload: dict[str, Any], cases: Sequence[WordCase], weights: TipRuleWeights, *, jobs: int = 1
) -> dict[str, Any]:
    """A follower's candidate file with the rule applied to every row in `cases`."""
    by_id = {case.id: case for case in cases}
    work = [(row, by_id[row["specimen_id"]], weights) for row in payload["rows"] if row["specimen_id"] in by_id]
    if jobs > 1:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            rows = list(pool.map(_relay_job, work))
    else:
        rows = [_relay_job(job) for job in work]
    # A run on other constants may not answer to the rule's own name.
    default = TipRuleWeights()
    changed = [f"+{f.name}={getattr(weights, f.name)}" for f in fields(weights)
               if getattr(weights, f.name) != getattr(default, f.name)]  # fmt: skip
    return {
        **{key: value for key, value in payload.items() if key != "rows"},
        "label": f"{payload.get('label', 'candidate')}{LABEL_SUFFIX}{''.join(changed)}",
        "tip_rule": asdict(weights),
        "rows": rows,
    }


def weights_from_overrides(overrides: Sequence[str]) -> TipRuleWeights:
    """`NAME=VALUE` onto the defaults; an unknown name is an error, never ignored."""
    known = {f.name for f in fields(TipRuleWeights)}
    values: dict[str, Any] = {}
    for item in overrides:
        name, sep, value = item.partition("=")
        if not sep or name not in known:
            raise SystemExit(f"--weight {item!r}: expected NAME=VALUE with NAME one of {', '.join(sorted(known))}")
        if name in values:
            raise SystemExit(f"--weight {item!r}: {name} is given twice")
        values[name] = tuple(float(v) for v in value.split(",")) if name == "widen" else float(value)
    return replace(TipRuleWeights(), **values)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--candidate", type=Path, required=True, help="the follower's candidate file (the base)")
    parser.add_argument("--candidate-out", type=Path, required=True, help="where the re-laid candidate file goes")
    parser.add_argument("--set", dest="which", default="words", help="the fixture set the candidate was run on")
    parser.add_argument("--style", default="suetterlin")
    parser.add_argument("--fixtures", type=Path, default=DEFAULT_FIXTURES_DIR)
    parser.add_argument("--ids", nargs="*", help="only these specimens; the others are left out of the output")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--weight", action="append", default=[], metavar="NAME=VALUE")
    add_expect_root_argument(parser)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.candidate.resolve() == args.candidate_out.resolve():
        raise SystemExit("--candidate-out must not be the base file: the base of a round stays as it is")
    started = time.perf_counter()
    root = fixture_root_for(args.which, style=args.style, fixtures_root=args.fixtures)
    announce_roots([root], args.expect_root)
    payload = json.loads(args.candidate.read_text())
    cases = iter_fixture_word_cases(which=args.which, style=args.style, only=args.ids, fixtures_root=args.fixtures)
    out = tip_rule_payload(payload, cases, weights_from_overrides(args.weight), jobs=max(1, args.jobs))
    named = {name for row in out["rows"] for name in (row["specimen_id"], row.get("word"))}
    unmatched = [name for name in args.ids or [] if name not in named]
    if unmatched or not out["rows"]:
        raise SystemExit(f"no row matched{': ' + ', '.join(unmatched) if unmatched else ''} — nothing written")
    args.candidate_out.parent.mkdir(parents=True, exist_ok=True)
    args.candidate_out.write_text(json.dumps(out, ensure_ascii=False))
    for row in out["rows"]:
        c = row["meta"]["tip_rule"]
        print(
            f"  {row['specimen_id']:<12} zones {c['zones']:3d} corners {c['corners']:3d} curves {c['curves']:3d}"
            f" kept {c['kept']:3d} refused {c['refused']:3d}"
        )
    done = {row["specimen_id"] for row in out["rows"]}
    left_out = [row["specimen_id"] for row in payload["rows"] if row["specimen_id"] not in done]
    if left_out and not args.ids:
        print(f"!! {len(left_out)} row(s) without a case in this root are NOT in the output: {', '.join(left_out)}")
    print(f"wrote {args.candidate_out} ({len(out['rows'])} rows) in {time.perf_counter() - started:.1f}s")


__all__ = [
    "LABEL_SUFFIX",
    "STEP_PX",
    "Ink",
    "Piece",
    "TipRuleWeights",
    "move_spans",
    "passes_other_side",
    "relay_row",
    "relay_stroke",
    "relay_word",
    "tip_rule_payload",
    "total_turning_deg",
    "true_runs",
    "untrusted",
    "weights_from_overrides",
    "winding_number",
]


if __name__ == "__main__":
    main()
