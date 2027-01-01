"""`python -m tools.deploywatch` — are both services running what main holds?

    uv run --no-project python -m tools.deploywatch                       # look once, print, change nothing
    uv run --no-project python -m tools.deploywatch --sha 56c0860         # the same, as of an older commit
    uv run --no-project python -m tools.deploywatch --wait 110 --issue    # what deploy-watch.yml runs

`--wait` gives running builds that many minutes to finish. `--issue` opens the
alarm issue, comments on it or closes it, so only the workflow passes it. Exit
status: 0 both services are deployed (or, without `--wait`, still building),
1 a deploy failed, 2 GitHub did not take a call.

Standard library plus the `gh` CLI, which brings the login both on the runner
(GH_TOKEN) and on a laptop.
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import subprocess
import sys
import time
from collections.abc import Callable, Iterator, Sequence
from urllib.parse import quote

from tools.deploywatch import (
    CHECK_APP_ID,
    ISSUE_TITLE,
    OPEN_STATES,
    SERVICES,
    Check,
    Commit,
    State,
    Verdict,
    alarm_text,
    checks_of,
    describe,
    judge,
    settled,
)


DEFAULT_REPO = "MarkusNeusinger/kurrentschrift"

# How many commits back a service's last build is looked for: one full page. Their
# checks are fetched one by one and only as far as the first build.
WINDOW = 100

# The check run of a build appears five seconds after the push, and no build here
# has started more than about two minutes late so far. Cloud Build can be much
# later: on 2026-10-14 it started three builds of the sibling repo anyplot 27 to
# 34 minutes after their push. Later than this is a trigger that is off or a
# connection that is broken.
START_GRACE_S = 45 * 60
POLL_S = 30

# An alarm must not die of one bad answer: neither of one that comes when the
# wait is over, nor of one while the issue is written.
OVERTIME_S = 5 * 60
ISSUE_TRIES = 5

# Who opens the issue when the workflow does. The repository is public and
# anyone may file an issue under the same title; only this account's is ours.
BOT = "github-actions[bot]"

Api = Callable[..., object]


class GitHubError(Exception):
    """GitHub did not answer a call, or answered it with an error."""


def gh_api(path: str, *, method: str = "GET", body: dict[str, object] | None = None) -> object:
    """One REST call through the `gh` CLI, its answer parsed."""
    command = ["gh", "api", "--method", method, path]
    if body is not None:
        command += ["--input", "-"]
    try:
        done = subprocess.run(
            command,
            input=None if body is None else json.dumps(body),
            capture_output=True,
            encoding="utf-8",
            timeout=60,
            check=True,
        )
        return json.loads(done.stdout)
    except subprocess.CalledProcessError as exc:
        raise GitHubError(f"{method} {path}: {exc.stderr.strip()}") from exc
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        raise GitHubError(f"{method} {path}: {exc}") from exc


class Main:
    """The newest commits of a branch, each with its deploy checks, fetched as they are read."""

    def __init__(self, api: Api, repo: str, ref: str) -> None:
        self._api = api
        self._repo = repo
        self._ref = ref
        self._listed: list[tuple[str, str]] = []
        self._settled: dict[str, dict[str, Check]] = {}

    def commits(self) -> Iterator[Commit]:
        """Newest first. A commit that is `settled` is asked about once per run."""
        if not self._listed:
            answer = self._api(f"repos/{self._repo}/commits?sha={quote(self._ref, safe='')}&per_page={WINDOW}")
            self._listed = [(c["sha"], c["commit"]["message"].partition("\n")[0]) for c in answer]
        for sha, title in self._listed:
            checks = self._settled.get(sha)
            if checks is None:
                # `filter=latest` is GitHub's default and the point: after a
                # retry only the newest run of each check comes back.
                query = f"app_id={CHECK_APP_ID}&per_page=100"
                checks = checks_of(self._api(f"repos/{self._repo}/commits/{sha}/check-runs?{query}"))
                if settled(checks):
                    self._settled[sha] = checks
            yield Commit(sha, title, checks)


def look(main_branch: Main) -> list[Verdict]:
    """Where every service stands right now."""
    # One pass over the commits for both services: the same answer for both, and
    # one call per commit and look.
    views = itertools.tee(main_branch.commits(), len(SERVICES))
    return [judge(name, view) for name, view in zip(SERVICES, views, strict=True)]


def watch(
    main_branch: Main, *, wait_s: float, clock: Callable[[], float], sleep: Callable[[float], None]
) -> list[Verdict]:
    """Ask until no build can change the answer any more, or `wait_s` is over."""
    start = clock()
    while True:
        elapsed = clock() - start
        try:
            verdicts = look(main_branch)
        except GitHubError as exc:
            # One failed call among dozens is no reason to give up a watch, not
            # even the last one: a failed build may have been in sight all along.
            # Not getting through any more is, and says so by itself.
            if not wait_s or elapsed >= wait_s + OVERTIME_S:
                raise
            print(f"asking again in {POLL_S} s: {exc}", file=sys.stderr, flush=True)
        else:
            open_ones = [v for v in verdicts if v.state in OPEN_STATES]
            if elapsed >= START_GRACE_S:
                open_ones = [v for v in open_ones if v.state is not State.NOT_STARTED]
            if not open_ones or elapsed >= wait_s:
                return verdicts
            print(f"waiting for {', '.join(v.service for v in open_ones)}", flush=True)
        sleep(POLL_S)


def _open_issue(api: Api, repo: str) -> dict[str, object] | None:
    """The alarm issue, if one is open."""
    issues = api(f"repos/{repo}/issues?state=open&creator={quote(BOT, safe='')}&per_page=100")
    return next((i for i in issues if i["title"] == ISSUE_TITLE and "pull_request" not in i), None)


def _own_comments(api: Api, repo: str, number: int) -> Iterator[str]:
    """What this tool has written under the issue. Anyone can comment there, and a build they name is not reported."""
    for page in itertools.count(1):
        comments = api(f"repos/{repo}/issues/{number}/comments?per_page=100&page={page}")
        yield from (c.get("body") or "" for c in comments if (c.get("user") or {}).get("login") == BOT)
        if len(comments) < 100:
            return


def raise_alarm(api: Api, repo: str, failed: Sequence[Verdict], *, owner: str, run_url: str) -> str:
    """Open the issue, or add to the open one what it does not know yet."""
    text = alarm_text(failed, owner=owner, run_url=run_url)
    issue = _open_issue(api, repo)
    if issue is None:
        # Assigned and named, or nobody hears of it: GitHub notifies the
        # watchers of a repository, and this one has none.
        fields = {"title": ISSUE_TITLE, "body": text, "labels": ["bug"], "assignees": [owner]}
        created = api(f"repos/{repo}/issues", method="POST", body=fields)
        return f"opened issue #{created['number']}"
    number = issue["number"]
    known = "\n".join([issue.get("body") or "", *_own_comments(api, repo, number)])
    # Every run until the fix finds the same failed build again. It is red each
    # time, but the issue hears of it once. By the whole line and not by the
    # build's address: a build that Cloud Build refuses has no id, and all of
    # those share one address. And a build that was reported as not finished and
    # then fails is news.
    if all(describe(v) in known for v in failed):
        return f"issue #{number} already names it"
    api(f"repos/{repo}/issues/{number}/comments", method="POST", body={"body": text})
    return f"commented on issue #{number}"


def clear_alarm(api: Api, repo: str, *, run_url: str) -> str:
    """Close the issue, if one is open and main is deployed."""
    issue = _open_issue(api, repo)
    if issue is None:
        return "no open alarm issue"
    number = issue["number"]
    # Asked anew. The run may have looked back from an older commit, or main may
    # have moved on while it waited: a merge with a CI skip marker starts no run
    # that would take over from this one. And a service without any build in
    # sight is no proof of a deploy.
    if not all(v.state is State.LIVE and v.commit for v in look(Main(api, repo, "main"))):
        return f"issue #{number} stays open: main is not known to be deployed"
    text = f"Both services are deployed again. [This run]({run_url})"
    # Closed first: if the comment fails, a second try finds nothing open and
    # does not say it twice.
    api(f"repos/{repo}/issues/{number}", method="PATCH", body={"state": "closed", "state_reason": "completed"})
    api(f"repos/{repo}/issues/{number}/comments", method="POST", body={"body": text})
    return f"closed issue #{number}"


def keep_trying(act: Callable[[], str], sleep: Callable[[float], None]) -> str:
    """Run `act`, which looks before it writes, until GitHub takes it or `ISSUE_TRIES` are used up."""
    for _ in range(ISSUE_TRIES - 1):
        try:
            return act()
        except GitHubError as exc:
            print(f"trying again in {POLL_S} s: {exc}", file=sys.stderr, flush=True)
            sleep(POLL_S)
    return act()


def main(
    argv: Sequence[str] | None = None,
    *,
    api: Api = gh_api,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> int:
    parser = argparse.ArgumentParser(prog="python -m tools.deploywatch", description=__doc__.partition("\n")[0])
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY") or DEFAULT_REPO)
    parser.add_argument("--sha", default="main", help="the commit or branch to look back from (default: main)")
    parser.add_argument("--wait", type=float, default=0, metavar="MINUTES", help="give running builds this long")
    parser.add_argument("--issue", action="store_true", help="open, extend or close the alarm issue")
    args = parser.parse_args(argv)
    if args.issue and not args.wait:
        # A build that is still running is no failure without --wait, and would close the issue.
        parser.error("--issue needs --wait")
    try:
        verdicts = watch(Main(api, args.repo, args.sha), wait_s=args.wait * 60, clock=clock, sleep=sleep)
        for verdict in verdicts:
            print(describe(verdict))
        failed = [v for v in verdicts if v.state is State.FAILED or (args.wait and v.state in OPEN_STATES)]
        # Before the issue, so that the run names the build even if GitHub takes no issue.
        for verdict in failed:
            print(f"::error::{describe(verdict)}", file=sys.stderr, flush=True)
        if args.issue:
            run_url = f"https://github.com/{args.repo}/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}"
            if failed:
                owner = args.repo.partition("/")[0]
                print(
                    keep_trying(lambda: raise_alarm(api, args.repo, failed, owner=owner, run_url=run_url), sleep=sleep)
                )
            else:
                print(keep_trying(lambda: clear_alarm(api, args.repo, run_url=run_url), sleep=sleep))
    except GitHubError as exc:
        print(f"::error::the deploy watch did not get through to GitHub — {exc}", file=sys.stderr)
        return 2
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
