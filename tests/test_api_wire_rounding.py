"""The 4-decimal wire contract of the `/write` render payloads.

`docs/reference/write-api.md` states that every number in a render payload is
rounded to four decimals, and `core/pipeline.py` holds that for what it stores.
Composition does not round, so `/write/word` shipped a third of its numbers as
float64 noise (`0.015600000000000001`) — bytes below the contract's own
resolution on the API's most-requested route. `core.rounding` is the walk that
puts the contract back on at serialisation; this suite pins it in three places:
the pure function, the `_geometry_response` boundary that calls it, and the
served responses.
"""

from __future__ import annotations

import re
import threading

import pytest
from fastapi import Response

from core.rounding import WIRE_DECIMALS, round_wire_numbers
from core.shaping import glyph_keys_of, shape_text
from tests.api_harness import Harness


# Every JSON number literal with a fractional part; the group is the fraction.
_FRACTION = re.compile(rb"-?\d+\.(\d+)")


def _over_contract(body: bytes) -> list[bytes]:
    """Number literals in `body` carrying more decimals than the contract."""
    return [m.group(0) for m in _FRACTION.finditer(body) if len(m.group(1)) > WIRE_DECIMALS]


def test_round_wire_numbers_walks_containers_and_spares_non_floats():
    payload = {
        "items": [{"centerline": [[0.015600000000000001, 1.3921424233232222]], "n": 240, "gap": True}],
        "text": "lesen",
        "missing": [],
        "bounds": (0.12345678, -0.98765432),
        "meta": None,
    }
    assert round_wire_numbers(payload) == {
        "items": [{"centerline": [[0.0156, 1.3921]], "n": 240, "gap": True}],
        "text": "lesen",
        "missing": [],
        # A tuple becomes a list, which is what JSON makes of it anyway.
        "bounds": [0.1235, -0.9877],
        "meta": None,
    }


def test_round_wire_numbers_is_idempotent():
    """`/write/glyphs` is already rounded by the pipeline, so a second pass
    must not move a single byte of it."""
    once = round_wire_numbers({"a": [0.1234567, 0.1], "b": {"c": -0.00005}})
    assert round_wire_numbers(once) == once


def test_geometry_response_rounds_before_serialising():
    """The boundary itself — the same place the Cache-Control header sits."""
    from api.routers.write import _geometry_response

    res = _geometry_response({"items": [{"centerline": [[0.015600000000000001, 1.3921424233232222]]}]})
    assert res.body == b'{"items":[{"centerline":[[0.0156,1.3921]]}]}'


def test_geometry_response_bytes_are_pinned():
    """The exact bytes orjson wrote before it was dropped (2026-12): compact, key order kept, UTF-8 unescaped,
    ints without a fraction. The edge keeps an answer for a day, so a serialiser that moved them would mix two
    spellings of one word."""
    from api.routers.write import _geometry_response

    res = _geometry_response(
        {
            "text": 'Müſſen "\\\x01\n',
            "items": [{"lift": False, "stroke_width": 1.0, "centerline": [[-0.0, 0.0001], [-0.00001, 12]]}],
            "meta": None,
            "missing": ["\U0001f58b", "/"],
        }
    )
    expected = (
        '{"text":"Müſſen \\"\\\\\\u0001\\n",'
        '"items":[{"lift":false,"stroke_width":1.0,"centerline":[[-0.0,0.0001],[-0.0,12]]}],'
        '"meta":null,"missing":["\U0001f58b","/"]}'
    )
    assert res.body == expected.encode()
    assert res.headers["content-type"] == "application/json"


@pytest.mark.parametrize("broken", [float("nan"), float("inf")])
async def test_a_non_finite_number_is_a_500_the_browser_can_read(
    api: Harness, monkeypatch: pytest.MonkeyPatch, broken: float
):
    """`NaN` is not JSON, and a silent `null` would sit at the edge for a day. The refusal carries the CORS header,
    which the handler for unhandled errors cannot add: without it the SPA sees a network error and retries."""
    from api.routers import write

    async def broken_word(*_args: object, **_kwargs: object) -> dict:
        return {"items": [{"centerline": [[broken, 0.0]]}]}

    monkeypatch.setattr(write, "compose_word_payload", broken_word)
    _, source_id = await api.seed_style_and_source()
    origin = "https://kurrentschrift.ink"
    res = await api.client.request(
        "GET", f"/sources/{source_id}/write/word", params={"text": "lesen"}, headers={"Origin": origin}
    )
    assert res.status == 500
    assert res.json() == {"detail": "internal server error"}
    assert res.headers["cache-control"] == "private, no-store"
    assert res.headers["access-control-allow-origin"] == origin


async def test_every_render_route_serialises_off_the_event_loop(api: Harness, monkeypatch: pytest.MonkeyPatch):
    """The rounding walk and the encoder take up to 80 ms for the largest batches, and the one worker serves every
    other visitor from the same event loop."""
    from api.routers import write

    on_the_loop: list[bool] = []
    serialise = write._geometry_response

    def spy(content: dict) -> Response:
        on_the_loop.append(threading.current_thread() is threading.main_thread())
        return serialise(content)

    monkeypatch.setattr(write, "_geometry_response", spy)
    style_id, source_id = await api.seed_style_and_source(width_resolver="constant")
    await api.seed_template(style_id, source_id, "e", "e")
    routes: list[tuple[str, dict | None]] = [
        ("glyphs", {"keys": "e"}),
        ("glyphs/e", None),
        ("word", {"text": "e"}),
        ("word/e", None),
    ]
    for route, params in routes:
        res = await api.client.request("GET", f"/sources/{source_id}/write/{route}", params=params)
        assert res.status == 200, route
    assert on_the_loop == [False] * len(routes)


async def test_write_word_response_holds_the_four_decimal_contract(api: Harness):
    style_id, source_id = await api.seed_style_and_source()
    word = "lesen"
    # Through the real shaper, so the seed always covers whatever `lesen`
    # shapes into (the long-s rule turns its `s` into `longs`).
    for key in glyph_keys_of(shape_text(word)):
        await api.seed_template(style_id, source_id, key, key)

    res = await api.client.request("GET", f"/sources/{source_id}/write/word", params={"text": word})
    assert res.status == 200
    assert res.json()["missing"] == []
    # Non-vacuity: a composed word is thousands of numbers, not a handful.
    assert len(_FRACTION.findall(res.body)) > 500
    assert _over_contract(res.body) == []


async def test_write_glyphs_response_holds_the_four_decimal_contract(api: Harness):
    """The batch read was already inside the contract except for the fluent
    widening's `advance`/`exit_pt`; the walk closes that too, and rounds
    nothing else — its bytes are otherwise unchanged."""
    style_id, source_id = await api.seed_style_and_source(width_resolver="constant")
    await api.seed_template(style_id, source_id, "e", "e")

    res = await api.client.request("GET", f"/sources/{source_id}/write/glyphs", params={"keys": "e"})
    assert res.status == 200
    assert len(_FRACTION.findall(res.body)) > 100
    assert _over_contract(res.body) == []
