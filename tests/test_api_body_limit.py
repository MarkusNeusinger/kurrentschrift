"""The bound on request bodies: refused before they are read, or cut off while they stream.

`api/body_limit.py` is the mechanism, `api/body_bounds.py` the table. Three parts here:

- The middleware against small apps that record what reaches them, because
  „refused" is only worth something if the application never took the bytes —
  and the larger bound of a route, which only a request with the admin
  credential gets.
- Through the real `api.main` app, where the position in the middleware stack,
  the admin gate's own credential check and the framework's handling of a body
  that ends early decide what a client sees. The strip upload is sent at the
  largest size the route accepts.
- The table held against the app's own routes: every operation a body can reach
  has an explicit decision, every larger bound sits behind the admin gate, and
  every derived bound takes the largest body its route accepts.

What these tests can see is what the application is handed. Whether the server
in front goes on taking bytes off the connection after the refusal is its own
matter and not measured here.
"""

from __future__ import annotations

import json
import re
import struct
import zlib
from collections.abc import AsyncIterator

import httpx
import pytest
from fastapi.routing import APIRoute
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse
from starlette.routing import Route
from starlette.types import Receive, Scope, Send

import api.auth as api_auth
from api.body_bounds import (
    BODY_BOUNDS,
    LONGEST_FLOAT_CHARS,
    MAX_FORMS_BODY_BYTES,
    MAX_LAUFFORM_BODY_BYTES,
    MAX_OPEN_BODY_BYTES,
    MAX_STRIP_BODY_BYTES,
    WIDEST_LETTER,
    max_items,
)
from api.body_limit import (
    DEFAULT_MAX_BODY_BYTES,
    PLATFORM_MAX_BODY_BYTES,
    BodyCutMidAnswer,
    BodyLimitMiddleware,
    rules_for,
)
from api.main import app
from api.origin_gate import ORIGIN_SECRET_HEADER
from api.rate_limit import public_limiter
from api.routers import csp
from api.routers.eigenhand import MAX_STRIP_BYTES
from api.schemas import EigenhandFleckenIn, GlyphPairIn, LaufformUpsert, LesartFormsIn
from core.config import settings
from core.eigenhand.flecken import FLECKEN_MAX
from core.lesarten import WORD_MAX
from tests.api_harness import ADMIN_TOKEN, Harness
from tests.test_api_eigenhand import HAND, _put_strip, _store_strip


CAP = 100
CHUNK = 16
JSON_BODY = {"Content-Type": "application/json"}
ADMIN = {"X-Admin-Token": ADMIN_TOKEN}


class Recorder:
    """An app that reads the whole body and says how much it got."""

    def __init__(self) -> None:
        self.calls = 0
        self.read = 0

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        self.calls += 1
        body = await Request(scope, receive).body()
        self.read = len(body)
        await JSONResponse({"read": len(body)})(scope, receive, send)


class Pulls:
    """A body that counts the chunks pulled from it, sent without a declared length."""

    def __init__(self, chunks: int, size: int = CHUNK) -> None:
        self.chunks = chunks
        self.size = size
        self.pulled = 0

    async def __aiter__(self) -> AsyncIterator[bytes]:
        for _ in range(self.chunks):
            self.pulled += 1
            yield b"a" * self.size


class Wire:
    """The two ends of one request, driven by hand: the messages a server would
    hand over, and everything the application side sent back."""

    def __init__(self, *bodies: bytes) -> None:
        self.incoming = [
            {"type": "http.request", "body": body, "more_body": index < len(bodies) - 1}
            for index, body in enumerate(bodies)
        ]
        self.taken = 0
        self.sent: list[dict] = []

    async def receive(self) -> dict:
        self.taken += 1
        return self.incoming.pop(0)

    async def send(self, message: dict) -> None:
        self.sent.append(message)

    @property
    def starts(self) -> list[int]:
        return [message["status"] for message in self.sent if message["type"] == "http.response.start"]


class Admin:
    """The credential check, answered by the test and counted."""

    def __init__(self, verdict: bool) -> None:
        self.verdict = verdict
        self.asked = 0

    async def __call__(self, scope: Scope) -> bool:
        self.asked += 1
        return self.verdict


def scope_of(path: str = "/x", headers: list[tuple[bytes, bytes]] | None = None, method: str = "POST") -> dict:
    return {"type": "http", "method": method, "path": path, "headers": headers or []}


def client_for(target) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=target), base_url="http://testserver")


def bounded(target, admin: Admin | None = None) -> BodyLimitMiddleware:
    """The default CAP everywhere, and ten times that for a POST to `/wide/{id}` — for the admin."""
    return BodyLimitMiddleware(
        target, default=CAP, rules=rules_for({("POST", "/wide/{id}"): 10 * CAP}), is_admin=admin or Admin(False)
    )


@pytest.fixture
def recorder() -> Recorder:
    return Recorder()


class TestTheMiddleware:
    async def test_a_body_within_the_bound_reaches_the_app_whole(self, recorder) -> None:
        async with client_for(bounded(recorder)) as client:
            answer = await client.post("/x", content=b"a" * CAP)
        assert answer.status_code == 200
        assert answer.json() == {"read": CAP}

    async def test_a_declared_length_above_the_bound_is_refused_unread(self, recorder) -> None:
        body = Pulls(chunks=50)
        async with client_for(bounded(recorder)) as client:
            answer = await client.post("/x", content=body, headers={"Content-Length": str(50 * CHUNK)})
        assert answer.status_code == 413
        assert answer.json() == {"detail": f"request body too large: this route takes at most {CAP} bytes"}
        assert answer.headers["cache-control"] == "private, no-store"
        # Neither the app nor the body was touched.
        assert recorder.calls == 0
        assert body.pulled == 0

    async def test_a_body_without_a_length_is_cut_off_at_the_bound(self, recorder) -> None:
        body = Pulls(chunks=500)
        async with client_for(bounded(recorder)) as client:
            answer = await client.post("/x", content=body)
        assert answer.status_code == 413
        assert answer.headers["cache-control"] == "private, no-store"
        # The application was handed what arrived up to the bound, never the body's end.
        assert body.pulled <= CAP // CHUNK + 2
        assert recorder.read == 0

    async def test_the_refusal_is_the_one_answer_whatever_the_application_says_next(self) -> None:
        """An application that answers for itself when its body ends early — a
        framework's 400, an app's own error page — must not be heard: the
        refusal is already out."""

        async def answers_anyway(scope: Scope, receive: Receive, send: Send) -> None:
            while (await receive())["type"] == "http.request":
                pass
            await PlainTextResponse("my own error", status_code=400)(scope, receive, send)

        wire = Wire(b"a" * CAP, b"a" * CAP, b"a" * CAP)
        await BodyLimitMiddleware(answers_anyway, default=CAP)(scope_of(), wire.receive, wire.send)
        assert wire.starts == [413]
        # The second chunk passed the bound; the third was never taken.
        assert wire.taken == 2

    async def test_an_application_that_keeps_asking_gets_no_more_of_the_body(self) -> None:
        seen: list[str] = []

        async def keeps_asking(scope: Scope, receive: Receive, send: Send) -> None:
            for _ in range(6):
                seen.append((await receive())["type"])

        wire = Wire(*[b"a" * CAP] * 6)
        await BodyLimitMiddleware(keeps_asking, default=CAP)(scope_of(), wire.receive, wire.send)
        assert seen == ["http.request"] + ["http.disconnect"] * 5
        assert wire.taken == 2
        assert wire.starts == [413]

    async def test_an_app_with_error_handling_of_its_own_gets_the_same_refusal(self) -> None:
        async def reads(request: Request) -> JSONResponse:
            return JSONResponse({"read": len(await request.body())})

        inner = Starlette(routes=[Route("/x", reads, methods=["POST"])])
        async with client_for(BodyLimitMiddleware(inner, default=CAP)) as client:
            answer = await client.post("/x", content=Pulls(chunks=500))
        assert answer.status_code == 413
        assert answer.json() == {"detail": f"request body too large: this route takes at most {CAP} bytes"}

    async def test_a_cut_after_the_answer_began_is_raised_and_the_rest_is_not_sent(self) -> None:
        """An answer on its way cannot be replaced by a refusal. The rest of it is
        dropped, and the failure leaves here as an error instead of in silence."""

        async def answers_then_reads(scope: Scope, receive: Receive, send: Send) -> None:
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"first half", "more_body": True})
            while (await receive())["type"] == "http.request":
                pass
            await send({"type": "http.response.body", "body": b"second half", "more_body": False})

        wire = Wire(b"a" * CAP, b"a" * CAP, b"a" * CAP)
        with pytest.raises(BodyCutMidAnswer):
            await BodyLimitMiddleware(answers_then_reads, default=CAP)(scope_of(), wire.receive, wire.send)
        assert wire.starts == [200]
        assert wire.taken == 2
        assert [message.get("body") for message in wire.sent[1:]] == [b"first half"]

    async def test_an_error_before_the_cut_is_still_an_error(self) -> None:
        async def broken(scope: Scope, receive: Receive, send: Send) -> None:
            raise RuntimeError("a real fault")

        wire = Wire(b"a")
        with pytest.raises(RuntimeError, match="a real fault"):
            await BodyLimitMiddleware(broken, default=CAP)(scope_of(), wire.receive, wire.send)

    @pytest.mark.parametrize(
        "lengths",
        [
            [b"lots"],
            [b"-1"],
            [b"1_0"],
            [b""],
            # Two that differ: a refusal that read only the first would let the second decide.
            [b"0", b"100000"],
            [b"100000", b"0"],
        ],
    )
    async def test_a_length_nobody_can_go_by_is_a_bad_request(self, recorder, lengths) -> None:
        wire = Wire(b"a")
        middleware = bounded(recorder)
        await middleware(scope_of(headers=[(b"content-length", value) for value in lengths]), wire.receive, wire.send)
        assert wire.starts == [400]
        assert wire.taken == 0
        assert recorder.calls == 0

    @pytest.mark.parametrize("length", [b"18446744073709551616", b"9" * 5000])
    async def test_a_length_of_any_number_of_digits_is_still_a_length(self, recorder, length) -> None:
        """A number too long to read is not a malformed one: it is above every
        bound, so it gets the refusal for a body that is too large."""
        wire = Wire(b"a")
        await bounded(recorder)(scope_of(headers=[(b"content-length", length)]), wire.receive, wire.send)
        assert wire.starts == [413]
        assert wire.taken == 0

    async def test_leading_zeros_do_not_make_a_length_longer(self, recorder) -> None:
        wire = Wire(b"abc")
        await bounded(recorder)(scope_of(headers=[(b"content-length", b"0" * 40 + b"3")]), wire.receive, wire.send)
        assert wire.starts == [200]
        assert recorder.read == 3

    async def test_the_same_length_stated_twice_is_one_length(self, recorder) -> None:
        wire = Wire(b"abc")
        headers = [(b"content-length", b"3"), (b"content-length", b"3")]
        await bounded(recorder)(scope_of(headers=headers), wire.receive, wire.send)
        assert wire.starts == [200]
        assert recorder.read == 3

    async def test_a_body_no_application_reads_is_never_taken(self) -> None:
        """What is bounded is what the application takes: a route that answers
        without reading gets nothing counted and nothing refused."""

        async def answers_unread(scope: Scope, receive: Receive, send: Send) -> None:
            await JSONResponse({"ok": True})(scope, receive, send)

        wire = Wire(*[b"a" * CAP] * 6)
        await BodyLimitMiddleware(answers_unread, default=CAP)(scope_of(), wire.receive, wire.send)
        assert wire.starts == [200]
        assert wire.taken == 0

    @pytest.mark.parametrize("method", ["GET", "HEAD", "OPTIONS"])
    async def test_a_method_no_route_reads_a_body_on_passes_untouched(self, recorder, method) -> None:
        wire = Wire(b"a" * 3 * CAP)
        headers = [(b"content-length", str(3 * CAP).encode())]
        await bounded(recorder)(scope_of(headers=headers, method=method), wire.receive, wire.send)
        assert wire.starts == [200]
        assert recorder.read == 3 * CAP


class TestTheRules:
    def test_a_rule_holds_its_method_and_the_whole_path(self, recorder) -> None:
        middleware = bounded(recorder)
        assert middleware.bound_for("POST", "/wide/s1") == 10 * CAP
        # One trailing slash: the router answers it with a redirect, unread, as before.
        assert middleware.bound_for("POST", "/wide/s1/") == 10 * CAP
        assert middleware.bound_for("PUT", "/wide/s1") == CAP
        for path in ("/wide", "/wide/s1/more", "/wide/s1//", "/x/wide/s1", "/wider/s1"):
            assert middleware.bound_for("POST", path) == CAP, path

    def test_a_template_reads_as_the_router_reads_it(self) -> None:
        """A parameter is one path segment; everything else is literal — a
        dot in a template is a dot, not „any character"."""
        ((method, pattern, max_bytes),) = rules_for({("put", "/a/{key}.svg"): 7})
        assert (method, max_bytes) == ("PUT", 7)
        assert pattern.fullmatch("/a/n.svg")
        assert not pattern.fullmatch("/a/nXsvg")
        assert not pattern.fullmatch("/a/b/n.svg")


class TestTheCredential:
    """A route's larger bound is the admin's; everyone else is held to the default."""

    async def test_the_larger_bound_is_granted_to_the_admin(self, recorder) -> None:
        body = b"a" * 5 * CAP
        async with client_for(bounded(recorder, Admin(True))) as client:
            answer = await client.post("/wide/s1", content=body)
        assert (answer.status_code, answer.json()) == (200, {"read": 5 * CAP})

    async def test_without_the_credential_the_default_holds_on_every_route(self, recorder) -> None:
        declared, streamed = Pulls(chunks=1), Pulls(chunks=500)
        async with client_for(bounded(recorder, Admin(False))) as client:
            unread = await client.post("/wide/s1", content=declared, headers={"Content-Length": str(5 * CAP)})
            cut = await client.post("/wide/s1", content=streamed)
        for answer in (unread, cut):
            assert answer.status_code == 413
            # The refusal says what was missing — the credential, not the size.
            assert answer.json() == {
                "detail": f"request body too large: at most {CAP} bytes without the admin credential "
                f"(this route takes up to {10 * CAP} bytes with it)"
            }
        assert declared.pulled == 0
        assert streamed.pulled <= CAP // CHUNK + 2
        assert recorder.calls == 1  # the streamed one reached the app and was cut off there

    async def test_the_admin_is_still_held_to_the_routes_bound(self, recorder) -> None:
        declared, streamed = Pulls(chunks=1), Pulls(chunks=500)
        async with client_for(bounded(recorder, Admin(True))) as client:
            unread = await client.post("/wide/s1", content=declared, headers={"Content-Length": str(10 * CAP + 1)})
            cut = await client.post("/wide/s1", content=streamed)
        for answer in (unread, cut):
            assert answer.status_code == 413
            assert answer.json() == {"detail": f"request body too large: this route takes at most {10 * CAP} bytes"}
        assert declared.pulled == 0
        assert streamed.pulled <= 10 * CAP // CHUNK + 2

    async def test_a_declared_length_above_the_routes_bound_is_refused_without_asking(self, recorder) -> None:
        """No credential lifts a body past the route's own bound, so the check —
        possibly a key fetch — is skipped and the refusal names that bound."""
        admin = Admin(True)
        body = Pulls(chunks=1)
        async with client_for(bounded(recorder, admin)) as client:
            answer = await client.post("/wide/s1", content=body, headers={"Content-Length": str(10 * CAP + 1)})
        assert answer.status_code == 413
        assert answer.json() == {"detail": f"request body too large: this route takes at most {10 * CAP} bytes"}
        assert admin.asked == 0
        assert (recorder.calls, body.pulled) == (0, 0)

    async def test_the_credential_is_checked_only_where_it_can_change_the_answer(self, recorder) -> None:
        """Verifying a Cloudflare Access JWT can mean a key fetch: it is done for
        a body that could exceed the default on a route that takes more, and
        for nothing else."""
        admin = Admin(True)
        async with client_for(bounded(recorder, admin)) as client:
            await client.post("/x", content=b"a" * CAP, headers={"Content-Length": str(CAP)})
            await client.post("/x", content=Pulls(chunks=1), headers={"Content-Length": str(5 * CAP)})
            await client.post("/wide/s1", content=b"a" * CAP)
            assert admin.asked == 0
            await client.post("/wide/s1", content=b"a" * 5 * CAP)
            await client.post("/wide/s1", content=Pulls(chunks=2))
        assert admin.asked == 2


# ------------------------------------------------------------------ the real app


def _admin_check_counts(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str | None, str | None]]:
    """Record every credential check the bound makes, still answering with the gate's own decision."""
    asked: list[tuple[str | None, str | None]] = []
    original = api_auth.admin_refusal

    def counting(token, jwt):
        asked.append((token, jwt))
        return original(token, jwt)

    monkeypatch.setattr("api.body_limit.admin_refusal", counting)
    return asked


def _padded_png(png: bytes, size: int) -> bytes:
    """`png` grown to exactly `size` bytes by a private ancillary chunk before
    IEND — still a valid PNG, read by the route like any other."""
    iend = png.rindex(b"IEND") - 4
    pad = size - len(png) - 12
    chunk = struct.pack(">I", pad) + b"prVt" + bytes(pad) + struct.pack(">I", zlib.crc32(b"prVt" + bytes(pad)))
    return png[:iend] + chunk + png[iend:]


class TestTheApp:
    """Through `api.main`: every body is bounded where the bytes arrive."""

    @pytest.mark.parametrize(
        ("method", "path", "larger_for_the_admin"),
        [
            ("PUT", "/sources/s1/word-instances", True),
            ("PUT", "/eigenhand/strips/mn-suetterlin/S0001/F01", True),  # the largest bound
            ("POST", "/sources/s1/work-items", False),
            ("POST", "/csp-report", False),  # the one public body
        ],
    )
    async def test_an_anonymous_body_above_the_default_is_refused_unread(
        self, api: Harness, method: str, path: str, larger_for_the_admin: bool
    ) -> None:
        body = Pulls(chunks=1)
        headers = {**JSON_BODY, "Content-Length": str(DEFAULT_MAX_BODY_BYTES + 1)}
        async with client_for(app) as client:
            answer = await client.request(method, path, content=body, headers=headers)
        assert answer.status_code == 413
        detail = answer.json()["detail"]
        assert f"at most {DEFAULT_MAX_BODY_BYTES} bytes" in detail
        assert ("without the admin credential" in detail) is larger_for_the_admin
        assert answer.headers["cache-control"] == "private, no-store"
        assert body.pulled == 0

    async def test_a_streamed_body_gets_the_413_and_is_not_taken_to_its_end(self, api: Harness) -> None:
        """A route with a body model has its body read by the framework, which
        answers a body that ends early with its own 400. The client has to get
        the 413, and the read has to stop."""
        chunks = 64
        body = Pulls(chunks=chunks, size=DEFAULT_MAX_BODY_BYTES // 4)
        async with client_for(app) as client:
            answer = await client.put("/sources/s1/word-instances", content=body, headers=JSON_BODY)
        assert answer.status_code == 413
        assert answer.headers["cache-control"] == "private, no-store"
        assert body.pulled <= 6

    async def test_a_body_within_the_default_still_meets_the_gate(self, api: Harness) -> None:
        """The bound refuses a size, never a caller: a small anonymous body is
        the admin gate's to answer."""
        _, source_id = await api.seed_style_and_source()
        res = await api.client.request("PUT", f"/sources/{source_id}/word-instances", json_body={"items": []})
        assert res.status == 401

    async def test_the_admin_gets_the_routes_larger_bound(self, api: Harness, monkeypatch) -> None:
        """A word-trace push above the default, as the harvest sends it — with
        the token, and with a Cloudflare Access identity (the workbench's way)."""
        _, source_id = await api.seed_style_and_source()
        stroke = [[round(i / 1000, 4), round((i % 50) / 25, 4)] for i in range(1500)]
        items = [
            {"specimen_id": f"w{i}", "word": "lesen", "slots": ["l", "e", "longs", "e", "n"], "strokes": [stroke]}
            for i in range(6)
        ]
        body = json.dumps({"hand": {"id": "h1", "label": "Hand"}, "replace": True, "items": items}).encode()
        assert len(body) > 2 * DEFAULT_MAX_BODY_BYTES
        asked = _admin_check_counts(monkeypatch)
        async with client_for(app) as client:
            by_token = await client.put(
                f"/sources/{source_id}/word-instances", content=body, headers={**JSON_BODY, **ADMIN}
            )
            monkeypatch.setattr(settings, "admin_allowed_emails_raw", "admin@example.com")
            monkeypatch.setattr(api_auth, "_verify_cf_access_jwt", lambda token: "admin@example.com")
            by_access = await client.put(
                f"/sources/{source_id}/word-instances",
                content=body,
                headers={**JSON_BODY, "Cf-Access-Jwt-Assertion": "jwt"},
            )
        assert (by_token.status_code, by_token.json()["stored"]) == (200, 6)
        assert (by_access.status_code, by_access.json()["stored"]) == (200, 6)
        assert len(asked) == 2

    async def test_an_admin_body_above_the_routes_bound_is_refused_unread(self, api: Harness) -> None:
        body = Pulls(chunks=1)
        headers = {**JSON_BODY, **ADMIN, "Content-Length": str(MAX_OPEN_BODY_BYTES + 1)}
        async with client_for(app) as client:
            answer = await client.put("/sources/s1/word-instances", content=body, headers=headers)
        assert answer.status_code == 413
        assert answer.json() == {
            "detail": f"request body too large: this route takes at most {MAX_OPEN_BODY_BYTES} bytes"
        }
        assert body.pulled == 0

    async def test_the_largest_strip_the_route_accepts_passes_the_bound(self, api: Harness) -> None:
        """`MAX_STRIP_BYTES` of PNG, base64 in JSON exactly as `tools.eigenhand.sync
        --mit-streifen` sends it, is stored. One byte more is refused by the
        ROUTE's own check — so the bound sits above the largest legitimate
        strip, and the route's own limit still speaks."""
        stored = await _store_strip(api, record=True, upload=False)
        largest = _padded_png(stored["png"], MAX_STRIP_BYTES)
        assert len(largest) == MAX_STRIP_BYTES
        res = await _put_strip(api, largest, stored)
        assert res.status == 201, res.body[:200]
        assert res.json()["stored"] is True
        listing = await api.client.request("GET", f"/eigenhand/strips/{HAND}", headers=api.admin_headers())
        assert [row["sha256"] for row in listing.json()["strips"]]

        one_more = _padded_png(stored["png"], MAX_STRIP_BYTES + 1)
        refused = await _put_strip(api, one_more, stored)
        assert refused.status == 413
        assert refused.json()["detail"] == f"strip is {MAX_STRIP_BYTES + 1} bytes — the limit is {MAX_STRIP_BYTES}"

    async def test_a_read_passes_whatever_length_it_declares(self, api: Harness) -> None:
        async with client_for(app) as client:
            answer = await client.request(
                "GET", "/health", headers={"Content-Length": str(8 * DEFAULT_MAX_BODY_BYTES)}, content=Pulls(chunks=1)
            )
        assert answer.status_code == 200

    async def test_a_browser_can_read_the_refusal(self, api: Harness) -> None:
        """Inside CORS and the security headers: the 413 reaches a page as a 413."""
        origin = {**JSON_BODY, "Origin": "https://kurrentschrift.ink"}
        declared = {**origin, "Content-Length": str(2 * DEFAULT_MAX_BODY_BYTES)}
        async with client_for(app) as client:
            unread = await client.put("/sources/s1/bboxes/n", content=Pulls(chunks=1), headers=declared)
            cut = await client.put("/sources/s1/bboxes/n", content=Pulls(chunks=64, size=4096), headers=origin)
        for answer in (unread, cut):
            assert answer.status_code == 413
            assert answer.headers["access-control-allow-origin"] == "https://kurrentschrift.ink"
            assert answer.headers["x-content-type-options"] == "nosniff"

    async def test_a_caller_past_the_edge_is_refused_before_a_length_is_looked_at(self, api: Harness, monkeypatch):
        monkeypatch.setattr(settings, "origin_secret", "the-edge-secret")
        headers = {**JSON_BODY, "Content-Length": str(2 * DEFAULT_MAX_BODY_BYTES)}
        async with client_for(app) as client:
            direct = await client.put("/sources/s1/instances", content=Pulls(chunks=1), headers=headers)
            through_the_edge = await client.put(
                "/sources/s1/instances",
                content=Pulls(chunks=1),
                headers={**headers, ORIGIN_SECRET_HEADER: "the-edge-secret"},
            )
        assert direct.status_code == 403
        assert through_the_edge.status_code == 413

    async def test_a_refused_body_spends_a_token_like_any_request(self, api: Harness, monkeypatch) -> None:
        """The rate limiter sits outside the bound: a flood of oversized bodies
        is throttled like any other flood."""
        monkeypatch.setattr(public_limiter, "burst", 1.0)
        headers = {**JSON_BODY, "Content-Length": str(2 * DEFAULT_MAX_BODY_BYTES)}
        async with client_for(app) as client:
            first = await client.put("/sources/s1/instances", content=Pulls(chunks=1), headers=headers)
            second = await client.put("/sources/s1/instances", content=Pulls(chunks=1), headers=headers)
        assert (first.status_code, second.status_code) == (413, 429)

    async def test_the_csp_report_keeps_its_own_cap(self, api: Harness) -> None:
        """The one public body route caps its stream itself (`api/routers/csp.py`),
        at the same size as the bound: a report at the cap is taken, one byte
        more is refused — and the route's own read still refuses on its own,
        for an app built without the middleware."""
        envelope = json.dumps({"csp-report": {"script-sample": ""}})
        at_cap = envelope.replace('""', '"' + "x" * (csp.MAX_BODY_BYTES - len(envelope)) + '"').encode()
        assert len(at_cap) == csp.MAX_BODY_BYTES
        async with client_for(app) as client:
            taken = await client.post("/csp-report", content=at_cap, headers=JSON_BODY)
            refused = await client.post("/csp-report", content=at_cap + b" ", headers=JSON_BODY)
        assert (taken.status_code, refused.status_code) == (204, 413)

        async def stream() -> AsyncIterator[bytes]:
            yield b"a" * csp.MAX_BODY_BYTES
            yield b"a"

        class Streamed:
            async def stream(self) -> AsyncIterator[bytes]:
                async for chunk in stream():
                    yield chunk

        assert await csp._read_capped(Streamed(), csp.MAX_BODY_BYTES) is None


# ------------------------------------------------------------------ the table

# Every operation a body can reach that keeps the default, and why. A new
# POST/PUT/PATCH/DELETE has to land here, in `NO_BODY`, or in
# `api/body_bounds.py`, or `test_every_operation_has_an_explicit_decision`
# fails: a body is bounded by a decision, never by an oversight.
KEEPS_THE_DEFAULT: dict[tuple[str, str], str] = {
    ("POST", "/csp-report"): "the one public body; the route caps its own read at the same 64 KiB",
    ("PUT", "/eigenhand/setups/{hand}"): "five fields of at most 128 characters and a note",
    ("POST", "/eigenhand/sheets"): "a print request: counts, flags and strip ids",
    ("PATCH", "/eigenhand/strips/{hand}/{strip}/{fassung}/flecken"): "at most FLECKEN_MAX circles fit (tested)",
    ("POST", "/lesarten/dictionary/generations"): "a source label and a hash",
    ("POST", "/lesarten/dictionary/generations/{gen}/commit"): "a source label and a hash",
    ("PUT", "/sources/{source_id}/pairs/{left_key}/{right_key}"): "a connector of at most 500 points fits (tested)",
    ("POST", "/sources/{source_id}/templates/{glyph_key}/resample"): "an anchor count and a flag",
    ("POST", "/sources/{source_id}/work-items"): "prose: a note of a few paragraphs",
    ("PATCH", "/sources/{source_id}/work-items/{item_id}"): "prose: a restatement and a resolution",
    ("PATCH", "/work-items/{item_id}"): "prose: a restatement and a resolution",
}

# Operations whose route declares no body and never reads one. They keep the
# default like any path; listed so that a route which later grows a body model
# fails here instead of passing as „no body".
NO_BODY: set[tuple[str, str]] = {
    ("POST", "/hands/{hand_id}/aggregates/apply-laufform"),
    ("POST", "/hands/{hand_id}/aggregates/rebuild"),
    ("POST", "/hands/{hand_id}/pair-aggregates/rebuild"),
    ("DELETE", "/lesarten/dictionary/generations/{gen}"),
    ("DELETE", "/sources/{source_id}/bboxes/{glyph_key}"),
    ("DELETE", "/sources/{source_id}/instances"),
    ("DELETE", "/sources/{source_id}/pair-instances"),
    ("DELETE", "/sources/{source_id}/pairs/{left_key}/{right_key}"),
    ("DELETE", "/sources/{source_id}/templates/{glyph_key}"),
    ("DELETE", "/sources/{source_id}/templates/{glyph_key}/laufform"),
    ("DELETE", "/sources/{source_id}/word-instances"),
    ("DELETE", "/sources/{source_id}/work-items/{item_id}"),
}


def _operations() -> dict[tuple[str, str], APIRoute]:
    """Every (method, path) the app serves with a method that can carry a body.

    Recent FastAPI keeps an included router as a wrapper (`original_router` +
    `include_context.prefix`) rather than copying its routes in; both shapes
    are walked, as in `tests/test_api_public_surface.py`."""
    found: dict[tuple[str, str], APIRoute] = {}
    for route in app.routes:
        inner = getattr(route, "original_router", None)
        if inner is None:
            candidates, prefix = [route], ""
        else:
            candidates, prefix = inner.routes, getattr(getattr(route, "include_context", None), "prefix", "") or ""
        for candidate in candidates:
            if isinstance(candidate, APIRoute):
                for method in candidate.methods - {"GET", "HEAD", "OPTIONS"}:
                    found[(method, prefix + candidate.path)] = candidate
    return found


def _concrete(path: str) -> str:
    """A route's path as a request writes it, every parameter filled in."""
    return re.sub(r"\{[^}]+\}", "x1", path)


def _the_apps_middleware() -> BodyLimitMiddleware:
    (entry,) = [m for m in app.user_middleware if m.cls is BodyLimitMiddleware]
    return BodyLimitMiddleware(lambda scope, receive, send: None, *entry.args, **entry.kwargs)


def _gated(route: APIRoute) -> bool:
    def calls(dependant) -> list:
        return [sub.call for sub in dependant.dependencies] + [c for sub in dependant.dependencies for c in calls(sub)]

    return api_auth.require_admin in calls(route.dependant)


def _as_sent(payload: object) -> int:
    """The size of a body as the tools write it: `json.dumps` with its defaults."""
    return len(json.dumps(payload).encode())


class TestTheTable:
    def test_every_operation_has_an_explicit_decision(self) -> None:
        operations = _operations()
        assert len(operations) >= 30, f"only {len(operations)} operations found — the route walk is broken"
        named, default = set(BODY_BOUNDS), set(KEEPS_THE_DEFAULT)
        assert not (named & default) and not (named & NO_BODY) and not (default & NO_BODY)
        undecided = sorted(set(operations) - named - default - NO_BODY)
        stale = sorted((named | default | NO_BODY) - set(operations))
        assert not undecided, f"operations without a body decision: {undecided}"
        assert not stale, f"decisions for operations that no longer exist: {stale}"
        for key in NO_BODY:
            assert operations[key].body_field is None, f"{key} takes a body now — decide its bound"
        for key in BODY_BOUNDS:
            assert operations[key].body_field is not None, f"{key} takes no body — it needs no bound"

    def test_each_operation_resolves_to_its_bound(self) -> None:
        middleware = _the_apps_middleware()
        assert middleware.default == DEFAULT_MAX_BODY_BYTES
        for (method, path), _route in _operations().items():
            expected = BODY_BOUNDS.get((method, path), DEFAULT_MAX_BODY_BYTES)
            assert middleware.bound_for(method, _concrete(path)) == expected, (method, path)

    def test_every_larger_bound_is_behind_the_admin_gate(self) -> None:
        """The bound grants a larger body only with the admin credential; a public
        route that needed one would need a different answer than this table."""
        operations = _operations()
        for key, max_bytes in BODY_BOUNDS.items():
            assert max_bytes > DEFAULT_MAX_BODY_BYTES, key
            assert _gated(operations[key]), f"{key} takes a larger body but is not admin-gated"

    def test_no_bound_exceeds_the_platforms_own_limit(self) -> None:
        """Cloud Run refuses an HTTP/1 request above 32 MiB before it reaches
        the container; a bound above it could never be reached."""
        assert PLATFORM_MAX_BODY_BYTES == 32 * 1024 * 1024
        for key, max_bytes in BODY_BOUNDS.items():
            assert max_bytes <= PLATFORM_MAX_BODY_BYTES, key

    def test_an_open_route_refuses_the_admin_nothing_the_platform_takes(self) -> None:
        """The admin tools send each open-schema batch in ONE request, after
        writes of their own; a bound below the platform's would be a new
        refusal halfway through a run (Copilot review, PR #709)."""
        assert MAX_OPEN_BODY_BYTES == PLATFORM_MAX_BODY_BYTES

    def test_the_strip_bound_is_the_largest_strip_as_sent(self) -> None:
        envelope = {
            "sheet": "B0001",
            "row_index": 99,
            "png_base64": "",
            "width_px": 20000,
            "height_px": 20000,
            "dpi": 4800.0,
            "crop_origin_mm": [-1.2345678901234567e-300, -1.2345678901234567e-300],
            "sha256": "f" * 64,
        }
        base64_chars = 4 * -(-MAX_STRIP_BYTES // 3)
        assert _as_sent(envelope) + base64_chars <= MAX_STRIP_BODY_BYTES
        assert MAX_STRIP_BODY_BYTES - base64_chars == DEFAULT_MAX_BODY_BYTES

    async def test_the_largest_dictionary_batch_passes_its_bound(self, api: Harness) -> None:
        """Every word at `WORD_MAX` letters, each one outside the Basic
        Multilingual Plane — a surrogate pair of two escapes as
        `tools.lesarten.sync` writes it (Copilot review, PR #709) — and the
        route parses it: generation 2 is not the open one, so the 409 comes
        only after the body was read."""
        word = WIDEST_LETTER * WORD_MAX
        assert len(word) == WORD_MAX
        assert len(json.dumps(WIDEST_LETTER)) == len('"\\ud835\\udd1e"')
        words = [[word, False]] * max_items(LesartFormsIn, "words")
        body = json.dumps({"words": words}).encode()
        assert LesartFormsIn.model_validate_json(body).words[0][0] == word
        assert len(body) <= MAX_FORMS_BODY_BYTES
        # Little to spare beyond the room left for the envelope.
        assert MAX_FORMS_BODY_BYTES - len(body) <= DEFAULT_MAX_BODY_BYTES
        async with client_for(app) as client:
            answer = await client.post(
                "/lesarten/dictionary/generations/2/forms", content=body, headers={**JSON_BODY, **ADMIN}
            )
        assert answer.status_code == 409, answer.text[:200]

    def test_the_largest_laufform_passes_its_bound(self) -> None:
        longest = -1.2345678901234567e-300
        assert len(repr(longest)) == LONGEST_FLOAT_CHARS
        anchors = [[longest, longest]] * max_items(LaufformUpsert, "anchors")
        body = json.dumps({"anchors": anchors, "n_occurrences": 2**63 - 1}).encode()
        assert len(LaufformUpsert.model_validate_json(body).anchors) == 4096
        assert len(body) <= MAX_LAUFFORM_BODY_BYTES

    def test_the_largest_bodies_of_the_default_routes_fit_under_it(self) -> None:
        """The two default routes whose schema caps a list: every element at its
        cap and every number at its longest still fits, as `json.dumps` writes it."""
        tiny = 1.2345678901234567e-300  # inside every range below, and as long as a float gets without a sign
        flecken = {"flecken": [{"x_mm": tiny, "y_mm": tiny, "r_mm": tiny, "quelle": "auto"}] * FLECKEN_MAX}
        assert len(EigenhandFleckenIn.model_validate(flecken).flecken) == FLECKEN_MAX
        assert _as_sent(flecken) <= DEFAULT_MAX_BODY_BYTES

        point = [-tiny, -tiny]
        connector_cap = max_items(GlyphPairIn.model_fields["geometry"].annotation, "connector")
        pair = {
            "geometry": {"offset": point, "connector": [point] * connector_cap},
            "provenance": "harvested",
            "specimen_id": "abb20-paar-17",
            "approved": False,
            "variant": 0,
        }
        assert len(GlyphPairIn.model_validate(pair).geometry.connector) == connector_cap
        assert _as_sent(pair) <= DEFAULT_MAX_BODY_BYTES

        assert csp.MAX_BODY_BYTES == DEFAULT_MAX_BODY_BYTES
