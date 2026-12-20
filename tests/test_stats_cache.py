"""The statistics' process cache (`api/stats_cache.py`): kept answers with a background refresh (also at a new
window), one query per key at a time, a bounded wait for a cold miss, and a failure kept for `RETRY_AFTER_S` (or
the exception's own span) so an outage does not send every load to the service."""

from __future__ import annotations

import asyncio
from collections.abc import Iterator
from typing import Any

import pytest

from api import stats_cache
from api.stats_cache import RETRY_AFTER_S, StatsUnavailable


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
        if isinstance(answer, BaseException):
            raise answer
        return answer


async def cached(key: str, factory: Any, *, window: str = "2026-12-20", **timing: Any) -> Any:
    return await stats_cache.cached(
        key,
        factory,
        window=window,
        refresh_after=timing.get("refresh_after", 60),
        expire_after=timing.get("expire_after", 600),
        wait=timing.get("wait"),
    )


async def _drain() -> None:
    """Let the background refreshes run."""
    for _ in range(5):
        await asyncio.sleep(0)


async def test_an_answer_is_kept_until_refresh(clock: Clock) -> None:
    factory = Factory("a", "b")
    assert await cached("k", factory) == "a"
    clock.now += 59
    assert await cached("k", factory) == "a"
    await _drain()
    assert factory.calls == 1


async def test_a_stale_answer_is_served_at_once_and_refreshed_once_in_the_background(clock: Clock) -> None:
    factory = Factory("a", "b")
    await cached("k", factory)
    clock.now += 61
    assert await cached("k", factory) == "a"
    assert await cached("k", factory) == "a"
    await _drain()
    assert factory.calls == 2
    assert await cached("k", factory) == "b"


async def test_a_new_window_is_refreshed_in_the_background_not_waited_for(clock: Clock) -> None:
    """At midnight the kept answer of yesterday goes out at once while today's is computed: no cold miss."""
    factory = Factory("yesterday", "today")
    await cached("k", factory, window="2026-12-19")
    assert await cached("k", factory, window="2026-12-20") == "yesterday"
    await _drain()
    assert await cached("k", factory, window="2026-12-20") == "today"
    await _drain()
    assert factory.calls == 2


async def test_an_expired_answer_is_not_served(clock: Clock) -> None:
    factory = Factory("a", "b")
    await cached("k", factory)
    clock.now += 601
    assert await cached("k", factory) == "b"


async def test_a_failure_is_kept_for_the_retry_span_then_asked_again(clock: Clock) -> None:
    factory = Factory(RuntimeError("403"), "a")
    with pytest.raises(RuntimeError):
        await cached("k", factory)
    clock.now += RETRY_AFTER_S - 1
    with pytest.raises(StatsUnavailable):
        await cached("k", factory)
    assert factory.calls == 1
    clock.now += 2
    assert await cached("k", factory) == "a"
    assert factory.calls == 2


async def test_an_exception_can_ask_to_be_kept_longer(clock: Clock) -> None:
    class Slow(Exception):
        retry_after_s = 300.0

    factory = Factory(Slow(), "a")
    with pytest.raises(Slow):
        await cached("k", factory)
    clock.now += RETRY_AFTER_S + 1
    with pytest.raises(StatsUnavailable):
        await cached("k", factory)
    clock.now += 300
    assert await cached("k", factory) == "a"


async def test_the_retry_span_is_within_the_plans_30_to_60_seconds() -> None:
    assert 30 <= RETRY_AFTER_S <= 60


async def test_a_failed_refresh_keeps_the_answer_and_is_not_retried_at_once(clock: Clock) -> None:
    factory = Factory("a", RuntimeError("timeout"), "c")
    await cached("k", factory)
    clock.now += 61
    assert await cached("k", factory) == "a"
    await _drain()
    assert factory.calls == 2
    assert await cached("k", factory) == "a"
    await _drain()
    assert factory.calls == 2  # the failure is kept: no second refresh within the span
    clock.now += RETRY_AFTER_S + 1
    assert await cached("k", factory) == "a"
    await _drain()
    assert await cached("k", factory) == "c"


async def test_a_burst_of_cold_misses_runs_one_query(clock: Clock) -> None:
    release = asyncio.Event()
    calls = 0

    async def slow() -> str:
        nonlocal calls
        calls += 1
        await release.wait()
        return "a"

    waiting = [asyncio.create_task(cached("k", slow)) for _ in range(5)]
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

    waiting = [asyncio.create_task(cached("k", failing)) for _ in range(3)]
    await asyncio.sleep(0)
    release.set()
    results = await asyncio.gather(*waiting, return_exceptions=True)
    assert calls == 1
    assert all(isinstance(result, RuntimeError) for result in results)
    with pytest.raises(StatsUnavailable):
        await cached("k", failing)
    assert calls == 1


async def test_a_cold_miss_waits_only_so_long_and_the_query_runs_on(clock: Clock) -> None:
    """A slow query holds no request slot for its whole timeout: the waiters give up, the answer is kept."""
    release = asyncio.Event()

    async def slow() -> str:
        await release.wait()
        return "a"

    for _ in range(3):
        with pytest.raises(StatsUnavailable):
            await cached("k", slow, wait=0.01)
    release.set()
    await _drain()
    assert await cached("k", slow, wait=0.01) == "a"


async def test_a_cancelled_waiter_leaves_the_query_running(clock: Clock) -> None:
    release = asyncio.Event()
    calls = 0

    async def slow() -> str:
        nonlocal calls
        calls += 1
        await release.wait()
        return "a"

    waiter = asyncio.create_task(cached("k", slow))
    await asyncio.sleep(0)
    waiter.cancel()
    with pytest.raises(asyncio.CancelledError):
        await waiter
    release.set()
    await _drain()
    assert await cached("k", slow) == "a" and calls == 1


async def test_a_finished_query_never_blocks_the_next(clock: Clock) -> None:
    factory = Factory("a", "b")
    await cached("k", factory)
    await _drain()
    assert stats_cache._inflight == {}
    clock.now += 61
    await cached("k", factory)
    await _drain()
    assert factory.calls == 2 and stats_cache._inflight == {}


async def test_clear_cancels_the_queries_in_flight(clock: Clock) -> None:
    never = asyncio.Event()

    async def stuck() -> str:
        await never.wait()
        return "a"

    with pytest.raises(StatsUnavailable):
        await cached("k", stuck, wait=0.01)
    task = stats_cache._inflight["k"]
    stats_cache.clear()
    await _drain()
    assert task.cancelled() and stats_cache._inflight == {}


async def test_a_factory_that_never_returns_is_given_up_and_retried_later(clock: Clock, monkeypatch) -> None:
    """The wait bounds a request; this bounds the query itself, so a hung one does not hold its key forever."""
    monkeypatch.setattr(stats_cache, "FACTORY_TIMEOUT_S", 0.02)
    calls = 0
    hang = asyncio.Event()

    async def stuck() -> str:
        nonlocal calls
        calls += 1
        if calls == 1:
            await hang.wait()  # never set
        return "a"

    with pytest.raises(StatsUnavailable):
        await cached("k", stuck, wait=0.01)
    task = stats_cache._inflight["k"]
    with pytest.raises(TimeoutError):
        await task
    await _drain()
    assert "k" not in stats_cache._inflight  # retired
    with pytest.raises(StatsUnavailable):  # kept as a failure for the retry span
        await cached("k", stuck)
    clock.now += RETRY_AFTER_S + 1
    assert await cached("k", stuck) == "a" and calls == 2


async def test_shutdown_refuses_new_queries_and_cancels_the_running_ones(clock: Clock) -> None:
    started = asyncio.Event()
    never = asyncio.Event()

    async def stuck() -> str:
        started.set()
        await never.wait()
        return "a"

    await cached("kept", Factory("old"), refresh_after=0)
    with pytest.raises(StatsUnavailable):
        await cached("k", stuck, wait=0.01)
    task = stats_cache._inflight["k"]
    assert await stats_cache.shutdown(timeout=0.5) == 1
    assert task.cancelled()
    factory = Factory("new")
    with pytest.raises(StatsUnavailable):
        await cached("other", factory)
    # A kept answer is still served, but no refresh starts behind the closed DB.
    assert await cached("kept", factory, refresh_after=0) == "old"
    await _drain()
    assert factory.calls == 0 and stats_cache._inflight == {}


async def test_keys_are_apart_and_expired_ones_are_dropped(clock: Clock) -> None:
    await cached("a", Factory(1), expire_after=100)
    await cached("b", Factory(2))
    assert set(stats_cache._values) == {"a", "b"}
    clock.now += 101
    await cached("c", Factory(3))
    assert set(stats_cache._values) == {"b", "c"}
