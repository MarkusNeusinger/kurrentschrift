"""Shaped coverage bookkeeping + strip-plan invariants of the Eigenhand tools."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from core.eigenhand import coverage
from core.eigenhand import plan as plan_mod
from core.eigenhand.plan import STREIFEN_JSON
from core.shaping import FUGE, strip_fugen
from tools.eigenhand import pool, progression, universe
from tools.eigenhand.corpus import (
    EVERYDAY_WORDS,
    PINNED_FIRST,
    REFERENCE_WORDS,
    everyday_floors,
    pool_entries,
    shaping_form,
)


REPO_ROOT = Path(__file__).resolve().parents[1]

# The committed plan as it stood BEFORE the reference-word pin wave of
# 2026-09-19: strips S0001–S0181, i.e. waves 0–2 plus the `Kurrentschrift`
# pin. Append-never makes this digest permanent — every later wave appends
# beyond it and leaves it alone. A failure here means a frozen strip was
# rewritten; re-recording the constant would hide the very accident it exists
# to catch (proposal §12 Prüfstein 4).
FROZEN_PREFIX_STRIPS = 181
FROZEN_PREFIX_SHA256 = "be4aacf5f910e372d9541d457b03b3962c53f8205f23658d695b23caf9a3971e"
# The shaping form of every word on those strips, under the same rule (§4). The
# plan is the only place that still knows the form of a word that has left the
# curation, so nothing else can notice when it is lost.
FROZEN_PREFIX_FORMS_SHA256 = "744efd77e62a20e0e71b855549860e3d34cb96371518eb6a0a8f6e2315661696"

# The wave the reference words were pinned in, and the words the plan pins in
# total. RECORDED, not derived: deriving the expectation from the plan makes
# the assertion self-satisfying — un-pinning a strip would drop its word from
# both sides and the test would still pass. `pool pin` skips a word the plan
# already carries ("write this early", not "write this again", proposal §4),
# so this is PINNED_FIRST minus what the earlier waves had. A later pin run
# appends to this list on purpose; it never rewrites it.
REFERENCE_PIN_WAVE = 4
PINNED_WORDS = ["Kurrentschrift", "lesen", "denen", "Wer", "die", "laden", "unter", "will"]

# Planned words whose Fuge the curation has corrected since. The plan has to keep
# the form it froze (append-never, proposal §4), so the two differ on purpose
# and the word is named here. Any other difference is a wave that was committed
# without its `forms`.
RESHAPED_SINCE_PLANNED: set[str] = set()


def _digest(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def _prefix(plan: dict, count: int) -> dict[str, dict]:
    ids = sorted(plan["strips"], key=lambda sid: int(sid[1:]))[:count]
    return {sid: plan["strips"][sid] for sid in ids}


class TestShapedJoins:
    """Coverage runs on SHAPED glyph keys, never raw characters."""

    def test_ligature_swallows_the_raw_pair(self):
        joins = coverage.join_items("Buch")
        assert "u>ch" in joins
        assert "c>h" not in joins

    def test_sz_carries_no_s_join(self):
        joins = coverage.join_items("Fuß")
        assert joins == ["F>u", "u>sz"]

    def test_fuge_forces_round_s_and_blocks_ligature(self):
        joins = coverage.join_items("Haus|tür")
        assert "u>s" in joins  # round s, not longs
        assert "s>t" in joins  # separate letters — the ſt ligature is blocked
        assert not any("longst" in j for j in joins)

    def test_longst_ligature_inside_a_morpheme(self):
        assert "e>longst" in coverage.join_items("fest")

    def test_digits_and_punctuation_contribute_nothing(self):
        assert coverage.join_items("1922") == []
        assert coverage.join_items("Haus,") == ["H>a", "a>u", "u>s"]

    def test_positions_come_from_shaping(self):
        items = coverage.glyph_position_items("lesen")
        assert items == ["l@initial", "e@medial", "longs@medial", "e@medial", "n@final"]


class TestTargets:
    def test_floor_and_ceiling(self):
        assert coverage.target_for_weight(0.0, 100.0) == coverage.TARGET_FLOOR
        assert coverage.target_for_weight(100.0, 100.0) == coverage.TARGET_CEIL

    def test_sqrt_scaling_between(self):
        quarter = coverage.target_for_weight(25.0, 100.0)  # sqrt(0.25) = 0.5
        assert quarter == round(coverage.TARGET_FLOOR + 0.5 * (coverage.TARGET_CEIL - coverage.TARGET_FLOOR))


class TestStripPlan:
    UNIVERSE = {"l>e": 100.0, "e>longs": 50.0, "e>n": 80.0, "d>a": 30.0, "a>s": 20.0, "e@medial": 90.0}

    def test_build_is_deterministic(self):
        plan_a, _ = pool.build_wave({"format": 1, "waves": [], "strips": {}}, 3, dict(self.UNIVERSE))
        plan_b, _ = pool.build_wave({"format": 1, "waves": [], "strips": {}}, 3, dict(self.UNIVERSE))
        assert plan_a == plan_b

    def test_append_never_guard_raises_on_mutation(self):
        before = {
            "format": 1,
            "waves": [{"wave": 0, "strips": ["S0001"]}],
            "strips": {"S0001": {"wave": 0, "words": ["lesen"]}},
        }
        after = json.loads(json.dumps(before))
        after["strips"]["S0001"]["words"] = ["anders"]
        with pytest.raises(SystemExit, match="append-never"):
            pool.verify_immutable(before, after)

    def test_appending_a_wave_keeps_existing_strips_verbatim(self):
        plan, _ = pool.build_wave({"format": 1, "waves": [], "strips": {}}, 2, dict(self.UNIVERSE))
        frozen = json.loads(json.dumps(plan["strips"]))
        plan2, _ = pool.build_wave(plan, 2, dict(self.UNIVERSE))
        for sid, strip in frozen.items():
            assert plan2["strips"][sid] == strip
        assert len(plan2["waves"]) == 2
        new_ids = plan2["waves"][1]["strips"]
        assert new_ids and all(sid not in frozen for sid in new_ids)

    def test_committed_wave0_is_wellformed(self):
        plan = json.loads(STREIFEN_JSON.read_text(encoding="utf-8"))
        assert plan["format"] == plan_mod.PLAN_FORMAT
        ids = sorted(plan["strips"], key=lambda s: int(s[1:]))
        assert ids[0] == "S0001"
        assert [int(s[1:]) for s in ids] == list(range(1, len(ids) + 1))  # dense numbering
        assert all(plan["strips"][sid]["words"] for sid in ids)
        listed = [sid for wave in plan["waves"] for sid in wave["strips"]]
        assert sorted(listed) == sorted(ids)

    def test_a_pin_appends_a_leading_strip_and_moves_nothing(self):
        plan = {
            "format": 1,
            "waves": [{"wave": 0, "strips": ["S0001", "S0002"]}],
            "strips": {"S0001": {"wave": 0, "words": ["lesen"]}, "S0002": {"wave": 0, "words": ["das"]}},
            "forms": {},
            "pins": [],
        }
        frozen = json.loads(json.dumps(plan["strips"]))
        plan, pinned = pool.pin_words(plan, ["Kurrentschrift"])
        assert pinned["strips"] and pinned["pinned"] == ["Kurrentschrift"]
        for sid, strip in frozen.items():
            assert plan["strips"][sid] == strip, "a pin rewrote a frozen strip"
        new = pinned["strips"][0]
        assert plan_mod.ordered_strips(plan)[0] == new, "the pinned strip does not lead the plan"
        assert plan_mod.ordered_strips(plan)[1:] == sorted(frozen, key=lambda sid: int(sid[1:]))
        assert plan["strips"][new]["words"] == ["Kurrentschrift"]

    def test_every_pinned_word_gets_a_strip_of_its_own(self):
        # Short pins would fit one row together — they still get a row each:
        # a pinned word is written for its own sake and gets the full row
        # width, and "its own strip" has to stay true beyond the first pin.
        plan = {"format": 1, "waves": [], "strips": {}, "forms": {}, "pins": []}
        plan, pinned = pool.pin_words(plan, ["das", "lesen"])
        assert [plan["strips"][sid]["words"] for sid in pinned["strips"]] == [["das"], ["lesen"]]
        assert plan["pins"] == pinned["strips"] == plan_mod.ordered_strips(plan)

    def test_a_word_already_planned_is_not_pinned_again(self):
        plan = {"format": 1, "waves": [], "strips": {"S0001": {"wave": 0, "words": ["Kurrentschrift"]}}, "pins": []}
        plan, pinned = pool.pin_words(plan, ["Kurrentschrift"])
        assert pinned["strips"] == [] and pinned["skipped"] == ["Kurrentschrift"]
        assert plan["pins"] == []

    def test_pinning_a_word_the_pool_does_not_carry_is_refused(self):
        # The plan is the API's only word source — an uncurated word would
        # reach paper without a shaping form and the Bestand without an entry.
        with pytest.raises(SystemExit, match="Wortvorrat"):
            pool.pin_words({"format": 1, "waves": [], "strips": {}}, ["Kurrenzschrifd"])

    def test_the_committed_plan_pins_what_the_curation_pins(self):
        plan = plan_mod.load_plan()
        pinned_words = [word for sid in plan_mod.pinned_strips(plan) for word in plan["strips"][sid]["words"]]
        # The recorded fact first: exactly these words lead the plan. It is no
        # longer a plain `== PINNED_FIRST` because the reference words joined
        # that list and `pool pin` skips the ones the plan already carries
        # (proposal §4) — but the expectation stays a literal, so un-pinning a
        # strip fails loudly instead of quietly shrinking both sides.
        assert pinned_words == PINNED_WORDS
        # And the link this test is named for, robust against a later wave:
        # every pinned word comes from the curation, in curation order, and no
        # curated pin is missing from the plan altogether — pinned or already
        # planned, never neither.
        assert pinned_words == [word for word in PINNED_FIRST if word in set(pinned_words)]
        planned = {word for strip in plan["strips"].values() for word in strip["words"]}
        assert not [word for word in PINNED_FIRST if word not in planned]
        assert plan_mod.ordered_strips(plan)[: len(plan["pins"])] == plan["pins"]

    def test_the_frozen_prefix_of_the_committed_plan_is_byte_identical(self):
        plan = plan_mod.load_plan()
        assert len(plan["strips"]) >= FROZEN_PREFIX_STRIPS
        prefix = _prefix(plan, FROZEN_PREFIX_STRIPS)
        assert _digest(prefix) == FROZEN_PREFIX_SHA256
        forms = {word: plan_mod.shaping_form_of(plan, word) for strip in prefix.values() for word in strip["words"]}
        assert _digest(forms) == FROZEN_PREFIX_FORMS_SHA256, "a word on a frozen strip has lost or changed its form"

    def test_the_reference_pin_wave_only_appended(self):
        # Q17 (owner, 2026-09-18): one appended strip per reference word the
        # plan did not carry yet, each leading the queue, each its own row.
        # Selected by WAVE, not by strip number: the doc foresees further pin
        # runs (§4), and those append beyond S0188 without saying anything
        # about this wave.
        plan = plan_mod.load_plan()
        appended = [sid for sid in plan["pins"] if plan["strips"][sid]["wave"] == REFERENCE_PIN_WAVE]
        assert [plan["strips"][sid]["words"] for sid in appended] == [
            ["lesen"],
            ["denen"],
            ["Wer"],
            ["die"],
            ["laden"],
            ["unter"],
            ["will"],
        ]

    def test_every_reference_word_is_on_a_strip(self):
        # The point of the pin: every reference word gets an own-hand strip.
        # Either the pin wave put it on one or an earlier wave already had it
        # — never neither. (Only the dev-split words have a plate sample on
        # top of that; `lesen` and `denen` are not on the 1922 plate.)
        plan = plan_mod.load_plan()
        planned = {word for strip in plan["strips"].values() for word in strip["words"]}
        assert not [word for word in REFERENCE_WORDS if word not in planned]

    def test_the_reference_words_are_the_section_9_words_plus_the_dev_split(self):
        # Pinned literally, because the derivation strips the occurrence
        # suffix of a repeated specimen (`und-3` → `und`) and a silent change
        # there would quietly re-cut what gets written.
        assert REFERENCE_WORDS == [
            "lesen",
            "das",
            "denen",
            "Galoppieren",
            "Wer",
            "die",
            "laden",
            "linken",
            "mit",
            "muß",
            "und",
            "unter",
            "will",
            "zwei",
        ]

    def test_only_the_dev_split_words_have_a_plate_sample(self):
        # The docs promise the three-way comparison (Platte · Eigenhand ·
        # rendering) for the dev-split words and a two-way one for `lesen` and
        # `denen`, which the 1922 plate does not write. Pinned against the
        # committed sidecar so that sentence cannot drift away from the data.
        sidecar = json.loads((REPO_ROOT / "data/sources/suetterlin-1922/words.json").read_text(encoding="utf-8"))
        on_plate = {row["word"] for row in sidecar["words"]}
        assert [word for word in REFERENCE_WORDS if word not in on_plate] == ["lesen", "denen"]

    def test_every_reference_word_is_curated_outside_the_pin_layer(self):
        # The pin rows carry no era/lang/note because an earlier layer already
        # glosses every reference word — and `pool_entries()` keeps the first
        # writer's gloss, so a second one would be dropped. That claim needs a
        # tripwire: `_PIN_ENTRIES` injects the reference words into the pool
        # itself, so `pool.pin_words`' uncurated-word guard can never fire for
        # them. A re-baselined dev split would otherwise put an unglossed word
        # straight onto a strip and freeze its shaping form.
        tags = {entry["word"]: entry["tags"] for entry in pool_entries()}
        assert not [word for word in REFERENCE_WORDS if tags[word] == ["pin"]]

    def test_the_plan_carries_every_shaping_form_it_needs(self):
        # The plan is the API's ONLY word source: a reader without the
        # curation module must still shape `Amtszeit` as `Amts|zeit`. The
        # curation may move on and the plan may not (proposal §4), so a word
        # that has left the pool only has to keep a form of itself.
        plan = plan_mod.load_plan()
        planned = {word for strip in plan["strips"].values() for word in strip["words"]}
        frozen = {word: plan_mod.shaping_form_of(plan, word) for word in planned}
        assert not [word for word, form in frozen.items() if strip_fugen(form) != word]

        curated = {entry["word"]: shaping_form(entry) for entry in pool_entries() if entry["word"] in planned}
        assert any(FUGE in form for form in curated.values()), "no curated Fugen word is planned: nothing to compare"
        reshaped = {word for word, form in curated.items() if frozen[word] != form}
        named = RESHAPED_SINCE_PLANNED & set(curated)
        assert not reshaped - named, "a wave without its `forms`, or a corrected Fuge to name in RESHAPED_SINCE_PLANNED"
        assert not named - reshaped, "the plan took over a corrected Fuge: a planned strip was reshaped"


class TestDetachedGlyphs:
    """Digits and punctuation carry glyph-position Soll but never joins."""

    def test_digits_carry_positions_but_no_joins(self):
        assert coverage.join_items("1922") == []
        assert coverage.glyph_position_items("1922") == ["1@initial", "9@medial", "2@medial", "2@final"]

    def test_punctuation_at_a_word(self):
        items = coverage.glyph_position_items("ja!")
        assert "exclam@initial" in items
        assert coverage.join_items("ja!") == ["j>a"]


class TestProgression:
    PLAN = {
        "format": 1,
        "waves": [{"wave": 0, "strips": ["S0001", "S0002", "S0003"]}],
        "strips": {
            "S0001": {"wave": 0, "words": ["lesen"]},
            "S0002": {"wave": 0, "words": ["1922"]},
            "S0003": {"wave": 0, "words": ["Wer"]},
        },
    }

    def test_classify_buckets(self):
        assert progression.classify_key("a") == "klein"
        assert progression.classify_key("longs") == "klein"
        assert progression.classify_key("W") == "gross"
        assert progression.classify_key("Ue") == "gross"
        assert progression.classify_key("ch") == "ligatur"
        assert progression.classify_key("7") == "ziffer"
        assert progression.classify_key("quote-low") == "zeichen"

    def test_checkpoints_are_cumulative_and_include_the_final_partial(self):
        points = progression.checkpoints(self.PLAN, step=2, universe_items=None)
        assert [p["strips"] for p in points] == [2, 3]
        first, last = points
        assert first["glyphs"]["ziffer"] == {"1": 1, "2": 2, "9": 1}
        assert first["glyphs"]["gross"] == {}
        assert last["glyphs"]["gross"] == {"W": 1}
        assert last["glyphs"]["klein"]["e"] == 3  # lesen + Wer
        assert last["joins_distinct"] >= first["joins_distinct"]

    def test_quotas_appear_with_a_universe(self):
        points = progression.checkpoints(self.PLAN, step=3, universe_items={"l>e": 10.0, "x>y": 5.0})
        quotas = points[-1]["quotas"]
        assert 0.0 < quotas["erstbeleg_weighted"] < 1.0  # l>e covered, x>y not
        assert quotas["erstbeleg"] <= 1.0


class TestGlyphFloor:
    """Every glyph key is planned at least GLYPH_MIN_PLANNED times (owner rule)."""

    @staticmethod
    def _reachable_keys() -> set[str]:
        """Every glyph key any Wortvorrat word can supply — the honest universe."""
        keys: set[str] = set()
        for entry in pool_entries():
            for item in coverage.word_items(shaping_form(entry)):
                if coverage.JOIN_SEP not in item:
                    keys.add(item.split(coverage.POSITION_SEP)[0])
        return keys

    def test_committed_plan_meets_the_floor(self):
        plan = json.loads(STREIFEN_JSON.read_text(encoding="utf-8"))
        points = progression.checkpoints(plan, step=10_000, universe_items=None)
        totals = {key: count for bucket in points[-1]["glyphs"].values() for key, count in bucket.items()}
        # Counted over the reachable keys, not over what the plan happens to
        # contain: a key missing from the plan entirely is the silent failure
        # this floor exists to prevent.
        missing = sorted(self._reachable_keys() - set(totals))
        assert not missing, f"reachable glyphs never planned: {missing}"
        under = {key: totals[key] for key in self._reachable_keys() if totals[key] < pool.GLYPH_MIN_PLANNED}
        assert not under, f"glyphs under the floor: {under}"

    def test_builder_tops_up_starved_glyphs(self):
        # A universe that only rewards l>e would leave rare carriers at one
        # occurrence; phase A2 lifts every glyph to the floor regardless of
        # weight, given enough strips. "Enough" grows with the Wortvorrat —
        # phase A first spends strips covering every reachable item once, and
        # the pool imports the quiz bank (495 → 641 words on 2026-08-29 moved
        # phase A past the old fixed 120) — so the budget is found, not pinned:
        # the smallest rung of a ladder at which the floor is met, under a cap
        # that keeps the property honest (a builder needing more than 400
        # strips for the floor would be a regression, not a bigger pool). A
        # too-small budget is reported in `floor_unmet`, never silently met.
        empty = {"format": 1, "waves": [], "strips": {}}
        plan = stats = None
        for budget in (120, 160, 200, 260, 320, 400):
            plan, stats = pool.build_wave(empty, budget, {"l>e": 100.0})
            if not stats["floor_unmet"]:
                break
        assert plan is not None and stats is not None
        assert stats["floor_unmet"] == [], f"floor unmet even at {budget} strips: {stats['floor_unmet']}"
        points = progression.checkpoints(plan, step=10_000, universe_items=None)
        totals = {key: count for bucket in points[-1]["glyphs"].values() for key, count in bucket.items()}
        # Every reachable key, again — "floor met" must not mean "met among the
        # keys that happened to make it into the plan".
        assert not self._reachable_keys() - set(totals)
        assert min(totals.values()) >= pool.GLYPH_MIN_PLANNED

    def test_unreachable_floor_is_reported_not_silent(self):
        # Too few strips to satisfy the floor: the leftovers must be NAMED in
        # the stats (and warned about), never quietly dropped.
        _plan, stats = pool.build_wave({"format": 1, "waves": [], "strips": {}}, 12, {"l>e": 100.0})
        assert stats["floor_unmet"], "a wave too small to meet the floor must report it"


class TestGrundwortschatz:
    """The everyday words: planted as a wave, kept coming by a floor, interleaved.

    The defect behind all of it (author, 2026-09-21, found by writing the
    first sheets): both builder phases measure a word by the items it carries,
    items grow with word length, so `Schwindsucht` beat `ist` every round.
    Measured on the plan as it stood: of the 50 commonest German words, one
    stood in the first 40 strips.
    """

    def test_a_word_class_listed_twice_keeps_the_higher_floor(self):
        floors = everyday_floors()
        # `sein` is both a possessive pronoun (Kern) and a verb — being needed
        # twice over is not a reason to ask for it less often.
        assert floors["sein"] == max(floors["ist"], floors["gehen"])
        assert set(floors) == set(EVERYDAY_WORDS)

    def test_the_everyday_wave_packs_where_a_pin_does_not(self):
        # A pin gives its word the whole row because the word is singled out;
        # an everyday word earns its place by being ordinary, and four to six
        # of them fit a row — a row each would waste most of a sheet.
        empty = {"format": 2, "waves": [], "strips": {}, "forms": {}, "pins": [], "everyday": []}
        plan, wave = pool.everyday_wave(json.loads(json.dumps(empty)), ["ich", "du", "er", "sie", "es"])
        assert len(wave["strips"]) == 1
        assert plan["strips"][wave["strips"][0]]["words"] == ["ich", "du", "er", "sie", "es"]
        pinned, _ = pool.pin_words(json.loads(json.dumps(empty)), ["das", "lesen"])
        assert len(pinned["pins"]) == 2, "the pin contract is unchanged by the everyday wave"

    def test_the_everyday_wave_appends_and_moves_nothing(self):
        plan = {
            "format": 2,
            "waves": [{"wave": 0, "strips": ["S0001"]}],
            "strips": {"S0001": {"wave": 0, "words": ["Galoppieren"]}},
            "forms": {},
            "pins": [],
            "everyday": [],
        }
        frozen = json.loads(json.dumps(plan["strips"]))
        plan, wave = pool.everyday_wave(plan, ["ich", "du"])
        pool.verify_immutable({"strips": frozen}, plan)
        assert plan["strips"]["S0001"] == frozen["S0001"]
        assert plan["everyday"] == wave["strips"]

    def test_an_already_planned_word_is_not_planted_again(self):
        plan = {
            "format": 2,
            "waves": [],
            "strips": {"S0001": {"wave": 0, "words": ["ich"]}},
            "forms": {},
            "pins": [],
            "everyday": [],
        }
        plan, wave = pool.everyday_wave(plan, ["ich", "du"])
        assert wave["planted"] == ["du"] and wave["skipped"] == ["ich"]

    def test_the_everyday_strips_interleave_rather_than_lead(self):
        # The decision this encodes (owner, 2026-09-21): five everyday rows
        # and two frozen ones, so a seven-row Bogen is mostly writable and
        # still moves the coverage work. A leading BLOCK would only postpone
        # the wall of compounds instead of breaking it up.
        plan = {
            "format": 2,
            "waves": [],
            "strips": {f"S{n:04d}": {"wave": 0, "words": ["x"]} for n in range(1, 13)},
            "forms": {},
            "pins": ["S0001"],
            "everyday": [f"S{n:04d}" for n in range(2, 10)],
        }
        assert plan_mod.EVERYDAY_PATTERN == (5, 2)
        assert plan_mod.ordered_strips(plan) == [
            "S0001",  # the pin still leads, whatever else is ordered
            "S0002", "S0003", "S0004", "S0005", "S0006",  # five everyday
            "S0010", "S0011",  # two frozen
            "S0007", "S0008", "S0009",  # the everyday block runs out
            "S0012",  # and the rest simply streams on
        ]  # fmt: skip

    def test_a_zero_chunk_is_refused_before_it_hangs(self):
        # Copilot, PR #651: a zero freezes that list's cursor, so once the
        # OTHER list is exhausted the loop condition stays true and nothing
        # advances — a hang, not a wrong order, and the constant is meant to
        # be adjustable. Refuse it where it is read, not where it spins.
        for pattern in [(5, 0), (0, 2), (0, 0), (-1, 2)]:
            with pytest.raises(ValueError, match="positive chunk sizes"):
                plan_mod._interleave(["a"], ["b"], pattern)

    def test_a_plan_without_the_block_orders_exactly_as_before(self):
        # Additive, like `pins` — which is why the plan format stays 2.
        plan = {
            "format": 2,
            "waves": [],
            "strips": {f"S{n:04d}": {"wave": 0, "words": ["x"]} for n in range(1, 6)},
            "pins": [],
        }
        assert plan_mod.ordered_strips(plan) == ["S0001", "S0002", "S0003", "S0004", "S0005"]

    def test_a_strip_cannot_be_both_pinned_and_everyday(self):
        plan = {
            "format": 2,
            "waves": [],
            "strips": {f"S{n:04d}": {"wave": 0, "words": ["x"]} for n in range(1, 4)},
            "pins": ["S0001"],
            "everyday": ["S0001", "S0002"],
        }
        ordered = plan_mod.ordered_strips(plan)
        assert ordered == ["S0001", "S0002", "S0003"]
        assert len(ordered) == len(set(ordered)), "a strip appeared twice in plan order"

    @staticmethod
    def _wave_words(budget: int) -> set[str]:
        empty = {"format": 1, "waves": [], "strips": {}}
        plan, _ = pool.build_wave(empty, budget, dict(TestStripPlan.UNIVERSE))
        return {word for strip in plan["strips"].values() for word in strip["words"]}

    def test_the_floor_plants_what_coverage_would_never_pick(self):
        # The failure probe, both directions: with the floor the commonest
        # words reach the plan, and WITHOUT it — same universe, same budget —
        # they do not. Without both halves this would still pass on a phase A0
        # deleted down to a no-op. Measured: 98 everyday words against 16.
        planned = self._wave_words(60)
        floors = pool.everyday_floors
        pool.everyday_floors = dict  # type: ignore[assignment]
        try:
            bare = self._wave_words(60)
        finally:
            pool.everyday_floors = floors

        assert sum(1 for word in EVERYDAY_WORDS if word in planned) > 60
        assert sum(1 for word in EVERYDAY_WORDS if word in bare) < 40, "coverage alone already plants them"
        commonest = ["ich", "ist", "und", "der"]
        assert not [word for word in commonest if word not in planned]
        assert not [word for word in commonest if word in bare]

    def test_the_floor_runs_before_the_coverage_phase(self):
        # Placement is the fix, not an implementation detail: phase A can eat
        # a whole wave on its own (covering every reachable item takes a few
        # hundred strips), so a floor queued behind it starves in exactly the
        # waves that matter. A wave too small for phase A to finish must still
        # deliver everyday words.
        small = self._wave_words(12)
        assert sum(1 for word in EVERYDAY_WORDS if word in small) >= 10

    def test_the_floor_pays_the_shortest_debts_first(self):
        # Equal debt is broken by word length, so an early sheet fills with
        # `ich · er · sie` rather than `unterwegs`. Ranking by coverage here
        # would reproduce the very bias the phase exists to undo. Read off the
        # LEADING strips, which is where the floor's own output lands: the
        # later ones carry phase A and B words, everyday ones among them.
        plan, _ = pool.build_wave({"format": 1, "waves": [], "strips": {}}, 12, dict(TestStripPlan.UNIVERSE))
        opening = [word for sid in ["S0001", "S0002", "S0003"] for word in plan["strips"][sid]["words"]]
        assert not [word for word in opening if word not in set(EVERYDAY_WORDS)]
        assert max(len(word) for word in opening) <= 5

    def test_an_unpaid_floor_is_reported_not_silent(self):
        _plan, stats = pool.build_wave({"format": 1, "waves": [], "strips": {}}, 60, dict(TestStripPlan.UNIVERSE))
        assert stats["everyday_open"] > 0, "a 60-strip wave cannot pay off the whole floor — say so"

    def test_the_floor_leaves_room_for_the_build_out(self):
        # Bounded on purpose: the standing debt is hundreds of word slots, and
        # paying it in one wave would buy the everyday words at the price of
        # the coverage build-out. At most a third of a wave.
        plan, _ = pool.build_wave({"format": 1, "waves": [], "strips": {}}, 60, dict(TestStripPlan.UNIVERSE))
        everyday = set(EVERYDAY_WORDS)
        words = [word for strip in plan["strips"].values() for word in strip["words"]]
        share = sum(1 for word in words if word in everyday) / len(words)
        assert share < 0.75, f"phase A3 crowded out the build-out: {share:.0%} everyday words"

    def test_the_committed_plan_carries_every_everyday_word(self):
        plan = plan_mod.load_plan()
        planned = {word for strip in plan["strips"].values() for word in strip["words"]}
        missing = [word for word in EVERYDAY_WORDS if word not in planned]
        assert not missing, f"Grundwortschatz words the plan never asks for: {missing}"

    def test_the_committed_queue_starts_writable(self):
        # The regression guard for the complaint itself. Before the everyday
        # wave the first five sheets after the pins averaged 7.0 letters per
        # word with 13 % of them four letters or shorter; the thresholds are
        # set where a return of the old head would trip them, not at the
        # measured values.
        plan = plan_mod.load_plan()
        pinned = set(plan_mod.pinned_strips(plan))
        queue = [sid for sid in plan_mod.ordered_strips(plan) if sid not in pinned][:35]
        words = [word for sid in queue for word in plan["strips"][sid]["words"]]
        short = sum(1 for word in words if len(word) <= 4) / len(words)
        average = sum(len(word) for word in words) / len(words)
        assert short > 0.40, f"only {short:.0%} of the first sheets are short words"
        assert average < 6.0, f"the first sheets still average {average:.1f} letters per word"

    def test_the_everyday_wave_only_appended_to_the_committed_plan(self):
        # `pool everyday` appends one wave per run that finds a new word, so the
        # block is all everyday waves in plan order, however many there are.
        plan = plan_mod.load_plan()
        waves = [wave["strips"] for wave in plan["waves"] if wave.get("everyday")]
        assert waves and plan["everyday"] == [sid for strips in waves for sid in strips]
        assert min(int(sid[1:]) for sid in plan["everyday"]) > FROZEN_PREFIX_STRIPS


class TestProgressionCli:
    def test_a_step_of_zero_is_refused_before_it_reaches_range(self):
        # range(step, n, 0) raises deep inside checkpoints(); the CLI says so.
        with pytest.raises(SystemExit):
            progression.main(["--step", "0", "--no-universe"])


class TestUniverseFormat:
    """The weight table is a local artefact — a format bump must be loud."""

    def test_a_foreign_format_is_refused(self, tmp_path):
        path = tmp_path / "uebergangsraum.json"
        path.write_text(json.dumps({"format": 99, "items": {}}), encoding="utf-8")
        with pytest.raises(SystemExit, match="unsupported format"):
            universe.load_universe(path)

    def test_the_current_format_loads(self, tmp_path):
        path = tmp_path / "uebergangsraum.json"
        path.write_text(json.dumps({"format": universe.UNIVERSE_FORMAT, "items": {"l>e": 1.0}}), encoding="utf-8")
        assert universe.load_universe(path)["items"] == {"l>e": 1.0}


class TestMatchesItem:
    """The way from a coverage cell to the written words that hold it."""

    ITEMS = ["l>e", "e>s", "l@initial", "e@medial", "s@final"]

    def test_a_bare_key_stands_for_the_glyph_in_every_position(self):
        assert coverage.matches_item("e", self.ITEMS)
        assert coverage.matches_item("s", self.ITEMS)
        assert not coverage.matches_item("a", self.ITEMS)

    def test_a_positioned_key_and_a_join_match_exactly(self):
        assert coverage.matches_item("e@medial", self.ITEMS)
        assert not coverage.matches_item("e@final", self.ITEMS)
        assert coverage.matches_item("l>e", self.ITEMS)
        assert not coverage.matches_item("e>l", self.ITEMS)

    def test_a_bare_key_never_matches_a_join_and_a_prefix_is_not_a_key(self):
        # `l` is in `l>e`, but the join has its own cell; and `longs` must
        # not light up for `l` just because it starts with it.
        assert not coverage.matches_item("l", ["l>e"])
        assert not coverage.matches_item("l", ["longs@medial"])
        assert coverage.matches_item("longs", ["longs@medial"])

    def test_a_filter_takes_bare_keys_the_soll_universe_never_holds(self):
        assert not coverage.is_item_key("e")
        assert coverage.is_item_filter("e")
        assert coverage.is_item_filter("quote-low")
        assert coverage.is_item_filter("e@medial") and coverage.is_item_filter("l>e")
        for bad in ("a b", "", "e@", "l>", "ä", "e@somewhere"):
            assert not coverage.is_item_filter(bad), bad
