"""The suite cannot reach production, whatever a `.env`, the shell or a test itself says.

Two pins, one per layer of `tests/production_guard.py`:

1. a checkout with a decoy `.env` and a decoy environment, both naming a
   production of their own: a test that imports the API there without a single
   patch has no database, no admin token and no live API;
2. every client this repo reaches the network with is stopped at the
   connection, from a hard-coded URL to an engine on credentials a test set,
   and a refusal that never reaches the test still fails it.

No address below exists, so a broken guard turns these tests red without a
request to production.
"""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import urllib.request
from collections.abc import Iterator
from pathlib import Path

import httpx
import pytest
from sqlalchemy import text

from core.config import Settings
from core.database import connection
from tests.production_guard import BLANKED, refused


REPO_ROOT = Path(__file__).resolve().parents[1]
LIVE_API = "https://api.kurrentschrift.ink"

_DOTENV = """\
DATABASE_URL=postgresql+asyncpg://decoy:decoy@decoy.invalid:5432/decoy
DB_PASS=decoy-password
ADMIN_TOKEN=decoy-admin-token
Admin_Token=decoy-admin-token
PLAUSIBLE_API_KEY=decoy-key
MACHINE_READS_DATASET=decoy.machine_reads
KURRENTSCHRIFT_ARCHIVE=/decoy/archive
DECOY_WAS_READ=yes
"""

# What a cloud session exports: the live API with its token, and here the Cloud SQL instance and a thread count on top.
_EXPORTED = {
    "OPENBLAS_NUM_THREADS": "4",
    "INSTANCE_CONNECTION_NAME": "decoy:europe-west4:decoy",
    "ADMIN_TOKEN": "decoy-admin-token",
    "VITE_ADMIN_TOKEN": "decoy-admin-token",
    "KS_CHRONIK_ROOT": "/decoy/archive",
    "API_BASE_URL": LIVE_API,
    "EIGENHAND_API": LIVE_API,
}

# A test as someone would write it who has never heard of the guard: no patch, no fixture.
_UNPATCHED_TEST = """\
import os

import api.main
import tools.eigenhand
from api.main import app, lifespan
from core.config import settings
from core.database import connection
from tools.eigenhand.apiclient import DEFAULT_API, api_base


async def test_unpatched():
    assert os.environ["DECOY_WAS_READ"] == "yes"  # the decoy .env WAS loaded, and lost
    async with lifespan(app):
        assert connection.engine is None
    assert not connection.is_db_configured()
    assert (settings.database_url, settings.admin_token, settings.plausible_api_key) == (None, None, None)
    assert not settings.db_pass and not settings.machine_reads_dataset
    for name in ("ADMIN_TOKEN", "VITE_ADMIN_TOKEN", "KURRENTSCHRIFT_ARCHIVE", "KS_CHRONIK_ROOT"):
        assert not os.environ[name], name
    assert api_base() != DEFAULT_API
    assert (os.environ["API_BASE_URL"] or DEFAULT_API) != DEFAULT_API  # as the tools read it: empty is production
    assert os.environ["OPENBLAS_NUM_THREADS"] == "1"
"""

# The two ways a refusal gets lost: asyncio hands it over as a result, and a thread's exception ends with the thread.
# The fixture loses one on each side of its tests' own check.
_SWALLOWING_TEST = """\
import asyncio
import contextlib
import socket
import threading

import pytest


@pytest.fixture(scope="module")
def wide():
    with contextlib.suppress(BaseException):
        socket.create_connection(("before.invalid", 443))
    yield
    with contextlib.suppress(BaseException):
        socket.create_connection(("after.invalid", 443))


async def test_gather():
    async def connect():
        socket.create_connection(("swallowed.invalid", 443))

    await asyncio.gather(connect(), return_exceptions=True)


def test_thread():
    thread = threading.Thread(target=socket.create_connection, args=(("swallowed.invalid", 443),))
    thread.start()
    thread.join()


def test_wide_fixture(wide):
    pass
"""


@pytest.fixture(autouse=True)
def _refusals_expected() -> Iterator[None]:
    """The refusals below are the point; without this `tests/conftest.py` would fail each test for its own."""
    assert not refused, "left behind before this test, so not one of its own"
    yield
    refused.clear()


def _run_in_a_checkout(tmp_path: Path, source: str) -> subprocess.CompletedProcess[str]:
    """Run one test file in a copy, because the `.env` that counts is the one in the checkout's own root."""
    checkout = tmp_path / "checkout"
    (checkout / "tests").mkdir(parents=True)
    for package in ("api", "core", "tools/eigenhand"):
        shutil.copytree(REPO_ROOT / package, checkout / package, ignore=shutil.ignore_patterns("__pycache__"))
    for file in (
        "pyproject.toml",
        "tools/__init__.py",
        "tests/__init__.py",
        "tests/conftest.py",
        "tests/production_guard.py",
    ):
        shutil.copy2(REPO_ROOT / file, checkout / file)
    (checkout / ".env").write_text(_DOTENV, encoding="utf-8")
    (checkout / "tests" / "test_inner.py").write_text(source, encoding="utf-8")

    # The decoys have to arrive through the guard, not past it, and a coverage run must not measure the copy.
    env = {key: value for key, value in os.environ.items() if not key.startswith(("COV_CORE_", "COVERAGE_"))}
    for name in (*BLANKED, "PYTHONPATH"):
        env.pop(name, None)
    env |= _EXPORTED
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_inner.py"],
        cwd=checkout,
        env=env,
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
    )


def test_a_test_without_a_patch_finds_no_production(tmp_path: Path) -> None:
    result = _run_in_a_checkout(tmp_path, _UNPATCHED_TEST)
    assert result.returncode == 0, result.stdout[-4000:] + result.stderr[-2000:]
    assert "1 passed" in result.stdout


def test_a_swallowed_refusal_still_fails_its_test(tmp_path: Path) -> None:
    result = _run_in_a_checkout(tmp_path, _SWALLOWING_TEST)
    # Each test passes and then gets its error; the wide fixture's two attempts share the one of the last test.
    assert "3 passed" in result.stdout and "3 errors" in result.stdout, result.stdout[-4000:] + result.stderr[-2000:]
    for host in ("swallowed", "before", "after"):
        assert f"before it, tried to reach '{host}.invalid'" in result.stdout, host


def test_every_secret_the_api_takes_is_blanked() -> None:
    """A Secret-Manager-backed setting added later belongs in the guard, or a `.env` hands it to the suite."""
    secrets = Settings.__pydantic_decorators__.field_validators["_strip_secret"].info.fields
    missing = {name.upper() for name in secrets} - set(BLANKED)
    assert not missing, f"add to BLANKED in tests/production_guard.py: {sorted(missing)}"


def test_a_hard_coded_url_is_refused() -> None:
    with pytest.raises(pytest.fail.Exception, match=r"'hard-coded\.invalid'"):
        urllib.request.build_opener(urllib.request.ProxyHandler({})).open("https://hard-coded.invalid", timeout=5)


async def test_an_async_client_is_refused() -> None:
    async with httpx.AsyncClient(trust_env=False) as client:
        with pytest.raises(pytest.fail.Exception, match=r"'hard-coded\.invalid'"):
            await client.get("https://hard-coded.invalid")


@pytest.mark.parametrize("connect", ["connect", "connect_ex"])
@pytest.mark.parametrize(
    ("family", "address"),
    [
        (socket.AF_INET, ("127.0.0.1", 8000)),  # the dev server, whose database is the shared one
        (socket.AF_INET, ("203.0.113.1", 5432)),
        (socket.AF_UNIX, "/cloudsql/project:region:instance/.s.PGSQL.5432"),
        (socket.AF_UNIX, "/tmp/dev-server.sock"),
        (socket.AF_UNIX, "/tmp/pymp-dev-server.sock"),  # multiprocessing's prefix, but not its directory
    ],
    ids=["loopback", "address", "cloud-sql-socket", "dev-server-socket", "lookalike-socket"],
)
def test_a_bare_socket_is_refused(connect: str, family: socket.AddressFamily, address: object) -> None:
    with socket.socket(family) as sock, pytest.raises(pytest.fail.Exception, match="no test opens a connection"):
        sock.settimeout(1)  # so that a broken guard fails here instead of waiting for an answer
        getattr(sock, connect)(address)


async def test_a_database_url_a_test_sets_itself_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """The engine the API builds, on an address like the Cloud SQL instance's public IP."""
    monkeypatch.setattr(connection, "DATABASE_URL", "postgresql+asyncpg://decoy:decoy@203.0.113.1:5432/decoy")
    monkeypatch.setattr(connection, "engine", None)
    monkeypatch.setattr(connection, "AsyncSessionLocal", None)
    try:
        with pytest.raises(pytest.fail.Exception, match=r"203\.0\.113\.1"):
            async with connection.get_db_context() as session:
                await session.execute(text("SELECT 1"))
    finally:
        await connection.close_db()
