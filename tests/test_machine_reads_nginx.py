"""nginx's half of the machine-read lines, held against the API's half and against a person's browser.

`app/nginx.conf` writes a `machine_read` line for what it answers without the API, with the API's keys and closed
sets (`api/machine_reads.py`). Two writers of one record drift apart quietly: a vendor named one way here and
another way there splits one crawler into two rows, and a map that lets a browser through writes a person into a
dataset that promises to hold none. These tests read the maps out of the shipped file and evaluate them the way
nginx does, with the evaluator of `tests/test_app_crawler_path.py`. Whether nginx accepts the file, and that a
crawler on robots.txt writes exactly one line while a browser writes none, is the `app-image` job's in
`.github/workflows/ci.yml`, which boots the real image.

Ported from anyplot's `tests/unit/api/test_machine_reads_nginx.py`, without its `$prerender` half (not mirrored
here: `$is_bot` alone decides who gets the prerendered page) and with this site's routes, its `verified`
fallback, the HEAD rule and the hop proof.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import get_args

import pytest

from api.analytics import AI_AGENTS
from api.machine_reads import CATEGORY_VALUES, Host, Kind, MachineRead, Method, Route, Surface, classify
from api.verdict import FALLBACK_VERDICT, VERIFIED_CATEGORIES, Source
from core.config import settings
from tests.test_app_crawler_path import BROWSERS, CONF, IN_APP_BROWSERS, WORKER, _map, evaluate, is_bot


HOP_SECRET = "fedcba9876543210fedcba9876543210fedcba9876543210fedcba9876543210"
GOOGLEBOT = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
PETALBOT = "Mozilla/5.0 (compatible; PetalBot;+https://webmaster.petalsearch.com/site/petalbot)"
# Fixed: Google refuses an uptime check that sets a user agent of its own.
UPTIME_CHECK = "GoogleStackdriverMonitoring-UptimeChecks(https://cloud.google.com/monitoring)"


def writes_a_line(*, user_agent: str, request_uri: str, category: str = "", method: str = "GET") -> bool:
    """`$log_machine_read` for one request, every map in its key evaluated from the request.

    Whether and how the request was proxied is not part of the key: nginx writes every hop
    (`test_every_proxied_hop_is_nginxs_line_too`)."""
    agent = evaluate("machine_agent", evaluate("machine_who", user_agent))
    key = "|".join(
        [
            method,
            evaluate("machine_route", request_uri),
            is_bot(user_agent),
            agent,
            evaluate("machine_category", category),
            evaluate("own_uptime_check", f"{request_uri}|{user_agent}"),
        ]
    )
    return evaluate("log_machine_read", key) == "1"


class TestOneVendorTable:
    def test_the_who_map_is_ai_agents_in_order(self) -> None:
        """Same tokens, same vendors, same purposes, same order: first match wins in both writers."""
        _, entries = _map("machine_who")
        nginx = []
        for key, value in entries:
            if key == "default":
                assert value == "other:unknown"
                continue
            assert key.startswith("~*"), key
            vendor, kind = value.split(":")
            nginx.append((key[2:], vendor, kind))
        assert nginx == list(AI_AGENTS)

    def test_every_purpose_is_one_the_line_accepts(self) -> None:
        """A kind outside the model's set would make the API drop that vendor's lines while nginx keeps writing."""
        assert {kind for *_, kind in AI_AGENTS} <= set(get_args(Kind)) - {"unknown"}

    @pytest.mark.parametrize(
        ("user_agent", "vendor", "kind"),
        [
            ("Mozilla/5.0 (compatible; xAI-SearchBot/1.0)", "grok", "index"),
            ("Mozilla/5.0 (compatible; AhrefsBot/7.0; +http://ahrefs.com/robot/)", "ahrefs", "seo"),
            ("Sogou web spider/4.0(+http://www.sogou.com/docs/help/webmasters.htm#07)", "sogou", "search"),
            (GOOGLEBOT, "google", "search"),
            ("Mozilla/5.0 (compatible; Claude-User/1.0)", "claude", "user_directed"),
            ("Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ShapBot/0.1.0", "parallel", "index"),
            ("Twitterbot/1.0", "other", "unknown"),
        ],
    )
    def test_the_split_maps_take_vendor_and_kind_apart(self, user_agent: str, vendor: str, kind: str) -> None:
        who = evaluate("machine_who", user_agent)
        assert (evaluate("machine_agent", who), evaluate("machine_kind", who)) == (vendor, kind)

    def test_the_category_map_is_cloudflares_list_plus_the_fallback(self) -> None:
        _, entries = _map("machine_category")
        listed = {key: value for key, value in entries if key not in ("default", "")}
        assert listed == {category: category for category in (*VERIFIED_CATEGORIES, FALLBACK_VERDICT)}
        assert dict(entries)["default"] == "other"
        assert dict(entries)[""] == ""
        assert evaluate("machine_category", "search engine crawler") == "Search Engine Crawler"
        assert evaluate("machine_category", "Verified") == "verified"
        assert {value for _, value in entries} - {""} <= CATEGORY_VALUES


class TestTheClosedSets:
    def test_route_and_surface_values_are_the_apis(self) -> None:
        routes = {value for _, value in _map("machine_route")[1]} - {"static"}
        assert routes <= set(get_args(Route))
        assert {value for _, value in _map("machine_surface")[1]} <= set(get_args(Surface))
        assert {value for _, value in _map("machine_host")[1]} <= set(get_args(Host))
        assert {value for _, value in _map("machine_source")[1]} <= set(get_args(Source))
        assert {value for _, value in _map("machine_method")[1]} <= set(get_args(Method))

    @pytest.mark.parametrize(
        ("request_uri", "route"),
        [
            ("/", "home"),
            ("/?utm_source=x", "home"),
            ("/schriftkunde", "schriftkunde"),
            ("/schriftkunde/", "schriftkunde"),
            ("/lesen", "lesen"),
            ("/lesen/vergleichen?text=wortmarke", "vergleichen"),
            ("/quiz", "quiz"),
            ("/tafel?quelle=v0-loth-1866", "tafel"),
            ("/schreiben", "schreiben"),
            ("/schreiben/uebungsblatt", "uebungsblatt"),
            ("/federprobe?text=lesen", "federprobe"),
            ("/impressum", "impressum"),
            ("/statistik", "statistik"),
            ("/statistik/", "statistik"),
            # The 301 to /statistik names no page.
            ("/stats", "other"),
            ("/lehrbuch", "lehrbuch"),
            ("/robots.txt", "robots"),
            ("/llms.txt", "llms"),
            ("/sitemap.xml", "sitemap"),
            ("/assets/index-abc.js", "static"),
            ("/og.png", "static"),
            ("/favicon.ico", "static"),
            ("/fonts/x.woff2?v=1", "static"),
            ("/site.webmanifest", "static"),
            # A dot in the query string never makes a page static.
            ("/federprobe?text=z.B.png", "federprobe"),
            ("/admin", "other"),
            ("/index.html", "other"),
            ("/.well-known/llms.txt", "other"),
            ("/kurrentschrift-indexnow-5d1c9b2e7a4f8c31.txt", "other"),
            ("/a/b/c", "other"),
        ],
    )
    def test_the_route_is_a_name_never_the_path(self, request_uri: str, route: str) -> None:
        assert evaluate("machine_route", request_uri) == route

    def test_the_ten_pages_have_the_apis_names(self) -> None:
        """nginx's page names are the API's PAGE_ROUTES names: a page read is one row whoever wrote it."""
        from api.machine_reads import PAGE_ROUTES

        api_pages = {route for _, route in PAGE_ROUTES}
        nginx_pages = {value for _, value in _map("machine_route")[1]} - {
            "static",
            "robots",
            "sitemap",
            "llms",
            "other",
            "lehrbuch",
        }
        assert nginx_pages == api_pages

    @pytest.mark.parametrize(
        ("bot", "route", "surface"),
        [
            ("1", "impressum", "page"),
            ("0", "impressum", "shell"),
            ("1", "robots", "machine_file"),
            ("0", "sitemap", "machine_file"),
            ("1", "lehrbuch", "page"),
            ("0", "other", "other"),
        ],
    )
    def test_a_prerendered_crawler_is_never_called_a_shell_read(self, bot: str, route: str, surface: str) -> None:
        assert evaluate("machine_surface", f"{bot}:{route}") == surface

    def test_the_surface_follows_who_gets_the_prerendered_page(self) -> None:
        source, _ = _map("machine_surface")
        assert source == "$is_bot:$machine_route"

    def test_the_hosts_are_the_sites(self) -> None:
        assert evaluate("machine_host", "kurrentschrift.ink") == "kurrentschrift.ink"
        assert evaluate("machine_host", "kurrentschrift-app-661695800706.europe-west4.run.app") == "other"


class TestWhoWritesTheLine:
    @pytest.mark.parametrize("user_agent", BROWSERS + IN_APP_BROWSERS)
    @pytest.mark.parametrize("request_uri", ["/", "/quiz", "/federprobe?text=x", "/robots.txt", "/quiz/", "/lehrbuch"])
    def test_a_browser_never_writes_one(self, user_agent: str, request_uri: str) -> None:
        assert is_bot(user_agent) == "0", user_agent
        assert not writes_a_line(user_agent=user_agent, request_uri=request_uri)

    def test_a_shell_served_crawler_writes_one(self) -> None:
        """A vendor the table names that has no token in `$is_bot` gets the shell, and a line."""
        assert is_bot(PETALBOT) == "0"
        assert writes_a_line(user_agent=PETALBOT, request_uri="/schriftkunde")

    def test_static_assets_are_never_written(self) -> None:
        assert not writes_a_line(user_agent="Mozilla/5.0 (compatible; AhrefsBot/7.0)", request_uri="/assets/a.js")
        assert not writes_a_line(user_agent=GOOGLEBOT, request_uri="/favicon.ico", category="Search Engine Crawler")
        assert not writes_a_line(user_agent="Twitterbot/1.0", request_uri="/og.png", category="Page Preview")

    @pytest.mark.parametrize("request_uri", ["/robots.txt", "/llms.txt", "/sitemap.xml", "/quiz/", "/lehrbuch"])
    def test_what_nginx_answers_itself_for_a_crawler_is_written(self, request_uri: str) -> None:
        """robots.txt, llms.txt, sitemap.xml and the 301s never reach the API."""
        assert writes_a_line(user_agent=GOOGLEBOT, request_uri=request_uri)
        assert writes_a_line(user_agent="Twitterbot/1.0", request_uri=request_uri)

    def test_the_gates_refusal_of_a_crawler_is_written(self) -> None:
        assert writes_a_line(user_agent=GOOGLEBOT, request_uri="/impressum")

    def test_every_proxied_hop_is_nginxs_line_too(self) -> None:
        """nginx writes every hop — a 200, a 504 after its read timeout, a 499 abandoned hop, a retried "502, 200",
        a refusal by the API zone's edge — because whether and how it proxied is not in the map's key at all. The
        API's own line of the hop shares nginx's id (X-Hop-Id), and the base view keeps nginx's row, so a hop
        counts once with the status the crawler got (test_machine_reads.py TestOneLinePerHop)."""
        source, _ = _map("log_machine_read")
        assert source == "$request_method|$machine_route|$is_bot|$machine_agent|$machine_category|$own_uptime_check"
        assert "upstream" not in source
        assert writes_a_line(user_agent=GOOGLEBOT, request_uri="/impressum")

    def test_no_ack_header_is_left(self) -> None:
        """The API's former X-Machine-Read note became pointless once nginx writes every hop."""
        assert "X-Machine-Read" not in CONF
        import api.machine_reads as machine_reads

        assert not hasattr(machine_reads, "WRITTEN_HEADER")

    def test_a_verdict_alone_makes_a_machine_read(self) -> None:
        assert writes_a_line(user_agent="SomeBot/1.0", request_uri="/quiz", category="Monitoring & Analytics")
        assert writes_a_line(user_agent="SomeBot/1.0", request_uri="/quiz", category="verified")

    @pytest.mark.parametrize("request_uri", ["/robots.txt", "/impressum", "/lehrbuch"])
    def test_a_head_probe_is_never_written(self, request_uri: str) -> None:
        """Same rule as the API: a probe fetches nothing, and the read that follows is the one counted."""
        assert not writes_a_line(user_agent=GOOGLEBOT, request_uri=request_uri, method="HEAD")

    @pytest.mark.parametrize("category", ["", "Monitoring & Analytics", "verified"])
    def test_the_sites_own_uptime_check_is_never_written(self, category: str) -> None:
        """Whatever Cloudflare calls the monitor: the site does not count itself."""
        assert _map("own_uptime_check")[0] == "$request_uri|$http_user_agent"
        assert not writes_a_line(user_agent=UPTIME_CHECK, request_uri="/index.html", category=category)

    def test_only_the_check_itself_is_left_out(self) -> None:
        """A monitor on any other page is somebody else's, and a crawler on /index.html is a reader."""
        assert writes_a_line(user_agent=UPTIME_CHECK, request_uri="/", category="Monitoring & Analytics")
        assert writes_a_line(user_agent=GOOGLEBOT, request_uri="/index.html", category="Search Engine Crawler")


class TestTheLogLine:
    def _format(self) -> str:
        match = re.search(r"^log_format machine_read escape=json '([^']*)';$", CONF, re.MULTILINE)
        assert match, "app/nginx.conf has no `log_format machine_read escape=json '…';` line"
        return match.group(1)

    def test_its_keys_are_the_apis(self) -> None:
        keys = re.findall(r'"([a-z_]+)":', self._format())
        fields = {field.alias or name for name, field in MachineRead.model_fields.items()}
        required = {field.alias or name for name, field in MachineRead.model_fields.items() if field.is_required()}
        assert required <= set(keys) <= fields
        assert '"service":"kurrentschrift-app"' in self._format()
        assert '"writer":"nginx"' in self._format()

    def test_it_names_no_raw_request_value(self) -> None:
        variables = set(re.findall(r"\$([a-z_]+)", self._format()))
        allowed = {"request_id", "status"} | {name for name in variables if name.startswith("machine_")}
        assert variables <= allowed, variables - allowed
        for raw in ("remote_addr", "http_user_agent", "request_uri", "uri", "args", "http_referer", "seo_hop_proof"):
            assert raw not in variables

    def test_a_rendered_line_is_one_the_model_accepts(self) -> None:
        """Fill the format the way nginx would for a crawler on robots.txt and validate it as the API's model."""
        values = {
            "machine_source": "live",
            "request_id": "0123456789abcdef0123456789abcdef",
            "machine_agent": evaluate("machine_agent", evaluate("machine_who", GOOGLEBOT)),
            "machine_kind": evaluate("machine_kind", evaluate("machine_who", GOOGLEBOT)),
            "machine_category": "",
            "machine_surface": evaluate("machine_surface", f"{is_bot(GOOGLEBOT)}:robots"),
            "machine_route": evaluate("machine_route", "/robots.txt"),
            "machine_host": "kurrentschrift.ink",
            "machine_method": "GET",
            "status": "200",
        }
        rendered = re.sub(r"\$([a-z_]+)", lambda m: values[m.group(1)], self._format())
        line = json.loads(rendered)
        if line["verified_category"] == "":
            del line["verified_category"]
        model = MachineRead.model_validate(line)
        assert (model.writer, model.surface, model.route, model.assistant) == (
            "nginx",
            "machine_file",
            "robots",
            "google",
        )

    def test_one_access_log_at_http_level_and_none_in_a_server_block(self) -> None:
        """Same-level access_log directives add up; a server-level one would replace the image's combined log."""
        top_level = [line for line in CONF.splitlines() if line.startswith("access_log ")]
        assert top_level == ["access_log /var/log/nginx/access.log machine_read if=$log_machine_read;"]
        indented = re.findall(r"^\s+access_log\s+([^;]+);", CONF, re.MULTILINE)
        assert set(indented) <= {"off"}, indented

    def test_the_hop_tells_the_api_which_site_host_was_asked(self) -> None:
        body = re.search(r"location @seo_proxy \{(.*?)\n    \}", CONF, re.DOTALL)
        assert body, "app/nginx.conf has no @seo_proxy location"
        assert "proxy_set_header X-Forwarded-Host $host;" in body.group(1)

    def test_the_hop_hands_the_api_its_own_line_id(self) -> None:
        """The API's line of a hop takes nginx's `$request_id`, which is this file's `line_id`, so a hop both
        writers wrote collapses into one row in the base view."""
        body = re.search(r"location @seo_proxy \{(.*?)\n    \}", CONF, re.DOTALL)
        assert body
        assert "proxy_set_header X-Hop-Id $request_id;" in body.group(1)
        assert '"line_id":"$request_id"' in CONF

    def test_the_hop_verdict_is_the_closed_category(self) -> None:
        """The copy nginx vouches for under the proof is a value of the closed list, never the raw header."""
        assert dict(_map("hop_bot_category")[1]) == {"default": "", "live": "$machine_category"}


def _api_line(headers: dict[str, str], path: str = "/seo-proxy/impressum", host: str = "api.kurrentschrift.ink"):
    from starlette.requests import Request

    raw = [(b"host", host.encode())] + [(k.lower().encode(), v.encode()) for k, v in headers.items()]
    request = Request({"type": "http", "method": "GET", "path": path, "query_string": b"", "headers": raw})
    return classify(request, 200)


class TestAForgedVerdictLandsUnverified:
    """The two doors a client could carry a verdict of its own through, end to end (statistics plan §9 S13 b/c)."""

    @pytest.fixture(autouse=True)
    def _secret(self, monkeypatch):
        monkeypatch.setattr(settings, "seo_hop_secret", HOP_SECRET)

    # Every way into the container except the edge itself (gate match on the site host), where the Transform
    # Rule has already overwritten or removed the client's header.
    @pytest.mark.parametrize(
        ("gate_match", "host"),
        [
            ("0", "kurrentschrift.ink"),
            ("0", "kurrentschrift-app-661695800706.europe-west4.run.app"),
            ("1", "kurrentschrift-app-661695800706.europe-west4.run.app"),
        ],
    )
    def test_off_the_edge_nginx_sends_no_verdict_and_the_api_writes_none(self, gate_match: str, host: str) -> None:
        """A forged X-Verified-Bot-Category that did not pass the Transform Rule: nginx's hop carries the proof,
        but no verdict and `synthetic` — so the API's line is unverified and does not count in public."""
        source = evaluate("machine_source", f"{gate_match}:{host}")
        assert source == "synthetic"
        category = evaluate("hop_bot_category", source)
        assert category == ""
        headers = {"User-Agent": "Mozilla/5.0 (compatible; AhrefsBot/7.0)", "X-Prerender-Proof": HOP_SECRET}
        headers["X-Prerender-Source"] = source
        line = _api_line(headers)
        assert line is not None
        assert (line.verified_category, line.source) == (None, "synthetic")

    @pytest.mark.skipif(shutil.which("node") is None, reason="needs node to run the Worker module")
    def test_through_the_apex_worker_the_api_sees_no_verdict(self, tmp_path: Path) -> None:
        """The Worker's subrequest skips the Transform Rule; it deletes the client's verdict and hop headers, so
        what reaches the API is an unverified, unproven read."""
        harness = """
const { default: worker } = await import(process.argv[1]);
let seen;
globalThis.fetch = async (url, init) => { seen = { url, headers: Object.fromEntries(init.headers) }; return new Response('ok'); };
const request = new Request('https://kurrentschrift.ink/api/seo-proxy/impressum', { headers: JSON.parse(process.argv[2]) });
await worker.fetch(request, {});
console.log(JSON.stringify(seen));
"""
        module = tmp_path / "worker.mjs"
        module.write_text(WORKER.read_text(encoding="utf-8"), encoding="utf-8")
        forged = {
            "User-Agent": "Mozilla/5.0 (compatible; AhrefsBot/7.0)",
            "X-Verified-Bot-Category": "Search Engine Crawler",
            "X-Prerender-Bot-Category": "Search Engine Crawler",
            "X-Prerender-Source": "live",
            "X-Prerender-Proof": HOP_SECRET,
        }
        result = subprocess.run(
            ["node", "--input-type=module", "-e", harness, module.as_uri(), json.dumps(forged)],
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
        seen = json.loads(result.stdout)
        path = seen["url"].removeprefix("https://api.kurrentschrift.ink")
        line = _api_line(seen["headers"], path=path)
        assert line is not None
        assert (line.verified_category, line.source, line.assistant) == (None, "synthetic", "ahrefs")
