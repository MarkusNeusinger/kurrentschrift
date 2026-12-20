"""The process cache of the statistics reads (`api/routers/stats.py`): kept answers, kept failures, one query at a
time.

The tiles' numbers come from BigQuery and Postgres, and BigQuery's own result cache never answers a repeat (the
linked `_AllLogs` view changes with every line), so without this every page load would run a query. Three rules,
ported from anyplot's `api/cache.py` (`get_or_set_cache`) and narrowed to the few keys the statistics have:

- **Kept answers, refreshed in the background.** An answer is served as it is until `refresh_after`; after that
  the next request still gets it at once and starts ONE background refresh (stale-while-revalidate). After
  `expire_after` it is gone: numbers older than that are not shown at all, the tile says it has none.
- **One query per key at a time.** A cold miss takes the key's lock, so a burst of first loads runs one query, not
  one each (stampede protection); a refresh already running is not started twice.
- **Kept failures (negative caching).** A failed query — no table yet, no permission, a timeout — is remembered for
  `RETRY_AFTER_S`, and every request in that span is answered `StatsUnavailable` without asking the service
  again; afterwards the next request tries anew. anyplot keeps no failure, and an outage there sends every load to
  BigQuery (docs/proposals/statistik-seite.md §7). A failed background refresh is remembered the same way, and the
  kept answer stays until it expires.

The factories return `ok` answers only and raise otherwise, so a failure is never stored as a value. The clock is
`time.monotonic`, read through `clock` so a test can move it.
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, TypeVar, cast


logger = logging.getLogger(__name__)

T = TypeVar("T")

RETRY_AFTER_S = 45.0
"""How long a failure is kept: within the plan's 30–60 s, so an outage costs one query per key and window, not
one per page load, and a recovered service is seen within the minute."""

clock: Callable[[], float] = time.monotonic


class StatsUnavailable(Exception):
    """A recent failure of this key is kept: the caller answers `unavailable` without asking the service again."""


@dataclass(frozen=True)
class _Entry:
    value: Any
    refresh_at: float
    expire_at: float


_values: dict[str, _Entry] = {}
_failed_until: dict[str, float] = {}
_locks: dict[str, asyncio.Lock] = {}
_refreshing: dict[str, asyncio.Task[None]] = {}


def clear() -> None:
    """Forget every kept answer and failure (tests). A refresh in flight finishes and stores its answer."""
    _values.clear()
    _failed_until.clear()
    _locks.clear()


def _store(key: str, value: Any, *, refresh_after: float, expire_after: float) -> None:
    now = clock()
    # The keys carry a window's start day, so past days' answers would pile up in a long-lived process.
    for stale in [kept for kept, entry in _values.items() if entry.expire_at <= now]:
        del _values[stale]
        lock = _locks.get(stale)
        if lock is not None and not lock.locked():
            del _locks[stale]
    for stale in [kept for kept, until in _failed_until.items() if until <= now]:
        del _failed_until[stale]
    _values[key] = _Entry(value=value, refresh_at=now + refresh_after, expire_at=now + expire_after)
    _failed_until.pop(key, None)


def _fail(key: str, exc: BaseException) -> None:
    # The type only: an exception text from BigQuery or the database can name a table, a project or a query.
    logger.warning("statistics read failed for %s: %s", key, type(exc).__name__)
    _failed_until[key] = clock() + RETRY_AFTER_S


def _failed(key: str) -> bool:
    return _failed_until.get(key, 0.0) > clock()


async def _refresh(key: str, factory: Callable[[], Awaitable[Any]], refresh_after: float, expire_after: float) -> None:
    try:
        value = await factory()
    except Exception as exc:  # noqa: BLE001 — a background refresh reaches nobody; the kept answer stays
        _fail(key, exc)
    else:
        _store(key, value, refresh_after=refresh_after, expire_after=expire_after)
    finally:
        _refreshing.pop(key, None)


def _schedule_refresh(
    key: str, factory: Callable[[], Awaitable[Any]], refresh_after: float, expire_after: float
) -> None:
    if key in _refreshing or _failed(key):
        return
    # The dict holds the task strongly: asyncio keeps only a weak reference, and a collected task would never run.
    _refreshing[key] = asyncio.create_task(_refresh(key, factory, refresh_after, expire_after))


async def cached(key: str, factory: Callable[[], Awaitable[T]], *, refresh_after: float, expire_after: float) -> T:
    """The kept answer of `key`, or `factory()`'s, kept for next time; raises `StatsUnavailable` while a recent
    failure is kept, and the factory's own exception when it fails now (kept from then on)."""
    entry = _values.get(key)
    if entry is not None and clock() < entry.expire_at:
        if clock() >= entry.refresh_at:
            _schedule_refresh(key, factory, refresh_after, expire_after)
        return cast(T, entry.value)
    if _failed(key):
        raise StatsUnavailable
    lock = _locks.setdefault(key, asyncio.Lock())
    async with lock:
        # Whoever held the lock before may have stored an answer or a failure meanwhile.
        entry = _values.get(key)
        if entry is not None and clock() < entry.expire_at:
            return cast(T, entry.value)
        if _failed(key):
            raise StatsUnavailable
        try:
            value = await factory()
        except Exception as exc:
            _fail(key, exc)
            raise
        _store(key, value, refresh_after=refresh_after, expire_after=expire_after)
        return value
