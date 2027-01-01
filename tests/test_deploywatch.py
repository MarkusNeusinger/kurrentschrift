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
from urllib.parse import parse_qs, quote, unquote, urlsplit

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
    ids = {"slug": app, "id": dw.CHECK_APP_ID if app == dw.CHECK_APP else 15368}
    return {"name": name, "status": state[0], "conclusion": state[1], "details_url": url, "app": ids}


class GitHub:
    """The REST calls the tool makes, answered from memory."""

    def __init__(self, *commits: dict[str, tuple[str, str | None]], issues: list[dict] | None = None) -> None:
        # Newest first, like GitHub. A commit is its checks: {check name: (status, conclusion)}.
        self.commits = list(commits)
        self.issues = issues or []
        self.comments: dict[int, list[str]] = {}
        # What other people wrote under every issue, before the tool's own comments.
        self.chatter: list[str] = []
        self.asked: list[str] = []
        self.failing_calls = 0
        # The next writing call of this method fails once, and the world does not change.
        self.failing_write: str | None = None

    # Both count from the oldest commit, so that a push on top does not rename the commits under it.
    def sha(self, position: int) -> str:
        return f"{len(self.commits) - position:07x}".ljust(40, "0")

    def build(self, position: int, name: str) -> str:
        return f"https://builds.example/{len(self.commits) - position}/{name.split()[0]}"

    def __call__(self, path: str, *, method: str = "GET", body: dict | None = None) -> object:
        if self.failing_calls:
            self.failing_calls -= 1
            raise cli.GitHubError(f"{method} {path}: simulated")
        if method == self.failing_write:
            self.failing_write = None
            raise cli.GitHubError(f"{method} {path}: simulated")
        url = urlsplit(path)
        query = parse_qs(url.query)
        parts = url.path.removeprefix(f"repos/{REPO}/").split("/")
        self.asked.append(f"{method} {url.path}")
        match method, *parts:
            case "GET", "commits":
                ref = query["sha"][0]
                tip = 0 if ref == "main" else len(self.commits) - int(ref[:7], 16)
                listed = range(tip, len(self.commits))[: int(query["per_page"][0])]
                return [{"sha": self.sha(i), "commit": {"message": "Title\n\nbody"}} for i in listed]
            case "GET", "commits", sha, "check-runs":
                position = len(self.commits) - int(sha[:7], 16)
                # In front of the builds, as on a commit that main has rested on for weeks.
                runs = [check_run("Lint", FAILURE, "", "github-actions")] * 120
                runs += [check_run(n, s, self.build(position, n)) for n, s in self.commits[position].items()]
                if "app_id" in query:
                    runs = [r for r in runs if str(r["app"]["id"]) == query["app_id"][0]]
                return {"check_runs": runs[: int(query["per_page"][0])]}
            case "GET", "issues":
                creator = unquote(query["creator"][0])
                return [i for i in self.issues if i["state"] == "open" and i["user"]["login"] == creator]
            case "POST", "issues":
                issue = {**body, "number": 100 + len(self.issues), "state": "open", "user": {"login": cli.BOT}}
                self.issues.append(issue)
                return issue
            case "GET", "issues", number, "comments":
                # Oldest first, and GitHub sorts one issue's comments no other way.
                size, page = (int(query.get(key, [default])[0]) for key, default in (("per_page", "30"), ("page", "1")))
                written = [("somebody", text) for text in self.chatter]
                written += [(cli.BOT, text) for text in self.comments.get(int(number), [])]
                listed = written[(page - 1) * size : page * size]
                return [{"user": {"login": author}, "body": text} for author, text in listed]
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
        # Two weeks without a report, after which GitHub closes the check by itself.
        ([{API: ("completed", "stale")}], dw.State.RUNNING),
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
        # A commit Cloud Build never looked at is not live, and a docs merge on top does not change that.
        ([{}, {API: SUCCESS}], dw.State.NOT_STARTED),
        ([{API: NEUTRAL}, {}, {API: SUCCESS}], dw.State.NOT_STARTED),
        ([{API: SUCCESS}, {}, {API: SUCCESS}], dw.State.LIVE),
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


def _watch(github: GitHub, clock: Clock, minutes: float = 110) -> dict[str, dw.State]:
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


def test_a_build_that_starts_half_an_hour_late_is_no_alarm() -> None:
    # As on 2026-10-14, when Cloud Build started three builds 27 to 34 minutes after their push.
    github = GitHub({}, {API: SUCCESS, SITE: SUCCESS})

    def world(now: float) -> None:
        minutes = now / 60
        github.commits[0] = {} if minutes < 34 else {API: RUNNING if minutes < 38 else SUCCESS, SITE: NEUTRAL}

    assert _watch(github, Clock(world)) == {API: dw.State.LIVE, SITE: dw.State.LIVE}


def test_a_build_that_never_ends_is_given_up_at_the_deadline() -> None:
    clock = Clock()
    assert _watch(GitHub({API: RUNNING, SITE: SUCCESS}), clock)[API] is dw.State.RUNNING
    assert clock.now == 110 * 60


def test_a_failed_call_is_asked_again_and_a_dead_line_is_not_a_verdict() -> None:
    github = GitHub({API: SUCCESS, SITE: SUCCESS})
    github.failing_calls = 3
    assert _watch(github, Clock()) == {API: dw.State.LIVE, SITE: dw.State.LIVE}
    github.failing_calls = 10_000
    assert run(github, "--wait", "45", "--issue") == 2
    assert github.issues == [], "GitHub not answering was reported as a failed deploy"


def test_a_failed_call_at_the_deadline_does_not_lose_the_alarm() -> None:
    # The Site's build hangs, so the watch goes to the deadline with the API's failure in sight all along.
    github = GitHub({API: FAILURE, SITE: RUNNING})

    def world(now: float) -> None:
        github.failing_calls = int(now == 45 * 60)

    clock = Clock(world)
    flags = ["--repo", REPO, "--wait", "45", "--issue"]
    assert cli.main(flags, api=github, clock=clock, sleep=clock.sleep) == 1
    assert github.build(0, API) in github.issues[0]["body"]


def test_a_single_look_does_not_keep_asking() -> None:
    # Somebody at a laptop without a login wants to read the error, not to wait for it.
    github = GitHub({API: SUCCESS, SITE: SUCCESS})
    github.failing_calls = 1
    assert run(github) == 2


def test_a_failed_build_started_again_during_the_watch_is_no_alarm() -> None:
    github = GitHub({API: NEUTRAL, SITE: RUNNING}, {API: FAILURE, SITE: NEUTRAL}, {API: SUCCESS, SITE: SUCCESS})

    def world(now: float) -> None:
        github.commits[0][SITE] = RUNNING if now < 600 else SUCCESS
        github.commits[1][API] = FAILURE if now < 120 else RUNNING if now < 480 else SUCCESS

    clock = Clock(world)
    assert _watch(github, clock) == {API: dw.State.LIVE, SITE: dw.State.LIVE}
    assert clock.now == 600


def test_a_look_costs_one_call_per_open_commit_and_none_for_a_finished_one() -> None:
    # The hourly budget of the workflow's token is 1,000 calls for the whole repository.
    github = GitHub({API: RUNNING, SITE: NEUTRAL}, {API: SUCCESS, SITE: NEUTRAL}, {API: SUCCESS, SITE: SUCCESS})
    clock = Clock()
    _watch(github, clock)
    looks = clock.now / cli.POLL_S + 1
    assert github.asked.count(f"GET repos/{REPO}/commits/{github.sha(0)}/check-runs") == looks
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
    github.commits.insert(0, {API: NEUTRAL, SITE: NEUTRAL})
    assert run(github, "--wait", "45", "--issue") == 1
    assert github.comments == {}
    # The attempted fix fails as well: a different build, so the issue hears of it.
    github.commits.insert(0, {API: FAILURE, SITE: NEUTRAL})
    assert run(github, "--wait", "45", "--issue") == 1
    assert len(github.issues) == 1
    assert [github.build(0, API) in text for text in github.comments[100]] == [True]


def test_a_second_refused_build_is_reported_although_it_shares_the_address_of_the_first() -> None:
    # Cloud Build refuses a build whose configuration it cannot read, and links to a page without a build's id.
    github = GitHub({API: FAILURE, SITE: SUCCESS})
    github.build = lambda position, name: "https://builds.example/"
    run(github, "--wait", "45", "--issue")
    github.commits.insert(0, {API: FAILURE, SITE: NEUTRAL})
    for _ in range(2):
        assert run(github, "--wait", "45", "--issue") == 1
    (comment,) = github.comments[100]
    assert github.sha(0)[:7] in comment


def test_a_build_reported_as_hanging_is_reported_again_when_it_fails() -> None:
    github = GitHub({API: RUNNING, SITE: SUCCESS})
    run(github, "--wait", "45", "--issue")
    github.commits[0][API] = FAILURE
    for _ in range(2):
        assert run(github, "--wait", "45", "--issue") == 1
    (comment,) = github.comments[100]
    assert "ended with `failure`" in comment


@pytest.mark.parametrize("before", [0, 99, 100, 250])
def test_other_peoples_comments_neither_hide_a_failure_nor_repeat_it(before: int) -> None:
    github = GitHub({API: FAILURE, SITE: SUCCESS})
    run(github, "--wait", "45", "--issue")
    github.commits.insert(0, {API: FAILURE, SITE: NEUTRAL})
    # Somebody names the new build before the tool does.
    github.chatter = ["me too"] * before + [github.build(0, API)]
    for _ in range(2):
        assert run(github, "--wait", "45", "--issue") == 1
    assert [github.build(0, API) in text for text in github.comments[100]] == [True]


def test_a_build_that_never_started_and_one_that_hangs_are_alarms_too() -> None:
    github = GitHub({SITE: RUNNING}, {API: SUCCESS})
    assert run(github, "--wait", "45", "--issue") == 1
    body = github.issues[0]["body"]
    assert "has started no build" in body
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


def test_a_look_back_from_an_older_commit_does_not_call_off_the_alarm_of_main() -> None:
    github = GitHub({API: FAILURE, SITE: NEUTRAL}, {API: SUCCESS, SITE: SUCCESS})
    run(github, "--wait", "45", "--issue")
    assert run(github, "--sha", github.sha(1), "--wait", "45", "--issue") == 0
    assert github.issues[0]["state"] == "open"


def test_a_merge_that_starts_no_run_keeps_the_issue_open_if_it_lands_during_the_wait() -> None:
    github = GitHub({API: FAILURE, SITE: SUCCESS})
    run(github, "--wait", "45", "--issue")
    github.commits.insert(0, {API: RUNNING, SITE: NEUTRAL})

    def world(now: float) -> None:
        if now == 60:
            github.commits[0][API] = SUCCESS
            github.commits.insert(0, {})

    clock = Clock(world)
    flags = ["--repo", REPO, "--wait", "45", "--issue"]
    assert cli.main(flags, api=github, clock=clock, sleep=clock.sleep) == 0
    assert github.issues[0]["state"] == "open"


def test_an_alarm_is_not_called_off_without_a_build_to_show_for_it() -> None:
    github = GitHub({API: FAILURE, SITE: SUCCESS})
    run(github, "--wait", "45", "--issue")
    # So many docs merges later that the failed build is no longer among the commits looked at.
    github.commits = [{API: NEUTRAL, SITE: NEUTRAL}] * cli.WINDOW + github.commits
    assert run(github, "--wait", "45", "--issue") == 0
    assert github.issues[0]["state"] == "open"


@pytest.mark.parametrize("method", ["POST", "PATCH"])
def test_one_bad_answer_neither_loses_an_alarm_nor_repeats_it(method: str) -> None:
    github = GitHub({API: FAILURE, SITE: SUCCESS})
    github.failing_write = method
    assert run(github, "--wait", "45", "--issue") == 1
    assert len(github.issues) == 1
    github.commits[0] = {API: SUCCESS, SITE: SUCCESS}
    github.failing_write = method
    assert run(github, "--wait", "45", "--issue") == 0
    assert github.issues[0]["state"] == "closed"
    assert len(github.comments.get(100, [])) <= 1


def test_the_run_names_the_failed_build_even_if_no_issue_can_be_written(capsys: pytest.CaptureFixture[str]) -> None:
    github = GitHub({API: FAILURE, SITE: SUCCESS})

    def refuses_to_write(path: str, *, method: str = "GET", body: dict | None = None) -> object:
        if method != "GET":
            raise cli.GitHubError("simulated")
        return github(path)

    clock = Clock()
    flags = ["--repo", REPO, "--wait", "45", "--issue"]
    assert cli.main(flags, api=refuses_to_write, clock=clock, sleep=clock.sleep) == 2
    assert f"::error::**API**: the [build]({github.build(0, API)})" in capsys.readouterr().err


def test_the_issue_is_only_kept_by_a_run_that_waits() -> None:
    # Without the wait a build still running is no failure, and the open issue would be closed over it.
    with pytest.raises(SystemExit):
        run(GitHub({API: RUNNING, SITE: SUCCESS}, {API: FAILURE}), "--issue")


def test_somebody_elses_issue_of_the_same_title_is_left_alone() -> None:
    # The repository is public: anyone can file an issue under any title.
    theirs = {"number": 7, "title": dw.ISSUE_TITLE, "body": "", "state": "open", "user": {"login": "somebody"}}
    github = GitHub({API: SUCCESS, SITE: SUCCESS}, issues=[theirs])
    assert run(github, "--wait", "45", "--issue") == 0
    assert theirs["state"] == "open"
    github.commits[0] = {API: FAILURE, SITE: SUCCESS}
    run(github, "--wait", "45", "--issue")
    assert len(github.issues) == 2


def test_the_daily_crawler_alarm_keeps_to_its_own_issue_as_well() -> None:
    text = (WORKFLOW.parent / "bot-serving-check.yml").read_text(encoding="utf-8")
    lookups = re.findall(r"^ +num=\$\((.*)$", text, re.MULTILINE)
    assert len(lookups) == 2, "one to raise the alarm, one to stand it down"
    assert all(f"&creator={quote(cli.BOT, safe='')}&" in lookup for lookup in lookups), lookups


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
    assert re.search(r'python -m tools\.deploywatch --sha "\$SHA" --wait \d+ --issue$', text, re.MULTILINE)
    # A push has no inputs, and it is the push that has to work.
    assert "SHA: ${{ inputs.sha || 'main' }}" in text
    # Neither a run started from another branch nor one that looks back from an older commit sees main's newest
    # builds, so neither may end main's watch. The daily one does, but it would start the wait all over again.
    assert "  group: deploy-watch-${{ github.ref }}-${{ inputs.sha || 'main' }}\n" in text
    assert "  cancel-in-progress: ${{ github.event_name != 'schedule' }}\n" in text


def test_the_workflow_also_looks_once_a_day() -> None:
    # A merge whose message carries a CI skip marker starts neither a build nor a run on push.
    assert re.search(r'^  schedule:\n    - cron: "\d+ \d+ \* \* \*"', _workflow(), re.MULTILINE)


def test_the_job_outlives_the_wait_and_the_wait_outlives_a_build() -> None:
    # Cut off by its own timeout, the run would end red without having said why, and without an issue.
    # Cut off before the build is, it would call a build failed that is merely late.
    text = _workflow()
    wait = int(re.search(r"--wait (\d+)", text)[1])
    assert int(re.search(r"timeout-minutes: (\d+)", text)[1]) >= wait + cli.OVERTIME_S / 60 + 5
    for service in ("api", "app"):
        build = (WORKFLOW.parents[2] / service / "cloudbuild.yaml").read_text(encoding="utf-8")
        longest = int(re.search(r'^timeout: "(\d+)s"$', build, re.MULTILINE)[1])
        assert wait * 60 >= cli.START_GRACE_S + longest, service


def test_the_token_can_read_checks_and_write_issues_and_no_more() -> None:
    block = _workflow().partition("\npermissions:\n")[2].partition("\njobs:")[0]
    assert sorted(line.strip() for line in block.splitlines() if line.strip()) == [
        "checks: read",
        "contents: read",
        "issues: write",
    ]
