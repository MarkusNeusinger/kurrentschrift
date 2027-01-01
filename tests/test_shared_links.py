"""The share counter (`api/shared_links.py`), its preview-image route (`api/routers/og.py`) and the table they write.

What is under test: who counts as having shared a link, that nothing but a closed set of names reaches the table,
that only production counts, that verified and source come from the edge alone, that a 304 counts and a 404 or a
HEAD probe does not, that a counting failure never changes the image — and that the page keys stay one list across
the route, the model's CHECK, the migration, the machine-read route names and `app/src/routes/paths.ts`.

Ported from anyplot's `tests/unit/api/test_shared_links.py` (the platform and write-bound cases verbatim), with one
page key instead of anyplot's spec/library ids and with `source` in the key.
"""

from __future__ import annotations

import ast
import asyncio
import hashlib
import re
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import Any, get_args
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from sqlalchemy import select
from sqlalchemy.exc import ProgrammingError
from starlette.requests import Request

from api import shared_links
from api.analytics import detect_ai_agent
from api.machine_reads import OG_ROUTES, Route, route_of
from api.routers import og
from api.shared_links import (
    HEAD_SCOPE_KEY,
    OG_PAGES,
    OTHER,
    SHARE_PLATFORMS,
    SHARE_TOKENS,
    SharedLinksResponse,
    detail_numbers,
    fetch_facts,
    public_numbers,
    record_share,
    share_platform,
)
from core.config import settings
from core.database import LinkShare, LinkShareRepository
from core.database.models import SHARE_PAGES, SHARE_SOURCES
from tests.api_harness import Harness
from tests.test_app_crawler_path import is_bot


ROOT = Path(__file__).resolve().parent.parent
TODAY = date(2026, 12, 19)
ORIGIN_SECRET = "b" * 64
EDGE = {"X-Origin-Secret": ORIGIN_SECRET}
"""What the edge's Transform Rule stamps on every request to the API host: the proof a read is `live`."""
SLACK = "Slackbot-LinkExpanding 1.0 (+https://api.slack.com/robots)"
BROWSER = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0 Safari/537.36"
RUN_APP = "kurrentschrift-api-661695800706.europe-west4.run.app"

IMAGE_ONLY_TOKENS = frozenset({"slack-imgproxy", "github-camo"})
"""Share tokens that only ever fetch the image, never the page: Slack's image proxy (the page itself is read by
Slackbot-LinkExpanding) and GitHub's camo proxy (an image embedded in Markdown). They need no prerendered page, so
they are exempt from the `$is_bot` check."""


@pytest.fixture(autouse=True)
def _origin_secret(monkeypatch):
    monkeypatch.setattr(settings, "origin_secret", ORIGIN_SECRET)


def _request(
    user_agent: str,
    headers: dict[str, str] | None = None,
    *,
    host: str = "api.kurrentschrift.ink",
    path: str = "/og/home.png",
    head_probe: bool = False,
) -> Request:
    """A fetch of a preview image; through the edge unless `headers` leaves out `EDGE`."""
    raw = [(b"host", host.encode()), (b"user-agent", user_agent.encode())]
    raw += [(k.lower().encode(), v.encode("latin-1")) for k, v in (headers if headers is not None else EDGE).items()]
    scope = {
        "type": "http",
        "method": "GET",
        "path": path,
        "raw_path": path.encode(),
        "query_string": b"",
        "headers": raw,
        "scheme": "https",
        "server": (host, 443),
    }
    if head_probe:
        scope[HEAD_SCOPE_KEY] = True
    return Request(scope)


async def _settle() -> None:
    for write in list(shared_links._WRITES):
        await write
    await asyncio.sleep(0)  # the done callbacks that take the writes off the set


@pytest.fixture
def counted() -> Iterator[AsyncMock]:
    """The background write, replaced: what it was called with is what would be counted."""
    with patch.object(shared_links, "_count", new_callable=AsyncMock) as write:
        yield write


class TestSharePlatform:
    """The platform is one name of a closed set, read from the user agent."""

    @pytest.mark.parametrize(
        ("user_agent", "platform"),
        [
            ("Twitterbot/1.0", "twitter"),
            ("facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)", "facebook"),
            ("LinkedInBot/1.0 (compatible; Mozilla/5.0; Apache-HttpClient +http://www.linkedin.com)", "linkedin"),
            ("Pinterestbot/1.0", "pinterest"),
            ("redditbot/1.0", "reddit"),
            ("Tumblr/14.0.835.186", "tumblr"),
            ("http.rb/5.1.1 (Mastodon/4.2.0; +https://mastodon.social/)", "mastodon"),
            (SLACK, "slack"),
            # The image itself comes through Slack's image proxy, which carries no "slackbot".
            ("Slack-ImgProxy (+https://api.slack.com/robots)", "slack"),
            ("Mozilla/5.0 (compatible; Discordbot/2.0; +https://discordapp.com)", "discord"),
            # Telegram's own user agent names Twitter: it must not be counted there.
            ("TelegramBot (like TwitterBot)", "telegram"),
            ("Viber/16.0", "viber"),
            (
                "Mozilla/5.0 (Windows NT 6.1; WOW64) SkypeUriPreview Preview/0.5 skype-url-preview@microsoft.com",
                "teams",
            ),
            ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) Microsoft Teams", "teams"),
            ("Snap URL Preview Service; bot; snapchat; https://developers.snap.com/robots", "snapchat"),
            ("github-camo (f7b8fdd5)", "github"),
            ("Mozilla/5.0 (compatible; Embedly/0.2; +http://support.embed.ly/)", "embedly"),
            ("Quora Link Preview/1.0", "quora"),
            ("TWITTERBOT/1.0", "twitter"),
            # Apple's Messages borrows both names at once: neither Facebook nor Twitter.
            (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_1) AppleWebKit/601.2.4 (KHTML, like Gecko) "
                "Version/9.0.1 Safari/601.2.4 facebookexternalhit/1.1 Facebot Twitterbot/1.0",
                "imessage",
            ),
        ],
    )
    def test_names_a_preview_platform(self, user_agent: str, platform: str) -> None:
        assert share_platform(user_agent) == platform

    @pytest.mark.parametrize(
        ("user_agent", "platform"),
        [
            # The real app sends its full version; Signal and others borrow the bare name.
            ("WhatsApp/2.23.18.78 i", "whatsapp"),
            ("WhatsApp/2.21.22.23 A", "whatsapp"),
            ("WhatsApp/2.2587.9 W", "whatsapp"),
            ("WhatsApp", "whatsapp-lite"),
            ("WhatsApp/2", "whatsapp-lite"),
            ("whatsapp/2.23", "whatsapp-lite"),
            # WhatsApp is asked first, whatever else the string carries.
            ("WhatsApp/2.23.18.78 i Twitterbot", "whatsapp"),
        ],
    )
    def test_tells_whatsapp_from_the_apps_that_borrow_its_name(self, user_agent: str, platform: str) -> None:
        assert share_platform(user_agent) == platform

    @pytest.mark.parametrize(
        "user_agent",
        [
            BROWSER,
            "",
            "curl/8.5.0",
            "python-requests/2.32",
            # A search engine is no preview platform; the counter never sees one (`detect_ai_agent` takes it first).
            "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
            "Bluesky Cardyb/1.1; +mailto:support@bsky.app",
            # Snapchat's in-app browser: a person who opened the image, not Snap's preview fetcher.
            "Mozilla/5.0 (iPhone; CPU iPhone OS 13_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
            "Version/13.0.3 Mobile/15E148 Snapchat/10.72.0.2 (like Safari/604.1)",
            "NetworkingExtension/8621.1.15.11.7 Network/5569.42.2 iOS/26.1",
        ],
    )
    def test_everything_else_is_other(self, user_agent: str) -> None:
        assert share_platform(user_agent) == OTHER

    def test_no_user_agent_text_can_become_a_platform(self) -> None:
        names = {*SHARE_PLATFORMS, OTHER}
        for user_agent in ("'; DROP TABLE link_shares; --", "x" * 5000, "slackbot\nplatform=evil", "ＷhatsApp"):
            assert share_platform(user_agent) in names

    @pytest.mark.parametrize(("token", "platform"), shared_links.SHARE_TOKENS)
    def test_no_share_token_is_taken_by_the_ai_agent_table_first(self, token: str, platform: str) -> None:
        """`record_share` asks `detect_ai_agent` before `share_platform`: a token it claims is a dead row (anyplot's
        `showyoubot` was one — its `youbot` is You.com's crawler)."""
        assert detect_ai_agent(token) is None, f"{token!r} is read as an AI agent, so {platform} never counts"
        assert share_platform(token) == platform

    def test_every_platform_name_fits_the_column(self) -> None:
        assert {"whatsapp", "whatsapp-lite", "slack", "teams", "github", "imessage"} <= SHARE_PLATFORMS
        for name in (*SHARE_PLATFORMS, OTHER):
            assert 0 < len(name) <= 32
            assert name == name.lower()


class TestVerifiedAndSource:
    """Both from the edge: the verdict header counts only on a `live` fetch, `live` only with the edge's secret."""

    @pytest.mark.parametrize(
        ("headers", "host", "expected"),
        [
            ({**EDGE, "X-Verified-Bot-Category": "Page Preview"}, "api.kurrentschrift.ink", (True, "live")),
            # The Free-plan rule pair's static value, and a string Cloudflare added later: both a verdict.
            ({**EDGE, "X-Verified-Bot-Category": "verified"}, "api.kurrentschrift.ink", (True, "live")),
            ({**EDGE, "X-Verified-Bot-Category": "Something New"}, "api.kurrentschrift.ink", (True, "live")),
            (EDGE, "api.kurrentschrift.ink", (False, "live")),
            ({**EDGE, "X-Verified-Bot-Category": " "}, "api.kurrentschrift.ink", (False, "live")),
            # nginx's hop copy is believed on `/seo-proxy/*` beside the proof only; an image is no hop.
            ({**EDGE, "X-Prerender-Bot-Category": "Page Preview"}, "api.kurrentschrift.ink", (False, "live")),
            # Past the edge — the domain mapping without its secret, or the raw origin — the header is the caller's.
            ({"X-Verified-Bot-Category": "Page Preview"}, "api.kurrentschrift.ink", (False, "synthetic")),
            ({**EDGE, "X-Verified-Bot-Category": "Page Preview"}, RUN_APP, (False, "synthetic")),
        ],
        ids=["verified", "free-plan", "unlisted", "no-verdict", "blank", "hop-copy", "no-edge-secret", "raw-origin"],
    )
    def test_from_the_edge_only(self, headers: dict[str, str], host: str, expected: tuple[bool, str]) -> None:
        assert fetch_facts(_request(SLACK, headers, host=host)) == expected

    def test_without_an_origin_secret_on_the_service_nothing_is_live(self, monkeypatch) -> None:
        monkeypatch.setattr(settings, "origin_secret", None)
        assert fetch_facts(_request(SLACK, {**EDGE, "X-Verified-Bot-Category": "Page Preview"})) == (False, "synthetic")


class TestRecordShare:
    """Who is counted, and that only production counts."""

    async def test_counts_a_preview_platform_in_production(self, counted: AsyncMock, production) -> None:
        with patch.object(shared_links, "datetime") as clock:
            clock.now.return_value.date.return_value = TODAY
            assert record_share(_request(SLACK, {**EDGE, "X-Verified-Bot-Category": "Page Preview"}), page="lesen")
            await _settle()
        counted.assert_awaited_once_with(TODAY, "slack", True, "lesen", "live")

    async def test_counts_an_unknown_client_as_other(self, counted: AsyncMock, production) -> None:
        record_share(_request(BROWSER), page="home")
        await _settle()
        assert counted.await_args.args[1:] == (OTHER, False, "home", "live")

    async def test_a_probe_past_the_edge_is_stored_synthetic(self, counted: AsyncMock, production) -> None:
        record_share(_request(SLACK, {"X-Verified-Bot-Category": "Page Preview"}, host=RUN_APP), page="home")
        await _settle()
        assert counted.await_args.args[1:] == ("slack", False, "home", "synthetic")

    @pytest.mark.parametrize("environment", ["development", "test", "staging"])
    async def test_counts_nothing_outside_production(self, counted: AsyncMock, monkeypatch, environment) -> None:
        """The database is shared: a dev run or the suite must never add to the production counters."""
        monkeypatch.setattr(settings, "environment", environment)
        assert record_share(_request(SLACK), page="home") is False
        await _settle()
        counted.assert_not_called()

    @pytest.mark.parametrize(
        "user_agent",
        [
            "Mozilla/5.0 (compatible; ClaudeBot/1.0)",
            "Mozilla/5.0 (compatible; Googlebot/2.1)",
            "Mozilla/5.0 (compatible; PerplexityBot/1.0)",
            "Mozilla/5.0 (compatible; AhrefsBot/7.0; +http://ahrefs.com/robot/)",
        ],
    )
    async def test_a_crawler_fetch_is_a_machine_read_not_a_share(self, counted, production, user_agent) -> None:
        assert record_share(_request(user_agent), page="home") is False
        await _settle()
        counted.assert_not_called()

    async def test_a_head_probe_counts_nothing(self, counted: AsyncMock, production) -> None:
        assert record_share(_request(SLACK, head_probe=True), page="home") is False
        await _settle()
        counted.assert_not_called()

    async def test_counts_only_the_pages_with_a_preview_image(self, counted: AsyncMock, production) -> None:
        for page in ("impressum", "404", "admin", "/lesen"):
            assert record_share(_request(SLACK), page=page) is False
        await _settle()
        counted.assert_not_called()

    async def test_a_failing_decision_costs_the_count_never_the_caller(self, counted, production, caplog) -> None:
        with patch.object(shared_links, "fetch_facts", side_effect=KeyError("secret-marker")):
            assert record_share(_request(SLACK), page="home") is False
        assert "KeyError" in caplog.text
        assert "secret-marker" not in caplog.text
        counted.assert_not_called()

    async def test_the_writes_hold_at_most_two_database_connections(self, production) -> None:
        """A burst of previews waits its turn: the pool's other connections stay with the API's requests."""
        open_now = 0
        most_open = 0
        written = 0

        class Session:
            async def __aenter__(self) -> MagicMock:
                nonlocal open_now, most_open
                open_now += 1
                most_open = max(most_open, open_now)
                await asyncio.sleep(0)
                return MagicMock()

            async def __aexit__(self, *exc: object) -> None:
                nonlocal open_now
                open_now -= 1

        async def count(**_key: object) -> None:
            nonlocal written
            await asyncio.sleep(0)
            written += 1

        with (
            patch.object(shared_links, "_WRITE_SLOTS", asyncio.Semaphore(shared_links.WRITE_CONNECTIONS)),
            patch.object(shared_links, "get_db_context", side_effect=Session),
            patch.object(shared_links.LinkShareRepository, "count", side_effect=count),
        ):
            for _ in range(12):
                record_share(_request(SLACK), page="home")
            await _settle()

        assert most_open == shared_links.WRITE_CONNECTIONS == 2
        assert written == 12

    async def test_a_flood_is_not_queued_without_end(self, counted: AsyncMock, production) -> None:
        release = asyncio.Event()

        async def wait(*_key: object) -> None:
            await release.wait()

        counted.side_effect = wait
        with patch.object(shared_links, "MAX_PENDING_WRITES", 3):
            for _ in range(8):
                record_share(_request(SLACK), page="home")
            await asyncio.sleep(0)
            assert len(shared_links._WRITES) == 3
            release.set()
            await _settle()
        assert counted.await_count == 3
        assert not shared_links._WRITES

    async def test_a_failed_write_reaches_nobody(self, production) -> None:
        """The image is already out. A missing table is the case that can happen: the migrate job and the code
        deploy are separate steps."""
        missing = ProgrammingError("INSERT", {}, Exception('relation "link_shares" does not exist'))

        class Broken:
            async def __aenter__(self) -> None:
                raise missing

            async def __aexit__(self, *exc: object) -> None:
                return None

        with (
            patch.object(shared_links, "get_db_context", return_value=Broken()),
            patch.object(shared_links.logger, "warning") as warned,
        ):
            record_share(_request(SLACK), page="home")
            await _settle()
        warned.assert_called_once()
        # The exception's class, never its text: the statement and its values stay out of the log.
        assert warned.call_args.args[1] == "ProgrammingError"
        assert not shared_links._WRITES


class TestTheShutdown:
    """The writes in flight are settled before the DB closes, bounded, and nothing new starts after."""

    @pytest.fixture(autouse=True)
    def _reopen(self, monkeypatch):
        # `settle` closes the counter for the process; the fixture puts the flag back after each test.
        monkeypatch.setattr(shared_links, "_closing", False)

    async def test_a_write_in_flight_finishes_before_the_db_closes(self, counted: AsyncMock, production) -> None:
        release = asyncio.Event()
        finished: list[str] = []

        async def slow(*_key: object) -> None:
            await release.wait()
            finished.append("written")

        counted.side_effect = slow
        record_share(_request(SLACK), page="home")
        asyncio.get_running_loop().call_later(0.05, release.set)
        assert await shared_links.settle(timeout=2) == 0
        assert finished == ["written"]
        assert not shared_links._WRITES

    async def test_a_stalled_write_is_cancelled_after_the_timeout(self, counted: AsyncMock, production) -> None:
        async def stalled(*_key: object) -> None:
            await asyncio.Event().wait()

        counted.side_effect = stalled
        record_share(_request(SLACK), page="home")
        record_share(_request(SLACK), page="quiz")
        assert await shared_links.settle(timeout=0.05) == 2
        await asyncio.sleep(0)
        assert not shared_links._WRITES

    async def test_a_cancelled_shutdown_still_cancels_the_writes(self, counted: AsyncMock, production) -> None:
        """The lifespan's cleanup closes the DB even when the settle is cancelled; no write may outlive it."""

        async def stalled(*_key: object) -> None:
            await asyncio.Event().wait()

        counted.side_effect = stalled
        record_share(_request(SLACK), page="home")
        waiting = asyncio.create_task(shared_links.settle(timeout=10))
        await asyncio.sleep(0.05)
        waiting.cancel()
        with pytest.raises(asyncio.CancelledError):
            await waiting
        await asyncio.sleep(0)
        assert not shared_links._WRITES

    async def test_nothing_starts_after_the_settle(self, counted: AsyncMock, production) -> None:
        """A late write would reach `get_db_context()` after `close_db()` and open a new engine."""
        assert await shared_links.settle() == 0
        assert record_share(_request(SLACK), page="home") is False
        await _settle()
        counted.assert_not_called()

    async def test_the_lifespan_settles_before_it_closes_the_db_and_reports_after(self, caplog) -> None:
        import logging

        import api.main as api_main
        from api import machine_reads

        order: list[str] = []

        async def settle() -> int:
            order.append("settle")
            return 3

        def stop_writer() -> bool:
            order.append("stop_writer")
            machine_reads.SHUTDOWN_UNWRITTEN = 5
            return True

        async def close_db() -> None:
            order.append("close_db")

        async def stats_shutdown() -> int:
            order.append("stats_shutdown")
            return 0

        with (
            patch.object(api_main, "is_db_configured", return_value=False),
            patch.object(api_main, "close_db", side_effect=close_db),
            patch.object(shared_links, "settle", side_effect=settle),
            patch.object(api_main.stats_cache, "shutdown", side_effect=stats_shutdown),
            patch.object(machine_reads, "start_writer"),
            patch.object(machine_reads, "stop_writer", side_effect=stop_writer),
            patch.object(machine_reads, "SHUTDOWN_UNWRITTEN", 0),
            caplog.at_level(logging.WARNING, logger="api.main"),
        ):
            manager = api_main.lifespan(api_main.app)
            await manager.__aenter__()
            await manager.__aexit__(None, None, None)
        # The statistics' queries are refused and cancelled before the DB closes: a late shared-links refresh
        # would otherwise open a fresh engine through `get_db_context()`.
        assert order == ["settle", "stats_shutdown", "stop_writer", "close_db"]
        assert "machine read lines not written at shutdown: 5" in caplog.text
        assert "share counts cancelled at shutdown: 3" in caplog.text

    async def test_the_db_closes_even_when_the_stats_shutdown_raises(self) -> None:
        import api.main as api_main
        from api import machine_reads

        with (
            patch.object(api_main, "is_db_configured", return_value=False),
            patch.object(api_main, "close_db", new_callable=AsyncMock) as close_db,
            patch.object(shared_links, "settle", return_value=0),
            patch.object(api_main.stats_cache, "shutdown", side_effect=RuntimeError("stats-failed")),
            patch.object(machine_reads, "start_writer"),
            patch.object(machine_reads, "stop_writer") as stop_writer,
        ):
            manager = api_main.lifespan(api_main.app)
            await manager.__aenter__()
            with pytest.raises(RuntimeError, match="stats-failed"):
                await manager.__aexit__(None, None, None)
        stop_writer.assert_called_once()
        close_db.assert_awaited_once()

    async def test_the_db_closes_even_when_the_settle_raises(self) -> None:
        import api.main as api_main
        from api import machine_reads

        with (
            patch.object(api_main, "is_db_configured", return_value=False),
            patch.object(api_main, "close_db") as close_db,
            patch.object(shared_links, "settle", side_effect=RuntimeError("settle-failed")),
            patch.object(machine_reads, "start_writer"),
            patch.object(machine_reads, "stop_writer") as stop,
        ):
            manager = api_main.lifespan(api_main.app)
            await manager.__aenter__()
            with pytest.raises(RuntimeError, match="settle-failed"):
                await manager.__aexit__(None, None, None)
        stop.assert_called_once()
        close_db.assert_awaited_once()


class TestTheRoute:
    """`GET /og/{page}.png` through the app."""

    @pytest.fixture(autouse=True)
    def _card(self, tmp_path, monkeypatch) -> Iterator[bytes]:
        # Past GZipMiddleware's 1024-byte minimum, so the gzip test fails on PNG exclusion, not on size.
        card = b"\x89PNG\r\n\x1a\nnot-really-a-card" + b"\0" * 2048
        (tmp_path / "og.png").write_bytes(card)
        monkeypatch.setattr(settings, "og_image_path", tmp_path / "og.png")
        og.clear_card()
        yield card
        og.clear_card()

    async def test_every_page_serves_the_card_uncached_and_counts(self, api, counted, production, _card) -> None:
        etag = '"' + hashlib.sha256(_card).hexdigest()[:32] + '"'
        for page in OG_PAGES:
            res = await api.client.request("GET", f"/og/{page}.png", headers={**EDGE, "User-Agent": SLACK})
            assert res.status == 200, page
            assert res.headers["content-type"] == "image/png"
            assert res.headers["cache-control"] == "private, no-store"
            assert res.headers["etag"] == etag
            assert res.body.startswith(b"\x89PNG")
        await _settle()
        assert [call.args[3] for call in counted.await_args_list] == list(OG_PAGES)

    async def test_a_conditional_request_is_a_304_and_counts(self, api: Harness, counted, production) -> None:
        first = await api.client.request("GET", "/og/quiz.png", headers={**EDGE, "User-Agent": SLACK})
        for if_none_match in (first.headers["etag"], f"W/{first.headers['etag']}", '"other", ' + first.headers["etag"]):
            res = await api.client.request(
                "GET", "/og/quiz.png", headers={**EDGE, "User-Agent": SLACK, "If-None-Match": if_none_match}
            )
            assert (res.status, res.body) == (304, b"")
            assert res.headers["cache-control"] == "private, no-store"
        stale = await api.client.request(
            "GET", "/og/quiz.png", headers={**EDGE, "User-Agent": SLACK, "If-None-Match": '"x"'}
        )
        assert stale.status == 200
        await _settle()
        assert counted.await_count == 5

    async def test_the_card_is_never_gzipped_so_its_strong_etag_names_one_byte_sequence(self, api: Harness) -> None:
        """Starlette's GZip default skips image/png; were that to change, the strong ETag would name two different
        byte sequences (Copilot review, PR #717)."""
        plain = await api.client.request("GET", "/og/home.png", headers={**EDGE, "Accept-Encoding": "identity"})
        zipped = await api.client.request("GET", "/og/home.png", headers={**EDGE, "Accept-Encoding": "gzip"})
        assert "content-encoding" not in zipped.headers
        assert zipped.headers["etag"] == plain.headers["etag"]
        assert zipped.body == plain.body

    @pytest.mark.parametrize("path", ["/og/impressum.png", "/og/gibt-es-nicht.png", "/og/home.jpg", "/og/home"])
    async def test_an_unknown_page_is_a_404_and_counts_nothing(self, api: Harness, counted, production, path) -> None:
        res = await api.client.request("GET", path, headers={**EDGE, "User-Agent": SLACK})
        assert res.status == 404
        await _settle()
        counted.assert_not_called()

    async def test_a_missing_card_is_a_404_and_counts_nothing(self, api, counted, production, tmp_path, monkeypatch):
        monkeypatch.setattr(settings, "og_image_path", tmp_path / "gone.png")
        og.clear_card()
        res = await api.client.request("GET", "/og/home.png", headers={**EDGE, "User-Agent": SLACK})
        assert res.status == 404
        await _settle()
        counted.assert_not_called()

    async def test_a_missing_card_is_looked_for_again(self, api, counted, production, tmp_path, monkeypatch) -> None:
        """A miss is not kept for the life of the process: once the file is there, the next request serves it."""
        monkeypatch.setattr(settings, "og_image_path", tmp_path / "late.png")
        og.clear_card()
        headers = {**EDGE, "User-Agent": SLACK}
        assert (await api.client.request("GET", "/og/home.png", headers=headers)).status == 404
        (tmp_path / "late.png").write_bytes(b"\x89PNG late")
        res = await api.client.request("GET", "/og/home.png", headers=headers)
        assert (res.status, res.body) == (200, b"\x89PNG late")

    async def test_a_head_probe_is_answered_and_counts_nothing(self, api: Harness, counted, production) -> None:
        head = await api.client.request("HEAD", "/og/home.png", headers={**EDGE, "User-Agent": SLACK})
        assert (head.status, head.body) == (200, b"")
        await _settle()
        counted.assert_not_called()

    async def test_the_daily_monitor_probe_sees_an_image_and_counts_nothing(self, api: Harness, counted, production):
        """`bot-serving-check.yml` probes the live card as a HEAD with a plain browser UA: it must read 200
        `image/png` from the headers alone and leave no share behind."""
        head = await api.client.request("HEAD", "/og/home.png", headers={**EDGE, "User-Agent": BROWSER})
        assert head.status == 200
        assert head.headers.get("content-type", "").startswith("image/png")
        await _settle()
        counted.assert_not_called()

    async def test_a_counting_failure_never_changes_the_image(self, api: Harness, production, _card) -> None:
        with patch.object(shared_links, "share_platform", side_effect=RuntimeError("boom")):
            res = await api.client.request("GET", "/og/home.png", headers={**EDGE, "User-Agent": SLACK})
        assert (res.status, res.body) == (200, _card)

    async def test_the_fetch_writes_its_machine_read_line_as_og(self, api: Harness, counted, machine_lines, production):
        """A verified preview bot writes the line (surface `og`, route = the page key) and is counted as a share;
        a messenger without a verdict carries none of the three signs and writes no line."""
        verdict = {**EDGE, "User-Agent": SLACK, "X-Verified-Bot-Category": "Page Preview"}
        await api.client.request("GET", "/og/vergleichen.png", headers=verdict)
        await api.client.request("GET", "/og/home.png", headers={**EDGE, "User-Agent": "WhatsApp/2.23.18.78 i"})
        [line] = machine_lines.lines
        assert (line["surface"], line["route"], line["status"]) == ("og", "vergleichen", 200)
        await _settle()
        assert [call.args[1] for call in counted.await_args_list] == ["slack", "whatsapp"]

    def test_the_real_card_is_the_sites_og_png(self) -> None:
        """The default path names the file `tools/ogcard` builds, and the image ships it (api/Dockerfile)."""
        assert type(settings).model_fields["og_image_path"].default == ROOT / "app" / "public" / "og.png"
        assert (ROOT / "app" / "public" / "og.png").read_bytes().startswith(b"\x89PNG")
        dockerfile = (ROOT / "api" / "Dockerfile").read_text(encoding="utf-8")
        assert "COPY --chown=appuser:appuser app/public/og.png ./app/public/og.png" in dockerfile


class TestTheTable:
    async def test_the_counter_adds_to_one_row_per_key(self, api: Harness) -> None:
        async with api.session_maker() as session:
            repository = LinkShareRepository(session)
            for _ in range(3):
                await repository.count(day=TODAY, platform="slack", verified=True, page="home", source="live")
            await repository.count(day=TODAY, platform="slack", verified=False, page="home", source="live")
            await repository.count(day=TODAY, platform="slack", verified=True, page="home", source="synthetic")
            await session.commit()
            rows = (await session.execute(select(LinkShare).order_by(LinkShare.source, LinkShare.verified))).scalars()
            assert [(row.verified, row.source, row.fetches) for row in rows] == [
                (False, "live", 1),
                (True, "live", 3),
                (True, "synthetic", 1),
            ]

    def test_the_model_has_no_id_and_a_five_column_key(self) -> None:
        columns = LinkShare.__table__.columns
        assert [column.name for column in columns if column.primary_key] == [
            "day",
            "platform",
            "verified",
            "page",
            "source",
        ]
        assert {column.name for column in columns} == {"day", "platform", "verified", "page", "source", "fetches"}


def _migrated_list(constraint: str, name: str) -> tuple[str, ...]:
    """The list `name` of the newest revision that sets the CHECK `constraint`: what the database accepts.

    An applied revision is never edited, so a new page comes with a new revision that sets the CHECK again and spells
    its own list. `alembic check` cannot stand in for this: as configured here it does not compare CHECK constraints,
    and a page the CHECK does not know fails in production, at the counter's first insert.

    The list is read from the source, not from the loaded module: one taken over from `core` would follow the model
    and compare it with itself."""
    sets_it = re.compile(rf'(?:\bname=|\bcreate_check_constraint\(\s*)"{constraint}"')
    versions = (ROOT / "alembic" / "versions").glob("[0-9]*.py")
    sources = {path.name: path.read_text(encoding="utf-8") for path in versions}
    newest = max(revision for revision, source in sources.items() if sets_it.search(source))
    constants = {
        ast.unparse(node.targets[0]): node.value
        for node in ast.parse(sources[newest]).body
        if isinstance(node, ast.Assign)
    }
    spelled = constants.get(name)
    assert isinstance(spelled, ast.Tuple) and all(isinstance(item, ast.Constant) for item in spelled.elts), (
        f'{newest} sets {constraint}: spell its list out as `{name} = ("…", …)`, as 0033 does'
    )
    return ast.literal_eval(spelled)


def _paths_ts_routes() -> dict[str, str]:
    """The top-level public routes of `app/src/routes/paths.ts` (two-space indent: not the admin's nested maps)."""
    text = (ROOT / "app" / "src" / "routes" / "paths.ts").read_text(encoding="utf-8")
    return dict(re.findall(r"^  (\w+): '(/[^']*)',", text, flags=re.MULTILINE))


class TestOneListOfPages:
    """The page keys of the route, the table's CHECK, the migration and the machine-read lines are one list, and
    each names a route of the app."""

    def test_route_model_migration_and_machine_reads_agree(self) -> None:
        assert tuple(OG_PAGES) == SHARE_PAGES == _migrated_list("ck_link_shares_page", "PAGES")
        assert SHARE_SOURCES == _migrated_list("ck_link_shares_source", "SOURCES")
        assert set(SHARE_PAGES) <= set(get_args(Route))
        assert OG_ROUTES == {page: page for page in SHARE_PAGES}
        for page in SHARE_PAGES:
            assert route_of(f"/og/{page}.png")[:2] == ("og", page)

    def test_the_check_constraints_spell_the_lists(self) -> None:
        checks = {
            constraint.name: str(constraint.sqltext)
            for constraint in LinkShare.__table__.constraints
            if constraint.name and constraint.name.startswith("ck_")
        }
        assert checks == {
            "ck_link_shares_page": "page IN (" + ", ".join(f"'{page}'" for page in SHARE_PAGES) + ")",
            "ck_link_shares_source": "source IN ('live', 'synthetic')",
        }

    def test_every_key_names_a_route_of_paths_ts(self) -> None:
        routes = set(_paths_ts_routes().values())
        assert routes, "paths.ts parsed to nothing — has its shape changed?"
        for page, route in OG_PAGES.items():
            assert route in routes, f"/og/{page}.png previews {route}, which paths.ts does not have"

    def test_every_public_page_of_paths_ts_has_a_key(self) -> None:
        """Both directions: a new public page in paths.ts needs a preview key (or a reason to have none)."""
        without_preview = {"/impressum"}
        missing = set(_paths_ts_routes().values()) - set(OG_PAGES.values()) - without_preview
        assert not missing, f"public routes without a /og key: {sorted(missing)}"

    def test_the_prerender_twin_is_the_same_table(self) -> None:
        """`OG_PAGES` in `app/src/lib/seo/prerender.ts` picks each prerendered page's `og:image` key: same keys,
        same routes, same order — a key the app links but the API does not serve would preview a 404."""
        text = (ROOT / "app" / "src" / "lib" / "seo" / "prerender.ts").read_text(encoding="utf-8")
        block = re.search(r"^export const OG_PAGES = \{\n(.*?)^\} as const;", text, flags=re.MULTILINE | re.DOTALL)
        assert block, "OG_PAGES not found in prerender.ts — has its shape changed?"
        assert re.findall(r"^  (\w+): '(/[^']*)',$", block.group(1), flags=re.MULTILINE) == list(OG_PAGES.items())

    @pytest.mark.parametrize(
        "token", [token for token, _ in SHARE_TOKENS if token not in IMAGE_ONLY_TOKENS] + ["whatsapp"]
    )
    def test_every_page_reading_share_platform_gets_the_prerendered_page(self, token: str) -> None:
        """A share platform outside nginx's `$is_bot` reads the SPA shell, whose `og:image` is always `home` — every
        share of a deeper page would be counted as a share of the landing page. The map is anyplot's verbatim, so a
        failure here is fixed in both repos, never here alone."""
        assert is_bot(f"Mozilla/5.0 (compatible; {token}/1.0)") == "1", f"{token!r} is not in $is_bot"

    def test_imessage_gets_the_prerendered_page(self) -> None:
        assert is_bot("Mozilla/5.0 (Macintosh) facebookexternalhit/1.1 Facebot Twitterbot/1.0") == "1"

    def test_image_only_tokens_are_share_tokens(self) -> None:
        """The exemption list names real rows, so a renamed token cannot slip out of the check above."""
        assert IMAGE_ONLY_TOKENS <= {token for token, _ in SHARE_TOKENS}

    def test_the_spa_shell_previews_home_on_the_api_host(self) -> None:
        """`app/index.html` is what a preview fetcher outside `$is_bot` reads: home's counted card, never the apex."""
        html = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
        images = re.findall(r'<meta (?:property="og:image"|name="twitter:image") content="([^"]*)"', html)
        assert images == ["https://api.kurrentschrift.ink/og/home.png"] * 2


class TestTheNumbers:
    """The read half: the public numbers and the owner's split from the window's counters (pure, no database).

    The binding rule from the review of PR 4a: an unverified fetch is shown apart and never in the main number, and
    `other` and `synthetic` never reach the public answer."""

    def test_an_unverified_fetch_never_reaches_the_main_number(self) -> None:
        rows = [(TODAY, "whatsapp", False, "home", "live", 7), (TODAY, "slack", True, "home", "live", 1)]
        numbers = public_numbers(rows, today=TODAY)
        assert (numbers.verified, numbers.unverified) == (1, 7)
        assert sum(day.verified for day in numbers.days) == 1

    def test_a_forged_fetch_moves_only_the_side_line(self) -> None:
        """A forged messenger fetch is always unverified (the edge's verdict cannot be brought along): 10,000 of
        them — on a page and a platform of their own, and on ones a verified fetch already named — change no public
        number but the unverified ones: no main number, no entry, no order."""
        honest = [(TODAY, "slack", True, "lesen", "live", 2), (TODAY, "linkedin", True, "home", "live", 1)]
        forged = [
            *honest,
            (TODAY, "whatsapp-lite", False, "quiz", "live", 5_000),
            (TODAY, "linkedin", False, "home", "live", 5_000),
        ]
        before, after = public_numbers(honest, today=TODAY), public_numbers(forged, today=TODAY)
        assert after.unverified == 10_000

        def without_side_line(numbers: SharedLinksResponse) -> dict[str, Any]:
            body = numbers.model_dump(exclude={"generated_at", "unverified"})
            for entry in (*body["days"], *body["platforms"], *body["pages"]):
                entry.pop("unverified")
            return body

        assert without_side_line(after) == without_side_line(before)
        assert [page.page for page in after.pages] == ["lesen", "home"]
        assert [platform.platform for platform in after.platforms] == ["slack", "linkedin"]

    def test_an_entry_with_unverified_shares_only_is_not_listed(self) -> None:
        numbers = public_numbers([(TODAY, "whatsapp", False, "tafel", "live", 3)], today=TODAY)
        assert (numbers.verified, numbers.unverified, numbers.platforms, numbers.pages) == (0, 3, [], [])

    def test_other_and_synthetic_stay_out_of_the_public_numbers(self) -> None:
        rows = [(TODAY, OTHER, True, "home", "live", 4), (TODAY, "slack", True, "home", "synthetic", 5)]
        numbers = public_numbers(rows, today=TODAY)
        assert (numbers.verified, numbers.unverified, numbers.platforms, numbers.pages) == (0, 0, [], [])

    def test_the_window_is_28_utc_days_ending_today(self) -> None:
        rows = [
            (date(2026, 11, 22), "slack", True, "home", "live", 9),
            (date(2026, 11, 23), "slack", True, "home", "live", 1),
        ]
        numbers = public_numbers(rows, today=TODAY)
        assert numbers.days[0].date == "2026-11-22" and len(numbers.days) == 28
        assert numbers.verified == 10
        numbers = public_numbers(rows, today=date(2026, 12, 20))
        assert numbers.days[0].date == "2026-11-23" and numbers.verified == 1

    def test_a_page_is_named_by_its_key_and_route(self) -> None:
        numbers = public_numbers([(TODAY, "slack", True, "vergleichen", "live", 2)], today=TODAY)
        assert [(page.page, page.route) for page in numbers.pages] == [("vergleichen", "/lesen/vergleichen")]

    def test_the_owner_split_keeps_everything_apart(self) -> None:
        rows = [
            (TODAY, "slack", True, "home", "live", 3),
            (TODAY, "whatsapp", False, "home", "live", 2),
            (TODAY, OTHER, True, "lesen", "live", 4),
            (TODAY, OTHER, False, "lesen", "live", 1),
            (TODAY, "slack", True, "quiz", "synthetic", 5),
            (date(2026, 12, 12), "slack", True, "home", "live", 100),
        ]
        detail = detail_numbers(rows, today=TODAY, days=7)
        assert (detail.verified, detail.unverified, detail.other, detail.other_verified, detail.synthetic) == (
            3,
            2,
            5,
            4,
            5,
        )
        assert [(row.page, row.platform, row.source, row.verified, row.unverified) for row in detail.rows] == [
            ("lesen", OTHER, "live", 4, 1),
            ("quiz", "slack", "synthetic", 5, 0),
            ("home", "slack", "live", 3, 0),
            ("home", "whatsapp", "live", 0, 2),
        ]

    def test_the_owner_split_has_two_windows(self) -> None:
        with pytest.raises(ValueError):
            detail_numbers([], today=TODAY, days=30)

    async def test_the_repository_reads_the_window_with_both_ends(self, api: Harness) -> None:
        async with api.session_maker() as session:
            repository = LinkShareRepository(session)
            for day in (date(2026, 11, 21), date(2026, 11, 22), TODAY, date(2026, 12, 20)):
                await repository.count(day=day, platform="slack", verified=True, page="home", source="live")
            await session.commit()
            rows = await repository.window(date(2026, 11, 22), TODAY)
        assert rows == [
            (date(2026, 11, 22), "slack", True, "home", "live", 1),
            (TODAY, "slack", True, "home", "live", 1),
        ]
