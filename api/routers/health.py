"""Health + root endpoints."""

import asyncio
import logging
import os

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from api.http import NO_STORE
from api.origin_gate import header_verdict
from api.version import APP_VERSION
from core.database import get_db, is_db_configured


logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])

# How long `/health/ready` waits for the database before it answers 503. Below
# the uptime check's own 10 s (infra/monitoring/setup.sh), so a database that
# hangs is reported as a 503 with this reason rather than as a check that timed
# out, and far below asyncpg's 60 s connect timeout, which would hold one of
# this service's 30 request slots for a minute per probe. The answer can take two
# seconds more, because SQLAlchemy gives a dead pooled connection that long to
# close: five in all.
READY_TIMEOUT_S = 3.0


@router.get("/")
async def root() -> dict:
    return {"name": "kurrentschrift admin API", "version": APP_VERSION, "docs": "/docs"}


@router.get("/health")
async def health(request: Request) -> dict:
    """Cloud Run's health probe — the deploy's version check, and the one place
    the origin gate can be observed.

    `version` is `pyproject.toml`'s, i.e. what the candidate revision was built
    from. The pre-traffic smoke in `api/cloudbuild.yaml` asserts it equals the
    version in the build's own checkout: without it a smoke passes happily
    against an image that is not the one this build produced.

    `revision` is the name Cloud Run gave the running revision, null anywhere
    else. The version moves only with a release, so between two releases it
    cannot say whether a merge is live. The name of a revision that the
    pipeline deployed ends in the id of its Cloud Build, and that id is on the
    commit's `deploy-api` check. A revision made by hand (arming the origin
    gate, say) carries no build id, so its name does not say which code it runs.

    `origin_gate` reports what `api/origin_gate.py` makes of THIS request —
    `off` · `off-seen` · `ok` · `missing` · `mismatch`. `/health` is exempt from
    the gate, so the answer comes back on every route into the service: the
    `api.` host, the apex `/api/*` behind Cloudflare Access, the site's nginx,
    the raw `run.app`. That is what makes the rollout measurable instead of a
    leap: with the edge already stamping but the gate still off, every path that
    must keep working has to answer `off-seen` before the switch is thrown —
    which is how the admin route was caught still answering `off`, its Worker
    subrequest skipping the zone's Transform Rules (`infra/cloudflare/`). It
    reports the verdict, never the value, and tells a caller nothing about its
    own request it did not already know.
    """
    return {
        "status": "healthy",
        "database_configured": is_db_configured(),
        "version": APP_VERSION,
        "revision": os.environ.get("K_REVISION"),
        "origin_gate": header_verdict(request),
    }


@router.get("/health/ready")
async def ready(response: Response, db: AsyncSession | None = Depends(get_db)) -> dict:
    """Whether this service can do its job right now: 200 when the database answers, else 503.

    `/health` says the process is up and which build it is; it stays green with
    the database gone, because all it knows is that one is CONFIGURED. Nearly
    every page of the site needs the database, so this is the path an uptime
    check has to ask (`infra/monitoring/`).

    Unlike `/health` it is exempt from neither the origin gate nor the rate
    limiter: it costs a database round trip, so an open copy of it on the raw
    `run.app` address would be a way to load the shared instance past the edge.
    The check asks through `https://api.kurrentschrift.ink`, the way a visitor's
    browser does.

    `no-store` on both answers: the edge caches this host by rule, and a cached
    "ready" is the one answer that must never outlive the moment it was given.
    """
    response.headers["Cache-Control"] = NO_STORE
    try:
        if db is None:
            raise RuntimeError("no database session")
        await asyncio.wait_for(db.execute(text("SELECT 1")), READY_TIMEOUT_S)
    except Exception as exc:  # noqa: BLE001 — whatever went wrong, the answer to "ready?" is no
        # The type only: a driver's message can carry the host and the user.
        logger.warning("not ready: the database did not answer (%s)", type(exc).__name__)
        # Raised, not returned: `get_db` rolls the session back on an exception
        # and would try to COMMIT on a normal return, over a dead connection.
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="the database does not answer",
            headers={"Cache-Control": NO_STORE},
        ) from exc
    return {"status": "ready"}
