"""A bound on every request body, applied before anything reads it.

Taken from the sister project anyplot (`api/body_limit.py`, PRs #13172 and
#13178), whose reasoning holds here unchanged: FastAPI reads and parses the
whole body of a route that declares a body model BEFORE a dependency or the
route's own checks run — `require_admin` included — so a size check inside a
route or a dependency comes after the bytes are already in memory. Measured on
this API before the bound (audit of 2026-12-10): one unauthenticated 30 MB body
to an admin route lifted the process from 168 MB to 413 MB before the 401, on a
service that runs as ONE instance with 512 MiB. So this middleware stands in
front of the router instead:

- A request that declares a `Content-Length` above its bound is refused unread.
- A request that declares none (a chunked body) is counted as the application
  reads it. Once it passes the bound, the refusal is sent from here and the
  application is told the client has gone, so it takes no more of the body.

What is bounded is what the application takes. A route that never reads its
body is never handed it, whatever its size: nothing here reads a body ahead of
the application. The refusal never depends on what the application behind
does with an error — whatever it answers after the refusal went out is
dropped — so the 413 is the same on every route.

**Where this differs from anyplot, deliberately: a larger bound needs the admin
credential.** anyplot's large routes are public (a visitor's paste or upload),
so its large bodies are taken a few at a time instead. Here every route that
takes more than the default is admin-gated, and the size alone cannot be made
safe: JSON of the cheapest shape (`[[],[],…]`) parses into about 24 times its
own size in Python objects (measured, `docs/reference/frontend-stack.md`
§5 „Body-Grenze“), so ANY bound in the megabytes — and the strip upload needs
eleven — would let an anonymous caller spend the instance's whole headroom in
one request, before the 401. So a route's larger bound applies only to a
request that carries an admin's credential, checked here with the gate's own
decision (`api.auth.admin_refusal`); everyone else is held to the default on
every route. Memory from bodies nobody authenticated is then bounded by the
default times the instance's concurrency, whatever the routes allow.

The credential is checked only when it matters — a route with a larger bound
and a body that declares more than the default, or declares nothing — and the
check grants a size, never access: the route's own gate still decides.

`GET`, `HEAD` and `OPTIONS` pass untouched. No route reads a body on them, and
a body nobody reads is never handed to the application.
"""

from __future__ import annotations

import re
import sys
from collections.abc import Awaitable, Callable, Mapping

from starlette.concurrency import run_in_threadpool
from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from api.auth import admin_refusal
from api.http import NO_STORE


# The bound of every body no named bound covers, and of every body whose
# sender is not the admin. The one body this API takes from an anonymous caller
# is a CSP report, which `api/routers/csp.py` caps at this same size itself;
# every admin route whose body has a fixed shape fits under it too
# (`api/body_bounds.py`, held by `tests/test_api_body_limit.py`).
DEFAULT_MAX_BODY_BYTES = 64 * 1024

# Cloud Run's own cap on an HTTP/1 request: above it the platform answers 413
# before this process sees a byte. No bound here is larger — it could never be
# reached — and the admin tools check their batch bodies against it BEFORE their
# first write, so a batch that cannot land leaves no half-applied run behind.
PLATFORM_MAX_BODY_BYTES = 32 * 1024 * 1024

_BODYLESS_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})
# Python refuses to read a number of several thousand digits. A length of more
# digits than this (leading zeros aside) is above every bound anyway.
_MAX_INT_DIGITS = 18
# A path parameter as FastAPI's routes write it; the bounds table is keyed by
# the same templates, so a rule reads like the decorator it belongs to.
_PARAM = re.compile(r"\{[^}/]+\}")

Rule = tuple[str, re.Pattern[str], int]
AdminCheck = Callable[[Scope], Awaitable[bool]]


class BodyCutMidAnswer(RuntimeError):
    """A body was cut off after the application had begun to answer.

    No refusal can replace an answer that is on its way. The rest of that
    answer is dropped, and this is raised once the application returns, so the
    short answer is at least recorded as a failure. No route of this API
    answers before it has read its body, so this is the second line for one
    that would.
    """


def rules_for(bounds: Mapping[tuple[str, str], int]) -> tuple[Rule, ...]:
    """The middleware's rules from a table keyed by (method, route template).

    A `{parameter}` matches one path segment, exactly as the router matches it,
    and a rule has to match the WHOLE path: a longer or a shorter path is
    another route (`/…/pfade` is not the strip upload it extends). One trailing
    slash is let through, because the router answers that spelling with a
    redirect to the route — without reading the body — as it did before the
    bound existed.
    """
    rules: list[Rule] = []
    for (method, template), max_bytes in bounds.items():
        pattern = "".join(
            "[^/]+" if _PARAM.fullmatch(part) else re.escape(part) for part in re.split(f"({_PARAM.pattern})", template)
        )
        rules.append((method.upper(), re.compile(pattern + "/?"), max_bytes))
    return tuple(rules)


async def _admin_credential(scope: Scope) -> bool:
    """Whether the request carries the credential `require_admin` would let through.

    In a thread, as FastAPI runs the gate itself: a Cloudflare Access JWT can
    send the verifier off to fetch the team's keys.
    """
    headers = Headers(scope=scope)
    refusal = await run_in_threadpool(
        admin_refusal, headers.get("x-admin-token"), headers.get("cf-access-jwt-assertion")
    )
    return refusal is None


def _declared_length(scope: Scope) -> int | None:
    """The `Content-Length` a request declares, or `None` without one.

    `-1` for a length nobody can go by: one that is not a plain number, and
    more than one header whose values differ. The server in front refuses those
    itself; this is the second line for a server that does not. A number of
    more digits than Python reads is still a length, far above any bound.
    """
    declared = {value.strip() for name, value in scope["headers"] if name == b"content-length"}
    if not declared:
        return None
    if len(declared) > 1:
        return -1
    value = declared.pop()
    if not value.isdigit():
        return -1
    digits = value.lstrip(b"0")
    return int(digits or b"0") if len(digits) <= _MAX_INT_DIGITS else sys.maxsize


def _refusal(status: int, detail: str) -> JSONResponse:
    """A refusal of the bound: this API's error shape, never cached — it is
    about one request, and a cache that kept it would hand it to the next."""
    return JSONResponse({"detail": detail}, status_code=status, headers={"Cache-Control": NO_STORE})


def _too_large(limit: int, bound: int) -> JSONResponse:
    """The 413, naming the number the sender has to stay under.

    The tools print a refusal's `detail` as it comes, so it says what to fix:
    the bound, and — when the route takes more from the admin — that the
    credential is what was missing, not the size.
    """
    if limit < bound:
        return _refusal(
            413,
            f"request body too large: at most {limit} bytes without the admin credential "
            f"(this route takes up to {bound} bytes with it)",
        )
    return _refusal(413, f"request body too large: this route takes at most {limit} bytes")


class BodyLimitMiddleware:
    """Refuse a request body above the bound of its route, before or while it is read.

    A raw ASGI middleware, like the origin gate and the rate limiter: a refused
    request must cost as little as possible, and only at this level can the
    body be bounded before the framework buffers it.
    """

    def __init__(
        self,
        app: ASGIApp,
        *,
        default: int = DEFAULT_MAX_BODY_BYTES,
        rules: tuple[Rule, ...] = (),
        is_admin: AdminCheck = _admin_credential,
    ) -> None:
        self.app = app
        self.default = default
        self.rules = rules
        self.is_admin = is_admin

    def bound_for(self, method: str, path: str) -> int:
        """The bound of a request: that of the first rule for its method whose
        pattern matches the whole path, else the default."""
        for rule_method, pattern, max_bytes in self.rules:
            if rule_method == method and pattern.fullmatch(path):
                return max_bytes
        return self.default

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["method"] in _BODYLESS_METHODS:
            await self.app(scope, receive, send)
            return

        bound = self.bound_for(scope["method"], scope["path"])
        declared = _declared_length(scope)
        if declared is not None and declared < 0:
            await _refusal(400, "bad Content-Length")(scope, receive, send)
            return
        if declared is not None and declared > bound:
            # Above what the route takes from anyone: no credential can change
            # the answer, so none is checked — verifying an Access JWT can
            # fetch the team's keys and hold a worker thread for nothing.
            await _too_large(bound, bound)(scope, receive, send)
            return
        limit = self.default
        if bound > self.default and (declared is None or declared > self.default) and await self.is_admin(scope):
            limit = bound
        if declared is not None and declared > limit:
            await _too_large(limit, bound)(scope, receive, send)
            return
        await self._bounded(scope, receive, send, limit, bound)

    async def _bounded(self, scope: Scope, receive: Receive, send: Send, limit: int, bound: int) -> None:
        """Hand the request to the application and count its body against `limit` as it is read."""
        received = 0
        cut = False
        answering = False
        mid_answer = False

        async def counted_receive() -> Message:
            nonlocal received, cut, mid_answer
            if cut:
                # The body has ended here: an application that keeps asking is
                # told the client is gone, and nothing more is taken.
                return {"type": "http.disconnect"}
            message = await receive()
            if message["type"] != "http.request":
                return message
            received += len(message.get("body", b""))
            if received <= limit:
                return message
            cut = True
            if answering:
                # An answer already on its way cannot be replaced; the body
                # still ends here.
                mid_answer = True
            else:
                await _too_large(limit, bound)(scope, receive, send)
            return {"type": "http.disconnect"}

        async def guarded_send(message: Message) -> None:
            nonlocal answering
            if cut:
                # The refusal is out (or the body ended mid-answer): what the
                # application says about the body it lost goes nowhere. FastAPI
                # answers an early end with its own 400, which must not follow
                # the 413 onto the wire.
                return
            if message["type"] == "http.response.start":
                answering = True
            await send(message)

        try:
            await self.app(scope, counted_receive, guarded_send)
        except Exception:
            # After the refusal the request is over. An application that fails
            # on the body it lost (`/csp-report` reads its stream by hand and
            # meets the disconnect as an exception) has nothing more to report;
            # anything raised before the cut is a real error.
            if not cut:
                raise
        if mid_answer:
            raise BodyCutMidAnswer(f"the body of {scope['method']} {scope['path']} was cut off after the answer began")
