"""No test reaches production: neither the shared database nor the live API.

There is no local database here. The author's `.env` names the shared Cloud
SQL instance, `api.main` and the tools load that file on import, and a cloud
session exports the live API together with its admin token. A test that forgot
one patch would read or write real data there, while CI, which has neither
file nor secret, stays green. So `tests/conftest.py` calls `install()` before
anything else is imported, and it closes both ways out:

1. **The environment.** Every variable that names a production resource or
   carries a key to one is BLANKED, not deleted: `load_dotenv`,
   pydantic-settings and the two parsers in `tools/glyphlab` and
   `tools/wordlab` all let an existing variable win over the `.env` file, so
   an empty value keeps the file out where a missing one would let it in. The
   API bases get an address instead, because the tools read an empty base as
   "take production".
2. **The socket.** What no variable controls, such as a hard-coded
   `https://api.kurrentschrift.ink` or credentials a test sets itself, stops
   at the connection. Loopback is refused as well: a dev server on port 8000
   writes the shared database, and a cloud session's egress proxy listens on
   loopback too.

The second layer lives in Python's `socket` module and in this process. A
child process that a test starts and a client that connects in C (uvloop,
grpc) have the first layer only.

`tests/test_production_guard.py` pins both.
"""

from __future__ import annotations

import ipaddress
import os
import socket
from pathlib import Path
from typing import Any, NoReturn

import pytest
from dotenv import dotenv_values


_CHECKOUT = Path(__file__).resolve().parents[1]

# `.invalid` never resolves (RFC 2606), and https satisfies the tools that refuse a plain-text base.
UNREACHABLE_API = "https://production.invalid"

BLANKED = (
    # The shared database, by URL or through the Cloud SQL connector.
    "DATABASE_URL",
    "INSTANCE_CONNECTION_NAME",
    "DB_PASS",
    # The other Secret-Manager-backed settings of the API, ADMIN_TOKEN also as the key of every tool that writes and,
    # under its second name, of the SPA.
    "ADMIN_TOKEN",
    "VITE_ADMIN_TOKEN",
    "CF_ACCESS_AUD",
    "CF_ACCESS_TEAM_DOMAIN",
    "ORIGIN_SECRET",
    "PLAUSIBLE_API_KEY",
    "SEO_HOP_SECRET",
    # The BigQuery dataset behind the statistics, and the clones of the private archive.
    "MACHINE_READS_DATASET",
    "KURRENTSCHRIFT_ARCHIVE",
    "KS_CHRONIK_ROOT",
)

ENVIRONMENT = {**dict.fromkeys(BLANKED, ""), "API_BASE_URL": UNREACHABLE_API, "EIGENHAND_API": UNREACHABLE_API}

# What was refused so far. `tests/conftest.py` fails the test at whose end this is not empty, and empties it.
refused: list[str] = []

_real_connect = socket.socket.connect
_real_connect_ex = socket.socket.connect_ex
_real_getaddrinfo = socket.getaddrinfo


def install() -> None:
    """Close both ways out for the rest of the process."""
    # `Settings` ignores the case of a name and takes the last spelling it meets. So every spelling that the shell or
    # the `.env` uses is blanked, and the usual one comes last, so that a value a test sets still counts.
    for spelling in {*os.environ, *dotenv_values(_CHECKOUT / ".env")}:
        if spelling.upper() in ENVIRONMENT:
            os.environ[spelling] = ENVIRONMENT[spelling.upper()]
    for name, value in ENVIRONMENT.items():
        os.environ.pop(name, None)
        os.environ[name] = value
    socket.socket.connect = _connect
    socket.socket.connect_ex = _connect_ex
    socket.getaddrinfo = _getaddrinfo


def _refuse(target: object) -> NoReturn:
    # `pytest.fail` raises a BaseException: the `except Exception` around the API's database start-up and the
    # tools' own error handling cannot swallow it and leave the test green. A thread, a background task or
    # `gather(return_exceptions=True)` still can, so the refusal is also written down.
    refused.append(repr(target))
    pytest.fail(
        f"this test tried to reach {target!r}, and no test opens a connection (tests/production_guard.py). "
        "Use the `api` fixture, which runs on an in-memory database, or a fake client."
    )


def _check(sock: socket.socket, address: Any) -> None:
    # The one exception is multiprocessing's own traffic, in the directory it creates for itself. Any other Unix
    # socket can lead out as well: Postgres, the Cloud SQL proxy and a dev server all listen on one if asked to.
    if sock.family == socket.AF_UNIX and Path(os.fsdecode(address)).parent.name.startswith("pymp-"):
        return
    _refuse(address)


def _connect(self: socket.socket, address: Any) -> None:
    _check(self, address)
    _real_connect(self, address)


def _connect_ex(self: socket.socket, address: Any) -> int:
    _check(self, address)
    return _real_connect_ex(self, address)


def _getaddrinfo(host: str | bytes | None, *args: Any, **kwargs: Any) -> list[Any]:
    """Refuse the lookup of a name, so that the failure shows the host and is the same without a network."""
    name = os.fsdecode(host) if host else "localhost"
    if name != "localhost":
        try:
            ipaddress.ip_address(name)
        except ValueError:
            _refuse(name)
    return _real_getaddrinfo(host, *args, **kwargs)
