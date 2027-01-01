"""Says out loud when a merge to main did not reach production.

Cloud Build deploys both services on a push to main and reports each build as a
check run on the commit (`deploy-api (kurrentschrift)`, `deploy-app
(kurrentschrift)`). Nothing carried a red one any further: on 2026-12-10 the
API deploy of 56c0860 failed, and the only trace was a cross beside a commit
that nobody had a reason to open. `.github/workflows/deploy-watch.yml` runs
this module after every push to main and once a day; it waits for the builds and
keeps ONE issue with a fixed title, opened and assigned to the owner by a failed
deploy and closed by the first run that finds both services deployed.

It judges the STATE of each service, not the build of one commit, because the
two are not the same thing here:

- A path filter answers `neutral` for a service the commit does not touch, so a
  docs commit on top of a failed deploy would otherwise read as fine.
- Two merges a minute apart queue (`infra/cloudbuild/wait_turn.py`), and the
  later one brings the earlier one's code along. The newest commit that has a
  build for the service decides; what became of the ones before it no longer
  matters.

This file is the pure half (commits and check runs in, verdict and text out);
`__main__.py` does the waiting and the calls to GitHub.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from enum import Enum


ISSUE_TITLE = "A deploy to production failed"

# The GitHub app that owns the check runs. A name alone could be taken by any
# workflow in the repository. The id is what GitHub filters by, and the filter
# is needed: main rested on 97962e6 for eleven weeks, scheduled workflows kept
# adding runs to it, and among 177 of them the two builds were on page two.
CHECK_APP = "google-cloud-build"
CHECK_APP_ID = 10529

# Check-run name -> what the alarm calls it. Cloud Build builds the name from
# the trigger's name and the project id, so renaming a trigger lands here.
SERVICES: Mapping[str, str] = {"deploy-api (kurrentschrift)": "API", "deploy-app (kurrentschrift)": "Site"}

# `neutral` is Cloud Build's answer when the trigger's path filter does not
# match: nothing was built, so the service still runs what an older commit put
# there.
NOT_BUILT = frozenset({"neutral", "skipped"})


class State(Enum):
    """Where one service stands, seen from the newest commit on main."""

    LIVE = "live"
    RUNNING = "running"
    NOT_STARTED = "not started"
    FAILED = "failed"


# States that can still turn into a deploy by themselves, so the watch waits.
OPEN_STATES = frozenset({State.RUNNING, State.NOT_STARTED})


@dataclass(frozen=True)
class Check:
    """One Cloud Build check run on a commit."""

    name: str
    status: str
    conclusion: str | None
    url: str


@dataclass(frozen=True)
class Commit:
    """A commit on main with the Cloud Build checks it carries."""

    sha: str
    title: str
    checks: Mapping[str, Check]


@dataclass(frozen=True)
class Verdict:
    """What the newest build of one service came to."""

    service: str
    state: State
    commit: Commit | None = None
    check: Check | None = None


def checks_of(payload: Mapping[str, object]) -> dict[str, Check]:
    """The deploy checks in one answer of `GET /repos/…/commits/{sha}/check-runs`."""
    found: dict[str, Check] = {}
    runs = payload.get("check_runs")
    for run in runs if isinstance(runs, list) else []:
        if (run.get("app") or {}).get("slug") == CHECK_APP and run["name"] in SERVICES:
            found[run["name"]] = Check(
                name=run["name"],
                status=run["status"],
                conclusion=run.get("conclusion"),
                url=run.get("details_url") or run.get("html_url") or "",
            )
    return found


def settled(checks: Mapping[str, Check]) -> bool:
    """Whether asking about a commit again can only give the same answer.

    True once every deploy check is there and none is running or failed. A failed
    one is not the last word: it can be started again while the watch still waits
    for the other service.
    """
    final = {"success", *NOT_BUILT}
    return all(name in checks and checks[name].conclusion in final for name in SERVICES)


def judge(name: str, commits: Iterable[Commit]) -> Verdict:
    """Where the service behind check `name` stands; `commits` is main, newest first.

    Reads no further than the commit that decides, so a caller may hand in a
    generator that fetches each commit's checks on demand.
    """
    service = SERVICES[name]
    for commit in commits:
        check = commit.checks.get(name)
        if check is None:
            # Every commit on main is a push of its own (squash merges only), so
            # each has a check, `neutral` at least, unless its message carries
            # `[skip ci]`. One without was not looked at or not yet, and a docs
            # merge on top does not bring it live.
            return Verdict(service, State.NOT_STARTED, commit)
        # GitHub ends a check that nobody finished by itself, as `stale` after 14
        # days. That says no more about the build than the silence before it.
        if check.status != "completed" or check.conclusion == "stale":
            return Verdict(service, State.RUNNING, commit, check)
        if check.conclusion == "success":
            return Verdict(service, State.LIVE, commit, check)
        if check.conclusion not in NOT_BUILT:
            return Verdict(service, State.FAILED, commit, check)
    # Not one build in the whole window. That is no reason for an alarm, and no
    # proof of a deploy either: `commit` stays empty, so that a caller does not
    # call off an alarm on the strength of it.
    return Verdict(service, State.LIVE)


def describe(verdict: Verdict) -> str:
    """One verdict as one line of markdown, with the link that shows more."""
    commit, check = verdict.commit, verdict.check
    if commit is None:
        return f"**{verdict.service}**: no build among the recent commits"
    # In a code span, because GitHub notifies whoever an issue names with an `@`
    # and a dependency bump's title may well read "Bump @types/node".
    where = f"`{commit.sha[:7]} {commit.title.replace('`', '')}`"
    if check is None:
        return f"**{verdict.service}**: Cloud Build has started no build for {where}"
    build = f"[build]({check.url}) of {where}"
    match verdict.state:
        case State.LIVE:
            return f"**{verdict.service}**: the {build} succeeded"
        case State.RUNNING:
            return f"**{verdict.service}**: the {build} is still not finished"
        case _:
            return f"**{verdict.service}**: the {build} ended with `{check.conclusion}`"


def alarm_text(verdicts: Sequence[Verdict], *, owner: str, run_url: str) -> str:
    """The issue's text: what did not go live, and what to do about it."""
    lines = "\n".join(f"- {describe(v)}" for v in verdicts if v.state is not State.LIVE)
    return f"""@{owner}, production may not be running what main holds:

{lines}

What to do:

1. Open the build's log and find the step that failed. Traffic moves in the step `promote`: if the build stopped before it, visitors still get the previous version.
2. If the failure was a passing one, press **Retry** in the build, but only while no newer build of the same service has deployed or is waiting: a retry puts the code of its own commit live. Otherwise fix it in a new pull request.
3. If there is no build at all, look at the commit's message first: `[skip ci]` or `[ci skip]` anywhere in it starts none, and a quoted one counts. Otherwise look at the triggers in Cloud Build (region europe-west4) and at the connection between GitHub and Google Cloud. What the commit changed most likely goes live with the next merge that builds the same service; Google documents **Run** on the trigger as the way to build it sooner. If the commit does not touch the service and the last build before it succeeded, nothing is missing there, and this issue waits for that service's next build.
4. If a build is still not finished, open it. If Cloud Build shows it as successful, the code is live and only the report to GitHub got lost. Leave this issue open then: the next build of that service closes it, and if you close it by hand, the next check opens a new one.

The next push to main checks again, and so does a run every morning. Either closes this issue once both services are deployed. After a retry, [start the check by hand]({run_url.partition("/actions/runs/")[0]}/actions/workflows/deploy-watch.yml).

[This run]({run_url})
"""
