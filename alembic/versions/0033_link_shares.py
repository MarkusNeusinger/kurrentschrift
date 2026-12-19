"""Add link_shares — one counter per day, platform, verdict, page and source of shared links

A messenger or a social network that shows a link's preview fetches the page's
og:image, and from PR 4b on that image is served by the API
(`GET /og/{page}.png`, api/routers/og.py). The fetch is the one trace a share
leaves — it runs no JavaScript, so no page analytics sees it — and
`api/shared_links.py` adds one to this counter after the image was served
(docs/proposals/statistik-seite.md §5, anyplot's `link_shares`).

A row is a count and the five values that name it: no address, no user agent,
no time of day, so the rows are kept without a limit (§11 E5). The five
columns are the primary key, so the counter's `ON CONFLICT` adds to one row;
none of them is ever NULL (a NULL in a key conflicts with nothing and would
add a row per fetch). No id columns — anyplot's spec/library ids have no
counterpart here, a page key names everything.

`page` is CHECKed against the closed key list (`core.database.models.
SHARE_PAGES`, spelled out literally below so a later edit of the constant
cannot rewrite this revision) and `source` against `live`/`synthetic`.
`platform` has no CHECK: its set grows with every service that learns to
preview links, and the API writes only names from its own closed table. The
CHECKs are portable IN lists: the HTTP harness builds the same model on
SQLite.

Revision ID: 0033
Revises: 0032
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op


revision: str = "0033"
down_revision: str | None = "0032"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


PAGES = (
    "home",
    "schriftkunde",
    "lesen",
    "vergleichen",
    "schreiben",
    "uebungsblatt",
    "federprobe",
    "tafel",
    "quiz",
    "statistik",
)
SOURCES = ("live", "synthetic")


def _in_list(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN ({', '.join(repr(value) for value in values)})"


def upgrade() -> None:
    op.create_table(
        "link_shares",
        sa.Column("day", sa.Date(), primary_key=True, nullable=False),
        sa.Column("platform", sa.String(32), primary_key=True, nullable=False),
        sa.Column("verified", sa.Boolean(), primary_key=True, nullable=False),
        sa.Column("page", sa.String(20), primary_key=True, nullable=False),
        sa.Column("source", sa.String(16), primary_key=True, nullable=False),
        sa.Column("fetches", sa.Integer(), nullable=False),
        sa.CheckConstraint(_in_list("page", PAGES), name="ck_link_shares_page"),
        sa.CheckConstraint(_in_list("source", SOURCES), name="ck_link_shares_source"),
    )


def downgrade() -> None:
    op.drop_table("link_shares")
