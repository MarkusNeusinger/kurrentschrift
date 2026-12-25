"""The machine-read line (`api/machine_reads.py`, `api/verdict.py`): when it is written, what it holds, and what it
never holds.

Ported from anyplot's `tests/unit/api/test_machine_reads.py` without its MCP half, with this site's routes, and
with the hop proof anyplot does not have: on `/seo-proxy/*` the API believes nginx's `X-Prerender-*` copies only
beside an `X-Prerender-Proof` that matches `SEO_HOP_SECRET` (docs/proposals/statistik-seite.md §3 part 5).
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from starlette.requests import Request

from api import machine_reads, shared_links, verdict
from api.machine_reads import AUDIENCE_SQL, CATEGORY_VALUES, MachineRead, classify, record, route_of
from api.verdict import FALLBACK_VERDICT, VERIFIED_CATEGORIES, hop_proven, source_of, verified_category
from core.config import settings
from tests.api_harness import Harness
from tests.test_api_public_surface import PUBLIC, _get_routes


ROOT = Path(__file__).resolve().parent.parent
HOP_SECRET = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
ORIGIN_SECRET = "a" * 64
EDGE = {"X-Origin-Secret": ORIGIN_SECRET}
"""What the edge's Transform Rule (and the apex Worker) stamps on every request to the API host."""
CLAUDE_USER = (
    "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-User/1.0; +Claude-User@anthropic.com)"
)
GOOGLEBOT = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
BROWSER = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0 Safari/537.36"
RUN_APP = "kurrentschrift-api-661695800706.europe-west4.run.app"


@pytest.fixture(autouse=True)
def _hop_secret(monkeypatch):
    """The secret the hop proof is checked against; individual tests unset it."""
    monkeypatch.setattr(settings, "seo_hop_secret", HOP_SECRET)


def _hop(**extra: str) -> dict[str, str]:
    """The headers nginx's @seo_proxy sends for a live, verified Googlebot read."""
    return {
        "User-Agent": GOOGLEBOT,
        "X-Prerender-Proof": HOP_SECRET,
        "X-Prerender-Source": "live",
        "X-Prerender-Bot-Category": "Search Engine Crawler",
        "X-Forwarded-Host": "kurrentschrift.ink",
        **extra,
    }


def _request(
    path: str,
    headers: dict[str, str] | None = None,
    *,
    host: str = "api.kurrentschrift.ink",
    method: str = "GET",
    query: str = "",
) -> Request:
    raw = [(b"host", host.encode())] + [(k.lower().encode(), v.encode("latin-1")) for k, v in (headers or {}).items()]
    return Request(
        {
            "type": "http",
            "method": method,
            "path": path,
            "raw_path": path.encode(),
            "query_string": query.encode(),
            "headers": raw,
            "scheme": "https",
            "server": (host, 443),
        }
    )


def _line(path: str, headers: dict[str, str] | None = None, status: int = 200, **kwargs: Any) -> dict[str, Any] | None:
    line = classify(_request(path, headers, **kwargs), status)
    return None if line is None else line.model_dump(mode="json", by_alias=True, exclude_none=True)


class TestRouteTable:
    """A closed route name per path, never the path."""

    @pytest.mark.parametrize(
        ("path", "surface", "route"),
        [
            ("/seo-proxy/", "page", "home"),
            ("/seo-proxy", "page", "home"),
            ("/seo-proxy/schriftkunde", "page", "schriftkunde"),
            ("/seo-proxy/schriftkunde/", "page", "schriftkunde"),
            ("/seo-proxy/lesen", "page", "lesen"),
            ("/seo-proxy/lesen/vergleichen", "page", "vergleichen"),
            ("/seo-proxy/quiz", "page", "quiz"),
            ("/seo-proxy/tafel", "page", "tafel"),
            ("/seo-proxy/schreiben", "page", "schreiben"),
            ("/seo-proxy/schreiben/uebungsblatt", "page", "uebungsblatt"),
            ("/seo-proxy/federprobe", "page", "federprobe"),
            ("/seo-proxy/impressum", "page", "impressum"),
            ("/seo-proxy/statistik", "page", "statistik"),
            ("/seo-proxy/admin", "page", "other"),
            ("/seo-proxy/lesen/vergleichen/x", "page", "other"),
            ("/robots.txt", "machine_file", "robots"),
            ("/llms.txt", "machine_file", "llms"),
            ("/styles", "api", "styles"),
            ("/styles/kurrent", "api", "style_detail"),
            ("/sources", "api", "sources"),
            ("/sources/v0-loth-1866", "api", "source_detail"),
            ("/sources/v0-loth-1866/chart", "api", "chart"),
            ("/sources/v0-loth-1866/bboxes/status", "api", "bbox_status"),
            ("/sources/v0-loth-1866/bboxes/e/crop", "asset", "crop"),
            ("/sources/v0-loth-1866/templates", "api", "templates"),
            ("/sources/v0-loth-1866/word-samples", "api", "word_samples"),
            ("/sources/v0-loth-1866/word-samples/7/crop", "api", "word_sample_crop"),
            ("/sources/v0-loth-1866/write/glyphs", "api", "write_glyphs"),
            ("/sources/v0-loth-1866/write/glyphs/longs", "asset", "glyph"),
            ("/sources/v0-loth-1866/write/glyphs/e.svg", "asset", "glyph_svg"),
            ("/sources/v0-loth-1866/write/word", "asset", "word"),
            ("/sources/v0-loth-1866/write/word.svg", "asset", "word_svg"),
            ("/sources/v0-loth-1866/write/word/lesen", "asset", "word"),
            ("/sources/v0-loth-1866/write/word/lesen.svg", "asset", "word_svg"),
            ("/sources/v0-loth-1866/write/word/z.B..svg", "asset", "word_svg"),
            ("/quiz-words", "api", "quiz_words"),
            ("/lesarten", "api", "lesarten"),
            ("/lesarten/dictionary", "api", "lesarten_dictionary"),
            ("/openapi.json", "api", "openapi"),
            ("/docs", "api", "docs"),
            ("/og/home.png", "og", "home"),
            ("/og/vergleichen.png", "og", "vergleichen"),
            ("/og/statistik.png", "og", "statistik"),
            ("/og/impressum.png", "og", "other"),
            ("/og/gibt-es-nicht.png", "og", "other"),
            ("/og/home", "other", "other"),
            ("/og/lesen/vergleichen.png", "other", "other"),
            ("/", "other", "other"),
            ("/health", "other", "other"),
            ("/hands", "other", "other"),
            ("/sources/v0-loth-1866/templates/e", "other", "other"),
            ("/wp-login.php", "other", "other"),
        ],
    )
    def test_names_the_route(self, path: str, surface: str, route: str) -> None:
        assert route_of(path)[:2] == (surface, route)

    # The API's own plumbing: a reader of the site never needs a name for it.
    UNNAMED = {"/", "/health", "/health/ready"}

    def test_every_public_get_route_has_a_name(self) -> None:
        """Every route `tests/test_api_public_surface.py` lists as PUBLIC, or its reads land as `other`."""
        # Real samples, so `{route:path}` expands to a page this site has (a made-up one would be `other`).
        samples = {
            "source_id": "v0-loth-1866",
            "glyph_key": "e",
            "style_id": "kurrent",
            "text": "lesen",
            "sample_id": "7",
            "route": "schriftkunde",
            "page": "lesen",
        }
        # `_get_routes` flattens the included routers that recent FastAPI keeps as lazy wrappers in `app.routes`;
        # a plain walk over `app.routes` would skip them and check almost nothing.
        checked = sorted(_get_routes() & PUBLIC - self.UNNAMED)
        assert checked == sorted(PUBLIC - self.UNNAMED), "a PUBLIC route is missing from the app's GET routes"
        unnamed = []
        for template in checked:
            path = re.sub(r"\{(\w+)(:path)?\}", lambda m: samples.get(m.group(1), "x"), template)
            if route_of(path)[1] == "other":
                unnamed.append(template)
        assert not unnamed, f"public GET routes without a machine-read route name: {unnamed}"

    def test_every_prerendered_page_has_a_name(self) -> None:
        pages = sorted(
            p.relative_to(ROOT / "app" / "prerender").with_suffix("").as_posix()
            for p in (ROOT / "app" / "prerender").rglob("*.html")
        )
        for page in pages:
            if page == "404":
                continue
            route = "" if page == "index" else page
            assert route_of(f"/seo-proxy/{route}")[1] != "other", page


class TestWhenALineIsWritten:
    def test_a_browser_writes_nothing(self) -> None:
        assert _line("/styles", {"User-Agent": BROWSER}) is None
        assert _line("/sources/v0-loth-1866/write/word.svg", {"User-Agent": BROWSER}, query="text=lesen") is None

    def test_a_crawler_without_a_verdict_is_written_unverified(self) -> None:
        line = _line("/styles", {"User-Agent": CLAUDE_USER})
        assert line is not None
        assert (line["assistant"], line["kind"]) == ("claude", "user_directed")
        assert "verified_category" not in line

    def test_the_edge_verdict_counts_on_any_path(self) -> None:
        line = _line("/styles", {"User-Agent": "SomeVerifiedBot/1.0", "X-Verified-Bot-Category": "AI Crawler"})
        assert line is not None
        assert (line["assistant"], line["kind"], line["verified_category"]) == ("other", "unknown", "AI Crawler")

    def test_the_free_plan_fallback_is_a_verdict_too(self) -> None:
        """The rule pair sets the static `verified`: no category, but verified."""
        line = _line("/styles", {"User-Agent": GOOGLEBOT, "X-Verified-Bot-Category": "Verified"})
        assert line is not None
        assert line["verified_category"] == FALLBACK_VERDICT == "verified"

    def test_an_unknown_category_is_other_and_an_empty_one_is_absent(self) -> None:
        line = _line("/styles", {"User-Agent": GOOGLEBOT, "X-Verified-Bot-Category": "Brand New Thing"})
        assert line is not None
        assert line["verified_category"] == "other"
        assert _line("/styles", {"User-Agent": BROWSER, "X-Verified-Bot-Category": ""}) is None

    def test_nginxs_unknown_stays_unknown_and_cloudflares_other_stays_its_own(self) -> None:
        """nginx forwards a string outside the list as `other` on the hop; it must not become Cloudflare's
        `Other` here, or one crawler would read `other` on nginx's lines and `Other` on the API's page lines."""
        line = _line("/seo-proxy/impressum", _hop(**{"X-Prerender-Bot-Category": "other"}))
        assert line is not None
        assert line["verified_category"] == "other"
        line = _line("/seo-proxy/impressum", _hop(**{"X-Prerender-Bot-Category": "Other"}))
        assert line is not None
        assert line["verified_category"] == "Other"
        assert verified_category({"x-verified-bot-category": "other"}, "/styles") == "other"

    def test_the_category_match_ignores_case_but_writes_cloudflares_spelling(self) -> None:
        line = _line("/quiz-words", {"X-Verified-Bot-Category": "search engine crawler"})
        assert line is not None
        assert line["verified_category"] == "Search Engine Crawler"

    def test_every_prerendered_page_is_a_machine_read(self) -> None:
        """nginx sends only crawlers to /seo-proxy, so a previewer AI_AGENTS does not name still counts."""
        line = _line("/seo-proxy/quiz", {"User-Agent": "Twitterbot/1.0"})
        assert line is not None
        assert (line["assistant"], line["kind"], line["surface"], line["route"]) == ("other", "unknown", "page", "quiz")

    def test_a_head_probe_is_never_written(self) -> None:
        """It fetches nothing; a crawler that probes before it reads would be counted twice."""
        assert _line("/seo-proxy/quiz", _hop(), method="HEAD") is None
        assert _line("/styles", {"User-Agent": GOOGLEBOT}, method="HEAD") is None

    def test_the_sites_own_uptime_check_is_never_written(self) -> None:
        """Up to six regions, every five minutes, by a monitor Cloudflare may verify: the site counting itself."""
        monitor = {"User-Agent": BROWSER, "X-Verified-Bot-Category": "Monitoring & Analytics"}
        assert _line("/health/ready", monitor) is None
        assert _line("/health/ready", monitor, status=503) is None
        assert _line("/styles", monitor) is not None

    def test_a_failed_hop_is_written_by_both_under_one_id(self) -> None:
        """nginx writes every hop it makes, the API every hop it answers; the shared id lets the view keep one."""
        line = _line("/seo-proxy/impressum", _hop(**{"X-Hop-Id": "f" * 32}), status=503)
        assert line is not None
        assert (line["status"], line["line_id"]) == (503, "f" * 32)
        line = _line("/styles", {"User-Agent": GOOGLEBOT}, status=503)
        assert line is not None
        assert line["status"] == 503

    def test_a_direct_callers_5xx_on_a_hop_path_is_still_written(self) -> None:
        """No proof, no nginx in front, no nginx line: the API writes the 5xx itself — even with a forged source."""
        forged = {"User-Agent": GOOGLEBOT, "X-Prerender-Source": "live", "X-Prerender-Proof": "guess"}
        line = _line("/seo-proxy/impressum", forged, status=503)
        assert line is not None
        assert (line["status"], line["source"]) == (503, "synthetic")


class TestTheHopProof:
    """On `/seo-proxy/*` the X-Prerender-* copies count only beside the proof; the proof is the only guard there,
    because the path is exempt from the origin gate and the edge does not strip the headers on the API host."""

    def test_a_proven_hop_carries_nginxs_verdict_source_and_host(self) -> None:
        line = _line("/seo-proxy/impressum", _hop())
        assert line is not None
        assert (line["verified_category"], line["source"], line["host"]) == (
            "Search Engine Crawler",
            "live",
            "kurrentschrift.ink",
        )

    def test_on_a_proven_hop_the_copy_wins_over_the_edges_verdict_about_nginx(self) -> None:
        line = _line("/seo-proxy/impressum", _hop(**{"X-Verified-Bot-Category": "Monitoring & Analytics"}))
        assert line is not None
        assert line["verified_category"] == "Search Engine Crawler"

    def test_a_proven_hop_without_a_copy_is_unverified(self) -> None:
        """nginx sends no verdict beside a synthetic read; the edge's verdict about nginx must not stand in."""
        headers = _hop(**{"X-Verified-Bot-Category": "Search Engine Crawler"})
        del headers["X-Prerender-Bot-Category"]
        line = _line("/seo-proxy/impressum", headers)
        assert line is not None
        assert "verified_category" not in line

    @pytest.mark.parametrize("proof", [None, "", "wrong", HOP_SECRET[:-1], HOP_SECRET + "0", " " + HOP_SECRET + "x"])
    def test_without_a_valid_proof_every_copy_is_ignored(self, proof: str | None) -> None:
        headers = _hop()
        if proof is None:
            del headers["X-Prerender-Proof"]
        else:
            headers["X-Prerender-Proof"] = proof
        line = _line("/seo-proxy/impressum", headers)
        assert line is not None
        assert line["source"] == "synthetic"
        assert "verified_category" not in line
        # The forwarded host is the caller's word too: the API's own host stands.
        assert line["host"] == "api.kurrentschrift.ink"

    @pytest.mark.parametrize("configured", [None, ""])
    @pytest.mark.parametrize("proof", [None, ""])
    def test_an_unset_secret_matches_nothing_not_even_an_empty_header(self, monkeypatch, configured, proof) -> None:
        monkeypatch.setattr(settings, "seo_hop_secret", configured)
        headers = _hop()
        if proof is None:
            del headers["X-Prerender-Proof"]
        else:
            headers["X-Prerender-Proof"] = proof
        request = _request("/seo-proxy/impressum", headers)
        assert not hop_proven(request.headers, "/seo-proxy/impressum")
        line = classify(request, 200)
        assert line is not None
        assert (line.source, line.verified_category) == ("synthetic", None)

    def test_an_unset_secret_still_takes_the_edge_verdict_of_the_direct_caller(self, monkeypatch) -> None:
        """The edge's own verdict about whoever called is genuine; only nginx's copies need the proof."""
        monkeypatch.setattr(settings, "seo_hop_secret", None)
        line = _line("/seo-proxy/impressum", {"User-Agent": GOOGLEBOT, "X-Verified-Bot-Category": "AI Crawler"})
        assert line is not None
        assert (line["source"], line["verified_category"]) == ("synthetic", "AI Crawler")

    def test_a_proof_byte_above_0x7f_is_synthetic_not_an_error(self) -> None:
        """A header arrives latin-1-decoded; `compare_digest` on two `str` would raise on it."""
        line = _line("/seo-proxy/impressum", _hop(**{"X-Prerender-Proof": HOP_SECRET[:-1] + "\xff"}))
        assert line is not None
        assert line["source"] == "synthetic"

    def test_the_proof_counts_on_the_hop_path_only(self, monkeypatch) -> None:
        """Off the hop the copies are headers anyone can send: ignored, and a browser stays a browser."""
        monkeypatch.setattr(settings, "origin_secret", ORIGIN_SECRET)
        copy = {"User-Agent": BROWSER, **{k: v for k, v in _hop().items() if k != "User-Agent"}}
        assert _line("/styles", copy) is None
        line = _line("/styles", {**copy, **EDGE, "User-Agent": GOOGLEBOT, "X-Prerender-Source": "synthetic"})
        assert line is not None
        assert (line["source"], line["host"]) == ("live", "api.kurrentschrift.ink")
        assert "verified_category" not in line

    def test_the_verdict_module_alone(self) -> None:
        headers = _request("/seo-proxy/quiz", _hop()).headers
        assert verified_category(headers, "/seo-proxy/quiz") == "Search Engine Crawler"
        assert source_of(headers, "api.kurrentschrift.ink", "/seo-proxy/quiz") == "live"
        assert verdict.is_hop_path("/seo-proxy") and not verdict.is_hop_path("/seo-proxyx")


class TestServedIds:
    @pytest.mark.parametrize("status", [200, 304])
    def test_a_served_letter_carries_its_tafel_and_key(self, status: int) -> None:
        line = _line("/sources/v0-loth-1866/write/glyphs/longs.svg", {"User-Agent": CLAUDE_USER}, status=status)
        assert line is not None
        assert (line["source_id"], line["glyph_key"]) == ("v0-loth-1866", "longs")

    @pytest.mark.parametrize("status", [404, 301, 307, 400, 422])
    def test_a_miss_or_a_redirect_carries_none(self, status: int) -> None:
        """A 404's id is whatever the caller typed."""
        line = _line("/sources/made-up/write/glyphs/zz", {"User-Agent": CLAUDE_USER}, status=status)
        assert line is not None
        assert {"source_id", "glyph_key"}.isdisjoint(line)
        assert line["route"] == "glyph"

    def test_a_word_read_carries_the_tafel_and_never_the_word(self) -> None:
        for path, query in (
            ("/sources/v0-loth-1866/write/word.svg", "text=Wortmarke"),
            ("/sources/v0-loth-1866/write/word", "text=Wortmarke"),
            ("/sources/v0-loth-1866/write/word/Wortmarke.svg", ""),
            ("/sources/v0-loth-1866/write/word/Wortmarke", ""),
        ):
            line = classify(_request(path, {"User-Agent": CLAUDE_USER}, query=query), 200)
            assert line is not None
            dumped = json.dumps(line.model_dump(mode="json", by_alias=True, exclude_none=True))
            assert "Wortmarke" not in dumped, path
            assert line.source_id == "v0-loth-1866"
            assert line.glyph_key is None

    def test_values_outside_their_shape_are_left_out(self) -> None:
        line = _line("/sources/V0_Loth/write/glyphs/e_x", {"User-Agent": CLAUDE_USER})
        assert line is not None
        assert {"source_id", "glyph_key"}.isdisjoint(line)
        line = _line("/sources/" + "a" * 65 + "/write/glyphs/" + "b" * 33, {"User-Agent": CLAUDE_USER})
        assert line is not None
        assert {"source_id", "glyph_key"}.isdisjoint(line)

    def test_pages_carry_no_id(self) -> None:
        line = _line("/seo-proxy/tafel", _hop())
        assert line is not None
        assert {"source_id", "glyph_key"}.isdisjoint(line)


class TestSourceAndHost:
    def test_the_raw_run_app_origin_is_synthetic(self) -> None:
        line = _line("/styles", {"User-Agent": GOOGLEBOT}, host=RUN_APP)
        assert line is not None
        assert (line["source"], line["host"]) == ("synthetic", "other")

    def test_through_the_edge_it_is_live(self, monkeypatch) -> None:
        monkeypatch.setattr(settings, "origin_secret", ORIGIN_SECRET)
        line = _line("/styles", {"User-Agent": GOOGLEBOT, **EDGE})
        assert line is not None
        assert (line["source"], line["host"]) == ("live", "api.kurrentschrift.ink")

    @pytest.mark.parametrize("presented", [None, "", "wrong", ORIGIN_SECRET[:-1] + "\xff"])
    def test_the_api_host_without_the_edges_secret_is_synthetic(self, monkeypatch, presented) -> None:
        """The API host is a domain mapping: a caller past Cloudflare sends that Host, and on the gate-exempt
        `/health` (or anywhere while the gate is unarmed) could bring a verdict of its own. Only the edge's
        X-Origin-Secret makes the read `live`."""
        monkeypatch.setattr(settings, "origin_secret", ORIGIN_SECRET)
        headers = {"User-Agent": GOOGLEBOT, "X-Verified-Bot-Category": "Search Engine Crawler"}
        if presented is not None:
            headers["X-Origin-Secret"] = presented
        for path in ("/health", "/styles"):
            line = _line(path, headers)
            assert line is not None
            assert line["source"] == "synthetic", (path, presented)

    @pytest.mark.parametrize("configured", [None, ""])
    def test_without_an_origin_secret_on_the_service_nothing_is_live(self, monkeypatch, configured) -> None:
        monkeypatch.setattr(settings, "origin_secret", configured)
        for headers in ({"User-Agent": GOOGLEBOT}, {"User-Agent": GOOGLEBOT, "X-Origin-Secret": ""}):
            line = _line("/styles", headers)
            assert line is not None
            assert line["source"] == "synthetic"

    def test_the_raw_run_app_origin_is_synthetic_even_with_the_edges_secret(self, monkeypatch) -> None:
        """The deploy smoke carries the origin secret to pass the armed gate on the tag URL."""
        monkeypatch.setattr(settings, "origin_secret", ORIGIN_SECRET)
        line = _line("/styles", {"User-Agent": GOOGLEBOT, **EDGE}, host=RUN_APP)
        assert line is not None
        assert line["source"] == "synthetic"

    def test_on_a_proven_hop_nginx_says_where_the_crawler_came_from(self) -> None:
        line = _line("/seo-proxy/impressum", _hop(**{"X-Prerender-Source": "synthetic"}))
        assert line is not None
        assert line["source"] == "synthetic"

    def test_an_unknown_relayed_source_is_synthetic(self) -> None:
        line = _line("/seo-proxy/impressum", _hop(**{"X-Prerender-Source": "LIVE-ish"}))
        assert line is not None
        assert line["source"] == "synthetic"

    def test_a_proven_hop_on_the_raw_origin_is_synthetic(self) -> None:
        """nginx's hop goes to api.kurrentschrift.ink; whoever brings the proof to `*.run.app` is no reader."""
        line = _line("/seo-proxy/impressum", _hop(), host=RUN_APP)
        assert line is not None
        assert line["source"] == "synthetic"


class TestOneLinePerHop:
    """nginx passes its `$request_id` as X-Hop-Id; the API's line of a proven hop takes it, so a hop both writers
    wrote has one line_id, and the base view keeps nginx's row."""

    NGINX_ID = "0123456789abcdef0123456789abcdef"

    def test_a_proven_hop_takes_nginxs_id(self) -> None:
        line = _line("/seo-proxy/impressum", _hop(**{"X-Hop-Id": self.NGINX_ID}))
        assert line is not None
        assert line["line_id"] == self.NGINX_ID

    @pytest.mark.parametrize("hop_id", ["", "short", "0123456789ABCDEF0123456789ABCDEF", "g" * 32, "a" * 33])
    def test_a_malformed_id_falls_back_to_a_random_one(self, hop_id: str) -> None:
        line = _line("/seo-proxy/impressum", _hop(**{"X-Hop-Id": hop_id}))
        assert line is not None
        assert line["line_id"] != hop_id
        assert re.fullmatch(r"[0-9a-f]{16}", line["line_id"])

    def test_without_the_proof_the_id_is_ignored(self) -> None:
        """Otherwise a caller could pick ids and collapse other reads into its own."""
        headers = {"User-Agent": GOOGLEBOT, "X-Hop-Id": self.NGINX_ID, "X-Prerender-Proof": "forged"}
        line = _line("/seo-proxy/impressum", headers)
        assert line is not None
        assert line["line_id"] != self.NGINX_ID
        line = _line("/styles", {"User-Agent": GOOGLEBOT, "X-Hop-Id": self.NGINX_ID, "X-Prerender-Proof": HOP_SECRET})
        assert line is not None
        assert line["line_id"] != self.NGINX_ID

    def test_the_base_view_keeps_nginxs_row_of_a_shared_id(self) -> None:
        """The view's QUALIFY, read out of the file and applied to the case it exists for: the API's 200 logged
        before or after nginx's 504 of the same hop — nginx's row survives either way, and a second delivery of
        one line (same writer) still keeps the earliest copy."""
        reads = (ROOT / "api" / "telemetry" / "views" / "01_reads.sql").read_text(encoding="utf-8")
        clause = re.search(r"QUALIFY ROW_NUMBER\(\) OVER \((.*?)\) = 1;", reads, re.DOTALL)
        assert clause, "01_reads.sql has no QUALIFY ROW_NUMBER() … = 1"
        partition = re.search(r"PARTITION BY (.*?)\s+ORDER BY", clause.group(1), re.DOTALL)
        order = re.search(r"ORDER BY (.*)$", clause.group(1).strip(), re.DOTALL)
        assert partition and partition.group(1).strip() == "JSON_VALUE(json_payload.line_id)"
        assert order
        # Split on the commas outside parentheses only.
        terms = [term.strip() for term in re.split(r",(?![^()]*\))", order.group(1))]
        assert terms == ["IF(JSON_VALUE(json_payload.writer) = 'nginx', 0, 1)", "timestamp"]

        def kept(rows: list[dict[str, Any]]) -> dict[str, Any]:
            # The two ORDER BY terms above, ascending: nginx first, then the earliest.
            return min(rows, key=lambda row: (0 if row["writer"] == "nginx" else 1, row["timestamp"]))

        api_row = {"writer": "api", "status": 200}
        nginx_row = {"writer": "nginx", "status": 504}
        assert kept([{**api_row, "timestamp": 1}, {**nginx_row, "timestamp": 2}])["status"] == 504
        assert kept([{**nginx_row, "timestamp": 1}, {**api_row, "timestamp": 2}])["status"] == 504
        assert kept([{**api_row, "timestamp": 2}, {**api_row, "timestamp": 1, "status": 201}])["status"] == 201

    def test_an_unknown_site_host_is_other(self) -> None:
        line = _line("/seo-proxy/impressum", _hop(**{"X-Forwarded-Host": "evil.example"}))
        assert line is not None
        assert line["host"] == "other"

    @pytest.mark.parametrize(("method", "expected"), [("GET", "GET"), ("POST", "POST"), ("PROPFIND", "other")])
    def test_the_method_is_a_closed_set(self, method: str, expected: str) -> None:
        line = _line("/styles", {"User-Agent": GOOGLEBOT}, method=method)
        assert line is not None
        assert line["method"] == expected


class TestTheWrittenLine:
    def test_one_json_object_with_the_models_keys(self, machine_lines, production) -> None:
        record(_request("/seo-proxy/quiz", _hop()), 200)
        assert len(machine_lines.raw) == 1
        raw = machine_lines.raw[0]
        assert "\n" not in raw
        line = json.loads(raw)
        fields = {field.alias or name for name, field in MachineRead.model_fields.items()}
        required = {field.alias or name for name, field in MachineRead.model_fields.items() if field.is_required()}
        assert required <= set(line) <= fields
        assert list(line) == sorted(line)
        assert (line["log_type"], line["schema"], line["severity"], line["writer"], line["service"]) == (
            "machine_read",
            1,
            "INFO",
            "api",
            "kurrentschrift-api",
        )
        assert re.fullmatch(r"[0-9a-f]{16}", line["line_id"])

    def test_never_an_address_a_user_agent_a_query_the_path_a_word_or_the_proof(self, machine_lines, production):
        secret_ua = "Mozilla/5.0 (compatible; ClaudeBot/1.0; +unique-ua-marker)"
        request = _request(
            "/sources/v0-loth-1866/write/word/pathword-marker.svg",
            {
                "User-Agent": secret_ua,
                "X-Forwarded-For": "84.75.12.9, 172.68.0.1",
                "CF-Connecting-IP": "84.75.12.9",
                "Referer": "https://example.com/referer-marker",
                "X-Prerender-Proof": HOP_SECRET,
            },
            query="text=queryword-marker",
        )
        record(request, 200)
        record(_request("/seo-proxy/quiz", _hop(**{"User-Agent": secret_ua})), 200)
        assert len(machine_lines.raw) == 2
        for raw in machine_lines.raw:
            for leaked in (
                "84.75.12.9",
                "172.68.0.1",
                "unique-ua-marker",
                "ClaudeBot",
                "referer-marker",
                "queryword-marker",
                "pathword-marker",
                "/sources",
                "/seo-proxy",
                HOP_SECRET,
            ):
                assert leaked not in raw, leaked

    def test_the_line_ids_differ(self, machine_lines, production) -> None:
        for _ in range(3):
            record(_request("/styles", {"User-Agent": GOOGLEBOT}), 200)
        assert len({line["line_id"] for line in machine_lines.lines}) == 3

    def test_only_production_writes(self, machine_lines) -> None:
        """The suite runs as `development`: a dev run must not write into the stream the sink reads."""
        assert not settings.is_production
        record(_request("/styles", {"User-Agent": GOOGLEBOT}), 200)
        assert machine_lines.raw == []

    def test_a_value_outside_its_set_drops_the_line_and_names_the_field_only(self, machine_lines, caplog) -> None:
        with caplog.at_level(logging.WARNING, logger="api.machine_reads"):
            line = machine_reads._build(
                source="live",
                assistant="not-a-vendor-marker",
                kind="index",
                surface="api",
                route="styles",
                host="api.kurrentschrift.ink",
                method="GET",
                status=200,
            )
        assert line is None
        assert "assistant" in caplog.text
        assert "not-a-vendor-marker" not in caplog.text
        assert machine_lines.raw == []

    def test_a_failure_never_breaks_the_request(self, caplog, production) -> None:
        with patch.object(machine_reads, "classify", side_effect=KeyError("boom-marker")):
            with caplog.at_level(logging.WARNING, logger="api.machine_reads"):
                record(_request("/styles"), 200)
        assert "KeyError" in caplog.text
        assert "boom-marker" not in caplog.text


class TestTheMiddleware:
    """Through the app. Its position inside the origin gate is pinned in tests/test_api_origin_gate.py."""

    @pytest.fixture(autouse=True)
    def _pages(self, tmp_path, monkeypatch):
        monkeypatch.setattr(settings, "prerender_dir", tmp_path)
        for name in ("index", "impressum", "404"):
            (tmp_path / f"{name}.html").write_text(f"<title>{name}</title>", encoding="utf-8")
        from api.routers import seo

        seo._page.cache_clear()
        yield
        seo._page.cache_clear()

    async def test_a_crawler_read_writes_one_line_and_a_browser_none(self, api: Harness, machine_lines, production):
        assert (await api.client.request("GET", "/seo-proxy/impressum", headers=_hop())).status == 200
        await api.client.request("GET", "/styles", headers={"User-Agent": BROWSER})
        await api.client.request("GET", "/robots.txt", headers={"User-Agent": BROWSER})
        [line] = machine_lines.lines
        assert (line["surface"], line["route"], line["status"], line["source"]) == ("page", "impressum", 200, "live")
        assert line["verified_category"] == "Search Engine Crawler"

    async def test_nothing_is_written_outside_production(self, api: Harness, machine_lines) -> None:
        assert (await api.client.request("GET", "/seo-proxy/impressum", headers=_hop())).status == 200
        assert machine_lines.raw == []

    async def test_a_head_probe_is_answered_and_not_written(self, api: Harness, machine_lines, production) -> None:
        head = await api.client.request("HEAD", "/seo-proxy/impressum", headers=_hop())
        get = await api.client.request("GET", "/seo-proxy/impressum", headers=_hop())
        assert head.status == get.status == 200
        assert [line["method"] for line in machine_lines.lines] == ["GET"]

    async def test_a_hop_is_written_under_nginxs_id_whatever_its_status(self, api, machine_lines, production):
        """The API writes every hop it answers, a 5xx included; nginx writes the same hop under the same id, and
        the base view keeps nginx's row — no ack between the two any more."""
        from fastapi.responses import HTMLResponse

        from api.routers import seo

        hop = _hop(**{"X-Hop-Id": "0123456789abcdef0123456789abcdef"})
        ok = await api.client.request("GET", "/seo-proxy/impressum", headers=hop)
        with patch.object(seo, "_not_found", return_value=HTMLResponse("x", status_code=503)):
            failing = await api.client.request("GET", "/seo-proxy/gibt-es-nicht", headers=hop)
        assert (ok.status, failing.status) == (200, 503)
        assert "x-machine-read" not in ok.headers
        assert [(line["status"], line["line_id"]) for line in machine_lines.lines] == [
            (200, "0123456789abcdef0123456789abcdef"),
            (503, "0123456789abcdef0123456789abcdef"),
        ]

    async def test_a_hop_without_a_valid_proof_is_synthetic(self, api: Harness, machine_lines, production) -> None:
        await api.client.request("GET", "/seo-proxy/impressum", headers=_hop(**{"X-Prerender-Proof": "forged"}))
        [line] = machine_lines.lines
        assert (line["source"], line.get("verified_category")) == ("synthetic", None)

    async def test_with_an_empty_secret_every_hop_is_synthetic(self, api, machine_lines, production, monkeypatch):
        monkeypatch.setattr(settings, "seo_hop_secret", "")
        headers = _hop()
        await api.client.request("GET", "/seo-proxy/impressum", headers=headers)
        await api.client.request("GET", "/seo-proxy/impressum", headers={**headers, "X-Prerender-Proof": ""})
        assert [(line["source"], line.get("verified_category")) for line in machine_lines.lines] == [
            ("synthetic", None),
            ("synthetic", None),
        ]

    async def test_a_proof_byte_above_0x7f_is_no_500(self, api: Harness, machine_lines, production) -> None:
        """The path is gate-free: a compare that raised would let anyone turn a crawler page into a 500."""
        headers: dict[str, str | bytes] = {**_hop(), "X-Prerender-Proof": HOP_SECRET[:-1].encode() + b"\xff"}
        res = await api.client.request("GET", "/seo-proxy/impressum", headers=headers)
        assert res.status == 200
        [line] = machine_lines.lines
        assert line["source"] == "synthetic"

    async def test_a_failing_stdout_never_changes_the_response_and_is_counted(
        self, api, machine_lines, production, caplog, monkeypatch
    ):
        """A real stream that raises, not a mocked logger: `StreamHandler.emit` swallows the error, so it must be
        counted and warned about, and the request never even waits for the write."""

        class BrokenPipe:
            def write(self, _text: str) -> int:
                raise OSError("stdout-gone-marker")

            def flush(self) -> None:
                raise OSError("stdout-gone-marker")

        line_handler = next(h for h in machine_reads.logger.handlers if isinstance(h, machine_reads._LineHandler))
        monkeypatch.setattr(line_handler, "stream", BrokenPipe())
        monkeypatch.setattr(machine_reads, "WRITE_FAILURES", 0)
        baseline = await api.client.request("GET", "/seo-proxy/impressum", headers=_hop())
        with caplog.at_level(logging.WARNING, logger="api.machine_reads"):
            res = await api.client.request("GET", "/seo-proxy/impressum", headers=_hop())
            assert machine_reads.flush()
        assert (res.status, res.body) == (baseline.status, baseline.body)
        assert machine_reads.WRITE_FAILURES == 2
        assert "OSError" in caplog.text
        assert "stdout-gone-marker" not in caplog.text

    async def test_a_full_queue_drops_and_counts_the_line_without_logging(
        self, api, machine_lines, production, monkeypatch
    ):
        """Never block: with no room the line is dropped and counted — and the request's thread does no logging at
        all for it, since a warning to stderr is a synchronous write too (the writer thread reports drops)."""
        import queue

        class AlwaysFull(queue.Queue):
            def put_nowait(self, item):  # noqa: ANN001, ANN201 — the stdlib's signature
                raise queue.Full

        import time

        monkeypatch.setattr(machine_reads, "LINE_QUEUE", AlwaysFull())
        monkeypatch.setattr(machine_reads, "DROPPED", 0)
        # Keep the writer thread's own once-a-minute report out of this window: it is not the request thread.
        monkeypatch.setattr(machine_reads, "_last_drop_report", time.monotonic())
        with patch.object(logging.Logger, "_log") as logged:
            assert machine_reads.write(classify(_request("/seo-proxy/quiz", _hop()), 200)) is False
        logged.assert_not_called()
        res = await api.client.request("GET", "/seo-proxy/impressum", headers=_hop())
        assert res.status == 200
        assert machine_reads.DROPPED == 2

    def test_the_writer_thread_reports_drops_at_most_once_a_minute(self, monkeypatch, caplog) -> None:
        monkeypatch.setattr(machine_reads, "DROPPED", 3)
        monkeypatch.setattr(machine_reads, "_reported_drops", 0)
        monkeypatch.setattr(machine_reads, "_last_drop_report", 0.0)
        with caplog.at_level(logging.WARNING, logger="api.machine_reads"):
            machine_reads._report_drops()
            monkeypatch.setattr(machine_reads, "DROPPED", 5)
            machine_reads._report_drops()  # within the minute: nothing
        assert caplog.text.count("machine read lines dropped") == 1
        assert "3 new, 3 in all" in caplog.text

    async def test_without_a_writer_thread_nothing_is_queued(self, api, machine_lines, production, monkeypatch):
        """Nothing would ever write it; the drop is counted, and nginx's own line of the hop stands."""
        monkeypatch.setattr(machine_reads, "DROPPED", 0)
        machine_reads.stop_writer()
        assert not machine_reads.writer_running()
        res = await api.client.request("GET", "/seo-proxy/impressum", headers=_hop())
        assert res.status == 200
        assert machine_reads.LINE_QUEUE.empty()
        assert machine_reads.DROPPED == 1

    def test_the_writer_thread_writes_the_queue_and_stops_cleanly(self, machine_lines, production) -> None:
        assert machine_reads.writer_running()
        machine_reads.start_writer()  # idempotent
        assert record(_request("/seo-proxy/quiz", _hop()), 200) is True
        assert machine_reads.stop_writer() is True
        assert [line["route"] for line in machine_lines.lines] == ["quiz"]
        assert not machine_reads.writer_running()

    def test_a_line_left_after_the_thread_ended_is_counted_never_written_on_shutdown(
        self, machine_lines, production, monkeypatch
    ) -> None:
        """The shutdown does no I/O of its own: a write there would block on the very stdout the timeout guards
        against, and the DB close waits behind it (Copilot review, PR #716)."""
        monkeypatch.setattr(machine_reads, "DROPPED", 0)
        assert machine_reads.stop_writer() is True
        entry = machine_reads.logger.makeRecord(machine_reads.LOGGER_NAME, logging.INFO, __file__, 0, "{}", None, None)
        machine_reads.LINE_QUEUE.put_nowait(entry)
        machine_reads.start_writer()
        # Stop at once: the thread writes what is queued before it ends, so a fresh line still lands …
        assert machine_reads.stop_writer() is True
        assert machine_lines.raw == ["{}"]
        assert machine_reads.SHUTDOWN_UNWRITTEN == 0
        # … and only what is left behind a dead thread is discarded, counted, and reported to the lifespan.
        import threading

        dead = threading.Thread(target=lambda: None)
        dead.start()
        dead.join()
        machine_reads._writer = dead  # not monkeypatch: its teardown would orphan the writer started below
        machine_reads.LINE_QUEUE.put_nowait(entry)
        assert machine_reads.stop_writer() is True
        assert machine_reads.SHUTDOWN_UNWRITTEN == 1
        assert machine_reads.DROPPED == 1
        assert machine_reads.LINE_QUEUE.empty()
        assert machine_lines.raw == ["{}"]
        machine_reads.start_writer()

    def test_a_raising_drop_report_never_ends_the_thread(self, machine_lines, production, monkeypatch) -> None:
        monkeypatch.setattr(machine_reads, "_report_drops", lambda: (_ for _ in ()).throw(RuntimeError("report")))
        machine_reads.stop_writer()
        machine_reads.start_writer()
        assert record(_request("/seo-proxy/quiz", _hop()), 200) is True
        assert machine_reads.flush()
        assert machine_reads.writer_running()
        assert [line["route"] for line in machine_lines.lines] == ["quiz"]

    def test_a_raising_handler_never_ends_the_thread(self, machine_lines, production, monkeypatch) -> None:
        class Raises(logging.Handler):
            def emit(self, record: logging.LogRecord) -> None:
                raise RuntimeError("handler-marker")

        monkeypatch.setattr(machine_reads, "WRITE_FAILURES", 0)
        bad = Raises()
        machine_reads.logger.handlers.insert(0, bad)
        try:
            assert record(_request("/seo-proxy/quiz", _hop()), 200) is True
            assert machine_reads.flush()
        finally:
            machine_reads.logger.removeHandler(bad)
        assert machine_reads.WRITE_FAILURES == 1
        assert machine_reads.writer_running()
        assert record(_request("/seo-proxy/tafel", _hop()), 200) is True
        assert [line["route"] for line in machine_lines.lines] == ["tafel"]

    def test_a_blocked_stdout_cannot_hang_the_shutdown(self, machine_lines, production, monkeypatch) -> None:
        """The thread sits in a write that never returns; the stop gives up after its timeout instead of joining
        forever, so the lifespan still reaches the DB close."""
        import threading
        import time

        release = threading.Event()
        entered = threading.Event()

        class Blocked:
            def write(self, _text: str) -> int:
                entered.set()
                release.wait(10)
                return 0

            def flush(self) -> None:
                pass

        line_handler = next(h for h in machine_reads.logger.handlers if isinstance(h, machine_reads._LineHandler))
        monkeypatch.setattr(line_handler, "stream", Blocked())
        try:
            assert record(_request("/seo-proxy/quiz", _hop()), 200) is True
            assert entered.wait(5)
            assert record(_request("/seo-proxy/tafel", _hop()), 200) is True  # queued behind the stuck write
            started = time.monotonic()
            assert machine_reads.stop_writer(timeout=0.3) is False
            assert time.monotonic() - started < 2
            # Reported to the lifespan, which logs it after the DB close: the stuck line plus the one queued behind
            # it; the wake-up sentinel is not a line (Copilot review, PR #717).
            assert machine_reads.SHUTDOWN_UNWRITTEN == 2
        finally:
            release.set()
            assert machine_reads.stop_writer(timeout=5) is True

    async def test_a_classification_failure_never_changes_the_response(self, api, machine_lines, production):
        with patch.object(machine_reads, "route_of", side_effect=RuntimeError("boom")):
            res = await api.client.request("GET", "/seo-proxy/impressum", headers=_hop())
        assert res.status == 200
        assert b"impressum" in res.body
        assert machine_lines.raw == []

    async def test_a_handler_that_raises_still_writes_its_500(self, api: Harness, machine_lines, production) -> None:
        """The registered handler's 500 is built outside the stack; the line is written on the way out."""
        from api.routers import seo

        with patch.object(seo, "_page", side_effect=RuntimeError("boom")):
            res = await api.client.request("GET", "/styles", headers={"User-Agent": GOOGLEBOT})
            assert res.status == 200
            try:
                await api.client.request("GET", "/seo-proxy/impressum", headers={"User-Agent": GOOGLEBOT})
            except RuntimeError:
                pass  # the in-process client re-raises what ServerErrorMiddleware re-raises
        assert [(line["route"], line["status"]) for line in machine_lines.lines] == [
            ("styles", 200),
            ("impressum", 500),
        ]

    async def test_a_word_read_through_the_app_writes_no_word(self, api: Harness, machine_lines, production) -> None:
        style_id, source_id = await api.seed_style_and_source()
        await api.seed_template(style_id, source_id, "n", "n")
        ua = {"User-Agent": CLAUDE_USER}
        await api.client.request("GET", f"/sources/{source_id}/write/word.svg", params={"text": "nn"}, headers=ua)
        await api.client.request("GET", f"/sources/{source_id}/write/word/nn", headers=ua)
        await api.client.request("GET", f"/sources/{source_id}/write/glyphs/n.svg", headers=ua)
        await api.client.request("GET", f"/sources/{source_id}/write/glyphs/zz", headers=ua)
        got = [(line["route"], line["status"], line.get("glyph_key")) for line in machine_lines.lines]
        assert got == [("word_svg", 200, None), ("word", 200, None), ("glyph_svg", 200, "n"), ("glyph", 404, None)]
        assert all(line.get("source_id") in (source_id, None) for line in machine_lines.lines)
        assert all("nn" not in str(value) for line in machine_lines.lines for value in line.values())


class TestTheLifespan:
    @pytest.mark.parametrize("failure", [RuntimeError("shutdown-marker"), asyncio.CancelledError()])
    async def test_an_exception_into_the_lifespan_still_stops_the_writer_and_closes_the_db(self, failure) -> None:
        import api.main as api_main

        with (
            patch.object(api_main, "is_db_configured", return_value=False),
            patch.object(api_main, "close_db") as close_db,
            patch.object(shared_links, "settle", return_value=0),
            patch.object(machine_reads, "start_writer") as start,
            patch.object(machine_reads, "stop_writer") as stop,
        ):
            manager = api_main.lifespan(api_main.app)
            await manager.__aenter__()
            start.assert_called_once()
            # The exception is thrown into the generator at its `yield` and travels on: `__aexit__` answers
            # "not suppressed" and the caller re-raises it.
            suppressed = await manager.__aexit__(type(failure), failure, None)
            assert not suppressed
        stop.assert_called_once()
        close_db.assert_awaited_once()

    async def test_the_db_closes_even_when_the_writer_stop_raises(self) -> None:
        import api.main as api_main

        with (
            patch.object(api_main, "is_db_configured", return_value=False),
            patch.object(api_main, "close_db") as close_db,
            patch.object(shared_links, "settle", return_value=0),
            patch.object(machine_reads, "start_writer"),
            patch.object(machine_reads, "stop_writer", side_effect=RuntimeError("stop-failed")),
        ):
            manager = api_main.lifespan(api_main.app)
            await manager.__aenter__()
            with pytest.raises(RuntimeError, match="stop-failed"):
                await manager.__aexit__(None, None, None)
        close_db.assert_awaited_once()


class TestTheViews:
    def test_the_daily_view_folds_the_audience_with_the_same_case(self) -> None:
        daily = (ROOT / "api" / "telemetry" / "views" / "02_daily.sql").read_text(encoding="utf-8")
        assert AUDIENCE_SQL in daily, "api/telemetry/views/02_daily.sql no longer carries AUDIENCE_SQL verbatim"

    def test_the_base_view_types_every_field_of_the_line(self) -> None:
        reads = (ROOT / "api" / "telemetry" / "views" / "01_reads.sql").read_text(encoding="utf-8")
        for name, field in MachineRead.model_fields.items():
            key = field.alias or name
            if key in ("log_type", "severity"):
                # The filter's key, and Cloud Logging moves `severity` out of jsonPayload into the entry.
                continue
            assert f"json_payload.{key})" in reads, key

    def test_the_views_name_this_project(self) -> None:
        for name in ("01_reads.sql", "02_daily.sql"):
            text = (ROOT / "api" / "telemetry" / "views" / name).read_text(encoding="utf-8")
            assert "anyplot" not in text.replace("Ported from anyplot", ""), name
            assert "`kurrentschrift.machine_reads" in text, name

    def test_every_category_is_folded_or_deliberately_other(self) -> None:
        folded = set(re.findall(r"'([A-Za-z][^']+)'", AUDIENCE_SQL)) - {
            "user_directed",
            "index",
            "training",
            "search",
            "inspection",
            "seo",
            "for_person",
            "index_training",
            "preview",
            "other",
        }
        assert folded <= set(VERIFIED_CATEGORIES) | {FALLBACK_VERDICT}
        assert FALLBACK_VERDICT in folded, "the Free-plan fallback is folded explicitly"
        assert folded <= CATEGORY_VALUES
