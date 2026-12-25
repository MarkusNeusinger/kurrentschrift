"""The process cache of the statistics reads (`api/routers/stats.py`): kept answers, kept failures, one query per
key at a time, and a bounded wait.

The tiles' numbers come from BigQuery and Postgres, and BigQuery's own result cache never answers a repeat (the
linked `_AllLogs` view changes with every line), so without this every page load would run a query. The rules,
ported from anyplot's `api/cache.py` (`get_or_set_cache`) and narrowed to the few keys the statistics have:

- **Kept answers, refreshed in the background.** An answer is served as it is until `refresh_after`, or until the
  window it was computed for is no longer the caller's (a new day of the window: the UTC day for the BigQuery and
  Postgres tiles, the Plausible site's day for the visitors); after that the next request still gets it
  at once and starts ONE background refresh (stale-while-revalidate). After `expire_after` it is gone: numbers
  older than that are not shown at all, the tile says it has none.
- **One query per key at a time.** Every query runs as a task of its own (`_inflight`); a burst of cold misses
  waits on the one task, and a refresh already running is not started twice. A finished task never blocks the
  next one.
- **A bounded wait.** A cold miss waits at most `WAIT_S` for its query and then answers `StatsUnavailable`; the
  query runs on and keeps its answer for the next request. The API runs as one instance with 30 requests at a
  time (api/cloudbuild.yaml), and a request slot held for a whole BigQuery timeout is a slot a reader lacks.
  The task is shielded, so a client that goes away cancels its wait, never the query. The query itself is bounded
  too (`FACTORY_TIMEOUT_S`): a factory that hangs is given up, kept as a failure and retired, so a later request
  starts a fresh one instead of waiting on it forever.
- **Background work under `--cpu-throttling`.** A refresh runs after the response that started it, when Cloud Run
  gives the instance little CPU; it may finish only with a later request. Stale-while-revalidate by design: the
  kept answer stands until then, bounded by `expire_after`.
- **A bounded shutdown.** `shutdown` (from the lifespan, before `close_db()`) refuses new queries and cancels the
  ones in flight, so a late refresh cannot reopen the database engine.
- **Kept failures (negative caching).** A failed query — no table yet, no permission, a timeout — is remembered,
  for `RETRY_AFTER_S` or the exception's own `retry_after_s` (a query BigQuery did not finish in time is kept
  longer: re-issuing it every few seconds would bill the same scan again and again), and every request in that
  span is answered `StatsUnavailable` without asking the service; afterwards the next request tries anew.
  anyplot keeps no failure, and an outage there sends every load to BigQuery (docs/proposals/statistik-seite.md
  §7). A failed background refresh is remembered the same way, and the kept answer stays until it expires.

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
"""How long a failure is kept by default: within the plan's 30–60 s, so an outage costs one query per key and
window, not one per page load, and a recovered service is seen within the minute."""
WAIT_S = 5.0
"""How long a cold miss waits for its query before it answers `unavailable` (the query runs on)."""
FACTORY_TIMEOUT_S = 60.0
"""How long a query may run at all. Twice the BigQuery call's own bound (`QUERY_TIMEOUT_S` plus the HTTP slack in
`api/machine_reads_query.py`), so it only ever catches a factory that hangs, never a slow but working one."""
SHUTDOWN_TIMEOUT_S = 1.0
"""How long the shutdown waits for the cancelled queries to clean up before the DB closes."""

_closing = False
"""Set by `shutdown`: no query starts after it, so none can reopen the engine behind `close_db()`."""

clock: Callable[[], float] = time.monotonic


class StatsUnavailable(Exception):
    """No answer to give now: a recent failure of this key is kept, or the query did not finish within `WAIT_S`."""


@dataclass(frozen=True)
class _Entry:
    value: Any
    window: str
    refresh_at: float
    expire_at: float


_values: dict[str, _Entry] = {}
_failed_until: dict[str, float] = {}
_inflight: dict[str, asyncio.Task[Any]] = {}


def clear() -> None:
    """Forget every kept answer and failure, cancel the queries in flight and lift a shutdown (tests)."""
    global _closing
    for task in _inflight.values():
        task.cancel()
    _inflight.clear()
    _values.clear()
    _failed_until.clear()
    _closing = False


async def shutdown(timeout: float = SHUTDOWN_TIMEOUT_S) -> int:
    """At shutdown, before `close_db()`: refuse new queries, cancel the ones in flight and wait at most `timeout`
    for their cleanup (a session's rollback); how many were cancelled.

    A kept answer's background refresh runs outside any request, and the shared-links one opens its own session
    through `get_db_context()`; left running, it would initialise a fresh engine after the DB closed. Bounded like
    `api/shared_links.py` `settle`.
    """
    global _closing
    _closing = True
    running = [task for task in _inflight.values() if not task.done()]
    for task in running:
        task.cancel()
    if running:
        await asyncio.wait(running, timeout=timeout)
    return len(running)


def _store(key: str, value: Any, *, window: str, refresh_after: float, expire_after: float) -> None:
    now = clock()
    for stale in [kept for kept, entry in _values.items() if entry.expire_at <= now]:
        del _values[stale]
    for stale in [kept for kept, until in _failed_until.items() if until <= now]:
        del _failed_until[stale]
    _values[key] = _Entry(value=value, window=window, refresh_at=now + refresh_after, expire_at=now + expire_after)
    _failed_until.pop(key, None)


def _fail(key: str, exc: BaseException) -> None:
    # The type only: an exception text from BigQuery or the database can name a table, a project or a query.
    logger.warning("statistics read failed for %s: %s", key, type(exc).__name__)
    retry_after = getattr(exc, "retry_after_s", RETRY_AFTER_S)
    _failed_until[key] = clock() + (retry_after if isinstance(retry_after, int | float) else RETRY_AFTER_S)


def _failed(key: str) -> bool:
    return _failed_until.get(key, 0.0) > clock()


def _settled(key: str, task: asyncio.Task[Any]) -> None:
    if _inflight.get(key) is task:
        del _inflight[key]
    # Fetch the outcome, so an exception no waiter was left to see is not reported as never retrieved.
    if not task.cancelled():
        task.exception()


def kept(key: str) -> Any | None:
    """The kept answer of `key` while it has not expired, else `None`: a factory reads it to tell a refresh from a
    cold miss and to see what it would replace (the visitors read never puts a degraded answer in place of a good
    one, but does replace a degraded one with a newer)."""
    entry = _values.get(key)
    return entry.value if entry is not None and clock() < entry.expire_at else None


def _start(
    key: str,
    factory: Callable[[], Awaitable[Any]],
    *,
    window: str,
    refresh_after: float,
    expire_after: float,
    refresh_for: Callable[[Any], float] | None = None,
) -> asyncio.Task[Any]:
    """The key's query in flight, or a new one; `StatsUnavailable` once the shutdown began."""
    if _closing:
        raise StatsUnavailable
    running = _inflight.get(key)
    if running is not None and not running.done():
        return running

    async def run() -> Any:
        try:
            # Bounded, so a factory that never returns cannot hold its key forever: on the timeout the task gives
            # up (a thread under it may still finish, unheard), the failure is kept, and a later request retries.
            value = await asyncio.wait_for(factory(), FACTORY_TIMEOUT_S)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            _fail(key, exc)
            raise
        refresh = refresh_after if refresh_for is None else refresh_for(value)
        _store(key, value, window=window, refresh_after=refresh, expire_after=expire_after)
        return value

    # The dict holds the task strongly: asyncio keeps only a weak reference, and a collected task would never run.
    task = asyncio.create_task(run())
    _inflight[key] = task
    task.add_done_callback(lambda done: _settled(key, done))
    return task


async def cached(
    key: str,
    factory: Callable[[], Awaitable[T]],
    *,
    window: str,
    refresh_after: float,
    expire_after: float,
    wait: float | None = None,
    refresh_for: Callable[[T], float] | None = None,
) -> T:
    """The kept answer of `key`, or `factory()`'s, kept for next time.

    `window` names what the factory's answer covers (the day its window ends on — UTC, or the Plausible site's
    for the visitors): a kept answer for another window is served but refreshed, like one past `refresh_after`.
    `refresh_for`, when given, sets `refresh_after` per answer (a degraded one is retried sooner). Raises
    `StatsUnavailable` while a recent failure is kept or when the query does not finish within `wait` (default
    `WAIT_S`), and the factory's own exception when it fails now (kept from then on).
    """
    entry = _values.get(key)
    now = clock()
    if entry is not None and now < entry.expire_at:
        if (now >= entry.refresh_at or entry.window != window) and not _failed(key) and not _closing:
            _start(
                key,
                factory,
                window=window,
                refresh_after=refresh_after,
                expire_after=expire_after,
                refresh_for=refresh_for,
            )
        return cast(T, entry.value)
    if _failed(key):
        raise StatsUnavailable
    task = _start(
        key, factory, window=window, refresh_after=refresh_after, expire_after=expire_after, refresh_for=refresh_for
    )
    try:
        return cast(T, await asyncio.wait_for(asyncio.shield(task), WAIT_S if wait is None else wait))
    except TimeoutError:
        raise StatsUnavailable from None
