"""A tool started without arguments leaves nothing that `git add -A` would pick up.

The tools under `tools/` read the learned dataset, which is reserved outside the
MIT grant (`docs/reference/quellen-und-rechte.md` §5), and most of them write
what they derive from it into a default path. `tools.laufform.harvest` wrote its
drafts, occurrences and word records into the repo root under names that nothing
ignored, so only discipline kept them out of a public commit. The history guard
(`test_reserved_history.py`) fires after the push, when the blob is already
public. This one fires while the path is still only a default in the code.

Scope: a default written as `Path("…")` in the `add_argument` call itself, read
from the repo root, which is where the tools are started. A default built from a
module constant is not resolved here.
"""

from __future__ import annotations

import ast
import shutil
import subprocess
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git executable not available here")


def _literal_path_defaults(path: Path) -> list[str]:
    """Every `default=Path("…")` handed to an `add_argument` call in one file."""
    found = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"), filename=str(path))):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
            continue
        if node.func.attr != "add_argument":
            continue
        for keyword in node.keywords:
            value = keyword.value
            if (
                keyword.arg == "default"
                and isinstance(value, ast.Call)
                and isinstance(value.func, ast.Name)
                and value.func.id == "Path"
                and len(value.args) == 1
                and isinstance(value.args[0], ast.Constant)
            ):
                found.append(str(value.args[0].value))
    return found


def _git_says(*args: str) -> bool:
    """Exit status 0 or 1 of a yes/no git question; anything else is an error."""
    # A personal global ignore file must not hide a gap in the repo's own rules.
    command = ["git", "-C", str(REPO_ROOT), "-c", "core.excludesFile=", *args]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    assert result.returncode in (0, 1), result.stderr
    return result.returncode == 0


def _ignored(path: str) -> bool:
    # A rule such as `fixtures/` matches directories only, and git cannot tell
    # that a missing path is meant as one unless it ends in a slash.
    as_directory = path if Path(path).suffix else f"{path}/"
    return _git_says("check-ignore", "-q", path) or _git_says("check-ignore", "-q", as_directory)


def _tracked(path: str) -> bool:
    # Files only: git calls a directory tracked as soon as one file in it is,
    # and would still offer every new file beside it.
    return bool(Path(path).suffix) and _git_says("ls-files", "--error-unmatch", path)


DEFAULTS = sorted(
    {
        (source.relative_to(REPO_ROOT).as_posix(), default)
        for source in (REPO_ROOT / "tools").rglob("*.py")
        for default in _literal_path_defaults(source)
    }
)


def test_the_scan_sees_the_harvest() -> None:
    """Without this, a scan that finds nothing would pass as an all-clear."""
    names = {default for source, default in DEFAULTS if source == "tools/laufform/harvest.py"}
    assert names >= {"laufform_drafts.json", "laufform_occurrences.json", "laufform_words.json"}


@pytest.mark.parametrize(("source", "default"), DEFAULTS)
def test_a_default_path_is_ignored_or_tracked(source: str, default: str) -> None:
    assert _ignored(default) or _tracked(default), (
        f"{source} uses {default} by default, and git would offer that file for a commit. "
        "Write below temp/ or runs/, or add the name to .gitignore "
        "(docs/reference/quellen-und-rechte.md §5)."
    )


@pytest.mark.parametrize("name", ["laufform_diag.csv", "tools/laufform/laufform_drafts.json"])
def test_the_other_harvest_names_are_ignored(name: str) -> None:
    """The documented diagnostics name, and a harvest started from a subdirectory."""
    assert _ignored(name)
