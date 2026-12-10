"""Every reader of `.env` names THIS checkout's file; none searches upward.

`load_dotenv()` without a path asks `find_dotenv()`, which walks UP the
directory tree — from the calling file, or from the working directory in a
REPL, under a debugger or under the coverage tracer — and takes the first
`.env` it meets. In a git worktree nested in the main checkout
(`.claude/worktrees/…`) without a `.env` of its own, that first file is the
main checkout's, and its `DATABASE_URL` is the shared production database:
there is no local one, local dev writes prod data. A delegated agent's local
server, migration or fixture export would then reach production without
anyone asking. anyplot's delegated sessions hit exactly this twice in one day
and closed it the same way (anyplot PR #12105): every call names
`<checkout root>/.env`, and a missing file is silently skipped, so Cloud Run
and CI, which set their variables directly, are unaffected.

Two pins:

1. statically, over every tree a process here starts from: `find_dotenv` is
   never called; `load_dotenv` and `dotenv_values` always name a file, and
   `dotenv_values` never a relative one; the file `load_dotenv` names IS this
   checkout's `.env`; an export always wins over it (no `override=True` — the
   throwaway stack of `/verify-frontend` §1b depends on that); and pydantic's
   `env_file`, however it is set, is the same file, not a path relative to
   wherever the process was started. A reader imported under another name
   counts as itself. A hand-rolled parser is beyond the scan — the two that
   exist, in `tools/glyphlab` and `tools/wordlab`, read `REPO_ROOT / ".env"`;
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

from tests.checkout_files import checkout_files


REPO_ROOT = Path(__file__).resolve().parents[1]

# Every tree a Python process here can start from. tests/ is in on purpose:
# anyplot's last bare call sat in a test conftest.
SCANNED = ("api", "alembic", "core", "tools", "tests", ".claude")

# The calls that read a .env file. `find_dotenv` is not among them because it
# IS the upward search; calling it at all is the offence.
_READERS = {"load_dotenv", "dotenv_values"}

_SHAPES = 'Path(__file__).resolve().parents[N] / ".env" or REPO_ROOT / ".env"'


def _python_files(root: Path) -> list[Path]:
    """The Python files of the checkout at `root`, never those of a worktree nested in it."""
    return [file for top in SCANNED for file in checkout_files(root / top, ".py")]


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


def _relative_literal(node: ast.expr) -> str | None:
    """A relative path written out as `".env"` or `Path(".env")`, else None.

    Such a path is resolved against the working directory, so the file it
    names depends on where the process was started, not on the checkout.
    """
    match node:
        case ast.Constant(value=str(text)) | ast.Call(func=ast.Name(id="Path"), args=[ast.Constant(value=str(text))]):
            return None if Path(text).is_absolute() else text
    return None


def _module_names(tree: ast.Module, file: Path, root: Path) -> dict[str, Path]:
    """Module-level names bound to a path this test can evaluate, in order.

    `REPO_ROOT` imported from `core.config` counts as the checkout root: that
    module's own `env_file` is checked against the same file, so the constant
    cannot drift without failing here.
    """
    names: dict[str, Path] = {}
    for stmt in tree.body:
        if isinstance(stmt, ast.ImportFrom) and stmt.module == "core.config":
            names.update({alias.asname or alias.name: root for alias in stmt.names if alias.name == "REPO_ROOT"})
        elif isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
            value = _static_path(stmt.value, file, names)
            if value is not None:
                names[stmt.targets[0].id] = value
    return names


def _dotenv_aliases(tree: ast.Module) -> dict[str, str]:
    """Local names bound to python-dotenv's functions, so `load_dotenv as ld` is still seen."""
    return {
        alias.asname or alias.name: alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "dotenv"
        for alias in node.names
    }


def _callee(call: ast.Call, aliases: dict[str, str]) -> str | None:
    if isinstance(call.func, ast.Name):
        return aliases.get(call.func.id, call.func.id)
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def _env_file_settings(tree: ast.Module) -> list[tuple[int, ast.expr]]:
    """(line, value) of every place pydantic-settings is told which `.env` to read.

    `SettingsConfigDict(env_file=…)`, a plain `model_config = {"env_file": …}`,
    pydantic v1's `class Config: env_file = …`, and `Settings(_env_file=…)` at
    instantiation.
    """
    found: list[tuple[int, ast.expr]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            found += [(node.lineno, kw.value) for kw in node.keywords if kw.arg in ("env_file", "_env_file")]
        elif isinstance(node, ast.Dict):
            found += [
                (node.lineno, value)
                for key, value in zip(node.keys, node.values, strict=True)
                if isinstance(key, ast.Constant) and key.value == "env_file"
            ]
        elif isinstance(node, ast.ClassDef):
            found += [
                (stmt.lineno, stmt.value)
                for stmt in node.body
                if isinstance(stmt, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == "env_file" for target in stmt.targets)
            ]
    return found


def _scan_source(source: str, file: Path, root: Path = REPO_ROOT) -> tuple[list[str], list[str]]:
    """(offences, confirmed readers) of one Python source in the checkout at `root`.

    A confirmed reader is a `load_dotenv` call or an `env_file` setting that
    provably names this checkout's `.env`; the repo scan asserts the known
    ones are found, so a scanner that stopped seeing calls cannot pass.
    """
    tree = ast.parse(source, filename=str(file))
    dotenv = root / ".env"
    names = _module_names(tree, file, root)
    aliases = _dotenv_aliases(tree)
    where = file.relative_to(root).as_posix() if file.is_relative_to(root) else str(file)
    offences: list[str] = []
    confirmed: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        callee = _callee(node, aliases)
        keywords = {kw.arg: kw.value for kw in node.keywords if kw.arg}
        at = f"{where}:{node.lineno}"
        if callee == "find_dotenv":
            offences.append(f"{at}: find_dotenv() is the upward search itself — name the file ({_SHAPES})")
        elif callee in _READERS and "stream" not in keywords:  # a stream is read as handed, no file lookup
            target = node.args[0] if node.args else keywords.get("dotenv_path")
            if target is None or (isinstance(target, ast.Constant) and target.value is None):
                offences.append(f"{at}: {callee}() without a path walks up the directory tree ({_SHAPES})")
            elif callee == "dotenv_values":
                relative = _relative_literal(target)
                if relative is not None:
                    offences.append(f"{at}: dotenv_values({relative!r}) follows the working directory ({_SHAPES})")
            else:
                resolved = _static_path(target, file, names)
                if resolved is None:
                    offences.append(f"{at}: cannot tell which file load_dotenv() reads — write {_SHAPES}")
                elif resolved != dotenv:
                    offences.append(f"{at}: load_dotenv() reads {resolved}, not this checkout's {dotenv}")
                else:
                    confirmed.append(at)
                override = keywords.get("override")
                if override is not None and not (isinstance(override, ast.Constant) and override.value is False):
                    offences.append(
                        f"{at}: load_dotenv(override=…) lets .env beat an exported variable — the throwaway "
                        "stack (/verify-frontend §1b) depends on the export winning"
                    )
    for line, value in _env_file_settings(tree):
        at = f"{where}:{line}"
        if isinstance(value, ast.Constant) and value.value is None:
            continue  # no file at all: nothing to reach
        if _static_path(value, file, names) == dotenv:
            confirmed.append(at)
        else:
            offences.append(
                f"{at}: env_file={ast.unparse(value)} is not this checkout's .env — name "
                'REPO_ROOT / ".env"; a relative path follows whatever directory the process started in'
            )
    return offences, confirmed


def _scan_tree(root: Path) -> tuple[tuple[str, ...], frozenset[str]]:
    """(offences, files with a confirmed reader) of the checkout at `root`."""
    root = root.resolve()  # the readers' own paths go through .resolve()
    offences: list[str] = []
    confirmed: set[str] = set()
    for file in _python_files(root):
        found, readers = _scan_source(file.read_text(encoding="utf-8"), file, root)
        offences += found
        if readers:
            confirmed.add(file.relative_to(root).as_posix())
    return tuple(offences), frozenset(confirmed)


@functools.cache
def _scan_repo() -> tuple[tuple[str, ...], frozenset[str]]:
    return _scan_tree(REPO_ROOT)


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


@pytest.mark.parametrize("git_entry", ["file", "directory"], ids=["worktree", "clone"])
def test_the_scan_stops_at_a_nested_checkout(tmp_path: Path, git_entry: str) -> None:
    """A delegated agent's worktree under `.claude/worktrees/` is another checkout.

    Its readers rightly name ITS root's `.env`, which is not this checkout's;
    the walk stops at its `.git` entry instead of reporting them as offences.
    """
    reader = "from pathlib import Path\nfrom dotenv import load_dotenv\nload_dotenv(Path(__file__).resolve().parents[2] / '.env')\n"
    nested = tmp_path / ".claude" / "worktrees" / "agent-x"
    for root in (tmp_path, nested):
        cli = root / "tools" / "example" / "cli.py"
        cli.parent.mkdir(parents=True)
        cli.write_text(reader, encoding="utf-8")
    if git_entry == "file":
        (nested / ".git").write_text("gitdir: /elsewhere/.git/worktrees/agent-x\n", encoding="utf-8")
    else:
        (nested / ".git").mkdir()

    assert _scan_tree(tmp_path) == ((), frozenset({"tools/example/cli.py"}))


# Snippets placed as if at <repo>/tools/example/cli.py, so parents[2] is the root.
_EXAMPLE = REPO_ROOT / "tools" / "example" / "cli.py"


@pytest.mark.parametrize(
    "source",
    [
        "from dotenv import load_dotenv\nload_dotenv()",
        "import dotenv\ndotenv.load_dotenv()",
        "from dotenv import load_dotenv as ld\nld()",
        "from dotenv import load_dotenv\nload_dotenv(None)",
        "from dotenv import load_dotenv\nload_dotenv(dotenv_path=None, override=False)",
        "from dotenv import find_dotenv, load_dotenv\nload_dotenv(find_dotenv())",
        "from dotenv import dotenv_values\nvalues = dotenv_values()",
        "from dotenv import dotenv_values\nvalues = dotenv_values('.env')",
        # one level short: reads tools/.env, so the tool silently loses its credentials
        "from pathlib import Path\nfrom dotenv import load_dotenv\nload_dotenv(Path(__file__).resolve().parents[1] / '.env')",
        "import os\nfrom dotenv import load_dotenv\nload_dotenv(os.path.join(os.getcwd(), '.env'))",
        "from core.config import REPO_ROOT\nfrom dotenv import load_dotenv\nload_dotenv(REPO_ROOT / '.env', override=True)",
        "from pydantic_settings import SettingsConfigDict\nconfig = SettingsConfigDict(env_file='.env')",
        "class Settings:\n    model_config = {'env_file': '.env'}",
        "class Settings:\n    class Config:\n        env_file = '.env'",
        "from core.config import Settings\nsettings = Settings(_env_file='.env')",
    ],
    ids=[
        "bare",
        "bare-attribute",
        "bare-alias",
        "none-positional",
        "none-keyword",
        "find_dotenv",
        "bare-dotenv_values",
        "relative-dotenv_values",
        "wrong-parent",
        "not-evaluable",
        "override",
        "relative-env_file",
        "relative-env_file-dict",
        "relative-env_file-config-class",
        "relative-_env_file",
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
        "from core.config import REPO_ROOT\nfrom dotenv import load_dotenv as ld\nld(REPO_ROOT / '.env')",
        "import io\nfrom dotenv import load_dotenv\nload_dotenv(stream=io.StringIO('A=1'))",
        "from pathlib import Path\nfrom dotenv import dotenv_values\nvalues = dotenv_values(Path('/tmp/x.env'))",
        "from core.config import Settings\nsettings = Settings(_env_file=None)",
    ],
    ids=[
        "parents",
        "module-constant",
        "core-config-root",
        "alias-with-root",
        "stream",
        "dotenv_values-with-path",
        "no-env_file",
    ],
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
    without a `.env` of its own — the shape a delegated agent works in. With a
    bare `load_dotenv()`, importing `api.main` there put the decoy into
    `os.environ` and into the settings. The copy must have no database and no
    admin token, which is the honest state of a checkout that carries no
    credentials.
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
