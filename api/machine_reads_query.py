"""Aggregates of the machine-read telemetry: the public tile of `/statistik` and the owner's detail.

Both writers (`api/machine_reads.py`, `app/nginx.conf`) put one content-free line per machine read into the
`machine-reads` log bucket, which BigQuery reads through the linked dataset `<MACHINE_READS_DATASET>_logs`
(`kurrentschrift.machine_reads_logs`; docs/proposals/statistik-seite.md §4, §9 S8). This module runs two queries
over it and answers counts only: per day, per audience, per vendor and purpose, and per route name or closed id.
Every key is a value of a closed set or a validated id, so nothing here can carry an IP address, a user agent, a
query string, a raw path or a requested word.

- `public_sql` and `read_public` feed `GET /stats/machine-readers`: the last `PUBLIC_DAYS` UTC days of `live`
  reads that Cloudflare verified, served (2xx or 304), on the surfaces `PUBLIC_SURFACES` — a page, the SPA shell,
  an asset; never `og`, the preview image, which is the shared-links tile's (`api/shared_links.py`) — split into
  the three audiences of `PUBLIC_AUDIENCES`. Beside them one count the tile names as not verified: the same reads
  by a named vendor of `AI_AGENTS` that carried no verdict.
- `detail_sql` and `read_detail` feed the machine half of `GET /stats/detail` (admin): every line of the last 7 or
  28 UTC days, verified or not, every status and surface — the vendor matrix with its five most requested routes,
  the `other` vendor, the per-day audiences including `seo` and `preview`, and the `synthetic` probes apart.

Both raise when the query fails; `api/routers/stats.py` decides what is kept (`api/stats_cache.py`).

Deduplication. Cloud Logging may deliver a line twice, and on a crawler hop nginx and the API both write the hop
under nginx's id; the base view `api/telemetry/views/01_reads.sql` keeps one row per `line_id`, nginx's first (its
status is the one the crawler got), then the earliest. These queries read `_AllLogs` directly — the view
deduplicates over the whole bucket, which no time filter can prune — and must deduplicate exactly the same way:
`DEDUP_PARTITION` and `DEDUP_ORDER` are the view's clause, and `tests/test_machine_reads_query.py` reads both out
of the file. A `timestamp` filter comes before the `QUALIFY`, so BigQuery prunes the log view's partitions to the
window plus `DEDUP_MARGIN`, and the window itself is cut after it (`_lines` says why). The public filter is the
one `api/telemetry/views/02_daily.sql` describes (`SERVED`, the surfaces), pinned the same way.

Cost. BigQuery's result cache does not answer a repeat, because the linked `_AllLogs` view changes with every line
that arrives; the process cache bounds how often a query runs. Each window starts at 00:00 UTC, so a day's answers
cover the same days.

The BigQuery client is anyplot's small REST path (`api/agent_usage.py` there): `jobs.query` through google-auth's
`AuthorizedSession`, `decode_rows` types the answer by its schema. No BigQuery client library and no gRPC in the
image. Ported from anyplot (`api/machine_reads_query.py`), adapted to this site's line: no MCP, the surfaces
`asset`/`machine_file`/`api`, the ids `source_id`/`glyph_key`, nginx-first deduplication.
"""

from __future__ import annotations

import logging
import re
import threading
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any, Literal, Protocol

from pydantic import BaseModel, Field

from api.machine_reads import AUDIENCE_SQL


logger = logging.getLogger(__name__)

Status = Literal["ok", "not_configured", "unavailable"]
"""`ok` with numbers; `not_configured` while `MACHINE_READS_DATASET` is unset or no dataset name; `unavailable`
when BigQuery does not answer (no client, no table yet, no permission, a timeout)."""

PUBLIC_DAYS = 28
"""The tile's window: today and the 27 UTC days before it."""
DETAIL_WINDOWS = (7, 28)
"""The windows of the owner's detail, in days."""
TOP_PATHS = 5
"""The routes kept per vendor row."""
PUBLIC_SURFACES = ("page", "shell", "asset")
"""What the tile counts as a read: a page (prerendered, or the shell a crawler nginx does not prerender gets) and
an asset (a letter or word rendered, a chart crop). Never `og`: a preview image's fetch is a share, counted by the
shared-links tile. The machine files and the rest of the JSON API are left out, as anyplot does."""
PUBLIC_AUDIENCES = ("for_person", "index_training", "search")
"""The audiences the tile shows, from `AUDIENCE_SQL`; `seo`, `preview` and `other` are the owner's to see."""
SERVED = "(status BETWEEN 200 AND 299 OR status = 304)"
"""A served answer, the daily view's `served`."""
DEDUP_PARTITION = "JSON_VALUE(json_payload.line_id)"
"""One row per line id, as in the base view."""
DEDUP_ORDER = "IF(JSON_VALUE(json_payload.writer) = 'nginx', 0, 1), timestamp"
"""nginx's row of a hop first, then the earliest copy, as in the base view."""
DEDUP_MARGIN = "1 DAY"
"""How far before the window the deduplication reads, so both lines of a hop across the window's start meet in
the `QUALIFY`. nginx writes its line when the hop ends (read timeout 10 s); the API queues its own, and under
`--cpu-throttling` a queued line can wait for the instance's next request — on a quiet night that can be well over
an hour. A day covers that with room. A bounded heuristic, not the view's rule: the view deduplicates over the
whole bucket. The cost is one more day of partitions in a 28-day scan (about 4 %, still megabytes)."""

DATASET_PATTERN = re.compile(r"^[a-z][a-z0-9-]{4,28}[a-z0-9]\.[A-Za-z_][A-Za-z0-9_]{0,1018}$")
"""`<project>.<dataset>`, checked before it goes into the SQL text: a dataset name cannot be a query parameter.
The dataset leaves room for the `_logs` suffix of the linked log dataset (1,024 characters at most)."""
LOGS_SUFFIX = "_logs"
"""The linked log dataset is the views dataset's name plus this suffix (`kurrentschrift.machine_reads_logs`)."""


class MachineReadsUnavailable(Exception):
    """The dataset is configured, but the BigQuery client could not start (no credentials)."""


# --- Answers ------------------------------------------------------------------------------


class UsageItem(BaseModel):
    """A key and its count."""

    key: str
    count: int = Field(ge=0)


class MachineReaderPoint(BaseModel):
    """One UTC day of the tile: verified, served, live reads on the public surfaces, by audience."""

    date: str
    for_person: int = Field(default=0, ge=0)
    index_training: int = Field(default=0, ge=0)
    search: int = Field(default=0, ge=0)
    unverified: int = Field(default=0, ge=0)
    """The same reads by a named vendor that carried no verdict — never part of the three audiences."""


class MachineReaderTotals(BaseModel):
    """The window's sums of the points."""

    for_person: int = Field(default=0, ge=0)
    index_training: int = Field(default=0, ge=0)
    search: int = Field(default=0, ge=0)
    unverified: int = Field(default=0, ge=0)


class MachineReadersResponse(BaseModel):
    """The answer of `GET /stats/machine-readers`."""

    status: Status
    days: int = PUBLIC_DAYS
    points: list[MachineReaderPoint] = Field(default_factory=list)
    """Every day of the window, oldest first, a day without reads with zeros; empty unless `status` is `ok`."""
    totals: MachineReaderTotals = Field(default_factory=MachineReaderTotals)
    generated_at: str


class MachineReadsVendor(BaseModel):
    """One vendor and purpose of the owner's matrix, every status and surface counted."""

    assistant: str
    kind: str
    category: str | None = None
    """Cloudflare's category on most of the row's verified lines; None when none was verified."""
    requests: int = Field(default=0, ge=0)
    verified: int = Field(default=0, ge=0)
    unverified: int = Field(default=0, ge=0)
    pages: int = Field(default=0, ge=0)
    """Page reads answered with the prerendered page."""
    shell: int = Field(default=0, ge=0)
    """Page reads answered with the SPA's shell: a crawler that runs no JavaScript read nothing."""
    assets: int = Field(default=0, ge=0)
    og: int = Field(default=0, ge=0)
    machine_files: int = Field(default=0, ge=0)
    api: int = Field(default=0, ge=0)
    other_surface: int = Field(default=0, ge=0)
    """Requests outside every named route (the admin routes, a made-up path)."""
    not_found: int = Field(default=0, ge=0)
    top_paths: list[UsageItem] = Field(default_factory=list)
    """The most requested routes: `surface:route`, then the closed ids of a served answer (`asset:glyph_svg
    v0-loth-1866/a`)."""


class MachineReadsDay(BaseModel):
    """One UTC day of the owner's table: live lines, verified by audience, the unverified apart."""

    date: str
    for_person: int = Field(default=0, ge=0)
    index_training: int = Field(default=0, ge=0)
    search: int = Field(default=0, ge=0)
    seo: int = Field(default=0, ge=0)
    preview: int = Field(default=0, ge=0)
    other: int = Field(default=0, ge=0)
    """Verified lines of the `other` audience: a verified bot neither `AI_AGENTS` nor its category names."""
    unverified: int = Field(default=0, ge=0)


class MachineReadsDetail(BaseModel):
    """The machine half of `GET /stats/detail?days=N`."""

    status: Status
    days: int
    generated_at: str
    requests: int = Field(default=0, ge=0)
    """Live lines of the window, every surface and status."""
    verified: int = Field(default=0, ge=0)
    unverified: int = Field(default=0, ge=0)
    synthetic: int = Field(default=0, ge=0)
    """Lines of the probes and anyone else off the edge (a raw `*.run.app` origin, a hop without the proof),
    outside every other count."""
    vendors: list[MachineReadsVendor] = Field(default_factory=list)
    """One row per vendor and purpose, most requests first; `other` is the vendor no token names."""
    daily: list[MachineReadsDay] = Field(default_factory=list)
    """Every day of the window, newest first; empty unless `status` is `ok`."""


# --- Windows ------------------------------------------------------------------------------


def _midnight(now: datetime | None, days_back: int) -> datetime:
    current = (now or datetime.now(UTC)).astimezone(UTC)
    return datetime.combine(current.date() - timedelta(days=days_back), datetime.min.time(), UTC)


def public_start(now: datetime | None = None) -> datetime:
    """The tile's start: 00:00 UTC `PUBLIC_DAYS - 1` days before today, the same for the whole day."""
    return _midnight(now, PUBLIC_DAYS - 1)


def detail_start(days: int, now: datetime | None = None) -> datetime:
    """The owner's window start: 00:00 UTC `days - 1` days before today, the same for the whole day."""
    return _midnight(now, days - 1)


# --- Queries ------------------------------------------------------------------------------


def _quoted(values: tuple[str, ...]) -> str:
    return ", ".join(f"'{value}'" for value in values)


def _lines(dataset: str, columns: str) -> str:
    """The window's machine-read lines of the linked log dataset, deduplicated like the base view.

    The deduplication reads `DEDUP_MARGIN` more than the window and the window, `@since` up to the exclusive
    `@until`, is cut after it: with the cut before the `QUALIFY`, a hop straddling the window's start would keep
    the API's line inside it although the view keeps nginx's, outside. The view deduplicates over the whole bucket;
    this is a bounded stand-in for it — a hop whose two lines lie more than the margin apart could still count
    differently, which a day makes practically impossible. Above the window nothing is cut before the `QUALIFY`.
    `@until` makes every field of an answer cover the same UTC days, whatever arrives while the query runs.
    nginx writes an empty `verified_category` for an unverified request; it reads as NULL, as in the view. A line
    without a vendor or a purpose (none is written so, but the sink keeps whatever arrives) reads as `unknown`, so
    it still has a vendor row and the totals stay the rows' sum.
    """
    return f"""deduplicated AS (
  SELECT
    timestamp AS ts,
    JSON_VALUE(json_payload.source) AS source,
    IFNULL(JSON_VALUE(json_payload.assistant), 'unknown') AS assistant,
    IFNULL(JSON_VALUE(json_payload.kind), 'unknown') AS kind,
    NULLIF(JSON_VALUE(json_payload.verified_category), '') AS verified_category,
    JSON_VALUE(json_payload.surface) AS surface,
    LAX_INT64(json_payload.status) AS status{columns}
  FROM `{dataset}{LOGS_SUFFIX}._AllLogs`
  WHERE timestamp >= TIMESTAMP_SUB(@since, INTERVAL {DEDUP_MARGIN})
    AND JSON_VALUE(json_payload.log_type) = 'machine_read'
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY {DEDUP_PARTITION}
    ORDER BY {DEDUP_ORDER}
  ) = 1
),
lines AS (
  SELECT * FROM deduplicated WHERE ts >= @since AND ts < @until
)"""


def public_sql(dataset: str) -> str:
    """The tile's query: one row per UTC day with reads, the three audiences and the unverified.

    Live lines only, on the public surfaces and served. An audience counts a line Cloudflare verified
    (`verified_category IS NOT NULL`); the unverified count takes only a named vendor in the same audiences, so a
    crawler only Cloudflare could have named is never called one that carried a name.
    """
    audiences = _quoted(PUBLIC_AUDIENCES)
    counts = ",\n  ".join(
        f"COUNTIF(verified_category IS NOT NULL AND audience = '{audience}') AS {audience}"
        for audience in PUBLIC_AUDIENCES
    )
    return f"""
WITH {_lines(dataset, "")},
reads AS (
  SELECT DATE(ts) AS day, assistant, verified_category, {AUDIENCE_SQL} AS audience
  FROM lines
  WHERE source = 'live'
    AND surface IN ({_quoted(PUBLIC_SURFACES)})
    AND {SERVED}
)
SELECT
  day,
  {counts},
  COUNTIF(verified_category IS NULL AND assistant NOT IN ('other', 'unknown') AND audience IN ({audiences}))
    AS unverified
FROM reads
GROUP BY day
ORDER BY day
"""


_PATH_KEY = "CONCAT(surface, ':', route, IFNULL(CONCAT(' ', source_id), ''), IFNULL(CONCAT('/', glyph_key), ''))"
"""A route row's key: the surface and the route name, then the closed ids a served answer carries. The surface
tells a page from its preview image, which carry the same name (`page:home`, `og:home`)."""


def detail_sql(dataset: str) -> str:
    """The owner's query: one row with the window's totals, the vendor matrix and the per-day counts.

    Every live line counts, whatever its surface, status or verdict, in the totals and in exactly one vendor row
    (so the rows add up to `requests`); `synthetic` counts every line that is not `live` — the probes, and a line
    without a source, should one ever arrive. A vendor row is a vendor and purpose with the category Cloudflare
    gave most of its verified lines and its `TOP_PATHS` most requested routes.
    """
    columns = """,
    JSON_VALUE(json_payload.route) AS route,
    JSON_VALUE(json_payload.source_id) AS source_id,
    JSON_VALUE(json_payload.glyph_key) AS glyph_key"""
    return f"""
WITH {_lines(dataset, columns)},
live AS (
  SELECT *, {AUDIENCE_SQL} AS audience FROM lines WHERE source = 'live'
),
categories AS (
  SELECT assistant, kind, verified_category AS category
  FROM live
  WHERE verified_category IS NOT NULL
  GROUP BY assistant, kind, verified_category
  QUALIFY ROW_NUMBER() OVER (PARTITION BY assistant, kind ORDER BY COUNT(*) DESC, verified_category) = 1
),
paths AS (
  SELECT assistant, kind, ARRAY_AGG(STRUCT(key, count) ORDER BY count DESC, key) AS top_paths
  FROM (
    SELECT assistant, kind, {_PATH_KEY} AS key, COUNT(*) AS count
    FROM live
    GROUP BY assistant, kind, key
    QUALIFY ROW_NUMBER() OVER (PARTITION BY assistant, kind ORDER BY COUNT(*) DESC, key) <= {TOP_PATHS}
  )
  GROUP BY assistant, kind
),
vendors AS (
  SELECT
    assistant,
    kind,
    COUNT(*) AS requests,
    COUNTIF(verified_category IS NOT NULL) AS verified,
    COUNTIF(verified_category IS NULL) AS unverified,
    COUNTIF(surface = 'page') AS pages,
    COUNTIF(surface = 'shell') AS shell,
    COUNTIF(surface = 'asset') AS assets,
    COUNTIF(surface = 'og') AS og,
    COUNTIF(surface = 'machine_file') AS machine_files,
    COUNTIF(surface = 'api') AS api,
    COUNTIF(surface = 'other') AS other_surface,
    COUNTIF(status = 404) AS not_found
  FROM live
  GROUP BY assistant, kind
),
days AS (
  SELECT
    DATE(ts) AS day,
    COUNTIF(verified_category IS NOT NULL AND audience = 'for_person') AS for_person,
    COUNTIF(verified_category IS NOT NULL AND audience = 'index_training') AS index_training,
    COUNTIF(verified_category IS NOT NULL AND audience = 'search') AS search,
    COUNTIF(verified_category IS NOT NULL AND audience = 'seo') AS seo,
    COUNTIF(verified_category IS NOT NULL AND audience = 'preview') AS preview,
    COUNTIF(verified_category IS NOT NULL AND audience = 'other') AS other,
    COUNTIF(verified_category IS NULL) AS unverified
  FROM live
  GROUP BY day
)
SELECT
  (SELECT COUNT(*) FROM live) AS requests,
  (SELECT COUNTIF(verified_category IS NOT NULL) FROM live) AS verified,
  (SELECT COUNTIF(verified_category IS NULL) FROM live) AS unverified,
  (SELECT COUNTIF(source IS DISTINCT FROM 'live') FROM lines) AS synthetic,
  ARRAY(
    SELECT AS STRUCT vendors.*, categories.category, paths.top_paths
    FROM vendors
    LEFT JOIN categories USING (assistant, kind)
    LEFT JOIN paths USING (assistant, kind)
    ORDER BY requests DESC, assistant, kind
  ) AS vendors,
  ARRAY(SELECT AS STRUCT * FROM days ORDER BY day DESC) AS daily
"""


# --- The BigQuery client ------------------------------------------------------------------


class RowsQuery(Protocol):
    """Runs one standard-SQL query with the TIMESTAMP parameters `@since` and `@until` (exclusive) and returns its
    rows as dicts."""

    def rows(self, sql: str, since: datetime, until: datetime) -> list[dict[str, Any]]: ...


BIGQUERY_SCOPE = "https://www.googleapis.com/auth/bigquery"
QUERY_URL = "https://bigquery.googleapis.com/bigquery/v2/projects/{project}/queries"
QUERY_TIMEOUT_S = 20.0
QUERY_LOCATION = "europe-west4"
"""Where the `machine-reads` log bucket, and so its linked dataset, lives (statistics plan §4): pinned, so a job never
starts in a default location and fails to find the dataset there."""
MAX_BYTES_BILLED = 1 << 30
"""1 GiB: a query that would bill more fails instead of running. A line is ~400 bytes and the site sees thousands
of machine reads a month, so a 28-day window scans megabytes (BigQuery bills at least 10 MB per query); a scan near
a gibibyte means the partition pruning is lost or something floods the bucket, and then the query should stop, not
bill — the cap costs at most a few tenths of a cent per run, never a surprise. Raise it only with a measurement."""


class QueryIncomplete(Exception):
    """BigQuery did not finish the query within `QUERY_TIMEOUT_S` (`jobComplete: false`).

    Kept five minutes by the process cache rather than the usual 45 s (`retry_after_s`, `api/stats_cache.py`): the
    job ran and billed its scan, and a query that is too slow now would be too slow again on the next page load."""

    retry_after_s = 300.0


class QueryTruncated(Exception):
    """BigQuery answered only the first page of rows (`pageToken`). The queries return at most one row per day, so
    this means a query changed shape — failing loudly beats showing a silently cut answer."""


class BigQueryRest:
    """`RowsQuery` on BigQuery's REST API (`jobs.query`), billed to the dataset's project.

    It runs through google-auth's `AuthorizedSession` (the runtime service account's credentials on Cloud Run), so
    the API image carries no BigQuery client library and no gRPC. One synchronous call: the query is small, and an
    answer that is not complete within `QUERY_TIMEOUT_S` counts as a failure (`QueryIncomplete`), never a poll.
    One session per thread of the request pool: `requests` does not promise that a session is safe across threads,
    and one shared session behind a lock would make a slow owner's detail hold up a cold public tile. The
    credentials are shared; each session refreshes its token under its own lock.
    """

    def __init__(self, project: str, session_factory: Callable[[], Any] | None = None) -> None:
        if session_factory is None:
            # Deferred: only a configured dataset needs credentials, and a local run never resolves them.
            import google.auth
            from google.auth.transport.requests import AuthorizedSession

            credentials, _ = google.auth.default(scopes=[BIGQUERY_SCOPE])

            def session_factory() -> Any:
                return AuthorizedSession(credentials)

        self._new_session = session_factory
        self._local = threading.local()
        self._url = QUERY_URL.format(project=project)

    def _session(self) -> Any:
        session = getattr(self._local, "session", None)
        if session is None:
            session = self._local.session = self._new_session()
        return session

    def rows(self, sql: str, since: datetime, until: datetime) -> list[dict[str, Any]]:
        body = {
            "query": sql,
            "useLegacySql": False,
            "useQueryCache": True,
            "location": QUERY_LOCATION,
            # int64 travels as a string in BigQuery's JSON.
            "maximumBytesBilled": str(MAX_BYTES_BILLED),
            "timeoutMs": int(QUERY_TIMEOUT_S * 1000),
            "parameterMode": "NAMED",
            "queryParameters": [
                {
                    "name": name,
                    "parameterType": {"type": "TIMESTAMP"},
                    "parameterValue": {"value": value.strftime("%Y-%m-%d %H:%M:%S+00:00")},
                }
                for name, value in (("since", since), ("until", until))
            ],
        }
        response = self._session().post(self._url, json=body, timeout=QUERY_TIMEOUT_S + 10)
        response.raise_for_status()
        return decode_rows(response.json())


def decode_rows(answer: dict[str, Any]) -> list[dict[str, Any]]:
    """The rows of a `jobs.query` answer as dicts, typed by its schema (REST sends every scalar as a string)."""
    if not answer.get("jobComplete", False):
        raise QueryIncomplete
    if answer.get("pageToken"):
        raise QueryTruncated
    fields = (answer.get("schema") or {}).get("fields") or []
    return [
        {field["name"]: _cell(field, cell) for field, cell in zip(fields, row.get("f") or [], strict=False)}
        for row in answer.get("rows") or []
    ]


def _cell(field: dict[str, Any], cell: dict[str, Any] | None) -> Any:
    value = (cell or {}).get("v")
    if field.get("mode") == "REPEATED":
        return [_scalar(field, item.get("v") if isinstance(item, dict) else None) for item in value or []]
    return _scalar(field, value)


def _scalar(field: dict[str, Any], value: Any) -> Any:
    if value is None:
        return None
    kind = field.get("type")
    if kind in ("RECORD", "STRUCT"):
        subfields = field.get("fields") or []
        return {sub["name"]: _cell(sub, cell) for sub, cell in zip(subfields, value.get("f") or [], strict=False)}
    if kind in ("INTEGER", "INT64"):
        return int(value)
    if kind in ("FLOAT", "FLOAT64", "NUMERIC", "BIGNUMERIC"):
        return float(value)
    if kind in ("BOOLEAN", "BOOL"):
        return value == "true"
    return value


_CLIENTS: dict[str, RowsQuery] = {}
_CLIENTS_LOCK = threading.Lock()


def query_client(dataset: str | None) -> RowsQuery | None:
    """The BigQuery client for `dataset`'s project, one per process once it started, or None when the dataset is
    unset or the client cannot start. A failure is never kept: the next request tries again (credentials that
    appear later, a transient metadata-server error)."""
    if not dataset or not DATASET_PATTERN.fullmatch(dataset):
        return None
    project = dataset.split(".", 1)[0]
    with _CLIENTS_LOCK:
        client = _CLIENTS.get(project)
    if client is not None:
        return client
    try:
        client = BigQueryRest(project=project)
    except Exception as exc:  # noqa: BLE001 — no credentials (a local run): the tile's `unavailable` state
        logger.warning("BigQuery client unavailable: %s", type(exc).__name__)
        return None
    with _CLIENTS_LOCK:
        return _CLIENTS.setdefault(project, client)


# --- Reading ------------------------------------------------------------------------------


def now_iso() -> str:
    """The current UTC time as `YYYY-MM-DDTHH:MM:SSZ`, the answers' `generated_at`."""
    return datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def _count(value: Any) -> int:
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else 0


def _text(value: Any) -> str | None:
    return value if isinstance(value, str) and value else None


def _day(value: Any) -> str | None:
    """A row's day as `YYYY-MM-DD`: the REST answer sends a DATE as that string."""
    return value[:10] if isinstance(value, str) and len(value) >= 10 else None


def _checked(query: RowsQuery | None, dataset: str) -> RowsQuery:
    if not DATASET_PATTERN.fullmatch(dataset):
        raise ValueError("not a dataset name")
    if query is None:
        raise MachineReadsUnavailable
    return query


def empty_public(status: Status) -> MachineReadersResponse:
    """The tile's answer without numbers: `not_configured` or `unavailable`."""
    return MachineReadersResponse(status=status, generated_at=now_iso())


def empty_detail(status: Status, days: int) -> MachineReadsDetail:
    """The owner's answer without numbers: `not_configured` or `unavailable`."""
    return MachineReadsDetail(status=status, days=days, generated_at=now_iso())


def read_public(query: RowsQuery | None, dataset: str, *, now: datetime | None = None) -> MachineReadersResponse:
    """The tile's 28 days, oldest first and zero-filled, and their totals.

    Raises when the dataset name is not one, when the client could not start and when the query fails: the caller
    keeps only an answer, so the tile recovers once BigQuery answers.
    """
    query = _checked(query, dataset)
    since = public_start(now)
    rows = query.rows(public_sql(dataset), since, since + timedelta(days=PUBLIC_DAYS))
    by_day = {day: row for row in rows if (day := _day(row.get("day")))}
    points = []
    for offset in range(PUBLIC_DAYS):
        date = (since + timedelta(days=offset)).date().isoformat()
        row = by_day.get(date, {})
        points.append(
            MachineReaderPoint(
                date=date,
                for_person=_count(row.get("for_person")),
                index_training=_count(row.get("index_training")),
                search=_count(row.get("search")),
                unverified=_count(row.get("unverified")),
            )
        )
    totals = MachineReaderTotals(
        for_person=sum(point.for_person for point in points),
        index_training=sum(point.index_training for point in points),
        search=sum(point.search for point in points),
        unverified=sum(point.unverified for point in points),
    )
    return MachineReadersResponse(status="ok", points=points, totals=totals, generated_at=now_iso())


def _paths(value: Any) -> list[UsageItem]:
    if not isinstance(value, list):
        return []
    items = []
    for entry in value[:TOP_PATHS]:
        key, count = (entry.get("key"), entry.get("count")) if isinstance(entry, dict) else (None, None)
        if isinstance(key, str) and key and isinstance(count, int):
            items.append(UsageItem(key=key, count=_count(count)))
    return items


_VENDOR_COUNTS = (
    "requests",
    "verified",
    "unverified",
    "pages",
    "shell",
    "assets",
    "og",
    "machine_files",
    "api",
    "other_surface",
    "not_found",
)


def _vendor(row: dict[str, Any]) -> MachineReadsVendor | None:
    assistant, kind = _text(row.get("assistant")), _text(row.get("kind"))
    if assistant is None or kind is None:
        return None
    return MachineReadsVendor(
        assistant=assistant,
        kind=kind,
        category=_text(row.get("category")),
        top_paths=_paths(row.get("top_paths")),
        **{name: _count(row.get(name)) for name in _VENDOR_COUNTS},
    )


_DAY_COUNTS = ("for_person", "index_training", "search", "seo", "preview", "other", "unverified")


def _detail_day(date: str, row: dict[str, Any]) -> MachineReadsDay:
    return MachineReadsDay(date=date, **{name: _count(row.get(name)) for name in _DAY_COUNTS})


def read_detail(query: RowsQuery | None, dataset: str, days: int, *, now: datetime | None = None) -> MachineReadsDetail:
    """The owner's detail for the last `days` UTC days. Raises like `read_public`."""
    if days not in DETAIL_WINDOWS:
        raise ValueError("not a detail window")
    query = _checked(query, dataset)
    since = detail_start(days, now)
    rows = query.rows(detail_sql(dataset), since, since + timedelta(days=days))
    row = rows[0] if rows else {}
    entries = [entry for entry in row.get("daily") or [] if isinstance(entry, dict)]
    by_day = {day: entry for entry in entries if (day := _day(entry.get("day")))}
    vendors = [vendor for entry in row.get("vendors") or [] if isinstance(entry, dict) and (vendor := _vendor(entry))]
    dates = [(since + timedelta(days=offset)).date().isoformat() for offset in reversed(range(days))]
    return MachineReadsDetail(
        status="ok",
        days=days,
        generated_at=now_iso(),
        requests=_count(row.get("requests")),
        verified=_count(row.get("verified")),
        unverified=_count(row.get("unverified")),
        synthetic=_count(row.get("synthetic")),
        vendors=vendors,
        daily=[_detail_day(date, by_day.get(date, {})) for date in dates],
    )
