"""The deploy alarm (`tools/deploywatch`), against a GitHub that lives in this file.

`.github/workflows/deploy-watch.yml` runs only after a merge, and its alarm path
only after a deploy that failed, so nothing on a pull request ever executes it.
The stand-in below answers the REST calls the tool makes from a list of commits
and a list of issues, and records what is written. What it cannot say is
whether the token may do any of it and whether GitHub sends the mail.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

import pytest

from tools import deploywatch as dw
from tools.deploywatch import __main__ as cli


WORKFLOW = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "deploy-watch.yml"
REPO = "owner/repo"
API, SITE = dw.SERVICES

SUCCESS = ("completed", "success")
FAILURE = ("completed", "failure")
NEUTRAL = ("completed", "neutral")
RUNNING = ("in_progress", None)


def check_run(name: str, state: tuple[str, str | None], url: str, app: str = dw.CHECK_APP) -> dict[str, object]:
    return {"name": name, "status": state[0], "conclusion": state[1], "details_url": url, "app": {"slug": app}}


class GitHub:
    """The REST calls the tool makes, answered from memory."""

    def __init__(self, *commits: dict[str, tuple[str, str | None]], issues: list[dict] | None = None) -> None:
        # Newest first, like GitHub. A commit is its checks: {check name: (status, conclusion)}.
        self.commits = list(commits)
        self.issues = issues or []
        self.comments: dict[int, list[str]] = {}
        self.asked: list[str] = []
        self.failing_calls = 0

    @staticmethod
    def sha(position: int) -> str:
        return f"{position:040x}"

    @staticmethod
    def build(position: int, name: str) -> str:
        return f"https://builds.example/{position}/{name.split()[0]}"

    def __call__(self, path: str, *, method: str = "GET", body: dict | None = None) -> object:
        if self.failing_calls:
            self.failing_calls -= 1
            raise cli.GitHubError(f"{method} {path}: simulated")
        url = urlsplit(path)
        query = parse_qs(url.query)
        parts = url.path.removeprefix(f"repos/{REPO}/").split("/")
        self.asked.append(f"{method} {url.path}")
        match method, *parts:
            case "GET", "commits":
                return [
                    {"sha": self.sha(i), "commit": {"message": f"Commit {i}\n\nbody"}} for i in range(len(self.commits))
                ]
            case "GET", "commits", sha, "check-runs":
                position = int(sha, 16)
                runs = [check_run(n, s, self.build(position, n)) for n, s in self.commits[position].items()]
                return {"check_runs": [check_run("Lint", FAILURE, "", "github-actions"), *runs]}
            case "GET", "issues":
                creator = unquote(query["creator"][0])
                return [i for i in self.issues if i["state"] == "open" and i["user"]["login"] == creator]
            case "POST", "issues":
                issue = {**body, "number": 100 + len(self.issues), "state": "open", "user": {"login": cli.BOT}}
                self.issues.append(issue)
                return issue
            case "GET", "issues", number, "comments":
                return [{"body": text} for text in self.comments.get(int(number), [])]
            case "POST", "issues", number, "comments":
                self.comments.setdefault(int(number), []).append(body["body"])
                return {}
            case "PATCH", "issues", number:
                next(i for i in self.issues if i["number"] == int(number)).update(body)
                return {}
        raise AssertionError(f"the tool made a call this file does not know: {method} {path}")


class Clock:
    """Time that passes only while the tool sleeps, and lets a test change the world in between."""

    def __init__(self, on_sleep: Callable[[float], None] = lambda now: None) -> None:
        self.now = 0.0
        self._on_sleep = on_sleep

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds
        self._on_sleep(self.now)


@pytest.fixture(autouse=True)
def _run_id(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GITHUB_RUN_ID", "42")


def states(github: GitHub) -> dict[str, dw.State]:
    main = cli.Main(github, REPO, "main")
    return {name: dw.judge(name, main.commits()).state for name in dw.SERVICES}


def run(github: GitHub, *flags: str) -> int:
    clock = Clock()
    return cli.main(["--repo", REPO, *flags], api=github, clock=clock, sleep=clock.sleep)


# --- which build decides -----------------------------------------------------


@pytest.mark.parametrize(
    ("commits", "expected"),
    [
        ([{API: SUCCESS}], dw.State.LIVE),
        ([{API: FAILURE}], dw.State.FAILED),
        ([{API: RUNNING}, {API: FAILURE}], dw.State.RUNNING),
        ([{API: ("queued", None)}], dw.State.RUNNING),
        # Every way a build ends without deploying, and a word GitHub may add later.
        ([{API: ("completed", "cancelled")}], dw.State.FAILED),
        ([{API: ("completed", "timed_out")}], dw.State.FAILED),
        ([{API: ("completed", "something_new")}], dw.State.FAILED),
        # A commit that does not touch the service says nothing about it …
        ([{API: NEUTRAL}, {API: SUCCESS}], dw.State.LIVE),
        # … and above all does not heal a failed deploy below it.
        ([{API: NEUTRAL}, {API: NEUTRAL}, {API: FAILURE}], dw.State.FAILED),
        # A newer build decides, whatever became of the older one.
        ([{API: SUCCESS}, {API: FAILURE}], dw.State.LIVE),
        ([{API: SUCCESS}, {API: ("completed", "cancelled")}], dw.State.LIVE),
        ([{API: FAILURE}, {API: SUCCESS}], dw.State.FAILED),
        # No check yet on the commit just pushed; none ever on the middle of a push.
        ([{}, {API: SUCCESS}], dw.State.NOT_STARTED),
        ([{API: NEUTRAL}, {}, {API: SUCCESS}], dw.State.LIVE),
        # Nothing built in the whole window: an old deploy, not a failed one.
        ([{API: NEUTRAL}, {API: NEUTRAL}], dw.State.LIVE),
    ],
)
def test_the_newest_build_of_a_service_decides(commits: list[dict], expected: dw.State) -> None:
    assert states(GitHub(*commits))[API] is expected


def test_each_service_is_judged_by_itself() -> None:
    found = states(GitHub({API: FAILURE, SITE: NEUTRAL}, {API: SUCCESS, SITE: SUCCESS}))
    assert found == {API: dw.State.FAILED, SITE: dw.State.LIVE}


def test_a_check_of_the_same_name_from_another_app_is_not_a_deploy() -> None:
    payload = {"check_runs": [check_run(API, FAILURE, "", "github-actions"), check_run(API, SUCCESS, "")]}
    assert dw.checks_of(payload)[API].conclusion == "success"
    assert dw.checks_of({"check_runs": [check_run(API, FAILURE, "", "github-actions")]}) == {}


# --- waiting -----------------------------------------------------------------


def _watch(github: GitHub, clock: Clock, minutes: float = 45) -> dict[str, dw.State]:
    main = cli.Main(github, REPO, "main")
    verdicts = cli.watch(main, wait_s=minutes * 60, clock=clock, sleep=clock.sleep)
    return dict(zip(dw.SERVICES, (v.state for v in verdicts), strict=True))


def test_it_waits_until_both_builds_are_over() -> None:
    github = GitHub({}, {API: SUCCESS, SITE: SUCCESS})

    def world(now: float) -> None:
        github.commits[0] = {API: RUNNING if now < 180 else SUCCESS, SITE: RUNNING if now < 240 else FAILURE}

    clock = Clock(world)
    assert _watch(github, clock) == {API: dw.State.LIVE, SITE: dw.State.FAILED}
    assert clock.now == 240


def test_a_build_that_never_starts_is_given_up_after_the_grace_period() -> None:
    clock = Clock()
    found = _watch(GitHub({}, {API: SUCCESS, SITE: SUCCESS}), clock)
    assert found == {API: dw.State.NOT_STARTED, SITE: dw.State.NOT_STARTED}
    assert clock.now == cli.START_GRACE_S


def test_a_build_that_never_ends_is_given_up_at_the_deadline() -> None:
    clock = Clock()
    assert _watch(GitHub({API: RUNNING, SITE: SUCCESS}), clock)[API] is dw.State.RUNNING
    assert clock.now == 45 * 60


def test_a_failed_call_is_asked_again_and_a_dead_line_is_not_a_verdict() -> None:
    github = GitHub({API: SUCCESS, SITE: SUCCESS})
    github.failing_calls = 3
    assert _watch(github, Clock()) == {API: dw.State.LIVE, SITE: dw.State.LIVE}
    github.failing_calls = 10_000
    assert run(github, "--wait", "45", "--issue") == 2
    assert github.issues == [], "GitHub not answering was reported as a failed deploy"


def test_a_finished_commit_is_asked_about_once() -> None:
    # The hourly budget of the workflow's token is 1,000 calls for the whole repository.
    github = GitHub({API: RUNNING, SITE: NEUTRAL}, {API: SUCCESS, SITE: NEUTRAL}, {API: SUCCESS, SITE: SUCCESS})
    _watch(github, Clock())
    assert github.asked.count(f"GET repos/{REPO}/commits/{github.sha(1)}/check-runs") == 1
    assert github.asked.count(f"GET repos/{REPO}/commits") == 1


# --- the issue ---------------------------------------------------------------


def test_a_failed_deploy_opens_one_issue_for_the_owner() -> None:
    github = GitHub({API: FAILURE, SITE: NEUTRAL}, {API: SUCCESS, SITE: SUCCESS})
    assert run(github, "--wait", "45", "--issue") == 1
    (issue,) = github.issues
    assert issue["title"] == dw.ISSUE_TITLE
    # Both, because the repository has no watchers whom GitHub would mail otherwise.
    assert issue["assignees"] == ["owner"]
    assert issue["body"].startswith("@owner")
    assert github.build(0, API) in issue["body"]
    assert "**Site**" not in issue["body"], "the healthy service is named as if it had failed"
    assert f"https://github.com/{REPO}/actions/runs/42" in issue["body"]
    assert f"https://github.com/{REPO}/actions/workflows/{WORKFLOW.name}" in issue["body"]


def test_the_same_failed_build_is_reported_once_and_a_new_one_is_added() -> None:
    github = GitHub({API: FAILURE, SITE: SUCCESS})
    run(github, "--wait", "45", "--issue")
    # A docs commit on top: still not deployed, so the run is red again, but nobody is mailed twice.
    github.commits.append(github.commits[0])
    github.commits[0] = {API: NEUTRAL, SITE: NEUTRAL}
    github.build = lambda position, name: f"https://builds.example/{0 if position else 9}/{name.split()[0]}"
    assert run(github, "--wait", "45", "--issue") == 1
    assert github.comments == {}
    # The attempted fix fails as well: a different build, so the issue hears of it.
    github.commits[0] = {API: FAILURE, SITE: NEUTRAL}
    assert run(github, "--wait", "45", "--issue") == 1
    assert len(github.issues) == 1
    assert ["https://builds.example/9/" in text for text in github.comments[100]] == [True]


def test_a_build_that_never_started_and_one_that_hangs_are_alarms_too() -> None:
    github = GitHub({SITE: RUNNING}, {API: SUCCESS})
    assert run(github, "--wait", "45", "--issue") == 1
    body = github.issues[0]["body"]
    assert "never started" in body
    assert "still not finished" in body


def test_the_first_healthy_run_closes_the_issue() -> None:
    github = GitHub({API: FAILURE, SITE: SUCCESS})
    run(github, "--wait", "45", "--issue")
    github.commits.insert(0, {API: SUCCESS, SITE: NEUTRAL})
    assert run(github, "--wait", "45", "--issue") == 0
    assert github.issues[0]["state"] == "closed"
    assert len(github.comments[100]) == 1
    # And a healthy run with nothing open writes nothing.
    before = len(github.asked)
    assert run(github, "--wait", "45", "--issue") == 0
    assert [call for call in github.asked[before:] if not call.startswith("GET")] == []


def test_somebody_elses_issue_of_the_same_title_is_left_alone() -> None:
    # The repository is public: anyone can file an issue under any title.
    theirs = {"number": 7, "title": dw.ISSUE_TITLE, "body": "", "state": "open", "user": {"login": "somebody"}}
    github = GitHub({API: SUCCESS, SITE: SUCCESS}, issues=[theirs])
    assert run(github, "--wait", "45", "--issue") == 0
    assert theirs["state"] == "open"
    github.commits[0] = {API: FAILURE, SITE: SUCCESS}
    run(github, "--wait", "45", "--issue")
    assert len(github.issues) == 2


def test_without_the_flag_nothing_is_written() -> None:
    github = GitHub({API: FAILURE, SITE: SUCCESS})
    assert run(github) == 1
    assert [call for call in github.asked if not call.startswith("GET")] == []


def test_looking_once_at_a_running_build_is_no_alarm() -> None:
    assert run(GitHub({API: RUNNING, SITE: SUCCESS})) == 0


def test_a_commit_title_can_name_nobody() -> None:
    # GitHub mails whoever an issue names with an `@`, except inside a code span.
    commit = dw.Commit("a" * 40, "Bump `@types/node` for @someone", {})
    line = dw.describe(dw.Verdict("API", dw.State.NOT_STARTED, commit))
    assert re.sub(r"`[^`]*`", "", line).count("@") == 0


# --- the workflow around it --------------------------------------------------


def _workflow() -> str:
    """The workflow without its comment lines."""
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    return "\n".join(line for line in lines if not line.lstrip().startswith("#"))


def test_the_workflow_runs_the_tool_after_every_push_to_main() -> None:
    text = _workflow()
    assert "  push:\n    branches: [main]\n" in text
    assert "    if: github.ref == 'refs/heads/main'\n" in text
    assert "python -m tools.deploywatch --wait 45 --issue" in text


def test_the_job_outlives_the_wait() -> None:
    # Cut off by its own timeout, the run would end red without having said why, and without an issue.
    text = _workflow()
    wait = int(re.search(r"--wait (\d+)", text)[1])
    assert int(re.search(r"timeout-minutes: (\d+)", text)[1]) >= wait + 5


def test_the_token_can_read_checks_and_write_issues_and_no_more() -> None:
    block = _workflow().partition("\npermissions:\n")[2].partition("\njobs:")[0]
    assert sorted(line.strip() for line in block.splitlines() if line.strip()) == [
        "checks: read",
        "contents: read",
        "issues: write",
    ]
