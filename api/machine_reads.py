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
refusal) and for a failed hop, which the API cannot see. So the API leaves a 5xx on a proven hop to nginx.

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
import re
import secrets
import sys
from collections.abc import Mapping
from typing import Annotated, Any, Literal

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


LOGGER_NAME = "kurrentschrift.machine_reads"
"""The logger of the lines. It does not propagate and writes the bare message to stdout: the root handler of
`api/main.py` (`logging.basicConfig`) would prefix the time and level, and Cloud Run would store the line as
`textPayload`, which the sink's `jsonPayload.log_type` filter never matches."""
LOG_TYPE: Literal["machine_read"] = "machine_read"
SCHEMA: Literal[1] = 1
"""The line format's version: a field renamed or removed is a new schema; a field or a value added is not."""
DEFAULT_SERVICE = "kurrentschrift-api"


class _LineHandler(logging.StreamHandler):
    """The stdout handler of the lines; its own class so a re-import can tell it is already attached."""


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
the API renders (SVG or JSON) or a chart crop — the reads an assistant makes to SHOW something; `og` is reserved
for the per-page preview images (plan §5, PR 4)."""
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
    """A per-line random value, for deduplication only: it correlates nothing across requests."""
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
)
"""The ten prerendered pages (app/prerender/, `app/src/routes/paths.ts`), matched after the `/seo-proxy` prefix is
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
    (re.compile(r"^/openapi\.json$"), "api", "openapi"),
    (re.compile(r"^/(docs|redoc)$"), "api", "docs"),
)
"""Every other public path the API answers; anything unlisted (the admin routes, `/health`) is `other`."""


def route_of(path: str) -> tuple[Surface, Route, dict[str, str]]:
    """(surface, route, captured segments) for a request path; `("other", "other", {})` for anything unlisted."""
    if is_hop_path(path):
        public = path.removeprefix("/seo-proxy")
        for pattern, route in PAGE_ROUTES:
            if pattern.match(public):
                return "page", route, {}
        return "page", "other", {}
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


def _build(**fields: Any) -> MachineRead | None:
    """`MachineRead(**fields)` with the envelope filled in, or None (and a warning naming the fields) when a value
    is outside its set."""
    service, revision = _service()
    try:
        return MachineRead(service=service, revision=revision, line_id=secrets.token_hex(8), **fields)
    except ValidationError as exc:
        names = sorted({str(error["loc"][0]) for error in exc.errors() if error.get("loc")})
        warn.warning("machine read dropped: fails %s", ", ".join(names))
        return None


def classify(request: Request, status: int) -> MachineRead | None:
    """The line for one HTTP request the API answered, or None when it is not written.

    None for a request without any of the three signs (a person's browser); for a HEAD probe; and for a 5xx on a
    proven hop, which nginx writes because it also sees the hop fail. A 5xx on a hop path WITHOUT the proof is a
    direct caller's, which no nginx line covers, so it is written here.
    """
    if request.method == "HEAD":
        return None
    path = request.url.path
    headers = request.headers
    agent = detect_ai_agent(headers.get("user-agent", ""))
    category = verified_category(headers, path)
    if agent is None and category is None and not is_hop_path(path):
        return None
    if status >= 500 and hop_proven(headers, path):
        return None
    surface, route, segments = route_of(path)
    assistant, kind = agent if agent is not None else ("other", "unknown")
    return _build(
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


def write(record: MachineRead) -> None:
    """One JSON object on one stdout line, keys sorted, unknown values left out rather than written as null."""
    logger.info(json.dumps(record.model_dump(mode="json", by_alias=True, exclude_none=True), sort_keys=True))


WRITTEN_HEADER = "X-Machine-Read"
"""Set to `1` on a `/seo-proxy/*` response whose line the API wrote. nginx reads it as
`$upstream_http_x_machine_read` and writes the hop line itself whenever it is missing — a failed hop, a proven
hop's 5xx the API leaves to nginx, or a refusal by the API zone's edge (WAF, rate limit) that the API never saw —
so every hop is written exactly once. `@seo_proxy` hides it from the crawler (`proxy_hide_header`)."""


def record(request: Request, status: int) -> bool:
    """`classify` then `write`, in production only; whether a line was written. Never raises, because counting a
    read must not break it.

    The warning names the exception's type and nothing else: its message could carry a header value.
    """
    try:
        if not settings.is_production:
            return False
        line = classify(request, status)
        if line is None:
            return False
        write(line)
        return True
    except Exception as exc:  # noqa: BLE001 — a count must never take a response down
        warn.warning("machine read failed: %s", type(exc).__name__)
        return False
