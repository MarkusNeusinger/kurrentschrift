"""The statistics reads behind `/statistik` (docs/proposals/statistik-seite.md §4, §5, §7).

Public, one route per tile, each loaded and failing on its own:

- `GET /stats/visitors` — engaged visitors per day of the Plausible site's time zone for the last 28 days: the
  daily unique visitors who stayed ten seconds and used a pointer, a finger or a key, with the daily unique
  visitors beside them (`api/plausible_visitors.py`, Plausible Stats API v2; §6).
- `GET /stats/machine-readers` — verified crawler and AI assistant reads per UTC day for the last 28 days, by
  audience, plus the unverified reads of named vendors as a number apart (`api/machine_reads_query.py`, BigQuery).
- `GET /stats/shared-links` — link previews fetched by messengers and social networks per UTC day for the last 28
  days: the verified fetches as the main number, the unverified apart, by platform and by page
  (`api/shared_links.py`, Postgres `link_shares`).

Admin, without a surface of its own (§11 E4): `GET /stats/detail?days=7|28` — what the tiles leave out: the vendor
matrix, the vendor `other`, the `seo` and `preview` audiences, the probes (`synthetic`), and the shares split by
page, platform and source, `other` included.

Every answer carries a `status`: `ok`, `not_configured` (no Plausible key, no dataset name, no database) or
`unavailable` (the service did not answer or refused, the table is not there yet, no permission). `STATS_CACHE`
goes on an `ok` answer only; every other status is `NO_STORE`, so neither the browser nor the edge keeps an
outage. Behind all of them sits the process cache (`api/stats_cache.py`): an hour per tile with a background
refresh (and one at the turn of the tile's day — UTC, or the Plausible site's for the visitors), ten minutes
for the owner's detail, a cold miss answered `unavailable` after `WAIT_S` rather than holding a request slot for
a whole query, and a failure kept briefly so an outage does not send every load to the service again. Counts
only — every key is a closed name or a validated id, never an address, a user agent, a query or a requested word.
"""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel

from api import machine_reads_query, plausible_visitors, shared_links, stats_cache
from api.auth import require_admin
from api.http import NO_STORE, STATS_CACHE
from api.machine_reads_query import (
    DATASET_PATTERN,
    MachineReadersResponse,
    MachineReadsDetail,
    query_client,
    read_detail,
    read_public,
)
from api.plausible_visitors import VisitorsResponse
from api.shared_links import SharedLinksDetail, SharedLinksResponse
from api.stats_cache import cached
from core.config import settings
from core.database import is_db_configured


router = APIRouter(prefix="/stats", tags=["stats"])

PUBLIC_REFRESH_AFTER_S = 3600.0
"""A tile's kept answer is refreshed in the background after an hour."""
PUBLIC_EXPIRE_AFTER_S = 6 * 3600.0
"""…and dropped after six, when every refresh in between failed: older numbers are not shown at all."""
DETAIL_TTL_S = 600.0
"""The owner's detail is kept ten minutes, without a stale phase: who asks for it wants it current."""
DETAIL_DEFAULT_DAYS = 28


def _stamp(response: Response, answer_status: str) -> None:
    response.headers["Cache-Control"] = STATS_CACHE if answer_status == "ok" else NO_STORE


def _now() -> datetime:
    return datetime.now(UTC)


def _window(now: datetime) -> str:
    # The windows end on the current UTC day. The day is the kept answer's `window`, not part of its key: after
    # midnight yesterday's answer is still served at once while one background refresh computes today's.
    return now.date().isoformat()


def _dataset() -> str | None:
    dataset = settings.machine_reads_dataset
    return dataset if dataset and DATASET_PATTERN.fullmatch(dataset) else None


VISITORS_KEY = "visitors"


def _visitors_window(now: datetime) -> str:
    # The visitors' days are the Plausible site's, so its kept answer turns over at midnight THERE. Without the
    # zone database the UTC day stands in; the read itself then fails and answers `unavailable`.
    try:
        return plausible_visitors.today_in(settings.plausible_timezone, now).isoformat()
    except Exception:  # noqa: BLE001 — logged by the read that fails on the same zone
        return _window(now)


@router.get("/visitors", response_model=VisitorsResponse)
async def get_visitors(response: Response) -> VisitorsResponse:
    """Engaged visitors (unique per day) per day of the Plausible site's time zone for the last 28 days.

    A day's `engaged` is its unique visitors with a `stayed_10s` event whose `input` is `yes`; `None` before
    `engaged_since` and on a day Plausible did not answer that count, and the totals add up only the days that
    carry one. Kept an hour like every tile, which also keeps the API far under Plausible's 600 requests an hour.

    A DEGRADED answer — the visitors came, the engaged count did not, on a day it should exist — never replaces a
    kept good answer: the refresh fails instead, the kept answer stands and the failure is retried after its own
    delay. It does replace a kept degraded answer, so the visitors move on. Served, it goes out `no-store` and is
    asked again after the engaged failure's delay (45 s, a refusal's ten minutes, a 429's `Retry-After`), never
    held an hour at the edge or in the process.
    """
    api_key = settings.plausible_api_key
    timezone, engaged_since = settings.plausible_timezone, settings.engaged_since
    if not api_key:
        answer = plausible_visitors.empty_public("not_configured", timezone=timezone, engaged_since=engaged_since)
    else:
        now = _now()

        async def fetch() -> VisitorsResponse:
            # Read when the query starts, not when the request came: only a GOOD kept answer is protected — a
            # degraded one gives way to a newer degraded one, or its visitors would freeze until it expires.
            current = stats_cache.kept(VISITORS_KEY)
            return await plausible_visitors.read_public(
                api_key=api_key,
                site_id=settings.plausible_site_id,
                api_url=settings.plausible_api_url,
                timezone=timezone,
                engaged_since=engaged_since,
                now=now,
                refuse_degraded=isinstance(current, VisitorsResponse) and not current.degraded,
            )

        try:
            answer = await cached(
                VISITORS_KEY,
                fetch,
                window=_visitors_window(now),
                refresh_after=PUBLIC_REFRESH_AFTER_S,
                expire_after=PUBLIC_EXPIRE_AFTER_S,
                # A degraded answer is asked again as soon as its engaged failure allows (a 429's Retry-After).
                refresh_for=lambda kept: kept.retry_after_s if kept.degraded else PUBLIC_REFRESH_AFTER_S,
            )
        except Exception:  # noqa: BLE001 — logged by the read and the cache; the tile shows its sentence
            answer = plausible_visitors.empty_public("unavailable", timezone=timezone, engaged_since=engaged_since)
    _stamp(response, "degraded" if answer.degraded else answer.status)
    return answer


@router.get("/machine-readers", response_model=MachineReadersResponse)
async def get_machine_readers(response: Response) -> MachineReadersResponse:
    """Verified crawler and AI assistant reads per UTC day for the last 28 days, by audience.

    Live reads of a page, the shell or an asset that were served and that Cloudflare verified; the unverified
    reads of a named vendor are a count of their own. Never a preview image's fetch (that is a share).
    """
    dataset = _dataset()
    if dataset is None:
        answer = machine_reads_query.empty_public("not_configured")
    else:
        now = _now()

        async def fetch() -> MachineReadersResponse:
            return await run_in_threadpool(lambda: read_public(query_client(dataset), dataset, now=now))

        try:
            answer = await cached(
                "machine-readers",
                fetch,
                window=_window(now),
                refresh_after=PUBLIC_REFRESH_AFTER_S,
                expire_after=PUBLIC_EXPIRE_AFTER_S,
            )
        except Exception:  # noqa: BLE001 — logged by the cache, by type; the tile shows its sentence
            answer = machine_reads_query.empty_public("unavailable")
    _stamp(response, answer.status)
    return answer


@router.get("/shared-links", response_model=SharedLinksResponse)
async def get_shared_links(response: Response) -> SharedLinksResponse:
    """Link previews fetched per UTC day for the last 28 days: verified as the main number, unverified apart.

    Live fetches of a named messenger or social network only, by platform and by page; a fetch by a client the
    platform table does not name, and every probe, are the owner's to see.
    """
    if not is_db_configured():
        answer = shared_links.empty_public("not_configured")
    else:
        now = _now()

        async def fetch() -> SharedLinksResponse:
            return await shared_links.load_public(now.date())

        try:
            answer = await cached(
                "shared-links",
                fetch,
                window=_window(now),
                refresh_after=PUBLIC_REFRESH_AFTER_S,
                expire_after=PUBLIC_EXPIRE_AFTER_S,
            )
        except Exception:  # noqa: BLE001 — logged by the cache, by type; the tile shows its sentence
            answer = shared_links.empty_public("unavailable")
    _stamp(response, answer.status)
    return answer


class StatsDetail(BaseModel):
    """The answer of `GET /stats/detail`: both halves, each with its own status."""

    days: int
    machine_readers: MachineReadsDetail
    shared_links: SharedLinksDetail


async def _machine_detail(days: int) -> MachineReadsDetail:
    dataset = _dataset()
    if dataset is None:
        return machine_reads_query.empty_detail("not_configured", days)

    now = _now()

    async def fetch() -> MachineReadsDetail:
        return await run_in_threadpool(lambda: read_detail(query_client(dataset), dataset, days, now=now))

    try:
        return await cached(
            f"detail:machine-readers:{days}",
            fetch,
            window=_window(now),
            refresh_after=DETAIL_TTL_S,
            expire_after=DETAIL_TTL_S,
        )
    except Exception:  # noqa: BLE001 — logged by the cache, by type
        return machine_reads_query.empty_detail("unavailable", days)


async def _shares_detail(days: int) -> SharedLinksDetail:
    if not is_db_configured():
        return shared_links.empty_detail("not_configured", days)

    now = _now()

    async def fetch() -> SharedLinksDetail:
        return await shared_links.load_detail(days, now.date())

    try:
        return await cached(
            f"detail:shared-links:{days}",
            fetch,
            window=_window(now),
            refresh_after=DETAIL_TTL_S,
            expire_after=DETAIL_TTL_S,
        )
    except Exception:  # noqa: BLE001 — logged by the cache, by type
        return shared_links.empty_detail("unavailable", days)


@router.get("/detail", response_model=StatsDetail, dependencies=[Depends(require_admin)])
async def get_detail(days: int = Query(default=DETAIL_DEFAULT_DAYS)) -> StatsDetail:
    """The owner's numbers for the last 7 or 28 UTC days: the vendor matrix, `other`, the probes, the shares per
    page, platform and source. Admin only, `private, no-store` like every gated answer (`require_admin`)."""
    if days not in machine_reads_query.DETAIL_WINDOWS:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"days must be one of {', '.join(str(window) for window in machine_reads_query.DETAIL_WINDOWS)}",
        )
    # Side by side: the two halves read different services, and neither raises (each answers its own status).
    machine, shares = await asyncio.gather(_machine_detail(days), _shares_detail(days))
    return StatsDetail(days=days, machine_readers=machine, shared_links=shares)
