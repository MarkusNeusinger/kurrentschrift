"""The statistics routes (`api/routers/stats.py`) over HTTP: the three public tiles and the owner's detail.

What is under test: each tile answers `ok`, `not_configured` or `unavailable` on its own; `STATS_CACHE` goes on an
`ok` answer only and everything else is `no-store`; a failure is kept briefly, so a second load in the span runs no
query; the public answers carry no vendor, no `other`, no probe and no unverified share in the main number; the
detail is admin-gated and carries all of it; the visitors are the Plausible site's days, and engaged visitors are
counted from `engaged_since` only. BigQuery and Plausible are fakes; Postgres is the harness's SQLite.
"""

from __future__ import annotations

import asyncio
import logging
import threading
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from datetime import UTC, date, datetime, timedelta
from email.utils import format_datetime
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from api import plausible_visitors, shared_links, stats_cache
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

    Every other suite has no dataset: `tests/production_guard.py` blanks the variable."""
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


PLAUSIBLE_URL = "https://plausible.io/api/v2/query"
API_KEY = "test-plausible-key"

Answer = dict[str, Any] | httpx.Response | Exception


class FakePlausible:
    """A Plausible Stats API that records each query and answers it by what it asks, not by its order.

    `totals` answers the query without filters, `engaged` the one with them: a body (status 200), an
    `httpx.Response`, or an exception the call raises."""

    def __init__(self, totals: Answer, engaged: Answer) -> None:
        self.queries: list[dict[str, Any]] = []
        self.headers: list[dict[str, str]] = []
        self._totals = totals
        self._engaged = engaged

    async def __aenter__(self) -> FakePlausible:
        return self

    async def __aexit__(self, *_args: object) -> bool:
        return False

    async def post(self, url: str, *, headers: dict[str, str], json: dict[str, Any]) -> httpx.Response:
        self.queries.append(json)
        self.headers.append(headers)
        answer = self._engaged if "filters" in json else self._totals
        if isinstance(answer, Exception):
            raise answer
        request = httpx.Request("POST", url)
        if isinstance(answer, httpx.Response):
            answer.request = request
            return answer
        return httpx.Response(200, json=answer, request=request)


@pytest.fixture
def plausible(api: Harness, monkeypatch) -> Iterator[list[FakePlausible]]:
    """A Plausible key set; the Stats API is whatever the test puts in the returned list.

    Every other suite has no key: `tests/production_guard.py` blanks the variable."""
    holder: list[FakePlausible] = [FakePlausible(totals={"results": []}, engaged={"results": []})]
    monkeypatch.setattr(settings, "plausible_api_key", API_KEY)
    monkeypatch.setattr(settings, "plausible_site_id", "kurrentschrift.ink")
    monkeypatch.setattr(settings, "plausible_api_url", PLAUSIBLE_URL)
    monkeypatch.setattr(settings, "plausible_timezone", "Europe/Zurich")
    monkeypatch.setattr(settings, "engaged_since", date(2026, 12, 20))
    monkeypatch.setattr(plausible_visitors, "client", lambda: holder[0])
    yield holder


async def _visitors(api: Harness, monkeypatch, now: datetime) -> Any:
    """`GET /stats/visitors` on the day of `now`, a fresh process cache."""
    stats_cache.clear()
    monkeypatch.setattr(stats, "_now", lambda: now)
    return await api.client.request("GET", "/stats/visitors")


# The days up to 2026-12-24: unique visitors and visits, and the unique visitors with `input=yes`.
TOTALS = {
    "results": [
        {"dimensions": ["2026-12-18"], "metrics": [264, 275]},
        {"dimensions": ["2026-12-19"], "metrics": [292, 303]},
        {"dimensions": ["2026-12-20"], "metrics": [515, 526]},
        {"dimensions": ["2026-12-21 00:00:00"], "metrics": [606, 614]},
        {"dimensions": ["2026-12-22"], "metrics": [100, 120]},
        {"dimensions": ["2026-12-23"], "metrics": [90]},  # a row without the visits
        {"dimensions": ["2026-12-24"], "metrics": [50, 55]},
    ]
}
ENGAGED = {
    "results": [
        {"dimensions": ["2026-12-19"], "metrics": [40]},  # the day the tracker shipped: not counted
        {"dimensions": ["2026-12-20"], "metrics": [61]},
        {"dimensions": ["2026-12-21"], "metrics": [80]},
        {"dimensions": ["2026-12-22"], "metrics": [150]},  # more than the day's visitors
        {"dimensions": ["2026-12-24"], "metrics": ["many"]},  # no number
    ]
}
NOON = datetime(2026, 12, 24, 12, tzinfo=UTC)


class TestVisitors:
    """anyplot's visitor cases (`tests/unit/api/test_routers.py` there), ported to this site's statuses, plus the
    refusals, the cache and the key's privacy this route adds."""

    async def test_without_a_key_not_configured_and_never_cached(self, api: Harness, monkeypatch) -> None:
        monkeypatch.setattr(plausible_visitors, "client", lambda: pytest.fail("no key, no call"))
        response = await api.client.request("GET", "/stats/visitors")
        assert response.status == 200
        body = response.json()
        assert body["status"] == "not_configured" and body["points"] == []
        assert body["engaged_since"] == settings.engaged_since.isoformat()
        assert response.headers["cache-control"] == NO_STORE

    async def test_an_upstream_failure_is_unavailable_not_zeros(self, plausible, api: Harness, monkeypatch) -> None:
        plausible[0] = FakePlausible(totals=RuntimeError("plausible down"), engaged=RuntimeError("plausible down"))
        response = await _visitors(api, monkeypatch, NOON)
        assert response.json()["status"] == "unavailable" and response.json()["points"] == []
        assert response.headers["cache-control"] == NO_STORE

    async def test_the_counts_fill_a_28_day_series(self, plausible, api: Harness, monkeypatch) -> None:
        plausible[0] = FakePlausible(
            totals={"results": [{"dimensions": ["2026-12-24"], "metrics": [42]}]}, engaged={"results": []}
        )
        response = await _visitors(api, monkeypatch, NOON)
        body = response.json()
        assert response.headers["cache-control"] == STATS_CACHE
        assert body["status"] == "ok" and body["days"] == 28 and len(body["points"]) == 28
        assert body["timezone"] == "Europe/Zurich"
        assert body["points"][-1] == {"date": "2026-12-24", "visitors": 42, "visits": 0, "engaged": 0}
        assert body["points"][0] == {"date": "2026-11-27", "visitors": 0, "visits": 0, "engaged": None}

    async def test_the_window_is_an_explicit_range_that_includes_today(
        self, plausible, api: Harness, monkeypatch
    ) -> None:
        """Plausible's `28d` preset ends yesterday, which kept anyplot's rightmost bar at zero."""
        await _visitors(api, monkeypatch, NOON)
        assert len(plausible[0].queries) == 2
        assert [query["date_range"] for query in plausible[0].queries] == [["2026-11-27", "2026-12-24"]] * 2

    @pytest.mark.parametrize(
        ("now", "last_day"),
        [
            # 00:30 in Zurich (CET, UTC+1) and still 2026-12-23 in UTC.
            (datetime(2026, 12, 23, 23, 30, tzinfo=UTC), "2026-12-24"),
            # 00:30 in Zurich (CEST, UTC+2): an offset fixed at one hour would still say 2026-07-14.
            (datetime(2026, 7, 14, 22, 30, tzinfo=UTC), "2026-07-15"),
            # 23:59 in Zurich: still the day before, as in UTC.
            (datetime(2026, 12, 23, 22, 59, tzinfo=UTC), "2026-12-23"),
        ],
    )
    async def test_the_days_are_the_plausible_sites_days(
        self, plausible, api: Harness, monkeypatch, now: datetime, last_day: str
    ) -> None:
        plausible[0] = FakePlausible(
            totals={"results": [{"dimensions": [last_day], "metrics": [7, 8]}]}, engaged={"results": []}
        )
        body = (await _visitors(api, monkeypatch, now)).json()
        first_day = (date.fromisoformat(last_day) - timedelta(days=27)).isoformat()
        assert [query["date_range"] for query in plausible[0].queries] == [[first_day, last_day]] * 2
        assert body["points"][-1]["date"] == last_day and body["points"][-1]["visitors"] == 7

    async def test_without_a_zone_database_unavailable_and_no_query(
        self, plausible, api: Harness, monkeypatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        def no_zone(name: str) -> ZoneInfo:
            raise ZoneInfoNotFoundError("No time zone found")

        monkeypatch.setattr(plausible_visitors, "ZoneInfo", no_zone)
        with caplog.at_level(logging.WARNING, logger="api.plausible_visitors"):
            response = await _visitors(api, monkeypatch, NOON)
        assert response.json()["status"] == "unavailable"
        assert response.headers["cache-control"] == NO_STORE
        assert plausible[0].queries == []
        [warning] = [record for record in caplog.records if "visitors read failed" in record.getMessage()]
        assert "ZoneInfoNotFoundError" in warning.getMessage()

    def test_the_time_zone_is_the_plausible_sites(self) -> None:
        """The default must match the Plausible site's reporting zone, and resolve where the tests run."""
        assert type(settings).model_fields["plausible_timezone"].default == "Europe/Zurich"
        assert ZoneInfo("Europe/Zurich").utcoffset(datetime(2026, 12, 20)) == timedelta(hours=1)
        assert type(settings).model_fields["engaged_since"].default == date(2026, 12, 20)
        assert type(settings).model_fields["plausible_site_id"].default == "kurrentschrift.ink"

    async def test_engaged_are_the_visitors_who_stayed_and_did_something(
        self, plausible, api: Harness, monkeypatch
    ) -> None:
        """A day's engaged visitors are its unique visitors with a `stayed_10s` event whose `input` is `yes`.

        Counted from `engaged_since`, the first full day of the event; never more than the day's visitors, and 0
        for a day the second query has no row for. The totals add up the counted days only — both of them."""
        plausible[0] = FakePlausible(totals=TOTALS, engaged=ENGAGED)
        response = await _visitors(api, monkeypatch, NOON)
        body = response.json()

        window = {
            "site_id": "kurrentschrift.ink",
            "date_range": ["2026-11-27", "2026-12-24"],
            "dimensions": ["time:day"],
        }
        assert sorted(plausible[0].queries, key=lambda query: "filters" in query) == [
            {**window, "metrics": ["visitors", "visits"]},
            {
                **window,
                "metrics": ["visitors"],
                # The event's name, not its goal: renaming the goal in the dashboard must not break the count.
                "filters": [["is", "event:name", ["stayed_10s"]], ["is", "event:props:input", ["yes"]]],
            },
        ]
        assert body["engaged_since"] == "2026-12-20"
        by_day = {point["date"]: point for point in body["points"]}
        assert len(by_day) == 28
        # Before the first full day of the event: the visitors are there, the engaged ones are not a number.
        assert by_day["2026-11-27"] == {"date": "2026-11-27", "visitors": 0, "visits": 0, "engaged": None}
        assert by_day["2026-12-18"] == {"date": "2026-12-18", "visitors": 264, "visits": 275, "engaged": None}
        assert by_day["2026-12-19"] == {"date": "2026-12-19", "visitors": 292, "visits": 303, "engaged": None}
        # From that day on: the count as Plausible answers it.
        assert by_day["2026-12-20"] == {"date": "2026-12-20", "visitors": 515, "visits": 526, "engaged": 61}
        assert by_day["2026-12-21"] == {"date": "2026-12-21", "visitors": 606, "visits": 614, "engaged": 80}
        # Cut to the day's visitors, of whom they are a part.
        assert by_day["2026-12-22"]["engaged"] == 100
        # No row in an answer that came: none of the day's visitors; a metric that is no number reads as zero.
        assert by_day["2026-12-23"] == {"date": "2026-12-23", "visitors": 90, "visits": 0, "engaged": 0}
        assert by_day["2026-12-24"]["engaged"] == 0
        # Five counted days; the 556 visitors of the days before stay out of the line beside the main number.
        assert body["totals"] == {"engaged": 61 + 80 + 100, "visitors": 515 + 606 + 100 + 90 + 50, "counted_days": 5}
        assert response.headers["cache-control"] == STATS_CACHE

    async def test_without_engaged_when_their_query_fails(
        self, plausible, api: Harness, monkeypatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        """A refused engaged query leaves every day uncounted and the tile `ok`; the log names the status and
        Plausible's answer, so a filter it cannot answer reads differently from an outage.

        On a cold miss this degraded answer is served, but `no-store` and retried after the engaged failure's own
        delay (a refused query: ten minutes) — never held an hour at the edge or in the process."""
        clock = [1000.0]
        monkeypatch.setattr(stats_cache, "clock", lambda: clock[0])
        refused = httpx.Response(400, text='{"error":\n  "Invalid filters in this query."}')
        plausible[0] = FakePlausible(totals=TOTALS, engaged=refused)
        with caplog.at_level(logging.WARNING, logger="api.plausible_visitors"):
            response = await _visitors(api, monkeypatch, NOON)
        body = response.json()
        assert body["status"] == "ok" and len(body["points"]) == 28
        assert all(point["engaged"] is None for point in body["points"])
        assert {point["date"]: point["visitors"] for point in body["points"]}["2026-12-21"] == 606
        assert body["totals"] == {"engaged": 0, "visitors": 0, "counted_days": 0}
        assert "degraded" not in body
        assert response.headers["cache-control"] == NO_STORE
        assert stats_cache._values["visitors"].refresh_at == pytest.approx(
            1000.0 + plausible_visitors.REFUSED_RETRY_AFTER_S
        )
        [warning] = [record for record in caplog.records if "engaged visitors" in record.getMessage()]
        # One line, quoted: the body's own line break does not reach the log.
        assert 'HTTP 400: \'{"error": "Invalid filters in this query."}\'' in warning.getMessage()
        assert "\n" not in warning.getMessage()

    async def test_a_degraded_refresh_never_replaces_a_good_answer(self, plausible, api: Harness, monkeypatch) -> None:
        clock = [1000.0]
        monkeypatch.setattr(stats_cache, "clock", lambda: clock[0])
        plausible[0] = FakePlausible(totals=TOTALS, engaged=ENGAGED)
        good = (await _visitors(api, monkeypatch, NOON)).json()
        assert good["totals"]["counted_days"] == 5

        # An hour on, the engaged query fails: the refresh fails, the good answer stands.
        clock[0] += stats.PUBLIC_REFRESH_AFTER_S + 1
        plausible[0] = FakePlausible(totals=TOTALS, engaged=httpx.Response(500))
        response = await api.client.request("GET", "/stats/visitors")
        assert response.json() == good and response.headers["cache-control"] == STATS_CACHE
        for _ in range(100):
            if not stats_cache._inflight:
                break
            await asyncio.sleep(0.01)
        assert len(plausible[0].queries) == 2
        assert stats_cache._failed_until["visitors"] == pytest.approx(clock[0] + stats_cache.RETRY_AFTER_S)
        response = await api.client.request("GET", "/stats/visitors")
        assert response.json() == good and response.headers["cache-control"] == STATS_CACHE
        # Inside the failure's span no one is asked again.
        assert len(plausible[0].queries) == 2

    async def test_a_degraded_answer_gives_way_to_a_newer_degraded_one(
        self, plausible, api: Harness, monkeypatch
    ) -> None:
        """Only a good kept answer is protected: a degraded one must not freeze the visitors until it expires."""
        clock = [1000.0]
        monkeypatch.setattr(stats_cache, "clock", lambda: clock[0])
        plausible[0] = FakePlausible(totals=TOTALS, engaged=httpx.Response(500))
        first = (await _visitors(api, monkeypatch, NOON)).json()
        assert first["points"][-1]["visitors"] == 50

        clock[0] += stats_cache.RETRY_AFTER_S + 1
        newer = {"results": [{"dimensions": ["2026-12-24"], "metrics": [77, 80]}]}
        plausible[0] = FakePlausible(totals=newer, engaged=httpx.Response(500))
        await api.client.request("GET", "/stats/visitors")  # the kept answer, while the refresh starts
        for _ in range(100):
            if not stats_cache._inflight:
                break
            await asyncio.sleep(0.01)
        response = await api.client.request("GET", "/stats/visitors")
        assert response.json()["points"][-1]["visitors"] == 77
        assert response.headers["cache-control"] == NO_STORE

    async def test_a_degraded_answer_waits_as_long_as_the_rate_limit_asks(
        self, plausible, api: Harness, monkeypatch
    ) -> None:
        clock = [1000.0]
        monkeypatch.setattr(stats_cache, "clock", lambda: clock[0])
        limited = httpx.Response(429, headers={"Retry-After": "3600"})
        plausible[0] = FakePlausible(totals=TOTALS, engaged=limited)
        response = await _visitors(api, monkeypatch, NOON)
        assert response.headers["cache-control"] == NO_STORE
        assert stats_cache._values["visitors"].refresh_at == pytest.approx(
            1000.0 + plausible_visitors.MAX_RETRY_AFTER_S
        )

    async def test_two_failures_keep_the_longer_delay(self, plausible, api: Harness, monkeypatch) -> None:
        clock = [1000.0]
        monkeypatch.setattr(stats_cache, "clock", lambda: clock[0])
        limited = httpx.Response(429, headers={"Retry-After": "900"})
        plausible[0] = FakePlausible(totals=httpx.Response(503), engaged=limited)
        response = await _visitors(api, monkeypatch, NOON)
        assert response.json()["status"] == "unavailable"
        assert stats_cache._failed_until["visitors"] == pytest.approx(1900.0)

    @pytest.mark.parametrize(
        ("offset_s", "expected_s"),
        [
            (300, 300.0),  # an HTTP-date five minutes ahead
            (-300, stats_cache.RETRY_AFTER_S),  # a date already past clamps up to the floor
            (99999, plausible_visitors.MAX_RETRY_AFTER_S),
        ],
    )
    def test_retry_after_reads_an_http_date(self, offset_s: int, expected_s: float) -> None:
        now = datetime(2026, 12, 24, 12, tzinfo=UTC)
        header = format_datetime(now + timedelta(seconds=offset_s), usegmt=True)
        response = httpx.Response(429, headers={"Retry-After": header})
        assert plausible_visitors._retry_after(response, now) == pytest.approx(expected_s)

    def test_retry_after_reads_seconds_and_tolerates_nonsense(self) -> None:
        assert plausible_visitors._retry_after(httpx.Response(429, headers={"Retry-After": "120"})) == 120.0
        nonsense = httpx.Response(429, headers={"Retry-After": "soon"})
        assert plausible_visitors._retry_after(nonsense) == plausible_visitors.REFUSED_RETRY_AFTER_S

    async def test_an_engaged_failure_before_engaged_since_is_no_degradation(
        self, plausible, api: Harness, monkeypatch
    ) -> None:
        """Before the first counted day there is nothing the engaged query could have added."""
        plausible[0] = FakePlausible(totals=TOTALS, engaged=httpx.Response(500))
        response = await _visitors(api, monkeypatch, datetime(2026, 12, 19, 12, tzinfo=UTC))
        assert response.json()["status"] == "ok" and response.headers["cache-control"] == STATS_CACHE

    async def test_unavailable_when_the_visitors_query_fails(self, plausible, api: Harness, monkeypatch) -> None:
        """Without the day's visitors there is nothing to draw, whatever the engaged query answered."""
        plausible[0] = FakePlausible(totals=httpx.ConnectTimeout("slow"), engaged=ENGAGED)
        response = await _visitors(api, monkeypatch, NOON)
        assert response.json()["status"] == "unavailable" and response.json()["points"] == []

    # --- beyond anyplot: refusals, the cache and the key ---------------------------------------

    @pytest.mark.parametrize(
        ("answer", "kept_s"),
        [
            (httpx.Response(401, json={"error": "Invalid API key"}), plausible_visitors.REFUSED_RETRY_AFTER_S),
            (httpx.Response(429, headers={"Retry-After": "120"}), 120.0),
            (httpx.Response(429, headers={"Retry-After": "99999"}), plausible_visitors.MAX_RETRY_AFTER_S),
            (httpx.Response(429), plausible_visitors.REFUSED_RETRY_AFTER_S),
            # Every other 4xx is a refusal a retry will not change — except a request timeout.
            (httpx.Response(402), plausible_visitors.REFUSED_RETRY_AFTER_S),
            (httpx.Response(404), plausible_visitors.REFUSED_RETRY_AFTER_S),
            (httpx.Response(408), stats_cache.RETRY_AFTER_S),
            (httpx.Response(503), stats_cache.RETRY_AFTER_S),
            (httpx.Response(200, json=["not", "a", "body"]), stats_cache.RETRY_AFTER_S),
        ],
    )
    async def test_a_refusal_is_unavailable_and_kept(
        self, plausible, api: Harness, monkeypatch, answer: httpx.Response, kept_s: float
    ) -> None:
        clock = [1000.0]
        monkeypatch.setattr(stats_cache, "clock", lambda: clock[0])
        plausible[0] = FakePlausible(totals=answer, engaged={"results": []})
        response = await _visitors(api, monkeypatch, NOON)
        assert response.json()["status"] == "unavailable"
        assert response.headers["cache-control"] == NO_STORE
        assert stats_cache._failed_until["visitors"] == pytest.approx(1000.0 + kept_s)
        # Inside the span the next load asks no one.
        response = await api.client.request("GET", "/stats/visitors")
        assert response.json()["status"] == "unavailable" and len(plausible[0].queries) == 2

    async def test_a_second_load_runs_no_query(self, plausible, api: Harness, monkeypatch) -> None:
        await _visitors(api, monkeypatch, NOON)
        await api.client.request("GET", "/stats/visitors")
        assert len(plausible[0].queries) == 2

    async def test_the_key_goes_in_the_header_and_never_into_a_log_line(
        self, plausible, api: Harness, monkeypatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        plausible[0] = FakePlausible(totals=httpx.Response(401, text="Invalid API key"), engaged={"results": []})
        with caplog.at_level(logging.DEBUG):
            await _visitors(api, monkeypatch, NOON)
        assert {headers["Authorization"] for headers in plausible[0].headers} == {f"Bearer {API_KEY}"}
        assert API_KEY not in caplog.text
        assert "HTTP 401" in caplog.text

    async def test_a_key_echoed_back_is_redacted_from_the_log(
        self, plausible, api: Harness, monkeypatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        echoed = httpx.Response(
            401, text=f"Invalid key {API_KEY}; header was Authorization: Bearer someone-elses-token"
        )
        plausible[0] = FakePlausible(totals=echoed, engaged=echoed)
        with caplog.at_level(logging.DEBUG):
            await _visitors(api, monkeypatch, NOON)
        assert API_KEY not in caplog.text and "someone-elses-token" not in caplog.text
        assert "Invalid key [redacted]" in caplog.text and "Bearer [redacted]" in caplog.text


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
