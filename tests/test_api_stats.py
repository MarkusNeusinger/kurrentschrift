"""The statistics routes (`api/routers/stats.py`) over HTTP: the two public tiles and the owner's detail.

What is under test: each tile answers `ok`, `not_configured` or `unavailable` on its own; `STATS_CACHE` goes on an
`ok` answer only and everything else is `no-store`; a failure is kept briefly, so a second load in the span runs no
query; the public answers carry no vendor, no `other`, no probe and no unverified share in the main number; the
detail is admin-gated and carries all of it. BigQuery is a fake; Postgres is the harness's SQLite.
"""

from __future__ import annotations

import asyncio
import threading
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from api import shared_links, stats_cache
from api.http import NO_STORE, STATS_CACHE
from api.routers import stats
from core.config import settings
from core.database import LinkShareRepository
from tests.api_harness import Harness


DATASET = "kurrentschrift.machine_reads"


class FakeQuery:
    def __init__(self, rows: list[dict[str, Any]] | None = None, error: Exception | None = None) -> None:
        self.calls: list[str] = []
        self._rows = rows or []
        self._error = error

    def rows(self, sql: str, since: datetime, until: datetime) -> list[dict[str, Any]]:
        self.calls.append(sql)
        if self._error is not None:
            raise self._error
        return self._rows


@pytest.fixture(autouse=True)
def fresh_cache() -> Iterator[None]:
    stats_cache.clear()
    yield
    stats_cache.clear()


@pytest.fixture
def bigquery(api: Harness, monkeypatch) -> Iterator[list[FakeQuery]]:
    """`MACHINE_READS_DATASET` set; the client is whatever the test puts in the returned list (None: no client).

    After the `api` harness, which clears the dataset for every other suite."""
    holder: list[FakeQuery] = [FakeQuery()]
    monkeypatch.setattr(settings, "machine_reads_dataset", DATASET)
    monkeypatch.setattr(stats, "query_client", lambda dataset: holder[0] if dataset == DATASET else None)
    yield holder


@pytest.fixture
def database(api: Harness, monkeypatch) -> Harness:
    """The share counters read through the harness's SQLite, as `get_db_context` would through Postgres."""

    @asynccontextmanager
    async def context() -> AsyncIterator[AsyncSession]:
        async with api.session_maker() as session:
            yield session

    monkeypatch.setattr(shared_links, "get_db_context", context)
    monkeypatch.setattr(stats, "is_db_configured", lambda: True)
    return api


def _today():
    return datetime.now(UTC).date()


class TestMachineReaders:
    async def test_without_a_dataset_not_configured_and_never_cached(self, api: Harness, monkeypatch) -> None:
        monkeypatch.setattr(settings, "machine_reads_dataset", None)
        response = await api.client.request("GET", "/stats/machine-readers")
        assert response.status == 200
        assert response.json()["status"] == "not_configured" and response.json()["points"] == []
        assert response.headers["cache-control"] == NO_STORE

    async def test_a_malformed_dataset_is_not_configured(self, api: Harness, monkeypatch) -> None:
        monkeypatch.setattr(settings, "machine_reads_dataset", "kurrentschrift.x`; DROP")
        response = await api.client.request("GET", "/stats/machine-readers")
        assert response.json()["status"] == "not_configured"

    async def test_ok_is_the_tile_with_the_stats_cache(self, api: Harness, bigquery) -> None:
        today = _today().isoformat()
        bigquery[0] = FakeQuery(rows=[{"day": today, "for_person": 2, "search": 5, "unverified": 7}])
        response = await api.client.request("GET", "/stats/machine-readers")
        body = response.json()
        assert body["status"] == "ok" and len(body["points"]) == 28 and body["points"][-1]["date"] == today
        assert body["totals"] == {"for_person": 2, "index_training": 0, "search": 5, "unverified": 7}
        assert response.headers["cache-control"] == STATS_CACHE
        assert "vendors" not in body and "synthetic" not in body

    async def test_a_second_load_runs_no_query(self, api: Harness, bigquery) -> None:
        await api.client.request("GET", "/stats/machine-readers")
        await api.client.request("GET", "/stats/machine-readers")
        assert len(bigquery[0].calls) == 1

    async def test_a_failure_is_unavailable_no_store_and_kept_briefly(self, api: Harness, bigquery) -> None:
        bigquery[0] = FakeQuery(error=RuntimeError("403 Access Denied"))
        for _ in range(3):
            response = await api.client.request("GET", "/stats/machine-readers")
            assert response.json()["status"] == "unavailable"
            assert response.headers["cache-control"] == NO_STORE
        assert len(bigquery[0].calls) == 1

    async def test_a_slow_query_answers_unavailable_after_the_wait_and_keeps_its_answer(
        self, api: Harness, bigquery, monkeypatch
    ) -> None:
        """A cold miss holds its request slot `WAIT_S` at most, not the query's whole timeout."""
        release = threading.Event()

        class Slow(FakeQuery):
            def rows(self, sql: str, since: datetime, until: datetime) -> list[dict[str, Any]]:
                release.wait(5)
                return super().rows(sql, since, until)

        bigquery[0] = Slow()
        monkeypatch.setattr(stats_cache, "WAIT_S", 0.05)
        response = await api.client.request("GET", "/stats/machine-readers")
        assert response.json()["status"] == "unavailable"
        assert response.headers["cache-control"] == NO_STORE
        release.set()
        for _ in range(100):
            if stats_cache._values:
                break
            await asyncio.sleep(0.01)
        response = await api.client.request("GET", "/stats/machine-readers")
        assert response.json()["status"] == "ok" and len(bigquery[0].calls) == 1

    async def test_no_client_is_unavailable(self, api: Harness, bigquery) -> None:
        bigquery[0] = None  # type: ignore[call-overload]
        response = await api.client.request("GET", "/stats/machine-readers")
        assert response.json()["status"] == "unavailable"
        assert response.headers["cache-control"] == NO_STORE


class TestSharedLinks:
    async def _seed(self, api: Harness) -> None:
        today = _today()
        async with api.session_maker() as session:
            repository = LinkShareRepository(session)

            async def count(times: int, **key: Any) -> None:
                for _ in range(times):
                    await repository.count(**key)

            await count(3, day=today, platform="slack", verified=True, page="lesen", source="live")
            await count(2, day=today, platform="whatsapp", verified=False, page="home", source="live")
            await count(
                1, day=today - timedelta(days=1), platform="linkedin", verified=True, page="home", source="live"
            )
            # Neither may reach the public numbers: a client no table names, and a probe off the edge.
            await count(4, day=today, platform="other", verified=True, page="home", source="live")
            await count(5, day=today, platform="slack", verified=True, page="quiz", source="synthetic")
            # Outside the 28 days.
            await count(9, day=today - timedelta(days=28), platform="slack", verified=True, page="home", source="live")
            await session.commit()

    async def test_without_a_database_not_configured_and_never_cached(self, api: Harness, monkeypatch) -> None:
        monkeypatch.setattr(stats, "is_db_configured", lambda: False)
        response = await api.client.request("GET", "/stats/shared-links")
        assert response.json()["status"] == "not_configured"
        assert response.headers["cache-control"] == NO_STORE

    async def test_a_missing_table_is_unavailable_and_never_cached(self, api: Harness, monkeypatch) -> None:
        @asynccontextmanager
        async def broken() -> AsyncIterator[AsyncSession]:
            raise RuntimeError("relation link_shares does not exist")
            yield  # pragma: no cover

        monkeypatch.setattr(shared_links, "get_db_context", broken)
        monkeypatch.setattr(stats, "is_db_configured", lambda: True)
        response = await api.client.request("GET", "/stats/shared-links")
        assert response.json()["status"] == "unavailable"
        assert response.headers["cache-control"] == NO_STORE

    async def test_verified_is_the_main_number_and_unverified_stands_apart(self, database: Harness) -> None:
        await self._seed(database)
        response = await database.client.request("GET", "/stats/shared-links")
        body = response.json()
        assert response.headers["cache-control"] == STATS_CACHE
        assert body["status"] == "ok" and body["window_days"] == 28 and len(body["days"]) == 28
        # 3 slack + 1 linkedin verified; the 2 whatsapp fetches stand apart; `other` and the probe are not here.
        assert (body["verified"], body["unverified"]) == (4, 2)
        assert body["days"][-1] == {"date": _today().isoformat(), "verified": 3, "unverified": 2}
        # WhatsApp has unverified fetches only: its count is in the side line, the platform is the owner's to see.
        assert body["platforms"] == [
            {"platform": "slack", "verified": 3, "unverified": 0},
            {"platform": "linkedin", "verified": 1, "unverified": 0},
        ]
        assert body["pages"] == [
            {"page": "lesen", "route": "/lesen", "verified": 3, "unverified": 0},
            {"page": "home", "route": "/", "verified": 1, "unverified": 2},
        ]
        assert "other" not in {entry["platform"] for entry in body["platforms"]}
        assert "quiz" not in {entry["page"] for entry in body["pages"]}

    async def test_an_empty_window_is_ok_with_zeros(self, database: Harness) -> None:
        body = (await database.client.request("GET", "/stats/shared-links")).json()
        assert body["status"] == "ok" and (body["verified"], body["unverified"]) == (0, 0)
        assert body["platforms"] == [] and body["pages"] == []


class TestDetail:
    async def test_without_the_admin_credential_401(self, api: Harness) -> None:
        response = await api.client.request("GET", "/stats/detail")
        assert response.status == 401

    async def test_the_detail_carries_what_the_tiles_leave_out(self, database: Harness, bigquery) -> None:
        bigquery[0] = FakeQuery(
            rows=[
                {
                    "requests": 9,
                    "verified": 4,
                    "unverified": 5,
                    "synthetic": 600,
                    "vendors": [{"assistant": "other", "kind": "unknown", "requests": 3, "unverified": 3}],
                    "daily": [],
                }
            ]
        )
        await TestSharedLinks()._seed(database)
        response = await database.client.request("GET", "/stats/detail", headers=database.admin_headers())
        assert response.status == 200
        assert response.headers["cache-control"] == NO_STORE
        body = response.json()
        assert body["days"] == 28
        machine = body["machine_readers"]
        assert machine["status"] == "ok" and machine["synthetic"] == 600 and len(machine["daily"]) == 28
        assert machine["vendors"][0]["assistant"] == "other"
        shares = body["shared_links"]
        assert shares["status"] == "ok"
        assert (shares["verified"], shares["unverified"], shares["other"], shares["other_verified"]) == (4, 2, 4, 4)
        assert shares["synthetic"] == 5
        assert {"page": "quiz", "platform": "slack", "source": "synthetic", "verified": 5, "unverified": 0} in (
            shares["rows"]
        )

    async def test_the_seven_day_window(self, database: Harness, bigquery) -> None:
        response = await database.client.request(
            "GET", "/stats/detail", params={"days": 7}, headers=database.admin_headers()
        )
        body = response.json()
        assert body["days"] == 7 and body["machine_readers"]["days"] == 7 and body["shared_links"]["window_days"] == 7

    async def test_another_window_is_refused(self, api: Harness) -> None:
        response = await api.client.request("GET", "/stats/detail", params={"days": 30}, headers=api.admin_headers())
        assert response.status == 422

    async def test_each_half_fails_on_its_own(self, api: Harness, bigquery, monkeypatch) -> None:
        bigquery[0] = FakeQuery(error=RuntimeError("timeout"))
        monkeypatch.setattr(stats, "is_db_configured", lambda: False)
        body = (await api.client.request("GET", "/stats/detail", headers=api.admin_headers())).json()
        assert body["machine_readers"]["status"] == "unavailable"
        assert body["shared_links"]["status"] == "not_configured"

    async def test_the_two_halves_run_side_by_side(self, api: Harness, monkeypatch) -> None:
        """Each half passes a barrier only while the other is in flight: run one after the other, neither would."""
        both = asyncio.Barrier(2)
        real_machine, real_shares = stats._machine_detail, stats._shares_detail

        async def machine(days: int) -> Any:
            await asyncio.wait_for(both.wait(), 1)
            return await real_machine(days)

        async def shares(days: int) -> Any:
            await asyncio.wait_for(both.wait(), 1)
            return await real_shares(days)

        monkeypatch.setattr(stats, "_machine_detail", machine)
        monkeypatch.setattr(stats, "_shares_detail", shares)
        response = await api.client.request("GET", "/stats/detail", headers=api.admin_headers())
        assert response.status == 200
        assert response.json()["machine_readers"]["status"] == "not_configured"
