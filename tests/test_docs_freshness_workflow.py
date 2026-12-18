"""The weekly freshness workflow, executed here because nothing else can execute it before it is merged.

`.github/workflows/docs-freshness.yml` runs on a schedule. A scheduled workflow
exists only once its file is on the default branch, so the pull request that
adds or changes it never runs it; and its alarm path runs only in a week in
which a Stand block really is over the limit. A slip in it — a lookup that
reads a failed call as „no issue open", a guard that no longer matches the
text the tool prints — would be found weeks later, by a reminder that did not
appear or by a second one beside the first.

So the two shell scripts inside the workflow are run here. They are cut out of
the YAML as text — crudely, the way `tests/test_app_origin_gate.py` cuts nginx
blocks, because no YAML parser is declared among the test dependencies (one
that arrives transitively is not one to build on) — and handed to `bash -e`,
which is what the runner does with a `run:` step. Two commands are replaced by
stand-ins on the PATH:

- `gh` records its arguments and answers `issue list` by running the caller's
  own `--jq` filter, through the real `jq`, over a canned list of issues. The
  filter that picks the reminder by its title is therefore executed, not
  assumed.
- `uv` records its arguments, prints a canned text and exits with a canned
  status. The text is what `freshness_issue_body` returns, and the recorded
  arguments must be the `fresh --issue-body` call, which
  `tests/test_docs_budget.py` runs for real. The two files meet at that line.

What no test here can see is GitHub itself: that the token may write issues,
that the label exists, that the cron fires.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest

from tools import docs_budget as db


ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "docs-freshness.yml"
CI = ROOT / ".github" / "workflows" / "ci.yml"

# The three steps this file reads, by the names the workflow gives them.
CHECK = "Every Stand block inside its re-read limit"
RAISE = "Raise the reminder"
CLOSE = "Close the reminder"

DEFAULT_BRANCH_ONLY = "github.ref == format('refs/heads/{0}', github.event.repository.default_branch)"

RUN_URL = "https://github.example/owner/repo/actions/runs/42"
TODAY = dt.date(2026, 12, 10)
BODY = db.freshness_issue_body(
    db.stale_stand_blocks(
        {Path("docs/reference/alt.md"): dt.date(2026, 9, 4), Path("docs/concepts/aelter.md"): dt.date(2026, 6, 1)},
        today=TODAY,
    ),
    today=TODAY,
)

# The scripts are bash, and the stand-in `gh` evaluates the workflow's own jq
# filter. Both ship on the CI runner; a machine without them skips the runs and
# keeps the text pins at the end of this file.
runs_the_scripts = pytest.mark.skipif(
    os.name == "nt" or shutil.which("bash") is None or shutil.which("jq") is None,
    reason="running the workflow's scripts needs bash and jq on the PATH",
)

GH_STAND_IN = r"""#!/usr/bin/env bash
# Stand-in for the GitHub CLI: records the call, answers `issue list` from a canned list of issues.
set -euo pipefail
here=$(dirname "$0")
{ printf '%s\037' "$@"; printf '\036'; } >> "$here/gh.calls"
if [ -f "$here/gh.fails" ] && [ "$1 $2" = "$(cat "$here/gh.fails")" ]; then
  echo "gh: simulated failure of '$1 $2'" >&2
  exit 1
fi
if [ "$1 $2" = "issue list" ]; then
  # What the real CLI does with these two flags: `--state` narrows the list
  # (to the open issues when it is not given), `--jq` filters the JSON and
  # prints raw values.
  state=open
  filter=.
  while [ $# -gt 1 ]; do
    case "$1" in
      --state) state=$2 ;;
      --jq) filter=$2 ;;
    esac
    shift
  done
  jq -r --arg state "$state" \
    "[.[] | select(\$state == \"all\" or .state == \$state) | del(.state)] | $filter" "$here/issues.json"
fi
"""

UV_STAND_IN = r"""#!/usr/bin/env bash
# Stand-in for uv: records the call, prints the canned text, exits with the canned status.
set -euo pipefail
here=$(dirname "$0")
{ printf '%s\037' "$@"; printf '\036'; } >> "$here/uv.calls"
cat "$here/uv.stdout"
exit "$(cat "$here/uv.status")"
"""


# --- reading the workflow ----------------------------------------------------


def _without_comments(text: str) -> str:
    """Comment lines dropped — prose that MENTIONS a trigger or a command is not one."""
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))


def _step(name: str) -> str:
    """One step of the workflow as text: from its `- name:` line to the next step's."""
    text = WORKFLOW.read_text(encoding="utf-8")
    start = text.index(f"      - name: {name}\n")
    following = re.search(r"^      - name: ", text[start + 1 :], re.MULTILINE)
    return text[start : start + 1 + following.start()] if following else text[start:]


def _script(name: str) -> str:
    """The `run: |` block of that step — what the runner writes to a file and hands to bash."""
    _, marker, block = _step(name).partition("        run: |\n")
    assert marker, f"the step '{name}' carries no `run: |` block"
    lines: list[str] = []
    for line in block.split("\n"):
        # A block scalar ends at the first line indented less than its content.
        if line.strip() and not line.startswith(" " * 10):
            break
        lines.append(line[10:])
    return "\n".join(lines).strip("\n") + "\n"


def _env(name: str, key: str) -> str:
    """One value of that step's `env:` block."""
    match = re.search(rf"^          {key}: (.+)$", _step(name), re.MULTILINE)
    assert match, f"the step '{name}' sets no {key}"
    return match.group(1).strip()


def _condition(name: str) -> str:
    """That step's `if:`, folded to one line."""
    condition = _step(name).partition("        if:")[2].partition("        env:")[0]
    return " ".join(condition.replace(">-", "", 1).split())


# --- running its scripts -----------------------------------------------------


@dataclass(frozen=True)
class Outcome:
    """What one run of a step's script did."""

    returncode: int
    output: str
    gh: list[list[str]]
    uv: list[list[str]]
    checkout: Path


def _calls(log: Path) -> list[list[str]]:
    """Every call a stand-in recorded, as its argument list."""
    if not log.exists():
        return []
    return [record.split("\x1f")[:-1] for record in log.read_text(encoding="utf-8").split("\x1e")[:-1]]


def _flag(call: list[str], name: str) -> str:
    """The value a recorded call passed for that flag."""
    return call[call.index(name) + 1]


def _reminder(number: int, state: str = "open") -> dict[str, object]:
    """An issue carrying the reminder's own title, as the canned list knows it."""
    return {"number": number, "title": _env(RAISE, "ISSUE_TITLE"), "state": state}


def _other_issues() -> list[dict[str, object]]:
    """Open issues that are NOT the reminder — one of them only by a few words."""
    return [
        {"number": 3, "title": "Something else entirely", "state": "open"},
        {"number": 4, "title": _env(RAISE, "ISSUE_TITLE") + " — a question", "state": "open"},
    ]


def _run(
    tmp_path: Path,
    step: str,
    *,
    issues: list[dict[str, object]],
    tool: tuple[str, int] = ("", 0),
    gh_fails: str | None = None,
) -> Outcome:
    """Run one step's script the way the runner does, with `gh` and `uv` replaced by the stand-ins.

    `issues` is what the repository's issue list holds, `tool` what
    `tools.docs_budget` prints and exits with, and `gh_fails` names a `gh`
    subcommand that is to fail.
    """
    stand_ins = tmp_path / "bin"
    checkout = tmp_path / "checkout"
    runner_temp = tmp_path / "runner-temp"
    for folder in (stand_ins, checkout, runner_temp):
        folder.mkdir()
    for name, source in (("gh", GH_STAND_IN), ("uv", UV_STAND_IN)):
        (stand_ins / name).write_text(source, encoding="utf-8")
        (stand_ins / name).chmod(0o755)
    (stand_ins / "issues.json").write_text(json.dumps(issues), encoding="utf-8")
    (stand_ins / "uv.stdout").write_text(tool[0], encoding="utf-8")
    (stand_ins / "uv.status").write_text(str(tool[1]), encoding="utf-8")
    if gh_fails:
        (stand_ins / "gh.fails").write_text(gh_fails, encoding="utf-8")
    script = tmp_path / "step.sh"
    script.write_text(_script(step), encoding="utf-8")
    done = subprocess.run(
        ["bash", "-e", str(script)],
        cwd=checkout,
        # Nothing of the caller's environment but the PATH: no token, no HOME,
        # no proxy. Whatever a script runs, it cannot reach a real repository.
        env={
            "PATH": f"{stand_ins}{os.pathsep}{os.environ['PATH']}",
            "GH_TOKEN": "not-a-token",
            "GH_REPO": "owner/repo",
            "ISSUE_TITLE": _env(step, "ISSUE_TITLE"),
            "RUN_URL": RUN_URL,
            "RUNNER_TEMP": str(runner_temp),
        },
        capture_output=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    return Outcome(
        returncode=done.returncode,
        output=done.stdout + done.stderr,
        gh=_calls(stand_ins / "gh.calls"),
        uv=_calls(stand_ins / "uv.calls"),
        checkout=checkout,
    )


# --- a stale week ------------------------------------------------------------


@runs_the_scripts
def test_the_first_stale_run_opens_the_reminder(tmp_path: Path) -> None:
    done = _run(tmp_path, RAISE, issues=_other_issues(), tool=(BODY, 1))
    assert done.returncode == 0, done.output
    # The call whose output the script files — the one `tests/test_docs_budget.py` runs for real.
    assert done.uv == [["run", "--no-project", "python", "-m", "tools.docs_budget", "fresh", "--issue-body"]]
    lookup, create = done.gh
    assert lookup[:2] == ["issue", "list"]
    assert create[:2] == ["issue", "create"]
    assert _flag(create, "--title") == _env(RAISE, "ISSUE_TITLE")
    assert _flag(create, "--label") == "documentation"
    filed = Path(_flag(create, "--body-file")).read_text(encoding="utf-8")
    assert filed == BODY + f"\nLast run: {RUN_URL}\n"
    assert list(done.checkout.iterdir()) == [], "the issue text was written into the checkout"


@runs_the_scripts
def test_a_later_stale_run_rewrites_the_open_reminder_in_place(tmp_path: Path) -> None:
    done = _run(tmp_path, RAISE, issues=[*_other_issues(), _reminder(12)], tool=(BODY, 1))
    assert done.returncode == 0, done.output
    # Two calls and no more: no second issue beside the first, and no comment
    # that would mail the same list every Monday.
    lookup, edit = done.gh
    assert lookup[:2] == ["issue", "list"]
    assert edit[:3] == ["issue", "edit", "12"]
    assert Path(_flag(edit, "--body-file")).read_text(encoding="utf-8") == BODY + f"\nLast run: {RUN_URL}\n"


@runs_the_scripts
def test_a_reminder_that_was_closed_is_not_written_to(tmp_path: Path) -> None:
    # Closed by the run that found everything fresh, or by hand. Rewriting it
    # would update a text nobody is shown — the next stale week opens a new one.
    done = _run(tmp_path, RAISE, issues=[_reminder(12, state="closed")], tool=(BODY, 1))
    assert done.returncode == 0, done.output
    assert [call[:2] for call in done.gh] == [["issue", "list"], ["issue", "create"]]


@runs_the_scripts
@pytest.mark.parametrize(
    ("printed", "status"),
    [
        ("", 1),  # a traceback: exit 1 like a stale doc, and nothing on stdout
        ("", 2),  # a usage error
        ("", 0),  # the tool calls the tree fresh, inside the step that only runs on a failure
        ("As of 2026-12-10, 0 Stand blocks are dated more than 30 days ago:\n", 1),  # a list that names nothing
        (BODY, 143),  # killed after it had printed: nobody knows whether that is the whole list
    ],
)
def test_a_run_that_names_no_stand_block_leaves_the_issue_alone(tmp_path: Path, printed: str, status: int) -> None:
    # The step runs because the check step failed. That alone does not say a
    # doc is stale — and a broken run must neither open the reminder nor
    # replace the list of an open one with nothing.
    done = _run(tmp_path, RAISE, issues=[_reminder(12)], tool=(printed, status))
    assert done.returncode != 0
    assert done.gh == []
    assert "::error::" in done.output


@runs_the_scripts
def test_a_lookup_that_fails_does_not_read_as_no_issue_open(tmp_path: Path) -> None:
    # A failed `gh issue list` leaves the script's `num` as empty as „no
    # reminder open" does. If the step went on from there, one API hiccup
    # would open a second reminder beside the first.
    done = _run(tmp_path, RAISE, issues=[_reminder(12)], tool=(BODY, 1), gh_fails="issue list")
    assert done.returncode != 0
    assert [call[:2] for call in done.gh] == [["issue", "list"]]


# --- a fresh week ------------------------------------------------------------


@runs_the_scripts
def test_a_fresh_run_closes_the_reminder_and_says_which_run_did(tmp_path: Path) -> None:
    done = _run(tmp_path, CLOSE, issues=[*_other_issues(), _reminder(12)])
    assert done.returncode == 0, done.output
    lookup, comment, close = done.gh
    assert lookup[:2] == ["issue", "list"]
    assert comment[:3] == ["issue", "comment", "12"]
    assert RUN_URL in _flag(comment, "--body")
    assert close == ["issue", "close", "12"]
    assert done.uv == []


@runs_the_scripts
def test_a_fresh_run_without_an_open_reminder_touches_nothing(tmp_path: Path) -> None:
    done = _run(tmp_path, CLOSE, issues=[*_other_issues(), _reminder(12, state="closed")])
    assert done.returncode == 0, done.output
    assert [call[:2] for call in done.gh] == [["issue", "list"]]


@runs_the_scripts
def test_a_fresh_run_whose_lookup_fails_closes_nothing(tmp_path: Path) -> None:
    done = _run(tmp_path, CLOSE, issues=[_reminder(12)], gh_fails="issue list")
    assert done.returncode != 0
    assert [call[:2] for call in done.gh] == [["issue", "list"]]


# --- what the YAML around the scripts has to say -----------------------------


def test_both_steps_look_for_the_same_issue() -> None:
    # The title is all that ties the two steps to ONE issue. Apart, the
    # reminder would be opened under one name and looked for under another:
    # never rewritten, never closed.
    assert _env(RAISE, "ISSUE_TITLE") == _env(CLOSE, "ISSUE_TITLE")


def test_the_issue_is_only_touched_from_the_default_branch() -> None:
    # `workflow_dispatch` can run this file from any branch that carries it. A
    # branch that re-dated its Stand blocks must not be able to close the
    # reminder while main is still stale, nor a branch behind main to open it.
    for step in (RAISE, CLOSE):
        assert DEFAULT_BRANCH_ONLY in _condition(step), step


def test_the_reminder_follows_the_check_step_and_nothing_else() -> None:
    # A checkout or an install that failed is a broken run, not a stale doc:
    # the reminder is raised on the check step's own failure, and closed only
    # by a run in which every step — that one included — succeeded.
    assert "        id: fresh\n" in _step(CHECK)
    assert "        run: uv run --no-project python -m tools.docs_budget fresh\n" in _step(CHECK)
    assert _condition(RAISE).startswith("failure() && steps.fresh.conclusion == 'failure'")
    assert _condition(CLOSE).startswith("success()")


def test_the_schedule_is_weekly_and_off_the_full_hour() -> None:
    # `STAND_BLOCK_MAX_AGE_DAYS` promises that a Stand block is named at most
    # six days after it crossed the limit. That holds for exactly one run a
    # week — and GitHub delays, and under load drops, the runs queued at :00.
    (cron,) = re.findall(r'^\s+- cron: "([^"]+)"$', WORKFLOW.read_text(encoding="utf-8"), re.MULTILINE)
    minute, hour, day_of_month, month, day_of_week = cron.split()
    assert (day_of_month, month) == ("*", "*")
    assert re.fullmatch(r"[0-7]", day_of_week), f"'{day_of_week}' is not one day of the week"
    assert hour.isdigit()
    assert minute.isdigit() and int(minute) != 0


def test_a_stand_blocks_age_is_asked_on_the_calendar_and_nowhere_in_the_pr_path() -> None:
    """The owner's decision of 2026-12-10, at the two places where an edit could quietly undo it.

    A date crosses its limit because the calendar moved, so a check on it that
    runs on a pull request is red for every pull request at once, whatever its
    diff. This workflow must therefore never grow a `pull_request` or `push`
    trigger, and `ci.yml` must never call the `fresh` command.
    """
    workflow = _without_comments(WORKFLOW.read_text(encoding="utf-8"))
    triggers = workflow.partition("\non:\n")[2].partition("\nconcurrency:")[0]
    assert re.findall(r"^  (\w+):", triggers, re.MULTILINE) == ["schedule", "workflow_dispatch"]
    assert "docs_budget fresh" not in _without_comments(CI.read_text(encoding="utf-8"))
