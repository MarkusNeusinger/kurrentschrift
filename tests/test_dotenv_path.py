"""Every reader of `.env` names THIS checkout's file; none searches upward.

`load_dotenv()` without a path asks `find_dotenv()`, which walks UP the
directory tree — from the calling file, or from the working directory in a
REPL, under a debugger or under the coverage tracer — and takes the first
`.env` it meets. In a git worktree nested in the main checkout
(`.claude/worktrees/…`) without a `.env` of its own, that first file is the
main checkout's, and its `DATABASE_URL` is the shared production database:
there is no local one, local dev writes prod data. A delegated agent's local
server, migration or fixture export then reached production without anyone
asking. anyplot's delegated sessions hit exactly this twice in one day and
closed it the same way (anyplot PR #12105): every call names
`<checkout root>/.env`, and a missing file is silently skipped, so Cloud Run
and CI, which set their variables directly, are unaffected.

Two pins:

1. statically, over every tree a process here starts from: `find_dotenv` is
   never called; `load_dotenv` and `dotenv_values` always name a file; the
   file `load_dotenv` names IS this checkout's `.env`; an export always wins
   over it (no `override=True` — the throwaway stack of `/verify-frontend`
   §1b depends on that); and pydantic's `env_file` is the same file, not a
   path relative to wherever the process was started;
2. the behaviour itself: `api.main`, imported from a worktree-shaped copy
   below a decoy `.env`, ends up with no database and no admin token.
"""

from __future__ import annotations

import ast
import functools
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
DOTENV = REPO_ROOT / ".env"

# Every tree a Python process here can start from. tests/ is in on purpose:
# anyplot's last bare call sat in a test conftest.
SCANNED = ("api", "alembic", "core", "tools", "tests", ".claude")

# Never descended into: hidden directories (virtualenvs — tools/inksight keeps
# a multi-GB one — and tool caches), installed JS and bytecode. Third-party
# code is not this repository's to pin.
_SKIPPED_DIRS = {"node_modules", "__pycache__"}

# The calls that read a .env file. `find_dotenv` is not among them because it
# IS the upward search; calling it at all is the offence.
_READERS = {"load_dotenv", "dotenv_values"}

_SHAPES = 'Path(__file__).resolve().parents[N] / ".env" or REPO_ROOT / ".env"'


def _python_files() -> list[Path]:
    files: list[Path] = []
    for top in SCANNED:
        for dirpath, dirnames, filenames in os.walk(REPO_ROOT / top):
            dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and d not in _SKIPPED_DIRS)
            files += [Path(dirpath) / name for name in sorted(filenames) if name.endswith(".py")]
    return files


def _static_path(node: ast.expr, file: Path, names: dict[str, Path]) -> Path | None:
    """The path an expression denotes, for the few shapes these files use.

    `Path(__file__)`, `.resolve()`, `.parent`, `.parents[N]`, `/ "segment"` and
    a module-level name bound to one of those (`REPO_ROOT`). Anything else is
    None, and the caller treats "cannot tell" as a failure: a new reader has to
    be written in a shape this test can check, or the pin means nothing.
    """
    match node:
        case ast.Call(func=ast.Name(id="Path"), args=[ast.Name(id="__file__")], keywords=[]):
            return file
        case ast.Call(func=ast.Attribute(value=inner, attr="resolve"), args=[], keywords=[]):
            base = _static_path(inner, file, names)
            return None if base is None else base.resolve()
        case ast.Attribute(value=inner, attr="parent"):
            base = _static_path(inner, file, names)
            return None if base is None else base.parent
        case ast.Subscript(value=ast.Attribute(value=inner, attr="parents"), slice=ast.Constant(value=int(index))):
            base = _static_path(inner, file, names)
            return None if base is None else base.parents[index]
        case ast.BinOp(left=inner, op=ast.Div(), right=ast.Constant(value=str(segment))):
            base = _static_path(inner, file, names)
            return None if base is None else base / segment
        case ast.Name(id=name) if name in names:
            return names[name]
    return None


def _module_names(tree: ast.Module, file: Path) -> dict[str, Path]:
    """Module-level names bound to a path this test can evaluate, in order.

    `REPO_ROOT` imported from `core.config` counts as the checkout root: that
    module's own `env_file` is checked against the same file, so the constant
    cannot drift without failing here.
    """
    names: dict[str, Path] = {}
    for stmt in tree.body:
        if isinstance(stmt, ast.ImportFrom) and stmt.module == "core.config":
            names.update({alias.asname or alias.name: REPO_ROOT for alias in stmt.names if alias.name == "REPO_ROOT"})
        elif isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
            value = _static_path(stmt.value, file, names)
            if value is not None:
                names[stmt.targets[0].id] = value
    return names


def _callee(call: ast.Call) -> str | None:
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def _scan_source(source: str, file: Path) -> tuple[list[str], list[str]]:
    """(offences, confirmed readers) of one Python source.

    A confirmed reader is a `load_dotenv` call or an `env_file` setting that
    provably names this checkout's `.env`; the repo scan asserts the known
    ones are found, so a scanner that stopped seeing calls cannot pass.
    """
    tree = ast.parse(source, filename=str(file))
    names = _module_names(tree, file)
    where = file.relative_to(REPO_ROOT).as_posix() if file.is_relative_to(REPO_ROOT) else str(file)
    offences: list[str] = []
    confirmed: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        callee = _callee(node)
        keywords = {kw.arg: kw.value for kw in node.keywords if kw.arg}
        at = f"{where}:{node.lineno}"
        if callee == "find_dotenv":
            offences.append(f"{at}: find_dotenv() is the upward search itself — name the file ({_SHAPES})")
        elif callee in _READERS and "stream" not in keywords:  # a stream is read as handed, no file lookup
            target = node.args[0] if node.args else keywords.get("dotenv_path")
            if target is None or (isinstance(target, ast.Constant) and target.value is None):
                offences.append(f"{at}: {callee}() without a path walks up the directory tree ({_SHAPES})")
            elif callee == "load_dotenv":
                resolved = _static_path(target, file, names)
                if resolved is None:
                    offences.append(f"{at}: cannot tell which file load_dotenv() reads — write {_SHAPES}")
                elif resolved != DOTENV:
                    offences.append(f"{at}: load_dotenv() reads {resolved}, not this checkout's {DOTENV}")
                else:
                    confirmed.append(at)
                override = keywords.get("override")
                if override is not None and not (isinstance(override, ast.Constant) and override.value is False):
                    offences.append(
                        f"{at}: load_dotenv(override=…) lets .env beat an exported variable — the throwaway "
                        "stack (/verify-frontend §1b) depends on the export winning"
                    )
        if "env_file" in keywords:
            resolved = _static_path(keywords["env_file"], file, names)
            if resolved == DOTENV:
                confirmed.append(at)
            else:
                offences.append(
                    f"{at}: env_file={ast.unparse(keywords['env_file'])} is not this checkout's .env — name "
                    'REPO_ROOT / ".env"; a relative path follows whatever directory the process started in'
                )
    return offences, confirmed


@functools.cache
def _scan_repo() -> tuple[tuple[str, ...], frozenset[str]]:
    offences: list[str] = []
    confirmed: set[str] = set()
    for file in _python_files():
        found, readers = _scan_source(file.read_text(encoding="utf-8"), file)
        offences += found
        if readers:
            confirmed.add(file.relative_to(REPO_ROOT).as_posix())
    return tuple(offences), frozenset(confirmed)


def test_every_dotenv_reader_names_this_checkouts_file() -> None:
    offences, _ = _scan_repo()
    assert not offences, (
        "a .env reader can reach a file outside this checkout — in a worktree that is the main checkout's "
        "production credentials:\n" + "\n".join(offences)
    )


def test_the_scan_sees_the_readers_it_exists_for() -> None:
    """Non-vacuity: every reader the fix touched is found AND proven to name the right file."""
    _, confirmed = _scan_repo()
    expected = {
        "api/main.py",
        "alembic/env.py",
        "core/config.py",
        "tools/dbsnapshot/__init__.py",
        "tools/eigenhand/__init__.py",
        "tools/glyphbench/export_fixtures.py",
        "tools/wordbench/export_fixtures.py",
    }
    assert expected <= confirmed, f"the scan no longer confirms: {sorted(expected - confirmed)}"


# Snippets placed as if at <repo>/tools/example/cli.py, so parents[2] is the root.
_EXAMPLE = REPO_ROOT / "tools" / "example" / "cli.py"


@pytest.mark.parametrize(
    "source",
    [
        "from dotenv import load_dotenv\nload_dotenv()",
        "import dotenv\ndotenv.load_dotenv()",
        "from dotenv import load_dotenv\nload_dotenv(None)",
        "from dotenv import load_dotenv\nload_dotenv(dotenv_path=None, override=False)",
        "from dotenv import find_dotenv, load_dotenv\nload_dotenv(find_dotenv())",
        "from dotenv import dotenv_values\nvalues = dotenv_values()",
        # one level short: reads tools/.env, so the tool silently loses its credentials
        "from pathlib import Path\nfrom dotenv import load_dotenv\nload_dotenv(Path(__file__).resolve().parents[1] / '.env')",
        "import os\nfrom dotenv import load_dotenv\nload_dotenv(os.path.join(os.getcwd(), '.env'))",
        "from core.config import REPO_ROOT\nfrom dotenv import load_dotenv\nload_dotenv(REPO_ROOT / '.env', override=True)",
        "from pydantic_settings import SettingsConfigDict\nconfig = SettingsConfigDict(env_file='.env')",
    ],
    ids=[
        "bare",
        "bare-attribute",
        "none-positional",
        "none-keyword",
        "find_dotenv",
        "bare-dotenv_values",
        "wrong-parent",
        "not-evaluable",
        "override",
        "relative-env_file",
    ],
)
def test_the_scan_flags_each_way_to_reach_another_env(source: str) -> None:
    offences, _ = _scan_source(source, _EXAMPLE)
    assert offences, f"the scan let this through:\n{source}"


@pytest.mark.parametrize(
    "source",
    [
        "from pathlib import Path\nfrom dotenv import load_dotenv\nload_dotenv(Path(__file__).resolve().parents[2] / '.env')",
        "from pathlib import Path\nfrom dotenv import load_dotenv\n"
        "ROOT = Path(__file__).resolve().parent.parent.parent\nload_dotenv(ROOT / '.env', override=False)",
        "from core.config import REPO_ROOT\nfrom dotenv import load_dotenv\nload_dotenv(dotenv_path=REPO_ROOT / '.env')",
        "import io\nfrom dotenv import load_dotenv\nload_dotenv(stream=io.StringIO('A=1'))",
        "from pathlib import Path\nfrom dotenv import dotenv_values\nvalues = dotenv_values(Path('/tmp/x.env'))",
    ],
    ids=["parents", "module-constant", "core-config-root", "stream", "dotenv_values-with-path"],
)
def test_the_scan_accepts_the_checkouts_own_env(source: str) -> None:
    offences, _ = _scan_source(source, _EXAMPLE)
    assert not offences, offences


# Variables the probe reports; the parent environment must not supply them.
_PROBED = ("DATABASE_URL", "ADMIN_TOKEN")
_STRIPPED = {*_PROBED, "INSTANCE_CONNECTION_NAME", "PYTHONPATH"}


def test_api_main_in_a_worktree_never_reads_the_main_checkouts_env(tmp_path: Path) -> None:
    """The proof, as a test: a worktree-shaped copy below a decoy `.env`.

    `checkout/.env` plays the main checkout's file (decoy values, nothing
    real); `checkout/.claude/worktrees/wt/` holds a copy of `api/` and `core/`
    without a `.env` of its own — the shape a delegated agent works in. Before
    the fix, importing `api.main` there put the decoy into `os.environ` and
    into the settings. Now the copy has no database and no admin token, which
    is the honest state of a checkout that carries no credentials.
    """
    checkout = tmp_path / "checkout"
    worktree = checkout / ".claude" / "worktrees" / "wt"
    worktree.mkdir(parents=True)
    (checkout / ".env").write_text(
        "DATABASE_URL=postgresql+asyncpg://decoy:decoy@decoy.invalid:5432/decoy\nADMIN_TOKEN=decoy-admin-token\n",
        encoding="utf-8",
    )
    for package in ("api", "core"):
        shutil.copytree(REPO_ROOT / package, worktree / package, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(REPO_ROOT / "pyproject.toml", worktree / "pyproject.toml")  # api/version.py reads it on import

    # Nothing in this process's environment may stand in for the decoy or mask
    # its absence, and a coverage run must not start measuring the copy.
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in _STRIPPED and not key.startswith(("COV_CORE_", "COVERAGE_"))
    }
    env["PYTHONPATH"] = str(worktree)
    probe = (
        "import json, os\n"
        "import api.main\n"
        "from core.config import settings\n"
        "print(json.dumps({'module': api.main.__file__, "
        "'DATABASE_URL': os.environ.get('DATABASE_URL'), 'ADMIN_TOKEN': os.environ.get('ADMIN_TOKEN'), "
        "'settings.database_url': settings.database_url, 'settings.admin_token': settings.admin_token}))"
    )
    result = subprocess.run(
        [sys.executable, "-c", probe], cwd=worktree, env=env, capture_output=True, text=True, timeout=180, check=False
    )
    assert result.returncode == 0, result.stderr[-3000:]

    seen = json.loads(result.stdout.strip().splitlines()[-1])
    module = Path(seen.pop("module")).resolve()
    assert module.is_relative_to(worktree.resolve()), f"the probe imported {module}, not the worktree copy"
    assert seen == {
        "DATABASE_URL": None,
        "ADMIN_TOKEN": None,
        "settings.database_url": None,
        "settings.admin_token": None,
    }, f"the worktree read the main checkout's .env: {seen}"
