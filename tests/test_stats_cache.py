"""The statistics' process cache (`api/stats_cache.py`): kept answers with a background refresh, one query per key
at a time, and a failure kept for `RETRY_AFTER_S` so an outage does not send every load to the service."""

from __future__ import annotations

import asyncio
from collections.abc import Iterator

import pytest

from api import stats_cache
from api.stats_cache import RETRY_AFTER_S, StatsUnavailable, cached


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def clock(monkeypatch) -> Iterator[Clock]:
    fake = Clock()
    monkeypatch.setattr(stats_cache, "clock", fake)
    stats_cache.clear()
    yield fake
    stats_cache.clear()


class Factory:
    def __init__(self, *answers: object) -> None:
        self.answers = list(answers)
        self.calls = 0

    async def __call__(self) -> object:
        self.calls += 1
        answer = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        if isinstance(answer, Exception):
            raise answer
        return answer


async def _drain() -> None:
    """Let the background refreshes run."""
    for _ in range(3):
        await asyncio.sleep(0)


async def test_an_answer_is_kept_until_refresh(clock: Clock) -> None:
    factory = Factory("a", "b")
    assert await cached("k", factory, refresh_after=60, expire_after=600) == "a"
    clock.now += 59
    assert await cached("k", factory, refresh_after=60, expire_after=600) == "a"
    assert factory.calls == 1


async def test_a_stale_answer_is_served_at_once_and_refreshed_once_in_the_background(clock: Clock) -> None:
    factory = Factory("a", "b")
    await cached("k", factory, refresh_after=60, expire_after=600)
    clock.now += 61
    assert await cached("k", factory, refresh_after=60, expire_after=600) == "a"
    assert await cached("k", factory, refresh_after=60, expire_after=600) == "a"
    await _drain()
    assert factory.calls == 2
    assert await cached("k", factory, refresh_after=60, expire_after=600) == "b"


async def test_an_expired_answer_is_not_served(clock: Clock) -> None:
    factory = Factory("a", "b")
    await cached("k", factory, refresh_after=60, expire_after=600)
    clock.now += 601
    assert await cached("k", factory, refresh_after=60, expire_after=600) == "b"


async def test_a_failure_is_kept_for_the_retry_span_then_asked_again(clock: Clock) -> None:
    factory = Factory(RuntimeError("403"), "a")
    with pytest.raises(RuntimeError):
        await cached("k", factory, refresh_after=60, expire_after=600)
    clock.now += RETRY_AFTER_S - 1
    with pytest.raises(StatsUnavailable):
        await cached("k", factory, refresh_after=60, expire_after=600)
    assert factory.calls == 1
    clock.now += 2
    assert await cached("k", factory, refresh_after=60, expire_after=600) == "a"
    assert factory.calls == 2


async def test_the_retry_span_is_within_the_plans_30_to_60_seconds() -> None:
    assert 30 <= RETRY_AFTER_S <= 60


async def test_a_failed_refresh_keeps_the_answer_and_is_not_retried_at_once(clock: Clock) -> None:
    factory = Factory("a", RuntimeError("timeout"), "c")
    await cached("k", factory, refresh_after=60, expire_after=600)
    clock.now += 61
    assert await cached("k", factory, refresh_after=60, expire_after=600) == "a"
    await _drain()
    assert factory.calls == 2
    assert await cached("k", factory, refresh_after=60, expire_after=600) == "a"
    await _drain()
    assert factory.calls == 2  # the failure is kept: no second refresh within the span
    clock.now += RETRY_AFTER_S + 1
    assert await cached("k", factory, refresh_after=60, expire_after=600) == "a"
    await _drain()
    assert await cached("k", factory, refresh_after=60, expire_after=600) == "c"


async def test_a_burst_of_cold_misses_runs_one_query(clock: Clock) -> None:
    release = asyncio.Event()
    calls = 0

    async def slow() -> str:
        nonlocal calls
        calls += 1
        await release.wait()
        return "a"

    waiting = [asyncio.create_task(cached("k", slow, refresh_after=60, expire_after=600)) for _ in range(5)]
    await asyncio.sleep(0)
    release.set()
    assert await asyncio.gather(*waiting) == ["a"] * 5
    assert calls == 1


async def test_a_burst_behind_a_failure_runs_one_query(clock: Clock) -> None:
    release = asyncio.Event()
    calls = 0

    async def failing() -> str:
        nonlocal calls
        calls += 1
        await release.wait()
        raise RuntimeError("timeout")

    waiting = [asyncio.create_task(cached("k", failing, refresh_after=60, expire_after=600)) for _ in range(3)]
    await asyncio.sleep(0)
    release.set()
    results = await asyncio.gather(*waiting, return_exceptions=True)
    assert calls == 1
    assert isinstance(results[0], RuntimeError)
    assert all(isinstance(result, StatsUnavailable) for result in results[1:])


async def test_keys_are_apart_and_expired_ones_are_dropped(clock: Clock) -> None:
    await cached("a", Factory(1), refresh_after=60, expire_after=100)
    await cached("b", Factory(2), refresh_after=60, expire_after=600)
    assert set(stats_cache._values) == {"a", "b"}
    clock.now += 101
    await cached("c", Factory(3), refresh_after=60, expire_after=600)
    assert set(stats_cache._values) == {"b", "c"}
