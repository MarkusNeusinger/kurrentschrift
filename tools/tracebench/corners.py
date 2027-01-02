"""The corner sensor: which turns of the hand's pen a candidate path cuts off.

Where an up and a down stroke fuse, the ink's medial axis turns round before the
pen did. A path that rides it loses the tip by a fraction of an x-height: enough
for `dtw_xh` to move, too little for it to say where, and invisible to `aiou`,
which grades the ink as a whole. This inventory asks one question per corner of
the hand-made trace: does the candidate get there?

A CORNER is a local maximum of the turn between the chords 0.15 xh before and
after a point, above 95° — a tip or a hairpin of the script, not a round bow.
Four counts come out of it, two per direction, because reaching a tip and
putting a tip in the right place are different things:

* MISSED — a hand corner the candidate passes at more than half the pen's width,
  so that the pen-wide line no longer covers the point where the pen turned. Any
  part of the path counts, whether it turns there or not.
* MATCHED — a hand corner with a corner of the candidate within half a pen.
* OFF — a corner of the candidate more than half a pen away from the hand's
  path: a tip pushed out too far, or one the hand never went to.
* FOREIGN — a corner of the candidate with no hand corner within 0.2 xh, on or
  off the hand's path: a tip made up where the hand went straight or round.

Half the pen's width is read per word off the whole-pixel mask, the median depth
of the ink on its skeleton (0.091–0.100 xh on the development words). That is
about a fifth wider than the finer reading `tools.pairlab.tip_rule` works with,
so MISSED is also counted at three quarters and at five quarters of it.

It needs a hand-made trace, so it runs on authored words only, and it reads the
frozen fixtures and candidate files — no DB, no network, no solve. Nothing here
enters the trace bench's own numbers.

    uv run python -m tools.tracebench.corners base.json arm.json
        [--split dev|confirm-a|confirm|all] [--words die,mit]
        [--expect-root <digest-prefix>] [--json out.json]
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from tools.tracebench.candidates import file_provider
from tools.tracebench.metric import resample_by_step
from tools.tracebench.reference import DEFAULT_FIXTURES_DIR, Reference, load_reference
from tools.tracebench.run import find_fixture_root, select_split
from tools.wordbench.roots import add_expect_root_argument, announce_roots


# The turn is read between chords of `CHORD_STEPS` steps on either side: 0.15 xh,
# about one and a half pen half-widths of the 1922 plate, so a bow of pen width's
# radius still reads as a bow.
CORNER_STEP_UNITS = 0.05
CHORD_STEPS = 3
CORNER_MIN_TURN_DEG = 95.0
FOREIGN_RADIUS_UNITS = 0.2
# The candidate is read far finer than the half pen it is compared with.
PATH_STEP_UNITS = 0.01
# MISSED is read at these shares of half a pen as well: the count hangs on the
# threshold, and a verdict that only holds at one of them is no verdict.
NARROW, WIDE = 0.75, 1.25

Strokes = Sequence[Sequence[Sequence[float]]]
COUNTS = ("corners", "missed", "missed_narrow", "missed_wide", "matched", "own", "off", "foreign")


def corner_points(strokes_units: Strokes) -> np.ndarray:
    """`(n, 2)` corners of a path in x-height units, in writing order."""
    found: list[np.ndarray] = []
    k = CHORD_STEPS
    for stroke in strokes_units:
        if not len(stroke):
            continue
        q = resample_by_step(np.asarray(stroke, dtype=float), CORNER_STEP_UNITS)
        if len(q) < 2 * k + 1:
            continue
        u, v = q[k:-k] - q[: -2 * k], q[2 * k :] - q[k:-k]
        norm = np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-9)
        turn = np.degrees(np.arccos(np.clip((u * v).sum(axis=1) / norm, -1.0, 1.0)))
        i = 0
        while i < len(turn):
            if turn[i] <= CORNER_MIN_TURN_DEG:
                i += 1
                continue
            j = i
            while j + 1 < len(turn) and turn[j + 1] > CORNER_MIN_TURN_DEG:
                j += 1
            found.append(q[i + int(np.argmax(turn[i : j + 1])) + k])
            # A second maximum within one chord is the same tip read twice.
            i = j + k + 1
    return np.array(found, dtype=float).reshape(-1, 2)


def _distance(points: np.ndarray, to: np.ndarray) -> np.ndarray:
    """Per point the distance to the nearest of `to` — infinite when there is none."""
    if not len(points) or not len(to):
        return np.full(len(points), np.inf)
    return cKDTree(to).query(points)[0]


def _fine(strokes: Strokes) -> np.ndarray:
    return np.vstack([resample_by_step(np.asarray(s, dtype=float), PATH_STEP_UNITS) for s in strokes if len(s)])


def corner_row(candidate: Strokes, hand: Strokes, pen_half_units: float) -> dict[str, int]:
    """The counts of the module docstring for one word (`COUNTS`)."""
    hand_corners, own = corner_points(hand), corner_points(candidate)
    reached = _distance(hand_corners, _fine(candidate))
    return {
        "corners": len(hand_corners),
        "missed": int((reached > pen_half_units).sum()),
        "missed_narrow": int((reached > NARROW * pen_half_units).sum()),
        "missed_wide": int((reached > WIDE * pen_half_units).sum()),
        "matched": int((_distance(hand_corners, own) <= pen_half_units).sum()),
        "own": len(own),
        "off": int((_distance(own, _fine(hand)) > pen_half_units).sum()),
        "foreign": int((_distance(own, hand_corners) > FOREIGN_RADIUS_UNITS).sum()),
    }


def pen_half_units(reference: Reference, specimen_ids: Sequence[str]) -> dict[str, float]:
    """Half the pen's width per word: the median depth of the ink on its skeleton."""
    from tools.wordlab.cases import iter_fixture_word_cases  # noqa: PLC0415

    return {
        case.id: float(np.median(case.width_map[case.skel])) / reference.entries[case.id].frame.xh
        for case in iter_fixture_word_cases(which="words", style="suetterlin", only=list(specimen_ids))
        if case.width_map is not None and case.skel is not None and case.id in reference.entries
    }


def inventory(
    candidate_path: Path, reference: Reference, ids: Sequence[str]
) -> tuple[dict[str, dict[str, int]], dict[str, str]]:
    """`{specimen_id: corner_row}` over the authored words in `ids`, and the
    words that could not be read, each with its reason — a word that drops out
    makes every sum smaller, which would read as a gain."""
    candidates = file_provider(str(candidate_path))(reference, list(ids))
    half = pen_half_units(reference, ids)
    rows: dict[str, dict[str, int]] = {}
    unread: dict[str, str] = {}
    for specimen_id in ids:
        candidate, entry = candidates.get(specimen_id), reference.entries[specimen_id]
        if candidate is None:
            unread[specimen_id] = "no row in the candidate file"
        elif not candidate.ok:
            unread[specimen_id] = f"{candidate.status}: {candidate.detail}"
        elif specimen_id not in half:
            unread[specimen_id] = "no pen width in the fixtures"
        else:
            rows[specimen_id] = corner_row(
                entry.frame.trace_to_bench(candidate.strokes, candidate.registration_px, candidate.xh_px),
                entry.frame.trace_to_bench(entry.row.strokes, entry.row.registration_px, entry.row.xh_px),
                half[specimen_id],
            )
    return rows, unread


def totals(rows: dict[str, dict[str, int]]) -> dict[str, int]:
    return {key: sum(row[key] for row in rows.values()) for key in COUNTS}


def main() -> None:
    parser = argparse.ArgumentParser(prog="tracebench.corners", description=__doc__.splitlines()[0])
    parser.add_argument("candidates", nargs="+", type=Path, help="tracebench file-provider candidate JSONs")
    parser.add_argument("--split", default="dev", choices=("dev", "confirm-a", "confirm", "all"))
    parser.add_argument("--words", help="comma-separated id/word filter applied on top of the split")
    parser.add_argument("--json", type=Path, help="write the full inventory here")
    add_expect_root_argument(parser)
    args = parser.parse_args()

    root = find_fixture_root(DEFAULT_FIXTURES_DIR, "suetterlin", "words")
    announce_roots([root], args.expect_root)
    reference = load_reference(root)
    ids, warnings = select_split(reference, args.split, args.words)
    for line in warnings:
        print(line)
    if not ids:
        raise SystemExit(f"no words selected (split {args.split!r}, words {args.words!r})")
    out: dict[str, dict[str, dict[str, int]]] = {}
    for path in args.candidates:
        rows, unread = inventory(path, reference, ids)
        out[str(path)] = rows
        t = totals(rows)
        print(
            f"== {path.name} ({len(rows)} of {len(ids)} words · {args.split}): missed {t['missed']} of {t['corners']} "
            f"hand corners (at ¾ pen {t['missed_narrow']}, at 1¼ {t['missed_wide']}) · matched {t['matched']} · "
            f"off {t['off']} and foreign {t['foreign']} of {t['own']} own"
        )
        for specimen_id, row in rows.items():
            print(
                f"  {specimen_id:14s} missed {row['missed']:2d}/{row['corners']:2d}   matched {row['matched']:2d}"
                f"   off {row['off']:2d}   foreign {row['foreign']:2d}"
            )
        for specimen_id, reason in unread.items():
            print(f"!! {specimen_id}: NOT counted — {reason}")
    if len({frozenset(rows) for rows in out.values()}) > 1:
        print("!! the files were read on DIFFERENT words — their sums are not comparable")
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(out, indent=1, ensure_ascii=False))
        print(f"wrote {args.json}")


if __name__ == "__main__":
    main()
