"""Cloudflare's verdict on a reader, and whether the read reached the edge at all.

The statistics page counts machine readers as verified or not, and counts only
`live` reads in public (docs/proposals/statistik-seite.md §3). Both facts come
from headers, and every header can be written by a caller, so this module is
the one place that decides which header is believed on which path.

**The verdict.** A zone-wide Cloudflare Transform Rule (expression `true`)
sets `X-Verified-Bot-Category` from `cf.verified_bot_category` on every request
it proxies and removes it when the field is empty, so through the edge a client
cannot forge it (infra/cloudflare/README.md, "Transform Rule"). The value is
one of Cloudflare's category strings; if the Free plan turns out not to fill
the field, a rule pair sets the static value `verified` instead (plan §3 part
1). Both are accepted: the closed set is Cloudflare's 17 strings plus
`verified`, and a string outside it is written as `other`, never as sent.

**The hop.** The site's nginx answers a crawler with the prerendered page by
fetching `https://api.kurrentschrift.ink/seo-proxy/…` (`app/nginx.conf`
`@seo_proxy`). On that hop the Transform Rule judges nginx's own egress — no
verified bot — so nginx carries the crawler's verdict as
`X-Prerender-Bot-Category`, says where the crawler came from in
`X-Prerender-Source`, and proves the hop is its own with `X-Prerender-Proof`
= `SEO_HOP_SECRET`. `/seo-proxy/*` is exempt from the origin gate
(`api/origin_gate.py`) and the edge does NOT strip `X-Prerender-*` on the API
host, so a direct caller can send all three: the proof is the only guard.
Without a matching proof every `X-Prerender-*` header is ignored and the read
is `synthetic`; an unset or empty configured secret matches nothing, so the
failure mode is "fewer", never "forged".

The proof is compared with `api.secret_compare.secret_matches` — constant
time, byte-wise — because a header value arrives latin-1-decoded, and
`secrets.compare_digest` on two `str` raises `TypeError` on a character above
U+007F: on a gate-free path that would let anyone turn a crawler page into a
500. The proof's value is never logged, echoed or put on a line.

**The source.** `synthetic` for a read that did not come through the edge:
the raw `*.run.app` origin (the daily bot-serving check and the deploy smoke
knock there with crawler user agents; Google's front end answers a foreign
Host on a run.app address itself, so the host cannot be forged there), and any
`/seo-proxy/*` read without the proof. On a proven hop, nginx's
`X-Prerender-Source` decides, which it computes from the site gate's match and
the host (`$machine_source`). Everything else is `live` only when it carries
the edge's `X-Origin-Secret` matching `ORIGIN_SECRET` — the API host is a
domain mapping, reachable past Cloudflare with a forged Host, so the host alone
proves nothing (the same rule as nginx's `$origin_gate_match`). Without the
origin secret on the service nothing counts `live`.

Ported from the sister project anyplot (`api/machine_reads.py`
`verified_category`/`source_of`), with the proof added: anyplot trusts the hop
headers on the hop paths without one, a residual it documents.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Literal

from api.origin_gate import ORIGIN_SECRET_HEADER
from api.secret_compare import secret_matches
from core.config import settings


Source = Literal["live", "synthetic"]

VERIFIED_CATEGORIES: tuple[str, ...] = (
    "Academic Research",
    "Accessibility",
    "Advertising & Marketing",
    "Aggregator",
    "AI Assistant",
    "AI Crawler",
    "AI Search",
    "Archiver",
    "Feed Fetcher",
    "Monitoring & Analytics",
    "Page Preview",
    "Search Engine Crawler",
    "Search Engine Optimization",
    "Security",
    "Social Media Marketing",
    "Webhooks",
    "Other",
)
"""Cloudflare's verified bot categories (`cf.verified_bot_category`), the same list as anyplot's.
`app/nginx.conf`'s `$machine_category` map carries it too, plus `FALLBACK_VERDICT`."""

FALLBACK_VERDICT = "verified"
"""The static value of the Free-plan rule pair (`cf.client.bot` → Set `verified`): verified, category unknown.
The audience fold then falls back on the curated `kind` (`api/machine_reads.py` `AUDIENCE_SQL`)."""

UNKNOWN_CATEGORY = "other"
"""A verdict string Cloudflare added after this list was written. Lower case, unlike Cloudflare's own `Other`."""

_CATEGORY_BY_KEY: dict[str, str] = {category.lower(): category for category in VERIFIED_CATEGORIES} | {
    FALLBACK_VERDICT: FALLBACK_VERDICT
}

PROOF_HEADER = "x-prerender-proof"


def is_hop_path(path: str) -> bool:
    """A `/seo-proxy/*` path: the prerendered pages nginx fetches for a crawler, and the only hop there is.

    Unlike anyplot, `sitemap.xml` and `llms.txt` are static files nginx answers itself, so they are no hop.
    """
    return path == "/seo-proxy" or path.startswith("/seo-proxy/")


def hop_proven(headers: Mapping[str, str], path: str) -> bool:
    """Whether this request is nginx's own hop: a hop path with `X-Prerender-Proof` = `SEO_HOP_SECRET`.

    False for an absent or empty header, and always False while the secret is unset or empty.
    """
    return is_hop_path(path) and secret_matches(headers.get(PROOF_HEADER), settings.seo_hop_secret)


def _category(raw: str | None) -> str | None:
    value = (raw or "").strip()
    if not value:
        return None
    # The exact lower-case `other` is nginx's own name for a string outside the list (`$machine_category`), and
    # it reaches this function on the hop as the copy. The case-insensitive lookup below would turn it into
    # Cloudflare's `Other`, and one crawler would read `other` on nginx's lines and `Other` on the API's.
    if value == UNKNOWN_CATEGORY:
        return UNKNOWN_CATEGORY
    return _CATEGORY_BY_KEY.get(value.lower(), UNKNOWN_CATEGORY)


def verified_category(headers: Mapping[str, str], path: str) -> str | None:
    """Cloudflare's verdict for the reader: a category of `VERIFIED_CATEGORIES`, `verified`, `other`, or None.

    On a proven hop the copy nginx made (`X-Prerender-Bot-Category`) and nothing else: the hop's own
    `X-Verified-Bot-Category` would be the edge's verdict about nginx, not about the crawler. Everywhere else,
    a hop without the proof included, `X-Verified-Bot-Category` as the edge set it.
    """
    if hop_proven(headers, path):
        return _category(headers.get("x-prerender-bot-category"))
    return _category(headers.get("x-verified-bot-category"))


def is_run_app(host: str) -> bool:
    """A raw Cloud Run address rather than a hostname behind the edge."""
    return host.split(":", 1)[0].strip().lower().endswith(".run.app")


def source_of(headers: Mapping[str, str], host: str, path: str) -> Source:
    """`live` for a read that came through the edge, `synthetic` for anything else (see the module docstring)."""
    # The raw Cloud Run address first, on every path: nginx's hop always goes to api.kurrentschrift.ink, so a
    # proven hop on a `*.run.app` host is something else holding the proof, and nothing there is a reader.
    if is_run_app(host):
        return "synthetic"
    if is_hop_path(path):
        if not hop_proven(headers, path):
            return "synthetic"
        relayed = (headers.get("x-prerender-source") or "").strip().lower()
        return "live" if relayed == "live" else "synthetic"
    # The host alone is not enough: api.kurrentschrift.ink is a Cloud Run domain mapping, reachable past
    # Cloudflare by anyone who sends that Host — on the gate-exempt `/health`, and on every path while the gate
    # is unarmed. Only the edge's (and the apex Worker's) X-Origin-Secret proves the read came through the
    # Transform Rule, as `$origin_gate_match` does for nginx; no ORIGIN_SECRET on the service means nothing
    # counts `live`.
    origin = headers.get(ORIGIN_SECRET_HEADER)
    return "live" if secret_matches(origin, settings.origin_secret) else "synthetic"
