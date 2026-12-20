"""`GET /og/{page}.png` — the link-preview image of a public page, counted as a share on its way out.

A messenger or a social network that shows a preview of a shared link fetches the page's og:image. Served from the
API host rather than the site's nginx, because only here does the fetch reach code that can count it with the
edge's verdict (docs/proposals/statistik-seite.md §5; any detour through nginx would lose the verdict, and on the
apex `/og/*.png` would hit nginx's static-file location). Since PR 4b the app's `og:image` points here: each
prerendered page at its own key (`OG_PAGES` in `app/src/lib/seo/prerender.ts`), the SPA shell at `home`.

`page` is a key from a closed list (`api.shared_links.OG_PAGES`), never a path; an unknown key is a 404 and counts
nothing. Every page serves the same card for now (`app/public/og.png`, shipped in the image by api/Dockerfile).

`Cache-Control: private, no-store`, as on `/seo-proxy`: Cloudflare caches this host by rule, and with single-digit
shares a month a second service fetching the same preview within minutes is the typical case — an edge hit would
answer it uncounted. Not anyplot's `max-age=300`, and not `no-cache` either. A conditional request whose ETag
matches is answered 304 and counts as served: the client shows the copy it holds.

The route is public and NOT exempt from the origin gate: the fetch comes through the edge like any other.
"""

from __future__ import annotations

import hashlib
import logging

from fastapi import APIRouter, HTTPException, Request, Response

from api.http import NO_STORE
from api.shared_links import OG_PAGES, record_share
from core.config import settings


logger = logging.getLogger(__name__)

router = APIRouter(tags=["seo"])

MEDIA_TYPE = "image/png"


_cached: tuple[bytes, str] | None = None


def _card() -> tuple[bytes, str] | None:
    """The card's bytes and their strong ETag, read once per process (the file changes only with a deploy).

    Only a card that was found is kept: a miss is asked again on the next request (one `stat`), so a file that
    was briefly unreadable does not turn into a 404 for the life of the instance.
    """
    global _cached
    if _cached is not None:
        return _cached
    path = settings.og_image_path
    if not path.is_file():
        return None
    body = path.read_bytes()
    _cached = (body, f'"{hashlib.sha256(body).hexdigest()[:32]}"')
    return _cached


def clear_card() -> None:
    """Forget the cached card (tests that point `og_image_path` elsewhere)."""
    global _cached
    _cached = None


def etag_matches(if_none_match: str | None, etag: str) -> bool:
    """Whether an `If-None-Match` header names this ETag (weak comparison, RFC 9110 §13.1.2), or is `*`."""
    if not if_none_match:
        return False
    for candidate in if_none_match.split(","):
        candidate = candidate.strip()
        if candidate == "*" or candidate.removeprefix("W/") == etag:
            return True
    return False


@router.get("/og/{page}.png", include_in_schema=False)
async def og_image(page: str, request: Request) -> Response:
    """The preview card of a public page; a share is counted for a served 200 or 304."""
    if page not in OG_PAGES:
        raise HTTPException(status_code=404, detail="unknown page", headers={"Cache-Control": NO_STORE})
    card = _card()
    if card is None:
        # A broken image (the COPY missing) or a checkout without the file: no preview anyone saw, nothing counted.
        logger.warning("preview card missing: %s", settings.og_image_path)
        raise HTTPException(status_code=404, detail="preview card missing", headers={"Cache-Control": NO_STORE})
    body, etag = card
    headers = {"Cache-Control": NO_STORE, "ETag": etag}
    if etag_matches(request.headers.get("if-none-match"), etag):
        record_share(request, page=page)
        return Response(status_code=304, headers=headers)
    record_share(request, page=page)
    return Response(content=body, media_type=MEDIA_TYPE, headers=headers)
