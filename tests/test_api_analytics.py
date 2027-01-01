"""The vendor table of the machine reads (api/analytics.py `AI_AGENTS`, `detect_ai_agent`).

Adapted from anyplot's suite. Until 2026-12-19 this file also covered the
Plausible bot site (`track_bot_fetch`, `track_asset_fetch`, `visitor_ip`);
that site is retired, and the line that replaced it is covered by
`tests/test_machine_reads.py` and `tests/test_machine_reads_nginx.py`."""

from __future__ import annotations

import pytest

from api.analytics import AI_AGENTS, detect_ai_agent


# ------------------------------------------------------------------ taxonomy


@pytest.mark.parametrize(
    ("user_agent", "expected"),
    [
        ("Mozilla/5.0 (compatible; Claude-User/1.0)", ("claude", "user_directed")),
        ("Mozilla/5.0 (compatible; Claude-SearchBot/1.0)", ("claude", "index")),
        ("Mozilla/5.0 (compatible; ClaudeBot/1.0; +claudebot@anthropic.com)", ("claude", "training")),
        ("Mozilla/5.0 (compatible; ChatGPT-User/1.0; +https://openai.com/bot)", ("chatgpt", "user_directed")),
        ("Mozilla/5.0 (compatible; GPTBot/1.4)", ("chatgpt", "training")),
        ("Mozilla/5.0 (compatible; Google-InspectionTool/1.0)", ("google", "inspection")),
        ("Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)", ("google", "search")),
        ("MistralAI-User/1.0", ("mistral", "user_directed")),
        ("Mozilla/5.0 (compatible; Applebot-Extended/1.0)", ("apple", "search")),
        # The bare xAI tokens the nginx map serves: a plain "Grok" UA, and an
        # "xAI-Bot" UA that carries no grok substring at all. Both were
        # prerendered but not counted until these patterns existed — mirrored
        # from anyplot #10808.
        ("Grok/1.0", ("grok", "user_directed")),
        ("Mozilla/5.0 (compatible; xAI-Bot/1.0)", ("grok", "user_directed")),
        # The twenty rows anyplot added in November 2026 (#12962, #13070),
        # with anyplot's own cases. xAI's search index carries the bare "xai"
        # token too; ordered before it, it is an index read, not a person's
        # fetch (a live sample there read it as one).
        ("Mozilla/5.0 (compatible; xAI-SearchBot/1.0)", ("grok", "index")),
        ("Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Amazonbot/0.1)", ("amazon", "index")),
        (
            "meta-externalagent/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler)",
            ("meta", "training"),
        ),
        ("Mozilla/5.0 (compatible; Google-CloudVertexBot; +https://cloud.google.com)", ("gemini", "index")),
        ("Mozilla/5.0 (compatible; ExaSearchBot/1.0)", ("exa", "index")),
        ("Keenable-User/1.0 (+https://keenable.ai/bot)", ("keenable", "user_directed")),
        ("Keenable-SearchBot/1.0 (+https://keenable.ai/bot)", ("keenable", "index")),
        # Parallel's crawler as its documentation gives it, and as anyplot's
        # request log has it from the browser it drives.
        ("Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ShapBot/0.1.0", ("parallel", "index")),
        ("Lightpanda/1.0 ShapBot/0.1.0", ("parallel", "index")),
        ("Mozilla/5.0 (compatible; Shap-User/1.0)", ("parallel", "user_directed")),
        ("Mozilla/5.0 (Linux; Android 5.0) AppleWebKit/537.36 (compatible; Bytespider)", ("bytedance", "training")),
        ("CCBot/2.0 (https://commoncrawl.org/faq/)", ("commoncrawl", "training")),
        ("Mozilla/5.0 (compatible; SemrushBot/7~bl; +http://www.semrush.com/bot.html)", ("semrush", "seo")),
        ("Mozilla/5.0 (compatible; AhrefsBot/7.0; +http://ahrefs.com/robot/)", ("ahrefs", "seo")),
        ("Mozilla/5.0 (compatible; DataForSeoBot/1.0)", ("dataforseo", "seo")),
        ("Mozilla/5.0 (compatible; MJ12bot/v1.4.8; http://mj12bot.com/)", ("majestic", "seo")),
        ("Mozilla/5.0 (compatible; DotBot/1.2; +https://opensiteexplorer.org/dotbot)", ("moz", "seo")),
        ("Mozilla/5.0 (compatible; HaloBot/1.0)", ("haloscan", "seo")),
        ("Mozilla/5.0 (compatible; Qwantbot/2.1)", ("qwant", "search")),
        ("Mozilla/5.0 (compatible; PetalBot;+https://webmaster.petalsearch.com/site/petalbot)", ("huawei", "search")),
        ("Sogou web spider/4.0(+http://www.sogou.com/docs/help/webmasters.htm#07)", ("sogou", "search")),
    ],
)
def test_detect_ai_agent_classifies_vendor_and_kind(user_agent: str, expected: tuple[str, str]) -> None:
    assert detect_ai_agent(user_agent) == expected


@pytest.mark.parametrize(
    "user_agent",
    [
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
        "Twitterbot/1.0",  # a preview bot, not an assistant — the main site's business
        "Slackbot-LinkExpanding 1.0",
        # Sogou's browser, which people use: only the spider's full token is a crawler.
        "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 Chrome/88.0 Mobile Safari/537.36 SogouMobileBrowser/5.38.6",
        "",
    ],
)
def test_detect_ai_agent_ignores_humans_and_previews(user_agent: str) -> None:
    assert detect_ai_agent(user_agent) is None


def test_specific_patterns_come_before_their_prefixes() -> None:
    """Substring matching, first match wins — `claude-user` must never be
    shadowed by `claudebot`, `google-inspectiontool` never by `googlebot`."""
    order = [pattern for pattern, _, _ in AI_AGENTS]
    for specific, broad in (
        ("claude-user", "claudebot"),
        ("google-inspectiontool", "googlebot"),
        ("gptbot", "chatgpt-user"),
    ):
        if broad in specific:
            assert order.index(specific) < order.index(broad)


def test_no_pattern_is_shadowed_by_an_earlier_one() -> None:
    """The general form of the rule above, over every pair: a pattern that
    contains an EARLIER one can never match, because the earlier one wins
    first. `xai-searchbot` after `xai` would count xAI's index as a person's
    fetch, `keenable-user` after `keenable` a person's agent as an index."""
    patterns = [pattern for pattern, _, _ in AI_AGENTS]
    shadowed = [
        (earlier, later) for i, earlier in enumerate(patterns) for later in patterns[i + 1 :] if earlier in later
    ]
    assert shadowed == []
    assert len(set(patterns)) == len(patterns)


def test_the_bot_site_is_retired() -> None:
    """No module may send a crawler's read, its address or a requested word to Plausible again
    (docs/proposals/statistik-seite.md §4, „Die Bot-Site")."""
    import api.analytics as analytics
    import api.request_context as request_context
    from core.config import settings

    for gone in ("track_bot_fetch", "track_asset_fetch", "classify_asset", "PLAUSIBLE_ENDPOINT", "BOT_SENDER_UA"):
        assert not hasattr(analytics, gone), gone
    assert not hasattr(request_context, "visitor_ip")
    assert not hasattr(settings, "plausible_bots_domain")
    assert not hasattr(settings, "bot_analytics")
