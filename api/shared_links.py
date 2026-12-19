"""Shared links: how often a link to the site was shared, per day, platform and page.

A messenger or a social network that shows a link's preview fetches the page's og:image from this API
(`GET /og/{page}.png`, `api/routers/og.py`). It runs no JavaScript, so no page analytics ever sees it. That fetch
is the one trace a share leaves, and this module counts it: one counter per UTC day, platform, verdict, page and
source in the `link_shares` table (docs/proposals/statistik-seite.md §5).

What a row holds is a count and the five values that name it. No address, no user agent and no time of day are
stored or sent anywhere: the platform is one name from the closed table below, read from the user agent and then
dropped; the page is a key of `OG_PAGES`, never a path.

A user agent is whatever the client wrote, so a row also says whether Cloudflare's edge verified the fetcher as a
bot it knows (`verified`), and where the fetch came from (`source`, `live` through the edge or `synthetic`). Both
come from `api/verdict.py`: off the crawler hop only the edge's `X-Verified-Bot-Category` counts, and `live` needs
the edge's `X-Origin-Secret` (plan §3 part 5). `verified` is a label, not a filter: WhatsApp and Signal fetch the
preview from the sender's own phone, which no one can verify, so the public numbers (PR 5) count both and name the
unverified part on a line of its own. Only `live` rows are ever shown in public.

Who fetched decides what the fetch is:

- A crawler or an AI assistant (`detect_ai_agent`) read the image; no person shared anything. That is a machine
  read (`api/machine_reads.py`, surface `og`), not a share, and nothing is counted here.
- One of the preview platforms below shared a link.
- Anything else — a scanner, a browser opening the image, an app the table does not know yet — is counted as
  `other`. The public numbers leave it out; the owner's detail shows it, so a new platform gets noticed.

A HEAD probe is no fetch of the image and counts nothing, as it writes no machine-read line.

Only production counts (`settings.is_production`): the database is SHARED, so a dev run or the test suite must
never add to the production counters. The count is written after the image was served, in the background, and
never delays or fails it.

Ported from the sister project anyplot (`api/shared_links.py`, #13055/#13071/#13074): the platform table and the
write bounds verbatim; one page key instead of anyplot's spec/language/library ids; `source` added to the key.
The read half (the tile's numbers) comes with the stats API, PR 5.
"""

from __future__ import annotations

import asyncio
import logging
import re
from datetime import UTC, date, datetime

from starlette.requests import Request

from api.analytics import detect_ai_agent
from api.verdict import Source, source_of, verified_category
from core.config import settings
from core.database import LinkShareRepository, get_db_context
from core.database.models import SHARE_PAGES


logger = logging.getLogger(__name__)

OG_PAGES: dict[str, str] = {
    "home": "/",
    "schriftkunde": "/schriftkunde",
    "lesen": "/lesen",
    "vergleichen": "/lesen/vergleichen",
    "schreiben": "/schreiben",
    "uebungsblatt": "/schreiben/uebungsblatt",
    "federprobe": "/federprobe",
    "tafel": "/tafel",
    "quiz": "/quiz",
    "statistik": "/statistik",
}
"""Every page key of `/og/{page}.png` and the canonical route it previews (`app/src/routes/paths.ts`).

Keys, not paths: the URL carries no `/`. The keys are `core.database.models.SHARE_PAGES` (the table's CHECK) and the
machine-read route names of the same pages; `tests/test_shared_links.py` holds the three and `paths.ts` together.
`statistik` is the one key whose page does not exist yet — PR 7 adds `/statistik` to `paths.ts`, and until then the
test lists it as pending, so the day the route lands the test asks for the marker to go."""

# A fetch by a client that is neither a preview platform nor a known crawler.
OTHER = "other"

# The clients that fetch a preview image because a person shared a link: the token a user agent carries (matched
# in lowercase) and the platform it stands for. The first match wins, so the order matters where one name contains
# another's. WhatsApp is not in the table: `_whatsapp` tells it from the apps that borrow its name. anyplot's
# table, checked there against a week of its API's request log (2026-11-04 to 2026-11-11).
SHARE_TOKENS: tuple[tuple[str, str], ...] = (
    # Telegram signs as "TelegramBot (like TwitterBot)": before Twitter, or every Telegram share is counted there.
    ("telegrambot", "telegram"),
    # Social networks
    ("twitterbot", "twitter"),
    ("facebookexternalhit", "facebook"),
    ("linkedinbot", "linkedin"),
    ("pinterestbot", "pinterest"),
    ("redditbot", "reddit"),
    ("tumblr", "tumblr"),
    ("mastodon", "mastodon"),
    # Messengers. Slack reads the page as Slackbot-LinkExpanding and fetches the image through its image proxy, so
    # the image's fetch carries the second token only.
    ("slackbot", "slack"),
    ("slack-imgproxy", "slack"),
    ("discordbot", "discord"),
    ("viber", "viber"),
    # Microsoft's preview service still signs as SkypeUriPreview. Skype closed in May 2025, so what it fetches is a
    # link shared in Teams.
    ("skypeuripreview", "teams"),
    ("microsoft teams", "teams"),
    # Snap's fetcher, "Snap URL Preview Service; bot; snapchat; ...". Not the token "snapchat": the app's in-app
    # browser carries "Snapchat/<version>", and a person who opens the image there shared nothing.
    ("snap url preview", "snapchat"),
    # GitHub shows an image linked in a README, an issue or a comment through its image proxy.
    ("github-camo", "github"),
    # Link preview services
    ("embedly", "embedly"),
    ("quora link preview", "quora"),
    # Not anyplot's "outbrain" and "rogerbot": Outbrain crawls for recommendation indexing and Rogerbot runs Moz
    # site audits — neither fetch is a person sharing a link, so both fall to `other` (Copilot review, PR #717).
    # Not anyplot's ("showyoubot", "showyoubot"): `detect_ai_agent` reads its `youbot` as You.com's crawler and
    # takes the fetch first, so the row could never be reached (a test runs every token through it).
)

# Apple's Messages app, told by its two borrowed names (`share_platform`).
IMESSAGE = "imessage"

SHARE_PLATFORMS: frozenset[str] = frozenset(
    {platform for _, platform in SHARE_TOKENS} | {"whatsapp", "whatsapp-lite", IMESSAGE}
)
"""Every name a row's `platform` can hold besides `other`. Each fits the column's 32 characters."""

# Real WhatsApp sends its full version, "WhatsApp/2.23.18.78 i" (iOS) or "WhatsApp/2.21.22.23 A" (Android). Signal
# and others send the bare name or "WhatsApp/2" to pass rate limits meant for unknown clients
# (https://github.com/signalapp/Signal-Android/issues/10060).
_REAL_WHATSAPP = re.compile(r"whatsapp/\d+\.\d+\.\d+", re.IGNORECASE)

# Strong references to the writes in flight: asyncio holds a task only weakly, so the collector could otherwise
# drop one before it ran.
_WRITES: set[asyncio.Task[None]] = set()

WRITE_CONNECTIONS = 2
"""How many of the API's database connections the counter may hold at once. The pool has 15 for everything
(`core/database/connection.py`, 5 + 10 overflow), and a burst of previews must not make a reader's request wait for
one. The other writes wait their turn; one takes a few milliseconds."""
_WRITE_SLOTS = asyncio.Semaphore(WRITE_CONNECTIONS)

MAX_PENDING_WRITES = 256
"""Writes in flight or waiting. A fetch beyond that is not counted: this many waiting is a flood, and a count lost
in a flood costs less than a queue without an end."""

SETTLE_TIMEOUT_S = 2.0
"""How long a shutdown waits for the writes in flight before it cancels the rest (`settle`)."""

_closing = False
"""Set by `settle`: once the shutdown has waited for the writes, no new one starts — a write that reached
`get_db_context()` after `close_db()` would initialise a fresh engine during the shutdown."""

HEAD_SCOPE_KEY = "kurrentschrift.head_probe"
"""Set on the ASGI scope by `api.main.HeadAsGetMiddleware` when it turns a HEAD into the GET the router serves: the
route sees `GET`, and this is how it still knows the request fetched nothing."""


def _whatsapp(user_agent: str) -> str | None:
    """`whatsapp` for the real app, `whatsapp-lite` for an app that borrows its name, else None."""
    if "whatsapp" not in user_agent.lower():
        return None
    return "whatsapp" if _REAL_WHATSAPP.search(user_agent) else "whatsapp-lite"


def share_platform(user_agent: str) -> str:
    """The preview platform a user agent belongs to, or `other`.

    The answer is always one of a closed set of names (`SHARE_PLATFORMS` and `other`), so nothing a client wrote
    reaches the table.
    """
    whatsapp = _whatsapp(user_agent)
    if whatsapp:
        return whatsapp
    lowered = user_agent.lower()
    # Apple's Messages signs as both crawlers at once, "... facebookexternalhit/1.1 Facebot Twitterbot/1.0", which
    # neither of the two does itself.
    if "facebookexternalhit" in lowered and "twitterbot" in lowered:
        return IMESSAGE
    for token, platform in SHARE_TOKENS:
        if token in lowered:
            return platform
    return OTHER


def fetch_facts(request: Request) -> tuple[bool, Source]:
    """(verified, source) of a preview fetch, both from `api/verdict.py`.

    Verified needs the edge's verdict AND a `live` source: off the edge (the raw `*.run.app` origin, or the API's
    domain mapping without the edge's secret) the verdict header is whatever the caller wrote. `/og/*` is never the
    crawler hop, so the hop copies play no part.
    """
    path = request.url.path
    source = source_of(request.headers, request.headers.get("host") or "", path)
    verified = source == "live" and verified_category(request.headers, path) is not None
    return verified, source


async def _count(day: date, platform: str, verified: bool, page: str, source: Source) -> None:
    """Add one to the counter. A failure is logged — by its type only — and goes no further: the image is out.

    That covers the table not being there yet: the migration runs in the deploy's migrate job, which a rollback
    or a failed step can leave behind the code that writes.
    """
    try:
        async with _WRITE_SLOTS, get_db_context() as session:
            await LinkShareRepository(session).count(
                day=day, platform=platform, verified=verified, page=page, source=source
            )
    except Exception as exc:  # noqa: BLE001 — nothing a share counter does may reach the caller
        logger.warning("share not counted (non-critical): %s", type(exc).__name__)


def record_share(request: Request, *, page: str) -> bool:
    """Count the fetch of a page's preview image as a share, in the background; whether a write was scheduled.

    Call it once the image is certain to be served (a 200, or a 304 for a conditional request — the client shows
    the copy it holds): a fetch that ends in a 404 is no preview anyone saw. Never raises: the decision itself is
    wrapped too, so a header that trips a check costs the count and never the image.
    """
    try:
        if not settings.is_production or page not in SHARE_PAGES or _closing:
            return False
        if request.scope.get(HEAD_SCOPE_KEY):
            return False
        user_agent = request.headers.get("user-agent", "")
        if detect_ai_agent(user_agent) is not None:
            return False
        if len(_WRITES) >= MAX_PENDING_WRITES:
            return False
        verified, source = fetch_facts(request)
        write = asyncio.create_task(
            _count(datetime.now(UTC).date(), share_platform(user_agent), verified, page, source)
        )
        _WRITES.add(write)
        write.add_done_callback(_WRITES.discard)
        return True
    except Exception as exc:  # noqa: BLE001 — a count must never take the image down
        logger.warning("share not counted (non-critical): %s", type(exc).__name__)
        return False


async def settle(timeout: float = SETTLE_TIMEOUT_S) -> int:
    """At shutdown, before `close_db()`: wait at most `timeout` for the writes in flight, cancel the rest, and
    refuse new ones; how many were cancelled (each a share not counted).

    Under Cloud Run's `--cpu-throttling` a write scheduled after the response can sit until the next request or
    the SIGTERM; without this the DB would close under it, and a write that started late would open a new engine
    (`get_db_context` initialises one when none is there). Bounded like the machine-read writer's stop.
    """
    global _closing
    _closing = True
    pending = set(_WRITES)
    if not pending:
        return 0
    unfinished = pending
    try:
        _done, unfinished = await asyncio.wait(pending, timeout=timeout)
    finally:
        # Also when the shutdown itself is cancelled mid-wait: the lifespan's cleanup still closes the DB, and a
        # write left running would reopen the engine behind it (Copilot review, PR #717).
        for write in unfinished:
            if not write.done():
                write.cancel()
    if unfinished:
        # Let the cancellations run their cleanup (the session's rollback) before the engine goes away.
        await asyncio.wait(unfinished, timeout=0.5)
    return len(unfinished)
