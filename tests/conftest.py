"""Pytest fixtures: a synthetic chart + bbox so pipeline tests don't depend on
real data, plus the in-memory HTTP `api` harness shared by the API suites.

Two things have to be settled before anything else is imported: the ways to
production are closed (`tests/production_guard.py`), because `core` and the
tools read their environment on import, and the BLAS threads are pinned,
because numpy reads theirs when it loads."""

from __future__ import annotations

import os

from tests import production_guard


production_guard.install()

# The solvers are not bit-reproducible across thread environments (CLAUDE.md, the BLAS rule), so without the pin a
# test could pass on one machine and fail on another. An exported value loses: it is one of those environments.
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"

import json  # noqa: E402
import logging  # noqa: E402
from collections.abc import Iterator  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402
import pytest  # noqa: E402


def _fail_on_a_swallowed_refusal() -> None:
    # One by one, so that what a worker adds in the meantime stays for the next check.
    attempts = ", ".join([production_guard.refused.pop(0) for _ in range(len(production_guard.refused))])
    assert not attempts, f"this test, or a fixture or worker before it, tried to reach {attempts} (see conftest.py)"


@pytest.fixture(autouse=True)
def _no_connection_attempted() -> Iterator[None]:
    """Fail a test whose refused connection was swallowed on the way, by a thread or a background task.

    Nothing is cleared at the start: what an import, a wider fixture or a late worker left behind counts here too."""
    yield
    _fail_on_a_swallowed_refusal()


@pytest.fixture(autouse=True, scope="session")
def _no_connection_attempted_at_the_end() -> Iterator[None]:
    """The same for what runs after the last test's own check, such as the teardown of a module's fixture."""
    yield
    _fail_on_a_swallowed_refusal()


@pytest.fixture(autouse=True)
def _stats_cache_open() -> Iterator[None]:
    """Every test that runs the API's lifespan to its end calls `stats_cache.shutdown`, which refuses new queries
    for the rest of the process; lift that around each test so no suite depends on the order the others ran in."""
    from api import stats_cache

    stats_cache._closing = False
    yield
    stats_cache._closing = False


@pytest.fixture
def synthetic_chart() -> np.ndarray:
    """800x800 white grayscale ([0,1] float) with a thick black '|' downstroke
    from (400, 200) to (400, 600). Useful as a stand-in for a Loth-style glyph.
    """
    img = np.ones((800, 800), dtype=np.float32)
    img[200:600, 392:408] = 0.05  # 16px wide vertical bar
    return img


@pytest.fixture
def synthetic_bbox() -> dict:
    """Bbox that fully contains the synthetic glyph and sets baseline/midband
    so the x-height pixel unit is 100 (== a 1.0 unit in template coords).
    """
    return {
        "y0": 100,
        "y1": 700,
        "x0": 300,
        "x1": 500,
        "mask_strokes": [],
        "baseline_y": 600,
        "midband_y": 500,
        "n_anchors": 30,
    }


@pytest.fixture
def synthetic_chart_path(tmp_path, synthetic_chart) -> str:
    """Persist the synthetic chart to disk and return its absolute path."""
    from PIL import Image

    out = tmp_path / "chart.png"
    Image.fromarray((synthetic_chart * 255).astype(np.uint8), mode="L").save(out)
    return str(out)


@pytest.fixture
async def api(monkeypatch):
    """The FastAPI app wired to a fresh in-memory aiosqlite DB.

    - `get_db` is dependency-overridden with sessions off a StaticPool engine
      (one shared connection, so seeded rows are visible to request sessions);
    - `api.dependencies.is_db_configured` is forced True so `require_db` passes,
      although the suite has no database configured;
    - a known ADMIN_TOKEN is configured (individual tests may unset it);
    - BOTH token buckets are emptied of the previous test's requests — they are
      process-wide singletons, so without this the suite would spend one shared
      burst across every test that makes a request (the wide bucket sees every
      single one) and the last tests would start seeing 429s. Each test keeps
      the real limiters, with their own full buckets
      (`tests/test_api_rate_limit.py` drives them on a fake clock).

    Harness/client classes live in `tests/api_harness.py`.
    """
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
    from sqlalchemy.pool import StaticPool

    import api.dependencies as api_dependencies
    from api.main import app
    from api.rate_limit import public_limiter, write_limiter
    from core.config import settings
    from core.database import Base, get_db
    from tests.api_harness import ADMIN_TOKEN, AsgiClient, Harness

    engine = create_async_engine("sqlite+aiosqlite://", poolclass=StaticPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def _override_get_db():
        async with session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = _override_get_db
    monkeypatch.setattr(api_dependencies, "is_db_configured", lambda: True)
    # The statistics read through `get_db_context`, not `get_db`, so the override above never reaches them: they
    # see no database, no BigQuery dataset and no Plausible key unless a test wires one (tests/test_api_stats.py).
    monkeypatch.setattr(settings, "admin_token", ADMIN_TOKEN)
    write_limiter.reset()
    public_limiter.reset()

    try:
        yield Harness(AsgiClient(app), session_maker)
    finally:
        app.dependency_overrides.pop(get_db, None)
        await engine.dispose()


class MachineLines(logging.Handler):
    """Collects what the machine-read logger writes during one test (ported from anyplot's API conftest)."""

    def __init__(self) -> None:
        super().__init__(level=logging.INFO)
        self._raw: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self._raw.append(record.getMessage())

    @property
    def raw(self) -> list[str]:
        """What was written, once the writer thread has handed over everything queued so far."""
        from api.machine_reads import flush

        assert flush(), "the machine-read writer did not empty its queue in time"
        return self._raw

    @property
    def lines(self) -> list[dict[str, Any]]:
        return [json.loads(message) for message in self.raw]


@pytest.fixture
def machine_lines() -> Iterator[MachineLines]:
    """The machine-read lines of the test. The logger does not propagate (its lines must reach stdout bare), so
    `caplog` never sees them; this handler hangs on the logger itself.

    The in-process test client runs no lifespan, so this fixture starts the writer thread the lifespan would
    (without it the API acks nothing and queues nothing) and stops it again."""
    from api import machine_reads

    machine_reads.stop_writer()
    handler = MachineLines()
    lines_logger = logging.getLogger(machine_reads.LOGGER_NAME)
    lines_logger.addHandler(handler)
    machine_reads.start_writer()
    try:
        yield handler
    finally:
        machine_reads.stop_writer()
        lines_logger.removeHandler(handler)


@pytest.fixture
def production(monkeypatch):
    """Run the test as the deployed service: the machine-read lines are written in production only."""
    from core.config import settings

    monkeypatch.setattr(settings, "environment", "production")
