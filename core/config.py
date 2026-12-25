"""Centralised configuration via pydantic-settings.

Loaded once at process start from the checkout's `.env` + environment
variables. Import the singleton: `from core.config import settings`.
"""

from datetime import date
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


REPO_ROOT = Path(__file__).resolve().parent.parent

# Production allows exactly the public site origin; development additionally
# accepts localhost/LAN origins (any port) for the Vite dev server and
# stylus-on-tablet testing against a dev machine's LAN IP.
_CORS_PRODUCTION_REGEX = r"^https://(www\.)?kurrentschrift\.ink$"
_CORS_DEVELOPMENT_REGEX = (
    r"^https?://(localhost|127\.0\.0\.1|192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+|"
    r"(www\.)?kurrentschrift\.ink)(:\d+)?$"
)


class Settings(BaseSettings):
    """Application settings."""

    # The checkout root's .env, the same file every load_dotenv() call names
    # (api/main.py, alembic/env.py, the tools): a cwd-relative ".env" would make
    # the file depend on where the process happened to start. A missing file is
    # skipped, so Cloud Run and CI, which set their variables directly, are
    # unaffected; the process environment ranks above the file.
    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # ------------------------------------------------------------------ Database
    database_url: str | None = None
    instance_connection_name: str | None = None
    db_user: str = "postgres"
    db_pass: str = ""
    db_name: str = "kurrentschrift"

    # ------------------------------------------------------------------ App
    environment: str = "development"
    port: int = 8000

    # ------------------------------------------------------------------ Paths
    repo_root: Path = REPO_ROOT
    # The crawler pages the app build renders (app/src/lib/seo/prerender.ts →
    # app/prerender/, committed). api/Dockerfile copies the directory under the
    # same relative path, so the default holds in the image and in a checkout;
    # `PRERENDER_DIR` overrides it (tests point it at a temp dir).
    prerender_dir: Path = REPO_ROOT / "app" / "prerender"
    # The link-preview card (`tools/ogcard` builds it) that `GET /og/{page}.png`
    # serves for every page until each gets its own. Same relative path in the
    # image (api/Dockerfile) as in a checkout; `OG_IMAGE_PATH` overrides it.
    og_image_path: Path = REPO_ROOT / "app" / "public" / "og.png"

    # ------------------------------------------------------------------ Crawler hop proof
    # The secret the site's nginx sends as `X-Prerender-Proof` on its hop to
    # `/seo-proxy/*` (app/seo-hop.conf.template). Only with it does the API
    # believe the hop's verdict copy and its `live` (api/verdict.py); the path
    # is exempt from the origin gate, so anyone can reach it and send the other
    # two headers. UNSET MEANS NOTHING MATCHES: every crawler page read counts
    # `synthetic` — fewer, never forged. Attached by `--update-secrets` in
    # api/cloudbuild.yaml, never by hand (docs/proposals/statistik-seite.md §9 S3).
    seo_hop_secret: str | None = None

    # ------------------------------------------------------------------ Statistics
    # `<project>.<dataset>` of the machine-read views (api/machine_reads_query.py):
    # the queries read `_AllLogs` of the linked log dataset `<this>_logs`, so the
    # one value names both. Not a secret: api/cloudbuild.yaml passes its default
    # `kurrentschrift.machine_reads` in `--set-env-vars` on every deploy (a value
    # set by hand would be gone after the next one). Unset — every local run —
    # answers `not_configured`; set without the dataset or the runtime account's
    # rights, `unavailable` (docs/proposals/statistik-seite.md §4).
    machine_reads_dataset: str | None = None

    # The visitors tile (`GET /stats/visitors`, api/plausible_visitors.py) reads
    # the Plausible Stats API v2. The key is account-wide — it reads anyplot's
    # sites too — so it lives in Secret Manager only and reaches the service via
    # `--update-secrets` in api/cloudbuild.yaml (docs/proposals/statistik-seite.md
    # §9 S12). UNSET MEANS `not_configured`: every local run and every test, so
    # nothing here ever calls Plausible by accident.
    plausible_api_key: str | None = None
    plausible_site_id: str = "kurrentschrift.ink"
    plausible_api_url: str = "https://plausible.io/api/v2/query"
    # The Plausible site's reporting time zone: its `time:day` buckets and
    # `date_range` dates are days of this zone, so the tile's today is taken
    # here. It must match the site's setting in Plausible (plan §9 S11).
    plausible_timezone: str = "Europe/Zurich"
    # The first FULL day of the `stayed_10s` event in that zone (owner decision,
    # plan §6, §11 E9) — the tracker (plan PR 1) shipped on 2026-12-19, and a
    # partly measured day would count too few. Days before it carry no engaged
    # number and stay out of both sums. `ENGAGED_SINCE` overrides it.
    engaged_since: date = date(2026, 12, 20)

    # ------------------------------------------------------------------ Rate limit
    # Two token buckets per client, both in `api/rate_limit.py`, narrow first.
    #
    # NARROW — the compose path `/write/word*`, the one public read whose cost
    # is set by the CALLER's input: a unique text misses every cache and, at the
    # 160-character maximum, costs ~0.8 s of CPU and ~1.6 MB of egress. 60/min
    # sustained with a burst of 20 sits far above any human page (the
    # Schreibtafel composes one word per interaction) and far below a scripted
    # harvest.
    write_rate_limit_per_min: int = 60
    write_rate_limit_burst: int = 20

    # WIDE — every other route, GET and HEAD included (owner decision
    # 2026-09-02: block extreme use so no one can run up the bill or take the
    # service down with sheer request volume). A PROPOSAL, not a measurement:
    # 600/min with a burst of 120 is an order of magnitude above what browsing
    # the site produces — a Tafel page load is a handful of batched requests, a
    # quiz round one — and well under what walking the API in a loop needs.
    # It counts at the ORIGIN, so edge-cached reads never reach it and only
    # cache misses spend a token; `/health` and the prerendered `/seo-proxy`
    # pages are exempt (rate_limit.py says why). Either
    # `*_RATE_LIMIT_PER_MIN=0` disables that bucket.
    public_rate_limit_per_min: int = 600
    public_rate_limit_burst: int = 120

    # ------------------------------------------------------------------ CORS
    # Explicit env override wins; otherwise the effective regex is picked per
    # environment (see `cors_allow_origin_regex`) so the localhost/LAN dev
    # conveniences never widen the production allow-list.
    cors_origin_regex: str | None = None

    # ------------------------------------------------------------------ Admin auth
    # Cloudflare Access (Zero Trust) verifies a Google identity at the edge and
    # forwards Cf-Access-Jwt-Assertion to Cloud Run; api/auth.py verifies the
    # JWT against the team's JWKS endpoint. Leave unset for local dev — the
    # X-Admin-Token fallback handles CI / break-glass access.
    cf_access_team_domain: str | None = None
    cf_access_aud: str | None = None
    admin_token: str | None = None
    # Comma-separated env value parsed into a tuple. Browser users with a valid
    # JWT but an email not in this list receive 403 — required for the JWT path
    # to authorize anyone.
    admin_allowed_emails_raw: str = ""

    # ------------------------------------------------------------------ Origin gate
    # Shared secret between the Cloudflare edge and this service: a Transform
    # Rule stamps `X-Origin-Secret` onto every request it proxies for
    # api.kurrentschrift.ink, and `api/origin_gate.py` refuses anything else
    # with 403. That closes the direct `*.run.app` door, which otherwise
    # bypasses the Cloudflare rate-limiting rule, the WAF and the cache —
    # `ingress=all` on both services, no load balancer (it would cost more per
    # month than the project).
    #
    # UNSET MEANS OFF, and that is the rollback: remove the variable from the
    # Cloud Run service and the gate is gone without a deploy. Local dev and
    # the test suite never set it. `/health` and `/seo-proxy/…` are exempt even
    # when it is set — see origin_gate.py for why each one has to be.
    origin_secret: str | None = None

    # Secret Manager stores whatever bytes the version was created with, and a
    # value piped in via `echo` carries a trailing newline. Cloud Run injects
    # those bytes verbatim (`--set-secrets`), so the setting would keep the
    # newline while an HTTP header physically cannot transport one — the
    # X-Admin-Token break-glass path then rejects every request with 401 and no
    # token value can ever fix it. Strip at the source rather than at each use
    # site; whitespace is meaningless in all seven Secret-Manager-backed values,
    # and `origin_secret` and `seo_hop_secret` are compared against a header for
    # exactly the same reason the ADMIN_TOKEN incident of 2026-08 happened.
    @field_validator(
        "database_url",
        "cf_access_team_domain",
        "cf_access_aud",
        "admin_token",
        "origin_secret",
        "seo_hop_secret",
        "plausible_api_key",
        mode="after",
    )
    @classmethod
    def _strip_secret(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None

    @property
    def cors_allow_origin_regex(self) -> str:
        """The CORS origin regex the app should serve with (env override wins)."""
        if self.cors_origin_regex:
            return self.cors_origin_regex
        return _CORS_PRODUCTION_REGEX if self.is_production else _CORS_DEVELOPMENT_REGEX

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"

    @property
    def is_development(self) -> bool:
        return self.environment.lower() == "development"

    @property
    def is_database_configured(self) -> bool:
        return bool(self.database_url or self.instance_connection_name)

    @property
    def admin_allowed_emails(self) -> tuple[str, ...]:
        return tuple(e.strip().lower() for e in self.admin_allowed_emails_raw.split(",") if e.strip())


settings = Settings()
