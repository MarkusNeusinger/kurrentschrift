"""The visitors tile of `/statistik`: engaged visitors (unique per day) from the Plausible Stats API v2.

`GET /stats/visitors` (api/routers/stats.py) asks Plausible two questions over the same 28 days of the site's time
zone, sent together: the unique visitors and visits per day, and the unique visitors per day with a `stayed_10s`
event whose `input` is `yes` — a visitor who had the site in front of them for ten seconds of a visit and used a
pointer, a finger or a key in it (`app/src/lib/analytics/stay.ts`; docs/proposals/statistik-seite.md §6, §11 E3).
The tile draws the second, the engaged visitors; the first stands beside it as the summed line.

The days are the Plausible site's (`plausible_timezone`), not UTC days: its `time:day` buckets and `date_range`
dates are days of that zone, so today is taken there. The window ends on today, a partial day, as Plausible's own
"Last 28 days" does; its `28d` preset is not used because it ends yesterday (plausible/analytics PR #5282), which
left anyplot's rightmost bar at zero.

`engaged_since` is the first full day of the event (§11 E9): a day before it carries no engaged number (`None`),
as does every day when the second query failed, and the totals count only days that carry one — both sums, the
engaged ones and the visitors beside them, so the line never compares a measured part with an unmeasured whole.

Ported from anyplot (`api/routers/insights.py` §4 "Plausible Visitors"), with this site's statuses: no key is
`not_configured`; a failed first query, a refused key, a rate limit or an unresolvable time zone raise
`PlausibleUnavailable`, which the router answers `unavailable` (anyplot: `points: []`). The key goes into the
`Authorization` header only and never into a log line; a failure is logged by its HTTP status and the start of
Plausible's answer, which names a filter it cannot answer, never by the request.
"""

from __future__ import annotations

import asyncio
import logging
import re
from datetime import UTC, date, datetime, timedelta
from email.utils import parsedate_to_datetime
from typing import Any, cast
from zoneinfo import ZoneInfo

import httpx
from pydantic import BaseModel, Field

from api.machine_reads_query import Status, now_iso
from api.stats_cache import RETRY_AFTER_S


logger = logging.getLogger(__name__)

PUBLIC_DAYS = 28
"""The tile's window: today and the 27 days before it, in the site's time zone."""
REQUEST_TIMEOUT_S = 10.0
"""Each Plausible call's bound. Far inside `api/stats_cache.py` `FACTORY_TIMEOUT_S`; a cold miss answers
`unavailable` after `WAIT_S` anyway and keeps the answer for the next load."""
REFUSED_RETRY_AFTER_S = 600.0
"""How long a refused key (401/403) or a rate limit without `Retry-After` is kept as a failure: neither fixes
itself within the default 45 s, and Plausible counts every attempt against the 600 requests an hour."""
MAX_RETRY_AFTER_S = 3600.0
"""The longest a `Retry-After` is honoured: past it, the tile would stay dark for longer than its own refresh."""

STAYED_WITH_INPUT: list[list[Any]] = [["is", "event:name", ["stayed_10s"]], ["is", "event:props:input", ["yes"]]]
"""The engaged visitors' filter. It names the event, not its goal: a goal filter matches the goal's display name
in the dashboard, so renaming the goal there would break the count (anyplot, measured 2026-11-20). A `yes` also
carries `actions`, the kinds of input that made it count; should one kind start to fire by itself,
`["is_not", "event:props:actions", ["<kind>"]]` added here leaves out the visitors whose only kind it is."""


class VisitorPoint(BaseModel):
    """One day of the site's time zone."""

    date: str
    visitors: int = Field(ge=0)
    visits: int = Field(default=0, ge=0)
    engaged: int | None = Field(default=None, ge=0)
    """The day's unique visitors who stayed ten seconds and did something; never more than `visitors`. `None` for
    a day before `engaged_since` and for every day when Plausible did not answer that count: not counted, not 0."""


class VisitorTotals(BaseModel):
    """The window's sums over the counted days only (a day whose `engaged` is a number).

    `engaged` is the tile's main number, `visitors` the line beside it; both add up the DAILY unique visitors, so
    one person on two days counts twice (as anyplot does, plan §7)."""

    engaged: int = Field(default=0, ge=0)
    visitors: int = Field(default=0, ge=0)
    counted_days: int = Field(default=0, ge=0)


class VisitorsResponse(BaseModel):
    """The answer of `GET /stats/visitors`."""

    status: Status
    days: int = PUBLIC_DAYS
    timezone: str
    """Whose days `points` are: the Plausible site's time zone, not UTC like the other two tiles."""
    engaged_since: str
    points: list[VisitorPoint] = Field(default_factory=list)
    """Every day of the window, oldest first, a day without visitors with zeros; empty unless `status` is `ok`."""
    totals: VisitorTotals = Field(default_factory=VisitorTotals)
    generated_at: str
    degraded: bool = Field(default=False, exclude=True)
    """Not on the wire: the engaged query failed on a day it should have answered. The router serves such an
    answer `no-store` and retries it soon, and a refresh never puts it in place of a kept non-degraded answer."""
    retry_after_s: float = Field(default=RETRY_AFTER_S, exclude=True)
    """Not on the wire: when a degraded answer is asked again — the engaged failure's own delay (a rate limit's
    `Retry-After`, a refusal's ten minutes), so the retry respects what Plausible asked for."""


class PlausibleUnavailable(Exception):
    """No visitors to give: the first query failed, Plausible refused the key or the rate, or no time zone."""

    def __init__(self, reason: str, retry_after_s: float = RETRY_AFTER_S) -> None:
        super().__init__(reason)
        self.retry_after_s = retry_after_s


_PlausibleDays = dict[str, list[float | None]]
"""A query's metrics as numbers, by ISO date."""


def empty_public(status: Status, *, timezone: str, engaged_since: date) -> VisitorsResponse:
    """The tile's answer without numbers: `not_configured` or `unavailable`."""
    return VisitorsResponse(
        status=status, timezone=timezone, engaged_since=engaged_since.isoformat(), generated_at=now_iso()
    )


def client() -> httpx.AsyncClient:
    """The HTTP client of one read; a test replaces this function with a fake Plausible."""
    return httpx.AsyncClient(timeout=REQUEST_TIMEOUT_S)


def today_in(timezone: str, now: datetime) -> date:
    """The date of `now` in `timezone`; raises `ZoneInfoNotFoundError` without the zone database.

    Just after midnight in Zurich the UTC date is still yesterday's, and a fixed offset would be wrong for half
    the year. The image's base (`python:3.13-slim`) ships `tzdata`."""
    return now.astimezone(ZoneInfo(timezone)).date()


def _number(value: object) -> float | None:
    """A metric as a number, or `None` for anything else, such as a rate with nothing to divide."""
    return float(value) if isinstance(value, int | float) and not isinstance(value, bool) else None


def _count(metrics: list[float | None] | None, index: int) -> int:
    """A count from a day's metrics: zero for a day without a row, a metric it lacks or one that is no number."""
    value = metrics[index] if metrics is not None and index < len(metrics) else None
    return max(0, int(value or 0))


async def _days(client: httpx.AsyncClient, url: str, api_key: str, query: dict[str, Any]) -> _PlausibleDays:
    """One Stats API v2 query by `time:day`; raises when the call fails, Plausible refuses it, or the answer is not
    the documented shape `{"results": [{"dimensions": ["YYYY-MM-DD"], "metrics": [...]}, ...]}`."""
    response = await client.post(url, headers={"Authorization": f"Bearer {api_key}"}, json=query)
    response.raise_for_status()
    body = response.json()
    results = body.get("results") if isinstance(body, dict) else None
    if not isinstance(results, list):
        raise ValueError("Plausible answered without a results list")
    days: _PlausibleDays = {}
    for row in results:
        if not isinstance(row, dict):
            continue
        dims, metrics = row.get("dimensions"), row.get("metrics")
        if not isinstance(dims, list) or not dims or not isinstance(metrics, list) or not metrics:
            continue
        # `time:day` can come back as "YYYY-MM-DD" or as a datetime: the date is the join key with the axis.
        days[str(dims[0])[:10]] = [_number(value) for value in metrics]
    return days


def _retry_after(response: httpx.Response, now: datetime | None = None) -> float:
    """A 429's `Retry-After` in seconds — delta-seconds or an HTTP-date (RFC 9110 §10.2.3) — clamped to
    [`RETRY_AFTER_S`, `MAX_RETRY_AFTER_S`]; `REFUSED_RETRY_AFTER_S` when absent or unreadable."""
    header = response.headers.get("retry-after", "").strip()
    if header.isdigit():
        seconds = float(header)
    else:
        try:
            when = parsedate_to_datetime(header)
        except (TypeError, ValueError, IndexError):
            when = None
        if when is None:
            seconds = REFUSED_RETRY_AFTER_S
        else:
            # An HTTP-date is GMT by definition; a date without a zone is read as UTC. A past date clamps up.
            when = when if when.tzinfo is not None else when.replace(tzinfo=UTC)
            seconds = (when - (now or datetime.now(UTC))).total_seconds()
    return min(MAX_RETRY_AFTER_S, max(RETRY_AFTER_S, seconds))


_BEARER = re.compile(r"(?i)bearer\s+\S+")


def _failure(exc: BaseException, secret: str | None = None) -> str:
    """What a failure says in the log: for a refused query its status and the start of Plausible's answer (which
    names a filter it cannot answer); otherwise the kind of error. Never the request, which carries the key — and
    never the key echoed back in the answer: `secret` and any `Bearer <token>` are redacted before the cut."""
    if isinstance(exc, httpx.HTTPStatusError):
        text = exc.response.text
        if secret:
            text = text.replace(secret, "[redacted]")
        text = _BEARER.sub("Bearer [redacted]", text)
        # One line, quoted: the body is someone else's text, so its line breaks must not forge log lines.
        body = " ".join(text.split())[:300]
        return f"HTTP {exc.response.status_code}: {body!r}"
    return type(exc).__name__


def _unavailable(exc: BaseException, secret: str | None = None) -> PlausibleUnavailable:
    reason = _failure(exc, secret)
    if isinstance(exc, httpx.HTTPStatusError):
        code = exc.response.status_code
        if code == 429:
            return PlausibleUnavailable(reason, _retry_after(exc.response))
        # Every other refusal of the request itself (a key, a plan, a site, a query Plausible will not answer)
        # stays refused on a retry; a request timeout (408) is the one 4xx worth asking again soon.
        if 400 <= code < 500 and code != 408:
            return PlausibleUnavailable(reason, REFUSED_RETRY_AFTER_S)
    return PlausibleUnavailable(reason)


async def read_public(
    *,
    api_key: str,
    site_id: str,
    api_url: str,
    timezone: str,
    engaged_since: date,
    now: datetime | None = None,
    refuse_degraded: bool = False,
) -> VisitorsResponse:
    """The tile's numbers for the 28 days up to today in `timezone`; raises `PlausibleUnavailable` without them.

    A failed second query leaves every day's `engaged` at `None` and the answer `ok`: the visitors are there, the
    engaged ones are not counted (the decay rule of plan §7). From `engaged_since` on such an answer is `degraded`,
    and with `refuse_degraded` (a kept answer exists, which it must not replace) it raises instead."""
    try:
        # Inside the handling: a zone database that cannot be found answers no days, as an outage does.
        today = today_in(timezone, now or datetime.now(UTC))
    except Exception as exc:
        logger.warning("Plausible visitors read failed: %s", _failure(exc))
        raise PlausibleUnavailable(_failure(exc)) from exc
    start = today - timedelta(days=PUBLIC_DAYS - 1)
    window: dict[str, Any] = {
        "site_id": site_id,
        "date_range": [start.isoformat(), today.isoformat()],
        "dimensions": ["time:day"],
    }
    async with client() as http:
        totals, engaged = await asyncio.gather(
            _days(http, api_url, api_key, {**window, "metrics": ["visitors", "visits"]}),
            _days(http, api_url, api_key, {**window, "metrics": ["visitors"], "filters": STAYED_WITH_INPUT}),
            return_exceptions=True,
        )
    for outcome in (totals, engaged):
        if isinstance(outcome, asyncio.CancelledError):
            raise outcome
    engaged_failure = _unavailable(engaged, api_key) if isinstance(engaged, BaseException) else None
    if isinstance(totals, BaseException):
        failure = _unavailable(totals, api_key)
        logger.warning("Plausible visitors read failed: %s", failure)
        if engaged_failure is not None:
            # Both refused: wait as long as the longer one asks (a 429 on either is still a 429 for the key).
            failure.retry_after_s = max(failure.retry_after_s, engaged_failure.retry_after_s)
        raise failure from totals
    engaged_days: _PlausibleDays | None = None
    degraded = False
    if engaged_failure is not None:
        logger.warning("Plausible engaged visitors read failed (no day is counted): %s", engaged_failure)
        degraded = today >= engaged_since
        if degraded and refuse_degraded:
            raise engaged_failure from engaged
    else:
        engaged_days = cast(_PlausibleDays, engaged)

    points: list[VisitorPoint] = []
    sums = VisitorTotals()
    for offset in range(PUBLIC_DAYS - 1, -1, -1):
        day = today - timedelta(days=offset)
        key = day.isoformat()
        visitors = _count(totals.get(key), 0)
        engaged_count: int | None = None
        if engaged_days is not None and day >= engaged_since:
            # No row in an answer that came: none of the day's visitors. A count above the day's unique visitors
            # cannot be, and is cut to them.
            engaged_count = min(visitors, _count(engaged_days.get(key), 0))
            sums.engaged += engaged_count
            sums.visitors += visitors
            sums.counted_days += 1
        points.append(
            VisitorPoint(date=key, visitors=visitors, visits=_count(totals.get(key), 1), engaged=engaged_count)
        )
    return VisitorsResponse(
        status="ok",
        timezone=timezone,
        engaged_since=engaged_since.isoformat(),
        points=points,
        totals=sums,
        generated_at=now_iso(),
        degraded=degraded,
        retry_after_s=engaged_failure.retry_after_s if degraded and engaged_failure is not None else RETRY_AFTER_S,
    )
