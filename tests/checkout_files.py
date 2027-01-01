"""The files under a directory that belong to THIS checkout.

The repo-wide pins (`tests/test_dotenv_path.py`,
`tests/test_agent_instructions.py`) walk the code trees and `.claude/`. A
plain walk there also enters OTHER checkouts: Claude Code keeps delegated
agents' git worktrees in `.claude/worktrees/`, each a full copy of the
repository — the 2026-09-02 audit counted five, later eight, in the author's
checkout. Their files are not this checkout's to pin: a copy's `.env` reader
rightly names ITS root, and a copy of a dated note quotes instructions this
checkout has since changed. Walking into them turns the pins red in exactly
the checkout /verify-core runs in while agents work, and nowhere else — CI and
sibling worktrees never see it.
"""

from __future__ import annotations

import os
from pathlib import Path


# Never descended into, besides hidden directories (virtualenvs — tools/inksight
# keeps a multi-GB one — and tool caches): installed JS and bytecode.
# Third-party code is not this repository's to pin.
_SKIPPED_DIRS = frozenset({"node_modules", "__pycache__"})


def checkout_files(top: Path, suffix: str) -> list[Path]:
    """Files under `top` whose name ends in `suffix`, in a stable order.

    A directory holding a `.git` entry is the root of another checkout — a
    worktree has a `.git` file, a clone a `.git` directory — so the walk stops
    there. `top` itself is never tested, so a walk from this checkout's own
    root, whose `.git` is right there, still works.
    """
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(top):
        here = Path(dirpath)
        dirnames[:] = sorted(
            name
            for name in dirnames
            if not name.startswith(".") and name not in _SKIPPED_DIRS and not (here / name / ".git").exists()
        )
        found += [here / name for name in sorted(filenames) if name.endswith(suffix)]
    return found
