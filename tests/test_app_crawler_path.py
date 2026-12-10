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
"""

from __future__ import annotations

import re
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
    assert len(seo_tokens) >= 6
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


def test_the_daily_check_asks_with_user_agents_the_map_names() -> None:
    """Its crawler probes expect the prerendered page, so each user agent it sends must be one `$is_bot` matches —
    a map change that drops one turns the next morning's check red in production instead of this test red here."""
    text = BOT_CHECK.read_text(encoding="utf-8")
    named = dict(re.findall(r'^\s+(GOOGLEBOT|TWITTERBOT|CLAUDEBOT|CHATGPTUSER|HUMAN)="([^"]*)"$', text, re.MULTILINE))
    assert set(named) == {"GOOGLEBOT", "TWITTERBOT", "CLAUDEBOT", "CHATGPTUSER", "HUMAN"}, named
    loop = re.search(r"for ua in \\\n(.*?)\n\s+do\n", text, re.DOTALL)
    assert loop, "bot-serving-check.yml has no `for ua in \\` list of user-directed fetchers"
    fetchers = re.findall(r'^\s+"([^"]+)"(?: \\)?$', loop.group(1), re.MULTILINE)
    assert len(fetchers) >= 10, fetchers
    for user_agent in [*(named[name] for name in ("GOOGLEBOT", "TWITTERBOT", "CLAUDEBOT", "CHATGPTUSER")), *fetchers]:
        assert is_bot(user_agent) == "1", user_agent
    assert is_bot(named["HUMAN"]) == "0"
