"""Shared HTTP test harness — FastAPI app over an in-memory SQLite (aiosqlite) DB.

Extracted from `test_api_http.py` so the admin-write and auth suites reuse the
same stack: `get_db` is dependency-overridden with an aiosqlite in-memory
AsyncSession (`Base.metadata.create_all` — the models use a portable JSON type
that maps to JSONB on Postgres only), and the app is driven through a minimal
in-process ASGI client, so the lifespan (which would initialise the real
engine) never runs and no extra HTTP client dependency is needed.

The `api` fixture wiring lives in `tests/conftest.py`.
"""

from __future__ import annotations

import itertools
import json
from typing import Any
from urllib.parse import urlencode

from sqlalchemy.ext.asyncio import async_sessionmaker

from core.database import Source, Style, Template


ADMIN_TOKEN = "test-admin-token"

# Unique style/source ids per test: api.rendering memoises the pooled pen per
# (style, source) with a 10-minute TTL, so reusing ids across tests would leak
# a pen calibrated from another test's templates.
_ids = itertools.count()


class _Response:
    def __init__(self, status: int, headers: dict[str, str], body: bytes):
        self.status = status
        self.headers = headers
        self.body = body

    def json(self):
        return json.loads(self.body)


class AsgiClient:
    """Minimal in-process ASGI 3 client (GET/PUT/POST/DELETE, JSON bodies).

    Deliberately does NOT run the lifespan protocol — `api.main`'s lifespan
    would initialise the real DB engine, which these tests replace wholesale.
    No accept-encoding is sent, so GZipMiddleware passes bodies through.
    """

    def __init__(self, asgi_app):
        self.app = asgi_app

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        headers: dict[str, str | bytes] | None = None,
        json_body: dict | list | None = None,
    ) -> _Response:
        body = json.dumps(json_body).encode() if json_body is not None else b""
        raw_headers = [(b"host", b"testserver")]
        if json_body is not None:
            raw_headers.append((b"content-type", b"application/json"))
        raw_headers.append((b"content-length", str(len(body)).encode()))
        for k, v in (headers or {}).items():
            # A `bytes` value goes onto the wire as it is: the only way to send
            # a byte >= 0x80 exactly, the way a hostile caller would.
            raw_headers.append((k.lower().encode(), v if isinstance(v, bytes) else v.encode()))
        scope = {
            "type": "http",
            "asgi": {"version": "3.0", "spec_version": "2.3"},
            "http_version": "1.1",
            "method": method.upper(),
            "scheme": "http",
            "path": path,
            "raw_path": path.encode(),
            # doseq: a list value becomes a REPEATED parameter (?k=a&k=b), the
            # shape FastAPI parses into `list[str]` — without it the list would
            # arrive as its Python repr.
            "query_string": urlencode(params or {}, doseq=True).encode(),
            "root_path": "",
            "headers": raw_headers,
            "client": ("testclient", 50000),
            "server": ("testserver", 80),
        }
        received = {"sent": False}
        messages: list[dict] = []

        async def receive():
            if not received["sent"]:
                received["sent"] = True
                return {"type": "http.request", "body": body, "more_body": False}
            return {"type": "http.disconnect"}

        async def send(message):
            messages.append(message)

        await self.app(scope, receive, send)
        start = next(m for m in messages if m["type"] == "http.response.start")
        out_headers = {k.decode().lower(): v.decode() for k, v in start.get("headers", [])}
        payload = b"".join(m.get("body", b"") for m in messages if m["type"] == "http.response.body")
        return _Response(start["status"], out_headers, payload)


class Harness:
    def __init__(self, client: AsgiClient, session_maker: async_sessionmaker):
        self.client = client
        self.session_maker = session_maker

    async def seed_style_and_source(
        self,
        width_resolver: str = "pressure",
        chart_path: str = "data/does-not-exist/chart.png",
        chart_size: dict | None = None,
    ) -> tuple[str, str]:
        """Insert one style + one chart source; returns (style_id, source_id).

        `chart_path` defaults to a nonexistent file (most tests never touch the
        chart bytes); the trace tests pass the on-disk synthetic chart. When a
        real chart is passed, its actual pixel size is read from disk so the
        stored `chart_size` metadata stays truthful.
        """
        n = next(_ids)
        style_id, source_id = f"teststyle{n}", f"test-source-{n}"
        if chart_size is None:
            # Placeholder matches the synthetic chart's 800×800 so the standard
            # test bbox (x1=500, y1=700) passes the chart-bounds validation
            # whether or not the chart bytes exist on disk.
            chart_size = {"w": 800, "h": 800}
            try:
                from PIL import Image

                with Image.open(chart_path) as img:
                    chart_size = {"w": img.width, "h": img.height}
            except OSError:
                pass  # default placeholder for the deliberately-nonexistent chart
        async with self.session_maker() as session:
            session.add(
                Style(
                    id=style_id,
                    name="Test style",
                    width_resolver=width_resolver,
                    default_slant_deg=65.0,
                    default_style_ratio=[2, 1, 2],
                )
            )
            session.add(
                Source(
                    id=source_id,
                    style_id=style_id,
                    kind="chart",
                    title="Synthetic test chart",
                    license="CC0",
                    chart_path=chart_path,
                    chart_size=chart_size,
                )
            )
            await session.commit()
        return style_id, source_id

    async def seed_template(
        self,
        style_id: str,
        source_id: str,
        glyph_key: str,
        glyph: str,
        *,
        variant: int = 0,
        half_width: float = 0.05,
        trace_meta: dict[str, Any] | None = None,
        anchors: list[list[float]] | None = None,
        advance: float | None = None,
        entry: dict[str, Any] | None = None,
        exit_pt: dict[str, Any] | None = None,
    ) -> None:
        """A minimal but render-valid canonical: an n-like arch in template coords
        (baseline = 0, midband = 1) with a constant hairline width profile.

        `half_width` is that profile's one value — the pooled-nib tests need
        templates whose widths differ, everything else takes the default.
        `trace_meta` defaults to empty, i.e. a row the derivation never scored;
        the stored-quality read needs rows that carry one. The geometry
        overrides let a test seed a specific shape (e.g. the fluent-widening
        test's pinched round body) without growing another seeder.
        """
        anchors = (
            anchors
            if anchors is not None
            else [[0.0, 0.0], [0.05, 0.45], [0.12, 0.62], [0.25, 0.55], [0.32, 0.25], [0.35, 0.0]]
        )
        async with self.session_maker() as session:
            session.add(
                Template(
                    style_id=style_id,
                    provenance_source_id=source_id,
                    glyph_key=glyph_key,
                    glyph=glyph,
                    variant=variant,
                    advance=advance if advance is not None else 0.45,
                    entry=entry
                    if entry is not None
                    else {"xy": [0.0, 0.0], "tangent_deg": 60.0, "coupling": "baseline"},
                    exit_pt=exit_pt
                    if exit_pt is not None
                    else {"xy": [0.35, 0.0], "tangent_deg": -60.0, "coupling": "baseline"},
                    anchors=anchors,
                    half_widths=[half_width] * len(anchors),
                    raw_path=[],
                    trace_meta=trace_meta or {},
                    measurements={},
                )
            )
            await session.commit()

    def admin_headers(self) -> dict[str, str]:
        return {"X-Admin-Token": ADMIN_TOKEN}
