"""The machine-read aggregates (`api/machine_reads_query.py`): the public tile's query and the owner's detail.

No test reaches BigQuery: the queries go to a fake that records the SQL and the window start and answers rows.
Beside anyplot's cases (`tests/unit/api/test_machine_reads_query.py` there) this suite pins the two things the
committed views decide and the queries must repeat because they read `_AllLogs` directly: the deduplication of
`api/telemetry/views/01_reads.sql` (one row per line id, nginx's row of a hop first) and the public filter
`api/telemetry/views/02_daily.sql` describes (served, `live`, verified, the surfaces `page`/`shell`/`asset`). The
preview image (`og`) never counts in the tile — it is a share (Fable review of PR 4a).
"""

from __future__ import annotations

import re
import threading
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, get_args

import pytest

from api import machine_reads_query
from api.machine_reads import AUDIENCE_SQL, Surface
from api.machine_reads_query import (
    DEDUP_MARGIN,
    DEDUP_ORDER,
    DEDUP_PARTITION,
    DETAIL_WINDOWS,
    PUBLIC_AUDIENCES,
    PUBLIC_DAYS,
    PUBLIC_SURFACES,
    SERVED,
    MachineReadsUnavailable,
    QueryIncomplete,
    QueryTruncated,
    decode_rows,
    detail_sql,
    detail_start,
    public_sql,
    public_start,
    query_client,
    read_detail,
    read_public,
)


ROOT = Path(__file__).resolve().parent.parent
VIEWS = ROOT / "api" / "telemetry" / "views"
DATASET = "kurrentschrift.machine_reads"
NOW = datetime(2026, 12, 20, 13, 50, tzinfo=UTC)

DETAIL_ROW: dict[str, Any] = {
    "requests": 81,
    "verified": 50,
    "unverified": 31,
    "synthetic": 10,
    "vendors": [
        {
            "assistant": "perplexity",
            "kind": "index",
            "category": None,
            "requests": 27,
            "verified": 0,
            "unverified": 27,
            "pages": 14,
            "assets": 8,
            "og": 5,
            "not_found": 0,
            "top_paths": [{"key": "asset:glyph_svg v0-loth-1866/a", "count": 1}, {"key": "", "count": 1}],
        },
        {
            "assistant": "ahrefs",
            "kind": "seo",
            "category": "Search Engine Optimization",
            "requests": 25,
            "verified": 25,
            "unverified": 0,
            "pages": 3,
            "shell": 17,
            "machine_files": 2,
            "api": 1,
            "other_surface": 2,
            "not_found": 1,
            "top_paths": [{"key": "shell:other", "count": 6}],
        },
        {"assistant": None, "kind": "index", "requests": 3},
    ],
    "daily": [
        {
            "day": "2026-12-20",
            "for_person": 0,
            "index_training": 16,
            "search": 4,
            "seo": 30,
            "preview": 2,
            "other": 1,
            "unverified": 31,
        }
    ],
}


class FakeQuery:
    def __init__(self, rows: list[dict[str, Any]] | None = None, error: Exception | None = None) -> None:
        self.calls: list[tuple[str, datetime, datetime]] = []
        self._rows = rows if rows is not None else [DETAIL_ROW]
        self._error = error

    def rows(self, sql: str, since: datetime, until: datetime) -> list[dict[str, Any]]:
        self.calls.append((sql, since, until))
        if self._error is not None:
            raise self._error
        return self._rows


def _flat(text: str) -> str:
    """SQL with every run of whitespace as one space, so a clause compares across line breaks."""
    return re.sub(r"\s+", " ", text).strip()


def _view_comment(name: str) -> str:
    """A view file's leading `--` comment as one line."""
    lines = (VIEWS / name).read_text(encoding="utf-8").splitlines()
    return " ".join(line.removeprefix("--").strip() for line in lines if line.startswith("--"))


class TestTheViewsRule:
    """The queries read `_AllLogs` and must decide exactly as the committed views do."""

    def test_the_deduplication_is_the_base_views(self) -> None:
        reads = (VIEWS / "01_reads.sql").read_text(encoding="utf-8")
        clause = re.search(r"QUALIFY ROW_NUMBER\(\) OVER \((.*?)\) = 1;", reads, re.DOTALL)
        assert clause, "01_reads.sql has no QUALIFY ROW_NUMBER() … = 1"
        assert _flat(clause.group(1)) == f"PARTITION BY {DEDUP_PARTITION} ORDER BY {DEDUP_ORDER}"
        for build in (public_sql, detail_sql):
            assert f"QUALIFY ROW_NUMBER() OVER ( PARTITION BY {DEDUP_PARTITION} ORDER BY {DEDUP_ORDER} ) = 1" in (
                _flat(build(DATASET))
            )

    def test_the_verdict_column_reads_like_the_base_views(self) -> None:
        reads = (VIEWS / "01_reads.sql").read_text(encoding="utf-8")
        column = "NULLIF(JSON_VALUE(json_payload.verified_category), '') AS verified_category"
        assert column in reads
        for build in (public_sql, detail_sql):
            assert column in build(DATASET)

    def test_served_is_the_daily_views_served(self) -> None:
        daily = (VIEWS / "02_daily.sql").read_text(encoding="utf-8")
        assert f"COUNTIF{SERVED} AS served" in daily
        assert f"AND {SERVED}" in public_sql(DATASET)

    def test_the_public_surfaces_are_the_ones_the_daily_view_names(self) -> None:
        comment = _view_comment("02_daily.sql")
        named = re.search(r"public tile counts `live`, verified, served reads of the surfaces ([^.]+)\.", comment)
        assert named, "02_daily.sql no longer says which surfaces the public tile counts"
        assert tuple(re.findall(r"`(\w+)`", named.group(1))) == PUBLIC_SURFACES

    def test_the_audience_fold_is_the_daily_views(self) -> None:
        assert AUDIENCE_SQL in (VIEWS / "02_daily.sql").read_text(encoding="utf-8")
        assert AUDIENCE_SQL in public_sql(DATASET) and AUDIENCE_SQL in detail_sql(DATASET)


class TestQueries:
    @pytest.mark.parametrize("build", [public_sql, detail_sql])
    def test_prune_to_the_window_before_they_deduplicate(self, build) -> None:
        sql = build(DATASET)
        assert f"`{DATASET}_logs._AllLogs`" in sql
        assert "JSON_VALUE(json_payload.log_type) = 'machine_read'" in sql
        assert "CURRENT_TIMESTAMP" not in sql and "CURRENT_DATE" not in sql

    @pytest.mark.parametrize("build", [public_sql, detail_sql])
    def test_deduplicate_with_a_margin_and_cut_the_window_after(self, build) -> None:
        """Both lines of a hop that straddles the window's start reach the `QUALIFY`, so the query keeps the row
        the view keeps (nginx's) and counts the hop in the window exactly when the view's row falls in it."""
        sql = build(DATASET)
        margin = f"timestamp >= TIMESTAMP_SUB(@since, INTERVAL {DEDUP_MARGIN})"
        qualify = sql.index("QUALIFY ROW_NUMBER()")
        assert sql.index(margin) < qualify  # partitions pruned before the deduplication
        # The window cut after it, both ends: every field of an answer covers the same UTC days.
        assert sql.index("WHERE ts >= @since AND ts < @until") > qualify
        assert "timestamp >= @since" not in sql and "@until" not in sql[:qualify]
        # Every count reads the cut lines, never the margin.
        assert sql.count("FROM deduplicated") == 1

    def test_the_margin_is_a_day(self) -> None:
        """An API line queued under `--cpu-throttling` can land hours after nginx's copy of the same hop."""
        assert DEDUP_MARGIN == "1 DAY"

    def test_the_tile_counts_verified_served_live_reads_on_page_shell_and_asset(self) -> None:
        sql = public_sql(DATASET)
        assert "source = 'live'" in sql
        # The literal, not PUBLIC_SURFACES: widening the tile's surfaces must fail here too.
        assert "surface IN ('page', 'shell', 'asset')" in sql
        for audience in ("for_person", "index_training", "search"):
            assert f"COUNTIF(verified_category IS NOT NULL AND audience = '{audience}') AS {audience}" in sql

    def test_a_preview_image_never_counts_in_the_tile(self) -> None:
        """`og` is a share (the shared-links tile); the machine-reader tile must never count it."""
        assert "og" in get_args(Surface)
        assert "og" not in PUBLIC_SURFACES
        assert "'og'" not in public_sql(DATASET)

    def test_the_unverified_count_takes_only_a_named_vendor_in_the_tiles_audiences(self) -> None:
        assert (
            "COUNTIF(verified_category IS NULL AND assistant NOT IN ('other', 'unknown') "
            "AND audience IN ('for_person', 'index_training', 'search'))\n    AS unverified"
        ) in public_sql(DATASET)
        assert PUBLIC_AUDIENCES == ("for_person", "index_training", "search")

    def test_the_owner_query_counts_every_live_line_and_the_synthetic_apart(self) -> None:
        sql = detail_sql(DATASET)
        live_cte = f"live AS (\n  SELECT *, {AUDIENCE_SQL} AS audience FROM lines WHERE source = 'live'\n)"
        assert live_cte in sql
        # After the `live` CTE, only the synthetic total reads `lines`; every other count reads `live`.
        rest = sql.split(live_cte, 1)[1]
        # `synthetic` is every line that is not live, so live + synthetic is every line of the window.
        assert rest.count("FROM lines") == 1 and "COUNTIF(source IS DISTINCT FROM 'live') FROM lines" in rest
        assert "status BETWEEN" not in sql  # every status: the matrix has a 404 column
        assert "surface IN (" not in sql  # every surface
        assert "PARTITION BY assistant, kind ORDER BY COUNT(*) DESC, key) <= 5" in sql

    def test_a_line_without_a_vendor_or_purpose_still_has_a_vendor_row(self) -> None:
        """The vendor rows group by both; a NULL in either would drop the line from every row but not the totals."""
        for build in (public_sql, detail_sql):
            sql = build(DATASET)
            assert "IFNULL(JSON_VALUE(json_payload.assistant), 'unknown') AS assistant" in sql
            assert "IFNULL(JSON_VALUE(json_payload.kind), 'unknown') AS kind" in sql

    def test_the_owner_query_counts_each_surface_apart(self) -> None:
        sql = detail_sql(DATASET)
        for surface in get_args(Surface):
            assert f"COUNTIF(surface = '{surface}') AS" in sql, surface

    def test_the_owner_query_keeps_seo_and_preview_apart(self) -> None:
        sql = detail_sql(DATASET)
        for audience in ("seo", "preview", "other"):
            assert f"COUNTIF(verified_category IS NOT NULL AND audience = '{audience}') AS {audience}" in sql

    def test_a_route_key_names_the_surface_so_a_page_and_its_preview_differ(self) -> None:
        assert "CONCAT(surface, ':', route" in detail_sql(DATASET)


class TestWindows:
    def test_the_tile_starts_at_utc_midnight_27_days_back_all_day(self) -> None:
        early = public_start(datetime(2026, 12, 20, 0, 0, 1, tzinfo=UTC))
        late = public_start(datetime(2026, 12, 20, 23, 59, 59, tzinfo=UTC))
        assert early == late == datetime(2026, 11, 23, tzinfo=UTC)

    def test_the_owner_window_starts_at_utc_midnight_days_minus_one_back(self) -> None:
        assert detail_start(7, NOW) == datetime(2026, 12, 14, tzinfo=UTC)
        assert detail_start(28, NOW) == datetime(2026, 11, 23, tzinfo=UTC)


class TestReadPublic:
    ROWS: list[dict[str, Any]] = [
        {"day": "2026-12-20", "for_person": 2, "index_training": 16, "search": 3, "unverified": 26},
        {"day": "2026-11-23", "for_person": 1, "index_training": 0, "search": 5, "unverified": 1},
        {"day": None, "for_person": 99},
    ]

    def test_zero_fills_28_days_oldest_first_and_sums_them(self) -> None:
        fake = FakeQuery(rows=self.ROWS)
        answer = read_public(fake, DATASET, now=NOW)
        assert answer.status == "ok" and answer.days == PUBLIC_DAYS
        assert [point.date for point in answer.points][:2] == ["2026-11-23", "2026-11-24"]
        assert answer.points[-1].date == "2026-12-20" and len(answer.points) == 28
        assert answer.points[1].model_dump() == {
            "date": "2026-11-24",
            "for_person": 0,
            "index_training": 0,
            "search": 0,
            "unverified": 0,
        }
        assert answer.totals.model_dump() == {"for_person": 3, "index_training": 16, "search": 8, "unverified": 27}
        # The window is [since, until): 28 whole UTC days, ending at the start of tomorrow.
        assert fake.calls[0][1:] == (datetime(2026, 11, 23, tzinfo=UTC), datetime(2026, 12, 21, tzinfo=UTC))
        assert answer.generated_at.endswith("Z")

    def test_the_answer_has_no_vendor_and_no_preview(self) -> None:
        """The vendor matrix, `other` and the previews are the owner's (§11 E4)."""
        body = read_public(FakeQuery(rows=self.ROWS), DATASET, now=NOW).model_dump()
        assert set(body) == {"status", "days", "points", "totals", "generated_at"}
        assert set(body["totals"]) == {"for_person", "index_training", "search", "unverified"}

    def test_an_empty_answer_is_28_zero_days(self) -> None:
        answer = read_public(FakeQuery(rows=[]), DATASET, now=NOW)
        assert answer.status == "ok" and len(answer.points) == 28
        assert set(answer.totals.model_dump().values()) == {0}

    def test_a_negative_or_odd_count_reads_as_zero(self) -> None:
        rows = [{"day": "2026-12-20", "for_person": -3, "index_training": True, "search": "4"}]
        assert set(read_public(FakeQuery(rows=rows), DATASET, now=NOW).totals.model_dump().values()) == {0}

    def test_raises_so_the_caller_keeps_nothing(self) -> None:
        with pytest.raises(RuntimeError):
            read_public(FakeQuery(error=RuntimeError("403 Access Denied")), DATASET)
        with pytest.raises(MachineReadsUnavailable):
            read_public(None, DATASET)
        with pytest.raises(ValueError):
            read_public(FakeQuery(), "kurrentschrift.x`; DROP")


class TestReadDetail:
    def test_reads_the_totals_the_vendors_and_every_day_newest_first(self) -> None:
        fake = FakeQuery()
        detail = read_detail(fake, DATASET, 7, now=NOW)
        assert detail.status == "ok" and detail.days == 7
        assert (detail.requests, detail.verified, detail.unverified, detail.synthetic) == (81, 50, 31, 10)
        # A row without a vendor is dropped; a path without a key too.
        assert [(vendor.assistant, vendor.kind) for vendor in detail.vendors] == [
            ("perplexity", "index"),
            ("ahrefs", "seo"),
        ]
        assert detail.vendors[0].category is None
        assert [path.key for path in detail.vendors[0].top_paths] == ["asset:glyph_svg v0-loth-1866/a"]
        assert (detail.vendors[0].assets, detail.vendors[0].og) == (8, 5)
        ahrefs = detail.vendors[1]
        assert (ahrefs.pages, ahrefs.shell, ahrefs.machine_files, ahrefs.api, ahrefs.other_surface) == (3, 17, 2, 1, 2)
        assert [day.date for day in detail.daily] == [f"2026-12-{n}" for n in range(20, 13, -1)]
        assert (detail.daily[0].seo, detail.daily[0].preview, detail.daily[0].other) == (30, 2, 1)
        assert detail.daily[1].unverified == 0
        assert fake.calls[0][1:] == (datetime(2026, 12, 14, tzinfo=UTC), datetime(2026, 12, 21, tzinfo=UTC))

    def test_an_empty_answer_is_every_day_with_zeros(self) -> None:
        detail = read_detail(FakeQuery(rows=[]), DATASET, 28, now=NOW)
        assert detail.status == "ok" and len(detail.daily) == 28 and detail.vendors == []

    @pytest.mark.parametrize("days", [0, 1, 30])
    def test_only_the_two_windows(self, days: int) -> None:
        assert days not in DETAIL_WINDOWS
        with pytest.raises(ValueError):
            read_detail(FakeQuery(), DATASET, days)

    def test_raises_on_a_failure(self) -> None:
        with pytest.raises(RuntimeError):
            read_detail(FakeQuery(error=RuntimeError("timeout")), DATASET, 7)
        with pytest.raises(MachineReadsUnavailable):
            read_detail(None, DATASET, 7)


class TestRestAnswer:
    """`decode_rows` reads the owner's one row: REPEATED STRUCT vendors with a nested REPEATED STRUCT."""

    PATH_FIELDS = [
        {"name": "key", "type": "STRING", "mode": "NULLABLE"},
        {"name": "count", "type": "INTEGER", "mode": "NULLABLE"},
    ]
    ANSWER: dict[str, Any] = {
        "jobComplete": True,
        "schema": {
            "fields": [
                {"name": "requests", "type": "INTEGER", "mode": "NULLABLE"},
                {
                    "name": "vendors",
                    "type": "RECORD",
                    "mode": "REPEATED",
                    "fields": [
                        {"name": "assistant", "type": "STRING", "mode": "NULLABLE"},
                        {"name": "kind", "type": "STRING", "mode": "NULLABLE"},
                        {"name": "requests", "type": "INTEGER", "mode": "NULLABLE"},
                        {"name": "category", "type": "STRING", "mode": "NULLABLE"},
                        {"name": "top_paths", "type": "RECORD", "mode": "REPEATED", "fields": PATH_FIELDS},
                    ],
                },
                {
                    "name": "daily",
                    "type": "RECORD",
                    "mode": "REPEATED",
                    "fields": [
                        {"name": "day", "type": "DATE", "mode": "NULLABLE"},
                        {"name": "search", "type": "INTEGER", "mode": "NULLABLE"},
                    ],
                },
            ]
        },
        "rows": [
            {
                "f": [
                    {"v": "25"},
                    {
                        "v": [
                            {
                                "v": {
                                    "f": [
                                        {"v": "ahrefs"},
                                        {"v": "seo"},
                                        {"v": "25"},
                                        {"v": "Search Engine Optimization"},
                                        {"v": [{"v": {"f": [{"v": "page:home"}, {"v": "3"}]}}]},
                                    ]
                                }
                            }
                        ]
                    },
                    {"v": [{"v": {"f": [{"v": "2026-12-20"}, {"v": "4"}]}}]},
                ]
            }
        ],
    }

    def test_types_the_nested_cells(self) -> None:
        assert decode_rows(self.ANSWER) == [
            {
                "requests": 25,
                "vendors": [
                    {
                        "assistant": "ahrefs",
                        "kind": "seo",
                        "requests": 25,
                        "category": "Search Engine Optimization",
                        "top_paths": [{"key": "page:home", "count": 3}],
                    }
                ],
                "daily": [{"day": "2026-12-20", "search": 4}],
            }
        ]

    def test_types_the_other_scalars(self) -> None:
        answer = {
            "jobComplete": True,
            "schema": {
                "fields": [
                    {"name": "share", "type": "FLOAT64"},
                    {"name": "flag", "type": "BOOL"},
                    {"name": "none", "type": "INTEGER"},
                ]
            },
            "rows": [{"f": [{"v": "0.5"}, {"v": "true"}, {"v": None}]}],
        }
        assert decode_rows(answer) == [{"share": 0.5, "flag": True, "none": None}]

    def test_an_unfinished_job_is_a_failure_kept_longer(self) -> None:
        with pytest.raises(QueryIncomplete) as raised:
            decode_rows({"jobComplete": False})
        # The process cache keeps it five minutes, not 45 s: the job billed its scan and would be slow again.
        assert raised.value.retry_after_s == 300.0

    def test_a_cut_answer_fails_loudly(self) -> None:
        """A second page of rows is never read; an answer that has one is refused rather than shown cut."""
        with pytest.raises(QueryTruncated):
            decode_rows({"jobComplete": True, "schema": {"fields": []}, "rows": [], "pageToken": "next"})

    def test_feeds_the_detail(self) -> None:
        class Rest:
            def rows(self, sql: str, since: datetime, until: datetime) -> list[dict[str, Any]]:
                return decode_rows(TestRestAnswer.ANSWER)

        detail = read_detail(Rest(), DATASET, 7, now=NOW)
        assert detail.status == "ok" and detail.requests == 25
        assert detail.vendors[0].top_paths[0].key == "page:home" and detail.vendors[0].top_paths[0].count == 3
        assert detail.daily[0].date == "2026-12-20" and detail.daily[0].search == 4


class TestTheClient:
    @pytest.mark.parametrize("dataset", [None, "", "machine_reads", "kurrentschrift.x`; DROP TABLE y; --"])
    def test_no_dataset_no_client(self, dataset: str | None) -> None:
        assert query_client(dataset) is None

    def test_a_client_that_cannot_start_is_none_and_not_kept(self, monkeypatch) -> None:
        attempts: list[str] = []

        def refuse(project: str) -> None:
            attempts.append(project)
            raise RuntimeError("no default credentials")

        monkeypatch.setattr(machine_reads_query, "BigQueryRest", refuse)
        monkeypatch.setattr(machine_reads_query, "_CLIENTS", {})
        assert query_client(DATASET) is None
        assert query_client(DATASET) is None
        assert attempts == ["kurrentschrift", "kurrentschrift"]

    def test_a_started_client_is_kept_per_project(self, monkeypatch) -> None:
        made: list[str] = []

        class Client:
            def __init__(self, project: str) -> None:
                made.append(project)

            def rows(self, sql: str, since: datetime, until: datetime) -> list[dict[str, Any]]:
                return []

        monkeypatch.setattr(machine_reads_query, "BigQueryRest", Client)
        monkeypatch.setattr(machine_reads_query, "_CLIENTS", {})
        first = query_client(DATASET)
        assert first is not None and query_client(DATASET) is first and made == ["kurrentschrift"]

    def test_the_rest_call_names_the_project_and_passes_the_window_as_a_parameter(self, monkeypatch) -> None:
        sent: dict[str, Any] = {}

        class Answer:
            def raise_for_status(self) -> None:
                return None

            def json(self) -> dict[str, Any]:
                return {"jobComplete": True, "schema": {"fields": []}, "rows": []}

        class Session:
            def post(self, url: str, json: dict[str, Any], timeout: float) -> Answer:
                sent.update(url=url, body=json, timeout=timeout)
                return Answer()

        client = machine_reads_query.BigQueryRest("kurrentschrift", session_factory=Session)
        assert client.rows("SELECT 1", datetime(2026, 11, 23, tzinfo=UTC), datetime(2026, 12, 21, tzinfo=UTC)) == []
        assert sent["url"].endswith("/projects/kurrentschrift/queries")
        assert sent["body"]["useLegacySql"] is False
        assert {p["name"]: p["parameterValue"]["value"] for p in sent["body"]["queryParameters"]} == {
            "since": "2026-11-23 00:00:00+00:00",
            "until": "2026-12-21 00:00:00+00:00",
        }
        # The bucket's region, and a bill cap: a query that would scan more fails instead of running.
        assert sent["body"]["location"] == "europe-west4"
        assert sent["body"]["maximumBytesBilled"] == str(1 << 30)

    def test_each_thread_has_its_own_session_and_threads_run_side_by_side(self) -> None:
        """No session is used by two threads at once (`requests` does not promise that is safe), and no call waits
        for another: a slow owner's detail must not hold up a cold public tile."""
        sessions: list[Any] = []
        all_inside = threading.Barrier(3, timeout=2)

        class Answer:
            def raise_for_status(self) -> None:
                return None

            def json(self) -> dict[str, Any]:
                return {"jobComplete": True, "schema": {"fields": []}, "rows": []}

        class Session:
            def __init__(self) -> None:
                self.inside = 0
                self.overlapped = False
                sessions.append(self)

            def post(self, url: str, json: dict[str, Any], timeout: float) -> Answer:
                self.inside += 1
                self.overlapped = self.overlapped or self.inside > 1
                all_inside.wait()  # passes only when three calls are in flight at the same time
                time.sleep(0.01)
                self.inside -= 1
                return Answer()

        client = machine_reads_query.BigQueryRest("kurrentschrift", session_factory=Session)
        errors: list[BaseException] = []

        def call() -> None:
            try:
                client.rows("SELECT 1", NOW, NOW)
            except BaseException as exc:  # noqa: BLE001 — collected for the assertion below
                errors.append(exc)

        threads = [threading.Thread(target=call) for _ in range(3)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        assert errors == []
        assert len(sessions) == 3 and not any(session.overlapped for session in sessions)

    def test_a_thread_keeps_its_session(self) -> None:
        made: list[int] = []

        class Session:
            def __init__(self) -> None:
                made.append(1)

            def post(self, url: str, json: dict[str, Any], timeout: float) -> Any:
                class Answer:
                    def raise_for_status(self) -> None:
                        return None

                    def json(self) -> dict[str, Any]:
                        return {"jobComplete": True, "schema": {"fields": []}, "rows": []}

                return Answer()

        client = machine_reads_query.BigQueryRest("kurrentschrift", session_factory=Session)
        client.rows("SELECT 1", NOW, NOW)
        client.rows("SELECT 1", NOW, NOW)
        assert len(made) == 1
