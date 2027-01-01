"""What `pyproject.toml` has to keep to for Dependabot to see every dependency.

Dependabot's uv updater names a requirement with extras `uvicorn[standard]`, while
`uv.lock` knows the same package as `uvicorn`. The two never meet, so the bot has
no current version for it, and a `>=` floor gives it nothing to change: the run
stays green, no pull request appears, and the package ages without anyone noticing
(https://github.com/dependabot/dependabot-core/issues/16431).
"""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any


PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"


def _requirements(document: dict[str, Any]) -> list[str]:
    """Every requirement in the four tables that Dependabot reads."""
    project = document["project"]
    tables = [
        project.get("dependencies", []),
        *project.get("optional-dependencies", {}).values(),
        *document.get("dependency-groups", {}).values(),
        document.get("build-system", {}).get("requires", []),
    ]
    # Neither `{include-group = "…"}` nor the project's own extras (`kurrentschrift[viz]`) name a package on an index.
    own = f"{project['name']}["
    return [entry for table in tables for entry in table if isinstance(entry, str) and not entry.startswith(own)]


def _with_extras(requirements: list[str]) -> list[str]:
    """The requirements that carry `[extras]`, looked for in front of the marker."""
    return [requirement for requirement in requirements if "[" in requirement.partition(";")[0]]


def test_no_requirement_carries_extras() -> None:
    requirements = _requirements(tomllib.loads(PYPROJECT.read_text(encoding="utf-8")))
    assert _with_extras(requirements) == [], "Dependabot skips these: list what the extra installs by name"


def test_the_check_finds_an_extra_in_every_table() -> None:
    document = tomllib.loads("""
        [project]
        name = "own"
        dependencies = ["uvicorn[standard]>=0.52", "uvloop>=0.24; sys_platform != 'win32'"]
        [project.optional-dependencies]
        viz = ["sqlalchemy [asyncio] >=2,<2.1"]
        dev = ["own[viz]", "pytest>=9"]
        [dependency-groups]
        lint = [{include-group = "docs"}, "coverage[toml]>=7"]
        docs = ["ruff>=0.17"]
        [build-system]
        requires = ["setuptools[core]>=80"]
    """)
    assert _with_extras(_requirements(document)) == [
        "uvicorn[standard]>=0.52",
        "sqlalchemy [asyncio] >=2,<2.1",
        "coverage[toml]>=7",
        "setuptools[core]>=80",
    ]
