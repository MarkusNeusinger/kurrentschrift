"""The site's crawler path in app/nginx.conf, held against people, preview fetchers and its two watchers.

`map $http_user_agent $is_bot` decides who gets the prerendered page instead of the app, and nothing shows a
wrong entry: a person it matches is served a page without the app and without its analytics, and a preview
fetcher it misses gets the empty shell, so every link shared in that app shows the home page's title. The map is
anyplot's block byte for byte (docs/reference/crawler-richtlinie.md §3), and so are the lists below, from
anyplot's `tests/unit/api/test_analytics_event_proxy.py` and `test_machine_reads_nginx.py`: the in-app browsers no
entry may match, the preview fetchers that must still match.

The map is read from the shipped file and evaluated the way nginx does (exact keys first, then the regexes in
order, first match wins, `~*` case-insensitive), with Python's `re` standing in for PCRE: the entries use nothing
whose meaning differs between the two. Whether nginx accepts the file is the `app-image` job's in
`.github/workflows/ci.yml`, which boots the real image and runs `nginx -t`.

The same evaluator holds the hop headers of the statistics plan (docs/proposals/statistik-seite.md §3): the
verdict copy, `live`/`synthetic` and the `SEO_HOP_SECRET` proof that `@seo_proxy` sets, the image that renders
the proof, the deploy that attaches it, and the apex Worker that deletes a client's copies.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from api.analytics import AI_AGENTS, detect_ai_agent
from api.routers.seo import ROBOTS_TXT as API_ROBOTS_TXT


ROOT = Path(__file__).resolve().parent.parent
CONF = (ROOT / "app" / "nginx.conf").read_text(encoding="utf-8")
SITE_ROBOTS = ROOT / "app" / "public" / "robots.txt"
APP_CLOUDBUILD = ROOT / "app" / "cloudbuild.yaml"
BOT_CHECK = ROOT / ".github" / "workflows" / "bot-serving-check.yml"


def _map(variable: str) -> tuple[str, list[tuple[str, str]]]:
    """(source, entries) of `map <source> $<variable> { … }`, comments dropped, quotes removed."""
    block = re.search(r"^map (\S+|\"[^\"]*\") \$" + variable + r" \{\n(.*?)^\}", CONF, re.MULTILINE | re.DOTALL)
    assert block, f"app/nginx.conf has no map for ${variable}"
    entries = []
    for line in block.group(2).splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        assert line.endswith(";"), f"map line without a closing semicolon: {line!r}"
        body = line[:-1]
        if body.startswith('"'):
            quoted = re.match(r'"((?:[^"\\]|\\.)*)"\s+(.*)$', body)
            assert quoted, f"unbalanced quotes in map key: {line!r}"
            # nginx's tokenizer unescapes only \", \' and \\ inside a quoted string.
            key, value = re.sub(r"\\([\"'\\])", r"\1", quoted.group(1)), quoted.group(2)
        else:
            # An unquoted key may hold an escaped space (`~*microsoft\ teams`); the value never does.
            key, value = body.rsplit(None, 1)
        if len(value) >= 2 and value.startswith('"') and value.endswith('"'):
            value = value[1:-1]
        entries.append((key, value))
    return block.group(1).strip('"'), entries


def evaluate(variable: str, source_value: str) -> str:
    """The value nginx gives `$<variable>` for one value of the map's source."""
    _, entries = _map(variable)
    default = dict(entries).get("default", "")
    exact = {key.lower(): value for key, value in entries if key != "default" and not key.startswith("~")}
    if source_value.lower() in exact:
        return exact[source_value.lower()]
    for key, value in entries:
        if not key.startswith("~"):
            continue
        pattern, flags = (key[2:], re.IGNORECASE) if key.startswith("~*") else (key[1:], 0)
        match = re.search(pattern, source_value, flags)
        if match:
            for number, group in enumerate(match.groups(), start=1):
                value = value.replace(f"${number}", group or "")
            return value
    return default


def is_bot(user_agent: str) -> str:
    return evaluate("is_bot", user_agent)


BROWSERS = [
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 "
    "Safari/537.36 Edg/150.0.0.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 15_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/19.0 "
    "Safari/605.1.15",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 19_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/19.0 "
    "Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:145.0) Gecko/20100101 Firefox/145.0",
    "Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0 Mobile Safari/537.36",
    # Sogou's own browser, which people use; its spider is named by the full token in AI_AGENTS only.
    "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/88.0 Mobile Safari/537.36 "
    "SogouMobileBrowser/5.38.6",
    "",
]

# A person reading the page inside an app: the app's in-app browser is Safari or Chrome with the app's own name
# appended. An `$is_bot` entry that names the app, not its preview fetcher, answers that person with the
# prerendered page, and nothing shows it.
IN_APP_BROWSERS = [
    # Snapchat on iOS, as reported from a live request, and the shape its Android WebView takes.
    "Mozilla/5.0 (iPhone; CPU iPhone OS 13_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
    "Version/13.0.3 Mobile/15E148 Snapchat/10.72.0.2 (like Safari/604.1)",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8 Build/AP2A.240805.005; wv) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Version/4.0 Chrome/127.0.6533.103 Mobile Safari/537.36 Snapchat/12.92.0.46 (Pixel 8; Android 14; gzip)",
    # Facebook and Instagram.
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 "
    "[FBAN/FBIOS;FBAV/470.0.0.37.103;FBDV/iPhone14,5;FBMD/iPhone;FBSN/iOS;FBSV/17.5;FBLC/en_US]",
    "Mozilla/5.0 (Linux; Android 14; SM-S918B Build/UP1A.231005.007; wv) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Version/4.0 Chrome/126.0.6478.134 Mobile Safari/537.36 [FB_IAB/FB4A;FBAV/470.0.0.37.103;]",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 "
    "Instagram 339.0.3.12.91 (iPhone14,5; iOS 17_5; en_US; en; scale=3.00; 1170x2532; 619461904)",
    # X, LinkedIn, Pinterest and Telegram.
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 "
    "Twitter for iPhone/10.50",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 "
    "[LinkedInApp]/9.29.8291",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 "
    "[Pinterest/iOS]",
    "Mozilla/5.0 (Linux; Android 14; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.134 Mobile "
    "Safari/537.36 Telegram-Android/11.0.0 (Samsung SM-S918B; Android 14; SDK 34; HIGH)",
]

# The fetchers the same apps send for a link's preview: these read no JavaScript and need the prerendered page.
PREVIEW_FETCHERS = [
    "Snap URL Preview Service; bot; snapchat; https://developers.snap.com/robots",
    "WhatsApp/2.23.18.78 i",
    # Signal signs as WhatsApp without a full version.
    "WhatsApp/2",
    "Mozilla/5.0 (Windows NT 6.1; WOW64) SkypeUriPreview Preview/0.5 skype-url-preview@microsoft.com",
    "TelegramBot (like TwitterBot)",
    "Slackbot-LinkExpanding 1.0 (+https://api.slack.com/robots)",
    "Mozilla/5.0 (compatible; Discordbot/2.0; +https://discordapp.com)",
    "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)",
    "Twitterbot/1.0",
    "LinkedInBot/1.0 (compatible; Mozilla/5.0; Apache-HttpClient +http://www.linkedin.com)",
    "Tumblr/14.0.835.186",
    "http.rb/5.1.1 (Mastodon/4.2.0; +https://mastodon.social/)",
    # Apple's Messages borrows two crawlers' names at once.
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_1) AppleWebKit/601.2.4 (KHTML, like Gecko) Version/9.0.1 "
    "Safari/601.2.4 facebookexternalhit/1.1 Facebot Twitterbot/1.0",
]

SEO_CRAWLERS = [
    "Mozilla/5.0 (compatible; SemrushBot/7~bl; +http://www.semrush.com/bot.html)",
    "Mozilla/5.0 (compatible; AhrefsBot/7.0; +http://ahrefs.com/robot/)",
    "Mozilla/5.0 (compatible; DataForSeoBot/1.0; +https://dataforseo.com/dataforseo-bot)",
    "Mozilla/5.0 (compatible; MJ12bot/v1.4.8; http://mj12bot.com/)",
    "Mozilla/5.0 (compatible; DotBot/1.2; +https://opensiteexplorer.org/dotbot; help@moz.com)",
    "Mozilla/5.0 (compatible; HaloBot/1.0; +https://www.haloscan.com/bot)",
]

LIGHTHOUSE = (
    "Mozilla/5.0 (Linux; Android 11; moto g power (2022)) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/150.0.0.0 Mobile Safari/537.36 Chrome-Lighthouse"
)


# ---------------------------------------------------------------- the map


def test_the_map_names_bots_by_their_user_agent_alone() -> None:
    """The shape the evaluator relies on: one source, a default of 0, and every entry a case-blind regex for 1."""
    source, entries = _map("is_bot")
    assert source == "$http_user_agent"
    assert dict(entries)["default"] == "0"
    others = [(key, value) for key, value in entries if key != "default"]
    assert others, "the map has no entries — the parse is wrong, not the file"
    assert all(key.startswith("~*") and value == "1" for key, value in others), others


@pytest.mark.parametrize("user_agent", BROWSERS)
def test_a_browser_gets_the_app(user_agent: str) -> None:
    assert is_bot(user_agent) == "0", f"{user_agent!r} is a person's browser and would be served the prerendered page"


@pytest.mark.parametrize("user_agent", IN_APP_BROWSERS)
def test_a_person_in_an_in_app_browser_is_no_crawler(user_agent: str) -> None:
    assert is_bot(user_agent) == "0", (
        f"{user_agent!r} is an app's in-app browser, a person, and `$is_bot` matches it: they get the prerendered "
        "page instead of the app. Name the app's preview fetcher in the map, not the app."
    )


@pytest.mark.parametrize("user_agent", PREVIEW_FETCHERS)
def test_a_preview_fetcher_gets_the_prerendered_page(user_agent: str) -> None:
    assert is_bot(user_agent) == "1", (
        f"{user_agent!r} fetches a link's preview and reads no JavaScript: without `$is_bot` it gets the empty "
        "shell, and every shared link shows the home page's title."
    )


def test_no_entry_names_an_app_whose_fetcher_signs_otherwise() -> None:
    """Snap's fetcher signs as "Snap URL Preview Service" and Signal's as WhatsApp: the apps' names match people."""
    assert is_bot("Snapchat/12.92.0.46") == "0"
    assert is_bot("Signal-Desktop/7.20.0") == "0"


@pytest.mark.parametrize("user_agent", SEO_CRAWLERS)
def test_an_seo_crawler_is_served_by_its_token(user_agent: str) -> None:
    """And counted by the same token: the `seo` rows of AI_AGENTS name it on the bot site."""
    assert is_bot(user_agent) == "1"
    detected = detect_ai_agent(user_agent)
    assert detected is not None and detected[1] == "seo", detected


def test_every_seo_row_of_the_vendor_table_has_its_token_in_the_map() -> None:
    """A new SEO vendor in AI_AGENTS that the map does not serve would be counted but get the empty shell."""
    seo_tokens = [token for token, _vendor, kind in AI_AGENTS if kind == "seo"]
    assert seo_tokens, "AI_AGENTS has no `seo` row — was the kind renamed?"
    for token in seo_tokens:
        assert is_bot(f"Mozilla/5.0 (compatible; {token}/1.0)") == "1", token


def test_a_speed_test_measures_the_app() -> None:
    """Lighthouse drives a real browser to measure the page a person gets; the prerendered page is not that page."""
    assert is_bot(LIGHTHOUSE) == "0"


# ---------------------------------------------------------------- the hop


def test_the_crawler_hop_gives_up_long_before_nginxs_minute() -> None:
    """One instance, 80 slots shared with people: a hanging API must not hold them for 60 s each."""
    blocks = dict(re.findall(r"^    location ([^{\n]+?) *\{(.*?)\n    \}", CONF, re.DOTALL | re.MULTILINE))
    hop = blocks["@seo_proxy"]
    assert "proxy_connect_timeout 3s;" in hop
    assert "proxy_read_timeout 10s;" in hop
    # Without it a timed-out GET goes to the API's next address, 10 s more for each one.
    assert "proxy_next_upstream_timeout 10s;" in hop


# ---------------------------------------------------------------- the hop headers (statistics plan §3, PR 2)
#
# The API will count a crawler read as `live` and believe its copied verdict only on a hop that carries the proof
# (docs/proposals/statistik-seite.md §3 parts 3 and 5). Four files hold that together and none sees the others:
# nginx.conf sets the headers, seo-hop.conf.template holds the secret, the Dockerfile renders it, cloudbuild
# attaches it; the apex Worker deletes the client's copies on the one path the Transform Rules skip.

HOP_HEADERS = {
    "X-Prerender-Bot-Category": "$hop_bot_category",
    "X-Prerender-Source": "$machine_source",
    "X-Prerender-Proof": "$seo_hop_proof",
}
HOP_TEMPLATE = ROOT / "app" / "seo-hop.conf.template"
GATE_TEMPLATE = ROOT / "app" / "origin-gate.conf.template"
APP_DOCKERFILE = ROOT / "app" / "Dockerfile"
WORKER = ROOT / "infra" / "cloudflare" / "kurrentschrift-api-proxy.js"
EDGE_HOST = "kurrentschrift.ink"
RUN_APP_HOSTS = (
    "kurrentschrift-app-661695800706.europe-west4.run.app",
    "kurrentschrift-app-abc123xyz-ez.a.run.app",
    "candidate---kurrentschrift-app-661695800706.europe-west4.run.app",
)


def _code(text: str) -> str:
    """Comment lines dropped: prose that names a directive is not one."""
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))


def _proxying_locations() -> dict[str, str]:
    """Every `location` of nginx.conf that hands a request on, by its head, comments dropped.

    A brace counter rather than an indentation pattern, so a location nested or indented differently is still
    found — a hop the regex missed would be a hop no test asks about.
    """
    code = _code(CONF)
    blocks: dict[str, str] = {}
    for match in re.finditer(r"^\s*location\s+([^{\n]+?)\s*\{", code, re.MULTILINE):
        depth = 0
        for i in range(match.end() - 1, len(code)):
            if code[i] == "{":
                depth += 1
            elif code[i] == "}":
                depth -= 1
                if depth == 0:
                    blocks[match.group(1)] = code[match.end() : i]
                    break
    return {head: body for head, body in blocks.items() if re.search(r"^\s*proxy_pass\s", body, re.MULTILINE)}


def test_every_hop_sets_the_three_headers_itself() -> None:
    """`proxy_set_header` replaces a client-sent header of the same name; without it nginx would forward the
    crawler's own `X-Prerender-*` to the API untouched, and a forged `live` would arrive looking like ours."""
    hops = _proxying_locations()
    assert "@seo_proxy" in hops, sorted(hops)
    for head, body in hops.items():
        for header, value in HOP_HEADERS.items():
            line = re.escape(f"proxy_set_header {header} {value};")
            assert re.search(rf"^\s*{line}$", body, re.MULTILINE), (
                f"`location {head}` proxies without `proxy_set_header {header} {value};`"
            )


def test_the_hop_names_its_proof_nowhere_but_the_header() -> None:
    """The rendered proof is the secret itself: a `log_format`, `add_header` or `return` that named it would
    publish what the API trusts. nginx.conf is copied verbatim, never rendered, so a `${SEO_HOP_SECRET}` there
    would reach nginx as an unknown variable and the container would not boot."""
    code = _code(CONF)
    uses = [line.strip() for line in code.splitlines() if "$seo_hop_proof" in line]
    assert uses == ["proxy_set_header X-Prerender-Proof $seo_hop_proof;"] * len(_proxying_locations()), uses
    assert "SEO_HOP_SECRET" not in code


def test_the_source_map_reads_the_gate_verdict_and_the_host() -> None:
    source, _ = _map("machine_source")
    assert source == "$origin_gate_match:$host"
    template = _code(GATE_TEMPLATE.read_text(encoding="utf-8"))
    assert re.search(r"^map \S+ \$origin_gate_match \{", template, re.MULTILINE), (
        "app/origin-gate.conf.template no longer defines $origin_gate_match, which the source map reads — nginx "
        "refuses to start on an unknown variable"
    )


def test_a_read_through_the_edge_is_live() -> None:
    assert evaluate("machine_source", f"1:{EDGE_HOST}") == "live"


def test_without_the_edges_secret_nothing_is_live() -> None:
    """The domain mapping answers without Cloudflare too, and with the gate rolled back nothing refuses that
    caller — so the host alone must never make a read `live`."""
    assert evaluate("machine_source", f"0:{EDGE_HOST}") == "synthetic"
    assert evaluate("machine_source", ":") == "synthetic"


@pytest.mark.parametrize("host", RUN_APP_HOSTS)
@pytest.mark.parametrize("match", ["0", "1"])
def test_the_raw_origin_is_synthetic_even_with_the_secret(host: str, match: str) -> None:
    """The deploy smoke and the daily bot check carry the origin secret (they must, to pass the armed gate) and
    knock on `run.app` with crawler user agents — about 600 reads in 28 days that are not readers."""
    assert evaluate("machine_source", f"{match}:{host}") == "synthetic"


def test_the_verdict_travels_only_beside_a_live_read() -> None:
    """Off the edge the caller writes X-Verified-Bot-Category itself, and the hop would carry it next to a genuine
    proof; only through the edge has the Transform Rule overwritten or removed it."""
    source, entries = _map("hop_bot_category")
    assert source == "$machine_source"
    # The closed list of tests/test_machine_reads_nginx.py, never the raw header (PR 3 closed it).
    assert dict(entries) == {"default": "", "live": "$machine_category"}
    assert evaluate("hop_bot_category", "live") == "$machine_category"
    for host in (EDGE_HOST, *RUN_APP_HOSTS):
        # A client-sent verdict on any read that is not live: the category nginx forwards is empty, i.e. no header.
        source_value = evaluate("machine_source", f"0:{host}")
        assert evaluate("hop_bot_category", source_value) == "", host
    for host in RUN_APP_HOSTS:
        assert evaluate("hop_bot_category", evaluate("machine_source", f"1:{host}")) == "", host


def test_the_proof_is_rendered_from_the_environment_and_nowhere_else() -> None:
    template = _code(HOP_TEMPLATE.read_text(encoding="utf-8"))
    assert template.count("${SEO_HOP_SECRET}") == 1, "the hop secret belongs in exactly one place of the template"
    assert re.search(r'^map \$host \$seo_hop_proof \{\n\s+default\s+"\$\{SEO_HOP_SECRET\}";\n\}', template, re.M), (
        "app/seo-hop.conf.template does not define $seo_hop_proof as the rendered secret"
    )
    assert "SEO_HOP_SECRET" not in _code(GATE_TEMPLATE.read_text(encoding="utf-8"))


def test_the_image_renders_the_proof_and_boots_without_it() -> None:
    """envsubst substitutes only names that exist in the environment AND pass NGINX_ENVSUBST_FILTER: a name
    missing from either leaves `${SEO_HOP_SECRET}` as a literal, which nginx reads as an unknown variable."""
    dockerfile = APP_DOCKERFILE.read_text(encoding="utf-8")
    assert re.search(r"^COPY .*seo-hop\.conf\.template /etc/nginx/templates/\S+\.conf\.template$", dockerfile, re.M)
    assert re.search(r'^ENV SEO_HOP_SECRET=""$', dockerfile, re.MULTILINE), (
        'app/Dockerfile must default SEO_HOP_SECRET to "" so a service without the secret still boots'
    )
    found = re.search(r'NGINX_ENVSUBST_FILTER="([^"]+)"', dockerfile)
    assert found, "app/Dockerfile sets no NGINX_ENVSUBST_FILTER"
    # The entrypoint applies it as an awk ERE to each environment NAME; these patterns mean the same in `re`.
    name_filter = re.compile(found.group(1))
    for name in ("ORIGIN_GATE", "ORIGIN_SECRET", "SEO_HOP_SECRET"):
        assert name_filter.search(name), f"NGINX_ENVSUBST_FILTER leaves {name} unrendered"
    for name in ("HOST", "HOSTNAME", "PATH", "URI", "SEO_HOP_SECRET_OLD", "MY_ORIGIN_SECRET"):
        assert not name_filter.search(name), f"NGINX_ENVSUBST_FILTER would substitute {name}"


def test_the_deploy_attaches_the_proof_without_stripping_the_gate_secret() -> None:
    build = APP_CLOUDBUILD.read_text(encoding="utf-8")
    assert '- "--update-secrets=SEO_HOP_SECRET=SEO_HOP_SECRET:latest"' in build
    # `--set-secrets` replaces the whole set and would drop ORIGIN_SECRET, attached by hand when the gate is armed.
    assert "--set-secrets" not in _code(build)


def test_the_worker_deletes_every_hop_header_before_it_forwards() -> None:
    """A Worker subrequest skips the zone's Transform Rules, so the apex path would forward a client-written
    verdict as is; it must read as unverified and never as a hop (statistics plan §3 part 2)."""
    worker = _code(WORKER.read_text(encoding="utf-8"))
    fetch_at = worker.index("return fetch(")
    for header in ("X-Verified-Bot-Category", *HOP_HEADERS, "X-Hop-Id"):
        delete = f"headers.delete('{header}');"
        assert delete in worker, f"the apex Worker does not delete {header}"
        assert worker.index(delete) < fetch_at, f"the apex Worker deletes {header} only after it forwards"
    assert not re.search(r"headers\.(set|append)\('X-(Verified|Prerender)-", worker)


_WORKER_HARNESS = """
const { default: worker } = await import(process.argv[1]);
let seen;
globalThis.fetch = async (url, init) => { seen = { url, headers: Object.fromEntries(init.headers) }; return new Response('ok'); };
const request = new Request('https://kurrentschrift.ink/api/seo-proxy/quiz', { headers: JSON.parse(process.argv[2]) });
await worker.fetch(request, {});
console.log(JSON.stringify(seen));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node to run the Worker module")
def test_the_worker_forwards_none_of_a_forged_hop(tmp_path: Path) -> None:
    """The same, run: the mirrored module itself with a stub `fetch`, a forged header of each kind in."""
    module = tmp_path / "worker.mjs"
    module.write_text(WORKER.read_text(encoding="utf-8"), encoding="utf-8")
    forged = {
        "X-Verified-Bot-Category": "Search Engine Crawler",
        **dict.fromkeys(HOP_HEADERS, "live"),
        "X-Hop-Id": "0123456789abcdef0123456789abcdef",
        "X-Keep": "1",
    }
    result = subprocess.run(
        ["node", "--input-type=module", "-e", _WORKER_HARNESS, module.as_uri(), json.dumps(forged)],
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    seen = json.loads(result.stdout)
    assert seen["url"] == "https://api.kurrentschrift.ink/seo-proxy/quiz"
    sent = {name.lower() for name in seen["headers"]}
    assert "x-keep" in sent, "the stub saw no headers at all — the harness, not the Worker, is broken"
    assert not sent & {name.lower() for name in forged if name != "X-Keep"}, sorted(sent)


# ---------------------------------------------------------------- the watchers


def test_the_watchers_know_robots_txt_by_a_line_only_the_site_file_has() -> None:
    """The deploy smoke and the daily check prove that robots.txt came from nginx's `location =` bypass.

    The marker therefore has to be a line of the site's file and of nothing a misrouted request could get
    instead: the API's own robots.txt (it shares `User-agent: *`), the prerendered 404 or the SPA shell.
    """
    smoke = re.findall(r"\$\$URL/robots\.txt\" \| grep -qF '([^']+)'", APP_CLOUDBUILD.read_text(encoding="utf-8"))
    daily = re.findall(r"\"\$ORIGIN/robots\.txt\"\s+\"([^\"]+)\"", BOT_CHECK.read_text(encoding="utf-8"))
    assert len(smoke) == 1 and len(daily) == 1, (smoke, daily)
    assert smoke == daily, "the two watchers look for different robots.txt lines"
    marker = smoke[0]
    assert marker in SITE_ROBOTS.read_text(encoding="utf-8").splitlines()
    for elsewhere in (
        API_ROBOTS_TXT,
        (ROOT / "app" / "prerender" / "404.html").read_text(encoding="utf-8"),
        (ROOT / "app" / "index.html").read_text(encoding="utf-8"),
    ):
        assert marker not in elsewhere


def _fetcher_loop(text: str) -> list[str]:
    """The user agents of the check's one written-out `for ua in \\` list, one for every line of it."""
    loop = re.search(r"for ua in \\\n(.*?)\n\s+do\n", text, re.DOTALL)
    assert loop, "bot-serving-check.yml has no `for ua in \\` list of user-directed fetchers"
    fetchers = re.findall(r'^\s+"([^"]+)"(?: \\)?$', loop.group(1), re.MULTILINE)
    assert fetchers and len(fetchers) == len(loop.group(1).splitlines()), f"a line of the list was not read: {fetchers}"
    return fetchers


def _curl_calls(text: str) -> list[str]:
    """Every command of the check that calls `curl`, its continuation lines joined."""
    lines = [line.strip() for line in text.replace("\\\n", " ").splitlines()]
    return [line for line in lines if re.search(r"\bcurl\b", line) and not line.startswith("#")]


def test_the_daily_check_asks_with_user_agents_the_map_names() -> None:
    """Its crawler probes expect the prerendered page, so each user agent it sends must be one `$is_bot` matches —
    a map change that drops one turns the next morning's check red in production instead of this test red here."""
    text = BOT_CHECK.read_text(encoding="utf-8")
    crawlers = ("GOOGLEBOT", "TWITTERBOT", "CLAUDEBOT", "CHATGPTUSER", "YANDEXBOT", "BAIDUSPIDER")
    named = dict(re.findall(rf'^\s+({"|".join(crawlers)}|HUMAN)="([^"]*)"$', text, re.MULTILINE))
    assert set(named) == {*crawlers, "HUMAN"}, named
    for user_agent in [*(named[name] for name in crawlers), *_fetcher_loop(text)]:
        assert is_bot(user_agent) == "1", user_agent
    assert is_bot(named["HUMAN"]) == "0"


def test_the_daily_checks_timeout_covers_every_probe() -> None:
    """A run that hits the job timeout is cancelled, not failed, and opens no alarm. The probes are counted here and
    not in the workflow's comment, because every page added under app/prerender/ adds one without touching the file."""
    text = BOT_CHECK.read_text(encoding="utf-8")
    pages = len(list((ROOT / "app" / "prerender").rglob("*.html")))
    single = len(re.findall(r'^ {10}check "', text, re.MULTILINE))
    assert 'for ua in "$YANDEXBOT" "$BAIDUSPIDER"; do' in text
    calls = pages + single + len(_fetcher_loop(text)) + len(('"$YANDEXBOT"', '"$BAIDUSPIDER"'))
    repeated = len(re.findall(r'^\s*check "', text, re.MULTILINE)) - single
    assert repeated == len(("the page sweep", "Yandex and Baidu", "the fetchers")), (
        "a check() stands in a loop or branch that is not counted here"
    )

    curls = _curl_calls(text)
    retried = [call for call in curls if "curl -sS --retry 2 --max-time 30 " in call]
    unretried = [call for call in curls if "curl -sS --max-time 30 " in call]
    assert len(retried) == len(("the gate", "check()")), retried
    assert len(retried) + len(unretried) == len(curls), "a probe has another --retry or --max-time than counted here"

    # Three attempts of 30 s and curl's waits of 1 s and 2 s between them, for the gate and every check(); one
    # attempt for each other probe; five minutes for the checkout and the alarm step.
    worst_case_s = (1 + calls) * (3 * 30 + 1 + 2) + len(unretried) * 30 + 5 * 60
    timeout = re.search(r"^    timeout-minutes: (\d+)$", text, re.MULTILINE)
    assert timeout and int(timeout[1]) * 60 > worst_case_s, f"{calls} check() calls: a run can take {worst_case_s} s"


def test_no_probe_of_the_daily_check_can_end_the_run_unnamed() -> None:
    """GitHub runs a step with `bash -e`: a `curl` that fails in an assignment without a fallback stops the run
    there, with no `::error::` and every later check left out."""
    probes = _curl_calls(BOT_CHECK.read_text(encoding="utf-8"))
    assert probes
    for probe in probes:
        assert re.fullmatch(r'(\w+)=("?)\$\(curl .+\)\2 \|\| \1="(000)?"', probe), probe


def test_only_the_default_branch_touches_the_alarm() -> None:
    """A run dispatched from a branch must neither open nor close the one alarm issue."""
    text = BOT_CHECK.read_text(encoding="utf-8")
    for step, outcome in (("Raise the alarm", "failure()"), ("Stand the alarm down", "success()")):
        guard = f"{outcome} && github.ref == format('refs/heads/{{0}}', github.event.repository.default_branch)"
        assert f"- name: {step}\n        if: {guard}\n" in text, step


# The daily check's own `check()`, run with a `curl` that answers what the test says instead of the network. The
# stub prints the `cf-mitigated` half only when it is asked for it, as curl does.
_CHECK_HARNESS = """
set -euo pipefail
HDR=() fail=0
curl() {
  printf '%s' "$BODY" > body.html
  case "$*" in *'%{http_code} %header{cf-mitigated}'*) printf '%s' "$ANSWER" ;; *) printf '%s' "${ANSWER%% *}" ;; esac
  return "$CURL_EXIT"
}
CHECK
check "YandexBot" "https://origin.test/quiz" "MARKER" 200 "<title>Quiz</title>"
echo "fail=$fail"
"""
_PAGE = "MARKER <title>Quiz</title>"


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash to run the workflow's check()")
@pytest.mark.parametrize(
    ("answer", "body", "curl_exit", "failed", "says"),
    [
        ("200 ", _PAGE, 0, 0, "OK: "),
        ("403 challenge", "Just a moment...", 0, 1, "Cloudflare challenged nginx's hop"),
        # Named even where the status and the body would pass.
        ("200 challenge", _PAGE, 0, 1, "Cloudflare challenged nginx's hop"),
        ("502 ", "Bad Gateway", 0, 1, "returned HTTP 502 (expected 200)"),
        ("200 ", "<title>Quiz</title>", 0, 1, "the body is missing: MARKER"),
        ("200 ", "MARKER <title>Tafel</title>", 0, 1, "whose title is not the committed <title>Quiz</title>"),
        # A curl that gave up may have printed a partial answer; it counts as none.
        ("200 ", _PAGE, 28, 1, "returned HTTP 000 (expected 200)"),
    ],
)
def test_the_daily_check_names_what_it_met(
    tmp_path: Path, answer: str, body: str, curl_exit: int, failed: int, says: str
) -> None:
    """A Cloudflare challenge on nginx's hop to the API is reported as one, not as a broken page: the fix is a
    setting in the zone, and the morning's alarm must not send anyone looking through `app/nginx.conf`."""
    text = BOT_CHECK.read_text(encoding="utf-8")
    function = re.search(r"^ {10}check\(\) \{\n.*?^ {10}\}$", text, re.MULTILINE | re.DOTALL)
    assert function, "bot-serving-check.yml has no check() function"
    result = subprocess.run(
        ["bash", "-c", _CHECK_HARNESS.replace("CHECK\n", function.group(0) + "\n", 1)],
        cwd=tmp_path,
        env={"PATH": os.environ["PATH"], "ANSWER": answer, "BODY": body, "CURL_EXIT": str(curl_exit)},
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    assert says in result.stdout, result.stdout
    assert result.stdout.endswith(f"fail={failed}\n"), result.stdout
