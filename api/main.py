"""FastAPI entry point — lifespan-managed DB + router registration.

Load the checkout's `.env` FIRST so all subsequent imports see DATABASE_URL etc.
"""

from pathlib import Path

from dotenv import load_dotenv


# This checkout's .env only, named explicitly: a bare load_dotenv() walks up
# from this file, so a git worktree without a .env of its own would load the
# main checkout's — whose DATABASE_URL is the shared production database. An
# exported variable wins (override=False); the throwaway stack of
# /verify-frontend §1b relies on that.
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

import logging  # noqa: E402
from contextlib import asynccontextmanager  # noqa: E402

from fastapi import FastAPI, Request, Response  # noqa: E402
from fastapi.exception_handlers import request_validation_exception_handler  # noqa: E402
from fastapi.exceptions import RequestValidationError  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.middleware.gzip import GZipMiddleware  # noqa: E402
from fastapi.responses import JSONResponse  # noqa: E402

from api import machine_reads, shared_links, stats_cache  # noqa: E402
from api.body_bounds import BODY_BOUNDS  # noqa: E402
from api.body_limit import BodyLimitMiddleware, rules_for  # noqa: E402
from api.http import NO_STORE, no_query_string_body  # noqa: E402
from api.origin_gate import OriginSecretMiddleware  # noqa: E402
from api.rate_limit import RateLimitMiddleware  # noqa: E402
from api.routers import (  # noqa: E402
    aggregates_router,
    bboxes_router,
    chart_router,
    csp_router,
    eigenhand_router,
    hands_router,
    health_router,
    instances_router,
    lesarten_router,
    og_router,
    pair_aggregates_router,
    pairs_router,
    quiz_words_router,
    seo_router,
    sources_router,
    stats_router,
    styles_router,
    templates_router,
    word_samples_router,
    work_items_router,
    work_items_session_router,
    write_router,
)
from api.security_headers import SECURITY_HEADERS_STR, SecurityHeadersMiddleware  # noqa: E402
from api.version import APP_VERSION  # noqa: E402
from core.config import settings  # noqa: E402
from core.database import close_db, init_db, is_db_configured  # noqa: E402


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class HeadAsGetMiddleware:
    """Answer HEAD with the matching GET route's status and headers, no body.

    Taken from the sister project anyplot (`api/main.py`). FastAPI's
    `@router.get` registers GET-only routes — Starlette's plain `Route` would
    add HEAD itself — so every HEAD probe answered 405 across the whole API:
    link checkers, and the assistants that preflight a URL before fetching it.
    That hit the two SVG assets `llms.txt` advertises; they only looked healthy
    from outside because Cloudflare answers HEAD from a cached GET.

    An ASGI rewrite rather than adding HEAD to `route.methods`: the latter also
    emits a `head` operation per path into openapi.json and doubles the
    documented surface. Content-Length from the GET response is kept — that is
    what HEAD promises.

    Placement differs from anyplot's, deliberately: this app is wrapped as the
    INNERMOST user middleware, so the machine-read middleware above it still
    sees the real `HEAD` and writes no line for a probe (api/machine_reads.py).
    anyplot wraps outermost, so its lines record a HEAD as the GET it becomes.
    The rewritten scope carries `HEAD_SCOPE_KEY`, so a route that counts a
    fetch itself (the preview images, api/shared_links.py) can tell the probe
    from the GET it now looks like.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "HEAD":
            await self.app(scope, receive, send)
            return
        scope = {**scope, "method": "GET", shared_links.HEAD_SCOPE_KEY: True}

        # Body chunks are emptied but their `more_body` sequencing is kept —
        # forcing an early end while a streaming response keeps sending would
        # violate the ASGI message protocol.
        async def send_without_body(message):
            if message["type"] == "http.response.body":
                message = {**message, "body": b""}
            await send(message)

        await self.app(scope, receive, send_without_body)


class ForwardedProtoMiddleware:
    """Take the scheme from Cloud Run's front end, so redirects stay on https.

    Taken from the sister project anyplot (`api/main.py`, PR #12227). TLS ends
    at Cloud Run's front end, which forwards plain HTTP and says so in
    `X-Forwarded-Proto: https`. uvicorn trusts that header only from
    127.0.0.1 (`--forwarded-allow-ips`), so the app saw every request as http,
    and Starlette's trailing-slash redirect sent
    `https://api.kurrentschrift.ink/styles/` to `http://api.kurrentschrift.ink/styles`
    (live, 2026-12-10) — one plain-HTTP hop for every client that followed it,
    and for a 307 that repeats method, body and headers, an `X-Admin-Token`
    sent in the clear once.

    Only the scheme is taken from the header. Trusting every proxy in uvicorn
    instead would also replace the socket peer with the leftmost
    `X-Forwarded-For` entry, which the client controls and which
    `api/request_context.py` deliberately never trusts. The header is
    client-writable on the direct `run.app` URL, where all it can change is the
    scheme of a URL this app builds — and the origin gate refuses those callers
    anyway.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and (b"x-forwarded-proto", b"https") in scope["headers"]:
            scope = {**scope, "scheme": "https"}
        await self.app(scope, receive, send)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("kurrentschrift API starting (env=%s)", settings.environment)
    if is_db_configured():
        try:
            await init_db()
            logger.info("Database connection initialised")
        except Exception:
            logger.exception("Failed to initialise database")
    else:
        logger.warning("No DATABASE_URL / INSTANCE_CONNECTION_NAME — running without DB")
    # The machine-read lines leave the event loop through a bounded queue; this thread writes them to stdout
    # (api/machine_reads.py `LINE_QUEUE`), and the stop writes what is still queued.
    machine_reads.start_writer()
    # The cleanup in a `finally` around the `yield`: an exception or a cancellation thrown into the lifespan at
    # shutdown must still stop the writer and close the DB.
    try:
        yield
    finally:
        unsettled = 0
        try:
            # The share counts still in flight need the DB: wait for them (bounded, api/shared_links.py
            # SETTLE_TIMEOUT_S) and refuse new ones BEFORE it closes, or a late one would open a fresh engine.
            unsettled = await shared_links.settle()
        finally:
            try:
                # The same for the statistics' queries: a background refresh of the shared-links tile opens its own
                # session. Refused and cancelled (bounded, api/stats_cache.py SHUTDOWN_TIMEOUT_S), never awaited
                # to the end — a number lost at shutdown is computed again by the next instance.
                await stats_cache.shutdown()
            finally:
                try:
                    # Bounded (api/machine_reads.py STOP_TIMEOUT_S): a blocked stdout must not keep the DB open.
                    machine_reads.stop_writer()
                finally:
                    await close_db()
                    # Reported only now, with the DB closed: a log write can block on the same stderr as the lines.
                    if machine_reads.SHUTDOWN_UNWRITTEN:
                        logger.warning(
                            "machine read lines not written at shutdown: %d", machine_reads.SHUTDOWN_UNWRITTEN
                        )
                    if unsettled:
                        logger.warning("share counts cancelled at shutdown: %d", unsettled)
    logger.info("kurrentschrift API stopped")


app = FastAPI(
    title="kurrentschrift admin API",
    description="Canonical ductus-template extraction for normed pre-1900 German Kurrent script.",
    version=APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


@app.exception_handler(Exception)
async def unhandled_exception(_request: Request, _exc: Exception) -> JSONResponse:
    """The one response `SecurityHeadersMiddleware` can never reach.

    Starlette builds `ServerErrorMiddleware` OUTSIDE every user middleware, so
    the 500 it writes for an unhandled exception is already on the wire before
    the header layer would see it — which made "every response this API answers"
    quietly untrue (Copilot review, PR #497). Registering a handler for
    `Exception` puts THIS response in its place, headers and all: Starlette
    lifts the handler out of the table and hands it to that very middleware.

    The exception is still re-raised afterwards by `ServerErrorMiddleware`, so
    the traceback reaches the log exactly as before — which is also why this
    handler logs NOTHING itself: a `logger.exception` here would put a second
    full traceback beside uvicorn's for every 500, doubling what an error-count
    alert sees (Copilot review, PR #497). Only the body changes, and it changes
    toward the rest of this API: a JSON `detail`, like the 401, the 403 and the
    429, instead of a bare text line. `no-store` because a failure is about one
    request and must never be served to the next visitor.
    """
    return JSONResponse(
        {"detail": "internal server error"},
        status_code=500,
        headers={**SECURITY_HEADERS_STR, "Cache-Control": NO_STORE},
    )


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError) -> Response:
    """FastAPI's 422, with ONE case reworded: the whole query string is gone.

    `api.http.no_query_string_body` says why that case exists (a fetch client
    that drops the query of an unseen URL, 2026-09-18) and what the body
    carries; every other validation failure keeps FastAPI's default `detail`
    list, which the SPA and the tests read. `no-store` because the answer is
    about what one client sent, and a shared cache that kept it would hand the
    same 422 to the next caller of the bare path.
    """
    body = no_query_string_body(request.url.path, exc.errors(), request.url.query)
    if body is None:
        return await request_validation_exception_handler(request, exc)
    return JSONResponse(body, status_code=422, headers={"Cache-Control": NO_STORE})


# The middleware stack, written innermost-first because `add_middleware`
# PREPENDS — the last one added is the outermost. Reading the calls below from
# the bottom up gives the order a request actually travels:
#
#   forwarded scheme → CORS → security headers → origin gate → machine reads →
#   gzip → rate limit → body bound → HEAD-as-GET → router
#
# Every position in it is load-bearing:
#
# * The forwarded scheme outermost: it only rewrites the scope, and every
#   layer inside — the router's trailing-slash redirect above all — has to see
#   the https the client actually used.
# * CORS outermost of the rest, so a refusal from either gate or the body bound
#   still carries the headers a browser needs to READ it as a 403/413/429
#   rather than as an opaque network error — and so a preflight, which can
#   never carry a custom header, is answered before the origin gate sees it.
# * The security headers directly inside CORS and OUTSIDE both gates and the
#   body bound, so a 403 from the origin gate, a 429 from the limiter and a 413
#   from the bound carry `nosniff` too — those are JSON bodies handed to a
#   browser like any other (api/security_headers.py).
# * The origin gate directly inside CORS: a caller that never came through the
#   edge is refused before ANY of the work below runs. That includes the
#   machine-read lines — otherwise a direct caller with a crawler User-Agent
#   would turn each of its own refusals into a line in the bucket, unthrottled,
#   because the rate limiter sits further in (Copilot review, PR #493, when the
#   counter still sent a Plausible request each time). That holds for every
#   gated path, NOT for the two exempt ones: `/health` and `/seo-proxy/*` pass
#   both the gate and the rate limiter, so a direct caller can still write
#   `/seo-proxy` lines without limit. Accepted (statistics plan §4, „Kosten"):
#   each line is ~400 bytes, `synthetic` without the hop proof, and never
#   counted in public — the cost is Cloud Logging volume, nothing else.
# * The rate limiter outside HeadAsGet, so a HEAD probe spends a token exactly
#   like the GET it stands for.
# * The body bound directly inside the rate limiter, with only the HEAD rewrite
#   between it and the router: an oversized body is refused after every gate
#   above and before the router reads a byte of it, and a flood of them spends
#   tokens like any request. No layer outside it reads a body. It sends its 413
#   itself, so the answer does not depend on how a route treats a body that
#   ended early.
app.add_middleware(HeadAsGetMiddleware)
# Every body takes 64 KiB; the routes in `api/body_bounds.py` take more, and
# only from a request that carries the admin credential (api/body_limit.py).
app.add_middleware(BodyLimitMiddleware, rules=rules_for(BODY_BOUNDS))
app.add_middleware(RateLimitMiddleware)
# Geometry payloads (diagnostic ~15–22 KB, write batches) compress ~4–8×.
# Starlette's default exclude list skips image/png, jpeg, gif, webp and avif, so
# the preview card (`/og/*.png`) and the admin chart/crop images go out as they
# are, and the card's strong ETag stays tied to one byte sequence (pinned in
# tests/test_shared_links.py).
# Level 6 over the default 9: large geometry JSON compresses ~2-3x faster for ~1-2% more bytes.
app.add_middleware(GZipMiddleware, minimum_size=1024, compresslevel=6)


# Write which machine read what, one content-free line per request
# (api/machine_reads.py, docs/proposals/statistik-seite.md §4). A middleware
# rather than a router dependency: a dependency runs BEFORE the handler and
# cannot see the response, so every 404 would be recorded as a successful read.
# The status matters — an assistant asking for a URL that does not exist is a
# signal worth keeping, it just is not a page view.
@app.middleware("http")
async def record_machine_read(request: Request, call_next):
    """Write the machine-read line of a request the API answered; a person's request writes nothing.

    Production only, and inert everywhere else: a dev run and the test suite
    must not write into the stream the log sink reads. Requests, not reads: the
    status is on the line rather than filtered on. Never waits on I/O: the line
    is a non-blocking put into a bounded queue, and the writer thread started in
    the lifespan does the stdout write (a full queue drops and counts the line,
    api/machine_reads.py `LINE_QUEUE`). A handler that raises
    reaches the client as the registered handler's 500, built outside this
    stack, so its line is written here as a 500 before the exception travels on.
    `machine_reads.record` swallows every failure of its own, so the counting
    can never change or break the response. On a hop nginx writes its own
    line too; both carry nginx's request id, and the view keeps nginx's.
    """
    if not settings.is_production:
        return await call_next(request)
    try:
        response: Response = await call_next(request)
    except Exception:
        machine_reads.record(request, 500)
        raise
    machine_reads.record(request, response.status_code)
    return response


# The four outermost layers, registered AFTER the decorator above so they end
# up outside it — see the stack comment where the inner ones are added. The
# origin gate is dormant until ORIGIN_SECRET is set; the security headers apply
# always; CORS wraps everything so every refusal stays readable in a browser;
# the forwarded scheme wraps even that.
app.add_middleware(OriginSecretMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=settings.cors_allow_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # `ETag` is not one of the headers a browser hands to JavaScript by itself,
    # and the per-box Bahn write is the first route whose answer a caller has to
    # READ a header off (`If-Match`, api/routers/eigenhand.py). The admin is
    # same-origin today — the apex behind Cloudflare Access, the Vite proxy in
    # dev — so this changes nothing there; it is here so the token does not go
    # missing the day the workbench is served from anywhere else, which would
    # look like „saving is broken" and nowhere like a CORS setting.
    # `Retry-After` for the PUBLIC pages, which do read cross-origin (the `api.`
    # host): the SPA's client waits at least as long as a 429 asks
    # (api/rate_limit.py) instead of failing the page, and without this it saw
    # the 429 but not the wait.
    expose_headers=["ETag", "Retry-After"],
)
app.add_middleware(ForwardedProtoMiddleware)


app.include_router(health_router)
app.include_router(csp_router)
app.include_router(seo_router)
app.include_router(og_router)
app.include_router(stats_router)
app.include_router(styles_router)
app.include_router(hands_router)
app.include_router(aggregates_router)
app.include_router(pair_aggregates_router)
app.include_router(sources_router)
app.include_router(chart_router)
app.include_router(bboxes_router)
app.include_router(templates_router)
app.include_router(pairs_router)
app.include_router(instances_router)
app.include_router(word_samples_router)
app.include_router(work_items_router)
app.include_router(work_items_session_router)
app.include_router(write_router)
app.include_router(quiz_words_router)
app.include_router(lesarten_router)
app.include_router(eigenhand_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.port)
