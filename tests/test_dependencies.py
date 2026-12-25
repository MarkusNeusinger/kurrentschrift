"""What `pyproject.toml` has to keep to for Dependabot to see every dependency.

Dependabot's uv updater names a requirement with extras `uvicorn[standard]`, while
`uv.lock` knows the same package as `uvicorn`. The two never meet, so the bot has
no current version for it and passes over it: the run stays green, no pull request
appears, and the package ages without anyone noticing
(https://github.com/dependabot/dependabot-core/issues/16431).
"""

from __future__ import annotations

import tomllib
from pathlib import Path


PROJECT = tomllib.loads((Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8"))["project"]


def _with_extras(requirements: list[str]) -> list[str]:
    """The requirements that carry `[extras]`, looked for in front of the marker."""
    return [requirement for requirement in requirements if "[" in requirement.partition(";")[0]]


def test_no_requirement_carries_extras() -> None:
    requirements = [*PROJECT["dependencies"]]
    for group in PROJECT["optional-dependencies"].values():
        # The project's own extras (`kurrentschrift[viz]`) are no package on an index.
        requirements += [requirement for requirement in group if not requirement.startswith(f"{PROJECT['name']}[")]
    assert _with_extras(requirements) == [], "Dependabot never updates these: list what the extra installs by name"


def test_the_check_finds_an_extra() -> None:
    assert _with_extras(
        ["uvicorn[standard]>=0.52", "uvloop>=0.24; sys_platform != 'win32'", "sqlalchemy [asyncio] >=2,<2.1"]
    ) == ["uvicorn[standard]>=0.52", "sqlalchemy [asyncio] >=2,<2.1"]
