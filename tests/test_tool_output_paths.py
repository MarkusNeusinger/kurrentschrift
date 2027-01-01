"""A tool started without arguments leaves no new file that `git add -A` would pick up.

The tools under `tools/` read the learned dataset, which is reserved outside the
MIT grant (`docs/reference/quellen-und-rechte.md` §5), and most of them write
what they derive from it into a default path. `tools.laufform.harvest` wrote its
drafts, occurrences and word records into the repo root under names that nothing
ignored, so only discipline kept them out of a public commit. The history guard
(`test_reserved_history.py`) fires after the push, when the blob is already
public. This one fires while the path is still only a default in the code.

Scope: a path written out in the `add_argument` call itself, as
`default=Path("…")` or as a plain string beside `type=Path`, read from the repo
root, which is where the tools are started. Other spellings, above all a default
built from a module constant, are not resolved here.
"""

from __future__ import annotations

import ast
import shutil
import subprocess
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
# Third-party code a developer may have installed or cloned below tools/: slow
# to parse, and its defaults are not ours to judge.
FOREIGN_DIRS = {".venv", "vendor"}

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git executable not available here")


def _written_out_path(call: ast.Call) -> str | None:
    """The default path of one `add_argument` call, if the call spells it out."""
    options = {keyword.arg: keyword.value for keyword in call.keywords}
    default = options.get("default")
    if isinstance(default, ast.Call) and isinstance(default.func, ast.Name) and default.func.id == "Path":
        default = default.args[0] if len(default.args) == 1 else None
    elif not (isinstance(options.get("type"), ast.Name) and options["type"].id == "Path"):
        return None
    return default.value if isinstance(default, ast.Constant) and isinstance(default.value, str) else None


def _path_defaults(source: str) -> set[str]:
    calls = (
        node
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument"
    )
    return {path for call in calls if (path := _written_out_path(call)) is not None}


def _ignored(path: str) -> bool:
    # A personal global ignore file must not hide a gap in the repo's own rules.
    command = ["git", "-C", str(REPO_ROOT), "-c", "core.excludesFile=", "check-ignore", "-q", path]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    assert result.returncode in (0, 1), result.stderr
    return result.returncode == 0


SOURCES = [path.relative_to(REPO_ROOT) for path in sorted((REPO_ROOT / "tools").rglob("*.py"))]
DEFAULTS = [
    (source.as_posix(), default)
    for source in SOURCES
    if not FOREIGN_DIRS & set(source.parts)
    for default in sorted(_path_defaults((REPO_ROOT / source).read_text(encoding="utf-8")))
]


@pytest.mark.parametrize(
    ("argument", "expected"),
    [
        ('type=Path, default=Path("leak.json")', {"leak.json"}),
        ('type=Path, default="leak.json"', {"leak.json"}),
        ('default="leak.json"', set()),
        ("type=Path, default=DEFAULT_OUT", set()),
        ("type=Path", set()),
    ],
)
def test_the_scan_reads_both_spellings(argument: str, expected: set[str]) -> None:
    assert _path_defaults(f'parser.add_argument("--out", {argument})') == expected


def test_the_scan_sees_the_harvest() -> None:
    """Without this, a scan that finds nothing would pass as an all-clear."""
    names = {default for source, default in DEFAULTS if source == "tools/laufform/harvest.py"}
    assert names >= {"laufform_drafts.json", "laufform_occurrences.json", "laufform_words.json"}


@pytest.mark.parametrize(("source", "default"), DEFAULTS)
def test_a_default_path_is_ignored(source: str, default: str) -> None:
    assert _ignored(default), (
        f"{source} uses {default} by default, and git would offer a file written there for a commit. "
        "An output belongs below temp/ or runs/, or its name in .gitignore "
        "(docs/reference/quellen-und-rechte.md §5). If it is an input that the repo commits, "
        "this test needs an exception for it."
    )


@pytest.mark.parametrize("name", ["laufform_diag.csv", "tools/laufform/laufform_drafts.json"])
def test_the_other_harvest_names_are_ignored(name: str) -> None:
    """The documented diagnostics name, and a harvest started from a subdirectory."""
    assert _ignored(name)
