"""Machine reads: one content-free JSON line per request by a crawler or an AI assistant.

The line answers "which machines read the site, on whose behalf, and what did they read" without recording
anything about a person (docs/proposals/statistik-seite.md §4). The API writes one for every machine request it
answers (this module, called by the `record_machine_read` middleware in `api/main.py`); the site's nginx writes
the same keys for the requests it answers itself (`log_format machine_read` in `app/nginx.conf`). A Cloud Logging
sink routes every line with `jsonPayload.log_type="machine_read"` into the `machine-reads` log bucket, which
BigQuery reads through the linked dataset `kurrentschrift.machine_reads_logs`; the views in
`api/telemetry/views/` sit on top.

Who answers, writes. The API is the writer for everything it answers, including the prerendered pages nginx
fetches from `/seo-proxy/*` for a crawler; nginx is the writer for what it answers without the API (robots.txt,
llms.txt, sitemap.xml, the SPA shell a crawler it does not prerender receives, a redirect, the site gate's
refusal) and for every hop it proxies, whatever came back. Both write a hop under nginx's request id
(`hop_line_id`), and the base view keeps nginx's row: the status the crawler actually got.

A line is written when the request is a machine's by one of three signs: a user agent token of `AI_AGENTS`
(`api/analytics.py`), Cloudflare's verdict (`api/verdict.py`), or the path — every `/seo-proxy/*` request is a
machine read by definition, because nginx sends only crawlers there. A browser carries none of the three signs.
A HEAD probe is answered but never written, by either writer: it fetches nothing, and a crawler that probes
before it reads would otherwise be counted twice (`HeadAsGetMiddleware` sits inside this middleware for that
reason). Only production writes (`settings.is_production`): a dev run or the test suite must not put lines
into the stream the sink reads.

Never on a line: an IP address, the user agent, the referer, a query string, the raw path, a request body, the
`X-Prerender-Proof` value — and never a requested word: `/write/word` is written as its route name, the text in
its query or last path segment is not read at all. Every field is a `Literal` set, a bounded integer or an id
that matches a fixed pattern; a value outside its set becomes `None` before the line is built, and a line that
still fails validation is dropped with a warning that names the field, never the value. `source_id` (the Tafel)
and `glyph_key` are written only for a served response (2xx or 304), so an id a caller made up never lands: a
404 or a redirect carries the route name only.

Ported from the sister project anyplot (`api/machine_reads.py`), without its MCP half (no MCP server here),
with this site's closed route names, and with the verdict and source read through `api/verdict.py`, which
requires the hop proof anyplot does not have.
"""

from __future__ import annotations

import json
import logging
import os
import queue
import re
import secrets
import sys
import threading
import time
from collections.abc import Mapping
from typing import Annotated, Any, Literal, cast

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, ValidationError
from starlette.requests import Request

from api.analytics import AI_AGENTS, detect_ai_agent
from api.verdict import (
    FALLBACK_VERDICT,
    UNKNOWN_CATEGORY,
    VERIFIED_CATEGORIES,
    Source,
    hop_proven,
    is_hop_path,
    source_of,
    verified_category,
)
from core.config import settings
from core.database.models import SHARE_PAGES


LOGGER_NAME = "kurrentschrift.machine_reads"
"""The logger of the lines. It does not propagate and writes the bare message to stdout: the root handler of
`api/main.py` (`logging.basicConfig`) would prefix the time and level, and Cloud Run would store the line as
`textPayload`, which the sink's `jsonPayload.log_type` filter never matches."""
LOG_TYPE: Literal["machine_read"] = "machine_read"
SCHEMA: Literal[1] = 1
"""The line format's version: a field renamed or removed is a new schema; a field or a value added is not."""
DEFAULT_SERVICE = "kurrentschrift-api"


QUEUE_SIZE = 10_000
"""How many lines may wait for the writer thread: ~4 MB at ~400 bytes a line. Past that a line is dropped and
counted, never waited for."""
LINE_QUEUE: queue.Queue[logging.LogRecord] = queue.Queue(maxsize=QUEUE_SIZE)
"""The lines between the request and stdout. A request only ever does a non-blocking put here; the writer thread
(started in the app's lifespan, `start_writer`) does the write and the flush. A slow or blocked
stdout pipe therefore stalls that thread, never the event loop that serves every other request — which matters
because `/seo-proxy/*` is exempt from the rate limiter and a caller can produce lines as fast as it likes."""

DROPPED = 0
"""Lines dropped because the queue was full. Each is a read nobody will count."""
WRITE_FAILURES = 0
"""Lines the stdout handler failed to write (an error the stream raised on write or flush)."""


def _is_power_of_two(n: int) -> bool:
    return n & (n - 1) == 0


class _LineHandler(logging.StreamHandler):
    """The stdout handler of the lines; its own class so a re-import can tell it is already attached.

    `StreamHandler.emit` catches a failing write or flush and calls `handleError` instead of raising. The stock
    `handleError` prints a traceback that is easy to miss; this one counts the failure and warns, by the
    exception's type only, on the 1st, 2nd, 4th, 8th … failure so a broken pipe cannot flood stderr in turn.
    """

    def handleError(self, record: logging.LogRecord) -> None:  # noqa: N802 — the stdlib's name
        global WRITE_FAILURES
        WRITE_FAILURES += 1
        if _is_power_of_two(WRITE_FAILURES):
            failure = sys.exc_info()[0]
            warn.warning(
                "machine read line not written (%s), %d so far", getattr(failure, "__name__", "?"), WRITE_FAILURES
            )


def _stdout_logger() -> logging.Logger:
    """The dedicated logger, with exactly one stdout handler however often the module is imported."""
    lines = logging.getLogger(LOGGER_NAME)
    if not any(isinstance(handler, _LineHandler) for handler in lines.handlers):
        handler = _LineHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("%(message)s"))
        lines.addHandler(handler)
    lines.setLevel(logging.INFO)
    lines.propagate = False
    return lines


logger = _stdout_logger()
warn = logging.getLogger(__name__)


# --- Closed sets --------------------------------------------------------------------------

Writer = Literal["api", "nginx"]
Kind = Literal["user_directed", "index", "training", "search", "inspection", "seo", "unknown"]
"""The purpose `AI_AGENTS` records for the user agent's vendor token; `unknown` when no token matched."""
Surface = Literal["page", "shell", "asset", "og", "machine_file", "api", "other"]
"""`page` is a prerendered `/seo-proxy/*` read at the API, or what nginx answers itself for a crawler it would
prerender; `shell` the SPA shell nginx serves a crawler it does not prerender; `asset` a single letter or word
the API renders (SVG or JSON) or a chart crop — the reads an assistant makes to SHOW something; `og` the per-page
preview image `/og/{page}.png` (plan §5), named by the page key it previews — the same names as the pages, the
surface tells the two apart. A messenger's fetch of it is counted as a share (`api/shared_links.py`) and writes a
line here only when it carries one of the three signs; `og` never counts in the public machine-reader tile."""
Route = Literal[
    # pages, prerendered (API) or answered by nginx
    "home",
    "schriftkunde",
    "lesen",
    "vergleichen",
    "quiz",
    "tafel",
    "schreiben",
    "uebungsblatt",
    "federprobe",
    "impressum",
    # the statistics page (noindex, prerendered like the others) and its preview image `/og/statistik.png`
    "statistik",
    # the retired /lehrbuch, which nginx answers with a 301 to /schriftkunde
    "lehrbuch",
    # the public read API
    "styles",
    "style_detail",
    "sources",
    "source_detail",
    "chart",
    "bbox_status",
    "crop",
    "templates",
    "word_samples",
    "word_sample_crop",
    "write_glyphs",
    "glyph",
    "glyph_svg",
    "word",
    "word_svg",
    "quiz_words",
    "lesarten",
    "lesarten_dictionary",
    # the statistics tiles (`/stats/detail` is admin-gated, so `other` like every admin route)
    "stats_visitors",
    "stats_machine_readers",
    "stats_shared_links",
    "openapi",
    "docs",
    # machine files
    "robots",
    "sitemap",
    "llms",
    "other",
]
Host = Literal["kurrentschrift.ink", "www.kurrentschrift.ink", "api.kurrentschrift.ink", "other"]
Method = Literal["GET", "POST", "HEAD", "other"]

ASSISTANTS: frozenset[str] = frozenset({assistant for _, assistant, _ in AI_AGENTS} | {"other"})
"""The vendors of `AI_AGENTS`, plus `other` for a machine read no token names. Both writers name a vendor alike:
`app/nginx.conf`'s `$machine_who` map repeats every `AI_AGENTS` entry in the same order
(`tests/test_machine_reads_nginx.py` holds the two together)."""

CATEGORY_VALUES: frozenset[str] = frozenset(VERIFIED_CATEGORIES) | {FALLBACK_VERDICT, UNKNOWN_CATEGORY}
"""Every value `verified_category` can take: Cloudflare's strings, the Free-plan fallback `verified`, and
`other` for a string Cloudflare adds later."""


def _assistant(value: str) -> str:
    if value not in ASSISTANTS:
        raise ValueError("not a known assistant")
    return value


def _category(value: str) -> str:
    if value not in CATEGORY_VALUES:
        raise ValueError("not a verified bot category")
    return value


SOURCE_ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
"""A Tafel's id (`sources.id`, e.g. `v0-loth-1866`, `suetterlin-1922`)."""
GLYPH_KEY_PATTERN = re.compile(r"^[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*$")
"""A bare glyph key (`a`, `longs`, `St`, `quote-low`): ASCII by construction (core/shaping.py)."""
SourceId = Annotated[str, Field(pattern=SOURCE_ID_PATTERN.pattern, max_length=64)]
GlyphKey = Annotated[str, Field(pattern=GLYPH_KEY_PATTERN.pattern, max_length=32)]
Assistant = Annotated[str, AfterValidator(_assistant)]
VerifiedCategory = Annotated[str, AfterValidator(_category)]


class MachineRead(BaseModel):
    """One line, schema 1. Field order is irrelevant: the line is written with sorted keys."""

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    log_type: Literal["machine_read"] = LOG_TYPE
    schema_: Literal[1] = Field(default=SCHEMA, alias="schema")
    severity: Literal["INFO"] = "INFO"
    writer: Writer = "api"
    service: Annotated[str, Field(pattern=r"^[a-z0-9-]{1,63}$")]
    revision: Annotated[str, Field(pattern=r"^[a-z0-9-]{1,63}$")]
    source: Source
    line_id: Annotated[str, Field(pattern=r"^[0-9a-f]{16,32}$")]
    """A per-line random value, for deduplication only: it correlates nothing across requests. On a proven hop it
    is nginx's `$request_id` of the same crawler request (`hop_line_id`), so the two writers' lines of one hop
    collapse into one."""
    assistant: Assistant
    kind: Kind
    verified_category: VerifiedCategory | None = None
    """`None` when the request carried no verdict: the unverified bucket, which includes every spoofer."""
    surface: Surface
    route: Route
    source_id: SourceId | None = None
    """The Tafel a served `/sources/{id}/…` read was for."""
    glyph_key: GlyphKey | None = None
    """The letter a served single-glyph or crop read was for."""
    host: Host
    method: Method
    status: Annotated[int, Field(ge=100, le=599)]


AUDIENCE_SQL = """CASE
    WHEN kind = 'user_directed' THEN 'for_person'
    WHEN kind IN ('index', 'training') THEN 'index_training'
    WHEN kind IN ('search', 'inspection') THEN 'search'
    WHEN kind = 'seo' THEN 'seo'
    WHEN verified_category = 'AI Assistant' THEN 'for_person'
    WHEN verified_category IN ('AI Crawler', 'AI Search') THEN 'index_training'
    WHEN verified_category = 'Search Engine Crawler' THEN 'search'
    WHEN verified_category = 'Search Engine Optimization' THEN 'seo'
    WHEN verified_category = 'Page Preview' THEN 'preview'
    WHEN verified_category = 'verified' THEN 'other'
    ELSE 'other'
  END"""
"""Who a read was for, folded from the line's `kind` and `verified_category` columns (not stored on the line).

anyplot's fold, verbatim, plus one explicit line. The curated `kind` wins and Cloudflare's category is the
fallback, so a vendor Cloudflare files differently from `AI_AGENTS` keeps its documented purpose. Cloudflare
treats `AI Search` as search behaviour; it folds into `index_training` here because an AI search index is what
the assistant later answers from. The Free-plan fallback `verified` names no category, so for it the fold rests
on `kind` alone: a vendor `AI_AGENTS` names lands in its audience through the lines above, an unnamed verified
bot in `other` — said explicitly rather than left to the ELSE. The daily view
(`api/telemetry/views/02_daily.sql`) carries this text verbatim, and a test keeps the two equal."""


# --- Routes -------------------------------------------------------------------------------

_SEG = r"[^/.]+"
"""A path segment without a dot, as nginx's `$machine_route` map has it: the route table names the route,
`_served_ids` decides whether the segment may be written as an id."""
_SOURCE = rf"/sources/(?P<source>{_SEG})"

PAGE_ROUTES: tuple[tuple[re.Pattern[str], Route], ...] = (
    (re.compile(r"^/?$"), "home"),
    (re.compile(r"^/schriftkunde/?$"), "schriftkunde"),
    (re.compile(r"^/lesen/vergleichen/?$"), "vergleichen"),
    (re.compile(r"^/lesen/?$"), "lesen"),
    (re.compile(r"^/quiz/?$"), "quiz"),
    (re.compile(r"^/tafel/?$"), "tafel"),
    (re.compile(r"^/schreiben/uebungsblatt/?$"), "uebungsblatt"),
    (re.compile(r"^/schreiben/?$"), "schreiben"),
    (re.compile(r"^/federprobe/?$"), "federprobe"),
    (re.compile(r"^/impressum/?$"), "impressum"),
    (re.compile(r"^/statistik/?$"), "statistik"),
)
"""The eleven prerendered pages (app/prerender/, `app/src/routes/paths.ts`), matched after the `/seo-proxy` prefix is
stripped. A trailing slash names the same route, as nginx's `$machine_route` map has it."""

API_ROUTES: tuple[tuple[re.Pattern[str], Surface, Route], ...] = (
    (re.compile(r"^/robots\.txt$"), "machine_file", "robots"),
    (re.compile(r"^/llms\.txt$"), "machine_file", "llms"),
    (re.compile(r"^/styles$"), "api", "styles"),
    (re.compile(rf"^/styles/{_SEG}$"), "api", "style_detail"),
    (re.compile(r"^/sources$"), "api", "sources"),
    (re.compile(rf"^{_SOURCE}$"), "api", "source_detail"),
    (re.compile(rf"^{_SOURCE}/chart$"), "api", "chart"),
    (re.compile(rf"^{_SOURCE}/bboxes/status$"), "api", "bbox_status"),
    (re.compile(rf"^{_SOURCE}/bboxes/(?P<glyph>{_SEG})/crop$"), "asset", "crop"),
    (re.compile(rf"^{_SOURCE}/templates$"), "api", "templates"),
    (re.compile(rf"^{_SOURCE}/word-samples$"), "api", "word_samples"),
    (re.compile(rf"^{_SOURCE}/word-samples/{_SEG}/crop$"), "api", "word_sample_crop"),
    (re.compile(rf"^{_SOURCE}/write/glyphs$"), "api", "write_glyphs"),
    # `.svg` before the bare key, as the router declares them.
    (re.compile(rf"^{_SOURCE}/write/glyphs/(?P<glyph>{_SEG})\.svg$"), "asset", "glyph_svg"),
    (re.compile(rf"^{_SOURCE}/write/glyphs/(?P<glyph>{_SEG})$"), "asset", "glyph"),
    # The word reads, query form and path form alike. The text segment is matched and never captured: a
    # requested word is free input, and it reaches no line.
    (re.compile(rf"^{_SOURCE}/write/word\.svg$"), "asset", "word_svg"),
    (re.compile(rf"^{_SOURCE}/write/word$"), "asset", "word"),
    (re.compile(rf"^{_SOURCE}/write/word/[^/]+\.svg$"), "asset", "word_svg"),
    (re.compile(rf"^{_SOURCE}/write/word/[^/]+$"), "asset", "word"),
    (re.compile(r"^/quiz-words$"), "api", "quiz_words"),
    (re.compile(r"^/lesarten$"), "api", "lesarten"),
    (re.compile(r"^/lesarten/dictionary$"), "api", "lesarten_dictionary"),
    (re.compile(r"^/stats/visitors$"), "api", "stats_visitors"),
    (re.compile(r"^/stats/machine-readers$"), "api", "stats_machine_readers"),
    (re.compile(r"^/stats/shared-links$"), "api", "stats_shared_links"),
    (re.compile(r"^/openapi\.json$"), "api", "openapi"),
    (re.compile(r"^/(docs|redoc)$"), "api", "docs"),
)
"""Every other public path the API answers; anything unlisted (the admin routes, `/health`) is `other`."""

READY_PATH = "/health/ready"
"""Asked every few minutes from several regions by this site's own uptime check (infra/monitoring/), whose monitor
Cloudflare may well verify as a bot. A line for each would be the site counting itself."""

OG_ROUTE = re.compile(rf"^/og/(?P<page>{_SEG})\.png$")
"""The preview images. Named by their page key when it is one of `SHARE_PAGES` (the route answers 404 for any
other, so a made-up key is `other`), never by the segment as sent."""
OG_ROUTES: dict[str, Route] = {page: cast(Route, page) for page in SHARE_PAGES}
"""Page key → route name; every key is a `Route` value (pinned by tests/test_shared_links.py)."""


def route_of(path: str) -> tuple[Surface, Route, dict[str, str]]:
    """(surface, route, captured segments) for a request path; `("other", "other", {})` for anything unlisted."""
    if is_hop_path(path):
        public = path.removeprefix("/seo-proxy")
        for pattern, route in PAGE_ROUTES:
            if pattern.match(public):
                return "page", route, {}
        return "page", "other", {}
    og = OG_ROUTE.match(path)
    if og is not None:
        return "og", OG_ROUTES.get(og["page"], "other"), {}
    for pattern, surface, route in API_ROUTES:
        match = pattern.match(path)
        if match is not None:
            return surface, route, match.groupdict()
    return "other", "other", {}


def is_served(status: int) -> bool:
    """A response that served the thing asked for: 2xx, or 304 for a conditional request."""
    return 200 <= status < 300 or status == 304


def _served_ids(segments: Mapping[str, str], status: int) -> dict[str, str]:
    """The closed ids of a served response, each only if it has its shape; nothing for any other status.

    A served answer proves the id: `require_source` answers 404 for an unknown Tafel, and the single-glyph reads
    and the crop answer 404 for a letter without a canonical or a box.
    """
    if not is_served(status):
        return {}
    ids: dict[str, str] = {}
    source = segments.get("source")
    if source is not None and len(source) <= 64 and SOURCE_ID_PATTERN.fullmatch(source):
        ids["source_id"] = source
    glyph = segments.get("glyph")
    if glyph is not None and len(glyph) <= 32 and GLYPH_KEY_PATTERN.fullmatch(glyph):
        ids["glyph_key"] = glyph
    return ids


# --- Request facts ------------------------------------------------------------------------

_HOSTS: dict[str, Host] = {
    "kurrentschrift.ink": "kurrentschrift.ink",
    "www.kurrentschrift.ink": "www.kurrentschrift.ink",
    "api.kurrentschrift.ink": "api.kurrentschrift.ink",
}


def host_of(headers: Mapping[str, str], path: str) -> Host:
    """The host the reader asked: the site's on a proven hop (`X-Forwarded-Host`, which nginx sets), else the
    API's own. Without the proof the forwarded host is a header like any other and is not read."""
    raw = (headers.get("x-forwarded-host") if hop_proven(headers, path) else None) or headers.get("host") or ""
    return _HOSTS.get(raw.split(",", 1)[0].split(":", 1)[0].strip().lower(), "other")


_METHODS: dict[str, Method] = {"GET": "GET", "POST": "POST", "HEAD": "HEAD"}


def method_of(method: str) -> Method:
    return _METHODS.get(method.upper(), "other")


def _service() -> tuple[str, str]:
    """Cloud Run's `K_SERVICE` and `K_REVISION`, cut to the line's pattern."""
    clean = re.compile(r"[^a-z0-9-]")
    service = clean.sub("-", (os.environ.get("K_SERVICE") or DEFAULT_SERVICE).lower())[:63] or DEFAULT_SERVICE
    revision = clean.sub("-", (os.environ.get("K_REVISION") or "local").lower())[:63] or "local"
    return service, revision


HOP_ID_HEADER = "x-hop-id"
_HOP_ID = re.compile(r"^[0-9a-f]{32}$")


def hop_line_id(headers: Mapping[str, str], path: str) -> str | None:
    """nginx's `$request_id` for this hop, sent as `X-Hop-Id`, or None.

    On a proven hop the API's line takes nginx's id, so when both write the same hop — the API finishes after
    nginx's 10 s read timeout and nginx writes its 504, or the connection is reset after the API answered — the
    two lines share one `line_id`, and the base view keeps nginx's, the one the crawler actually got
    (`api/telemetry/views/01_reads.sql`). Read only beside the proof: otherwise a caller could pick ids and make
    other reads collapse into its own.
    """
    if not hop_proven(headers, path):
        return None
    value = (headers.get(HOP_ID_HEADER) or "").strip()
    return value if _HOP_ID.fullmatch(value) else None


def _build(*, line_id: str | None = None, **fields: Any) -> MachineRead | None:
    """`MachineRead(**fields)` with the envelope filled in, or None (and a warning naming the fields) when a value
    is outside its set. `line_id` is random unless the hop supplied one."""
    service, revision = _service()
    try:
        return MachineRead(service=service, revision=revision, line_id=line_id or secrets.token_hex(8), **fields)
    except ValidationError as exc:
        names = sorted({str(error["loc"][0]) for error in exc.errors() if error.get("loc")})
        warn.warning("machine read dropped: fails %s", ", ".join(names))
        return None


def classify(request: Request, status: int) -> MachineRead | None:
    """The line for one HTTP request the API answered, or None when it is not written.

    None for a request without any of the three signs (a person's browser), for a HEAD probe and for the uptime
    check's own path (`READY_PATH`). A proven hop is written too, under nginx's id: nginx writes every hop it makes
    as well, and the base view keeps nginx's row, the status the crawler got (`hop_line_id`).
    """
    path = request.url.path
    if request.method == "HEAD" or path == READY_PATH:
        return None
    headers = request.headers
    agent = detect_ai_agent(headers.get("user-agent", ""))
    category = verified_category(headers, path)
    if agent is None and category is None and not is_hop_path(path):
        return None
    surface, route, segments = route_of(path)
    assistant, kind = agent if agent is not None else ("other", "unknown")
    return _build(
        line_id=hop_line_id(headers, path),
        source=source_of(headers, headers.get("host") or "", path),
        assistant=assistant,
        kind=kind,
        verified_category=category,
        surface=surface,
        route=route,
        host=host_of(headers, path),
        method=method_of(request.method),
        status=status,
        **_served_ids(segments, status),
    )


def write(record: MachineRead) -> bool:
    """Queue one JSON object for one stdout line — keys sorted, unknown values left out rather than written as
    null — and say whether it was queued. Never blocks: a full queue drops the line and counts it (`DROPPED`),
    warning on the 1st, 2nd, 4th … drop."""
    global DROPPED
    if not writer_running():
        # Nothing would ever write it: no ack, so nginx writes the hop's line itself instead of neither side.
        _count_drop("no writer thread")
        return False
    message = json.dumps(record.model_dump(mode="json", by_alias=True, exclude_none=True), sort_keys=True)
    entry = logger.makeRecord(LOGGER_NAME, logging.INFO, __file__, 0, message, None, None)
    try:
        LINE_QUEUE.put_nowait(entry)
    except queue.Full:
        _count_drop("queue full")
        return False
    return True


def _count_drop(reason: str) -> None:
    """Count a dropped line — nothing else. This runs on the request's thread, where even a warning to stderr is
    a synchronous write that could block; the writer thread reports the count (`_report_drops`)."""
    global DROPPED
    del reason  # kept at the call sites for the reader: queue full, or no writer thread
    DROPPED += 1


DROP_REPORT_INTERVAL_S = 60.0
_reported_drops = 0
_last_drop_report = 0.0


def _report_drops() -> None:
    """On the writer thread: warn about new drops, at most once per `DROP_REPORT_INTERVAL_S`."""
    global _reported_drops, _last_drop_report
    dropped = DROPPED
    if dropped == _reported_drops:
        return
    now = time.monotonic()
    if now - _last_drop_report < DROP_REPORT_INTERVAL_S and _last_drop_report:
        return
    warn.warning("machine read lines dropped: %d new, %d in all", dropped - _reported_drops, dropped)
    _reported_drops = dropped
    _last_drop_report = now


# --- The writer thread --------------------------------------------------------------------
#
# Our own small thread rather than `logging.handlers.QueueListener`: its `stop()` joins without a timeout, so a
# blocked stdout would hang the shutdown (and the DB close after it), and an exception from its handler ends the
# thread silently — after which every ack would promise a line nobody writes.

STOP_TIMEOUT_S = 2.0
"""How long a shutdown waits for the queue to be written before it gives up on the rest."""
_POLL_S = 0.2

_writer: threading.Thread | None = None
_stop = threading.Event()


def writer_running() -> bool:
    """Whether a writer thread is alive to take the next line."""
    return _writer is not None and _writer.is_alive()


def _hand_over(entry: logging.LogRecord) -> None:
    """One line to the dedicated logger's handlers; an exception from any of them is counted, never fatal."""
    try:
        logger.handle(entry)
    except Exception as exc:  # noqa: BLE001 — the thread must outlive a bad handler
        global WRITE_FAILURES
        WRITE_FAILURES += 1
        if _is_power_of_two(WRITE_FAILURES):
            warn.warning("machine read line not written (%s), %d so far", type(exc).__name__, WRITE_FAILURES)


def _run() -> None:
    """Write queued lines until stopped; once stopped, write what is still queued and end.

    The drop report is guarded like a write: a warning handler that raised would otherwise end the thread with
    lines still queued, and the shutdown would have to count them as lost.
    """
    while True:
        try:
            _report_drops()
        except Exception:  # noqa: BLE001, S110 — a report is never worth the thread
            pass
        line_queue = LINE_QUEUE
        try:
            entry = line_queue.get(timeout=_POLL_S)
        except queue.Empty:
            if _stop.is_set():
                return
            continue
        try:
            if isinstance(entry, logging.LogRecord):
                _hand_over(entry)
        finally:
            line_queue.task_done()
        if _stop.is_set() and line_queue.empty():
            return


def start_writer() -> None:
    """Start the thread that writes the queued lines to stdout (idempotent). Called by the app's lifespan."""
    global _writer
    if writer_running():
        return
    _stop.clear()
    _writer = threading.Thread(target=_run, name="machine-read-writer", daemon=True)
    _writer.start()


def stop_writer(timeout: float = STOP_TIMEOUT_S) -> bool:
    """Stop the thread after it wrote what is queued, waiting at most `timeout`; whether it ended.

    Bounded on purpose: with stdout blocked the thread cannot finish, and a shutdown that waited for it would
    never reach the DB close. A thread still alive is left behind (it is a daemon) and nothing is written here
    on the calling thread, which would block the same way.
    """
    global _writer, SHUTDOWN_UNWRITTEN
    SHUTDOWN_UNWRITTEN = 0
    thread = _writer
    if thread is None:
        return True
    _stop.set()
    try:
        LINE_QUEUE.put_nowait(None)  # type: ignore[arg-type] — a wake-up, skipped by the thread
    except queue.Full:
        pass  # the thread is busy anyway and sees the stop after the next line
    thread.join(timeout)
    if thread.is_alive():
        # No log line here: stderr may be the very pipe that is blocked, and this is the shutdown path. The lines
        # still queued behind the stuck write are reported by the lifespan, after the DB is closed. The stuck line
        # itself left the queue already but is not `task_done` yet, so `unfinished_tasks` still holds it; queued
        # wake-up sentinels are subtracted, they are no lines.
        sentinels = sum(1 for entry in list(LINE_QUEUE.queue) if entry is None)
        SHUTDOWN_UNWRITTEN = max(LINE_QUEUE.unfinished_tasks - sentinels, 0)
        return False
    _writer = None
    # The thread writes everything queued before it ends (`_run`), inside the budget above. Whatever is left now
    # — a line put after it ended, or a thread that died early — is counted as dropped, never written here: a
    # write on this thread would block on the same stdout the timeout exists for, and the DB close waits behind it.
    SHUTDOWN_UNWRITTEN = discard()
    return True


SHUTDOWN_UNWRITTEN = 0
"""How many lines the last `stop_writer` left unwritten: discarded (and counted in `DROPPED`) after the thread
ended, or still queued behind a thread stuck in a write. The lifespan logs it once, after the DB is closed."""


def flush(timeout: float = 5.0) -> bool:
    """Wait until every queued line was handed over; whether that happened in time. For tests and checks."""
    deadline = time.monotonic() + timeout
    while LINE_QUEUE.unfinished_tasks:
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.005)
    return True


def discard() -> int:
    """Empty the queue without writing, counting each line as dropped (`DROPPED`); how many. Only where no writer
    thread runs: it does no I/O at all, so it cannot block the shutdown that calls it."""
    global DROPPED
    count = 0
    while True:
        try:
            entry = LINE_QUEUE.get_nowait()
        except queue.Empty:
            return count
        try:
            if isinstance(entry, logging.LogRecord):
                DROPPED += 1
                count += 1
        finally:
            LINE_QUEUE.task_done()


def record(request: Request, status: int) -> bool:
    """`classify` then `write`, in production only; whether a line was queued. Never raises, because counting a
    read must not break it.

    The warning names the exception's type and nothing else: its message could carry a header value.
    """
    try:
        if not settings.is_production:
            return False
        line = classify(request, status)
        if line is None:
            return False
        return write(line)
    except Exception as exc:  # noqa: BLE001 — a count must never take a response down
        warn.warning("machine read failed: %s", type(exc).__name__)
        return False
