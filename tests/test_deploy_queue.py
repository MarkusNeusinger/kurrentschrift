"""The deploy queue: one deploy per service at a time, oldest first.

`infra/cloudbuild/wait_turn.py` is the queue; the two `cloudbuild.yaml` files
are only as serial as the place their `wait-turn` step stands in. Nothing but a
deploy runs either, so what can be checked before the merge is checked here:
the order the script works out from a list of builds, that it stops rather than
guesses, and that no step which touches something shared can start before it.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest

from infra.cloudbuild import wait_turn
from infra.cloudbuild.wait_turn import Build, ListError, builds_ahead, wait_for_turn


ROOT = Path(__file__).resolve().parents[1]
CONFIGS = {service: ROOT / service / "cloudbuild.yaml" for service in ("api", "app")}


def build(build_id: str, created: str = "2025-12-10T22:55:10Z", service: str = "api", **fields: object) -> Build:
    return {
        "id": build_id,
        "status": "WORKING",
        "createTime": created,
        "buildTriggerId": f"trigger-{service}",
        "substitutions": {"_SERVICE_NAME": f"kurrentschrift-{service}", "SHORT_SHA": f"sha-{build_id}"},
        **fields,
    }


class Clock:
    """Time that moves only when the script sleeps."""

    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


# ------------------------------------------------------------------ the order


def test_only_older_builds_of_the_same_service_are_ahead():
    unfinished = [
        build("newer", "2025-12-10T22:57:00Z"),
        build("own", "2025-12-10T22:56:00Z"),
        build("second", "2025-12-10T22:55:30Z"),
        build("app", "2025-12-10T22:50:00Z", service="app"),
        build("first", "2025-12-10T22:55:00Z"),
    ]
    assert [b["id"] for b in builds_ahead("own", unfinished)] == ["first", "second"]


def test_a_fraction_of_a_second_decides():
    """`…:10Z` is older than `…:10.5Z`, though the raw strings sort the other way."""
    unfinished = [build("half", "2025-12-10T22:55:10.5Z"), build("full", "2025-12-10T22:55:10Z")]
    assert [b["id"] for b in builds_ahead("half", unfinished)] == ["full"]
    assert builds_ahead("full", unfinished) == []


def test_two_builds_never_wait_for_each_other():
    """Even with the same creation time: a tie that both sides lose is a deadlock."""
    twins = [build("a"), build("b")]
    assert [b["id"] for b in builds_ahead("b", twins)] == ["a"]
    assert builds_ahead("a", twins) == []


def test_a_build_by_hand_counts_through_its_service_name():
    by_hand = build("hand", "2025-12-10T22:00:00Z")
    del by_hand["buildTriggerId"]
    assert [b["id"] for b in builds_ahead("own", [by_hand, build("own")])] == ["hand"]


def test_a_build_outside_the_triggers_region_does_not_go_on():
    """A `gcloud builds submit` without `--region` runs in `global`: it is not in
    the list, and nobody it should wait for would see it either."""
    with pytest.raises(ListError, match="--region"):
        builds_ahead("own", [build("trigger")])


def test_a_build_that_names_no_service_has_no_queue():
    with pytest.raises(ListError, match="its queue is unknown"):
        builds_ahead("own", [build("own", buildTriggerId="", substitutions={})])


# ------------------------------------------------------------------ the waiting


def assert_warns_about_the_older_commit(out: str) -> None:
    """A build started again is the newest in the queue and holds its old commit,
    so a log that only says "run it again" brings the older state back live."""
    assert "Nothing was deployed" in out
    assert "only if no newer build of this service has deployed" in out


def test_it_waits_until_the_older_build_has_ended(capsys: pytest.CaptureFixture[str]):
    clock = Clock()
    own, older = build("own", "2025-12-10T22:56:00Z"), build("older")
    answers = iter([[own, older], [own, older], [own]])
    assert wait_for_turn("own", lambda: next(answers), 2400, clock=clock, sleep=clock.sleep)
    assert clock.now == 2 * wait_turn.POLL_SECONDS
    assert "waiting for older (sha-older, WORKING)" in capsys.readouterr().out


def test_it_gives_up_when_the_older_build_never_ends(capsys: pytest.CaptureFixture[str]):
    clock = Clock()
    unfinished = [build("own", "2025-12-10T22:56:00Z"), build("older")]
    assert not wait_for_turn("own", lambda: unfinished, 2400, clock=clock, sleep=clock.sleep)
    assert clock.now == 2400
    assert_warns_about_the_older_commit(capsys.readouterr().out)


def test_one_failed_read_is_not_the_end():
    clock = Clock()
    answers = iter([ListError("503"), [build("own")]])

    def fetch() -> list[Build]:
        answer = next(answers)
        if isinstance(answer, ListError):
            raise answer
        return answer

    assert wait_for_turn("own", fetch, 2400, clock=clock, sleep=clock.sleep)


def test_a_queue_it_cannot_read_stops_the_deploy(capsys: pytest.CaptureFixture[str]):
    """Going on would be the old race with a green check on top."""
    clock = Clock()

    def fetch() -> list[Build]:
        raise ListError("PERMISSION_DENIED")

    assert not wait_for_turn("own", fetch, 2400, clock=clock, sleep=clock.sleep)
    out = capsys.readouterr().out
    assert "PERMISSION_DENIED" in out
    assert "roles/cloudbuild.builds.viewer" in out
    assert_warns_about_the_older_commit(out)


# ------------------------------------------------------------------ the call


def test_the_list_asks_for_every_unfinished_status(monkeypatch: pytest.MonkeyPatch):
    """`--ongoing` would leave out PENDING, and a limit could cut off the oldest build."""
    calls: list[list[str]] = []

    def run(command: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        calls.append(command)
        return subprocess.CompletedProcess(command, 0, stdout=json.dumps([build("own")]), stderr="")

    monkeypatch.setattr(subprocess, "run", run)
    assert wait_turn.main(["--build=own", "--region=europe-west4", "--max-wait=2400"]) == 0
    (command,) = calls
    assert "--filter=status=(PENDING QUEUED WORKING)" in command
    assert "--region=europe-west4" in command
    assert "--limit=unlimited" in command


def test_giving_up_fails_the_step(monkeypatch: pytest.MonkeyPatch):
    """Only the exit code stops the build; the log alone would let it go on."""
    monkeypatch.setattr(wait_turn, "POLL_SECONDS", 0)
    monkeypatch.setattr(wait_turn, "list_unfinished", lambda region: [])
    assert wait_turn.main(["--build=own", "--region=europe-west4", "--max-wait=2400"]) == 1


@pytest.mark.parametrize(
    "failure",
    [
        subprocess.CalledProcessError(1, "gcloud", stderr="PERMISSION_DENIED"),
        subprocess.TimeoutExpired("gcloud", 60),
        json.JSONDecodeError("no JSON", "", 0),
    ],
    ids=["refused", "hung", "garbled"],
)
def test_every_way_the_call_fails_is_a_list_error(monkeypatch: pytest.MonkeyPatch, failure: Exception):
    def run(*_: object, **__: object) -> None:
        raise failure

    monkeypatch.setattr(subprocess, "run", run)
    with pytest.raises(ListError):
        wait_turn.list_unfinished("europe-west4")


# ------------------------------------------------------------------ the two configs


def steps(service: str) -> dict[str, str]:
    """The config's steps by id, each as its text without comment lines."""
    text = CONFIGS[service].read_text(encoding="utf-8")
    text = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
    body = text.split("\nsteps:\n", 1)[1].split("\nimages:\n", 1)[0]
    blocks = re.split(r"\n(?=  - name:)", body)
    return {re.search(r'^    id: "([\w-]+)"$', block, re.MULTILINE).group(1): block for block in blocks}


def comes_after(step: str, wanted: str, blocks: dict[str, str]) -> bool:
    """Whether `step` can start only once `wanted` is done, however many steps lie between."""
    waits_for = re.search(r"^    waitFor: \[(.*)\]$", blocks[step], re.MULTILINE)
    before = re.findall(r'"([\w-]+)"', waits_for.group(1)) if waits_for else []
    return any(name == wanted or comes_after(name, wanted, blocks) for name in before if name in blocks)


@pytest.mark.parametrize("service", CONFIGS)
def test_only_building_and_pushing_may_overlap(service: str):
    blocks = steps(service)
    outside = {name for name in blocks if name != "wait-turn" and not comes_after(name, "wait-turn", blocks)}
    assert outside == {"build-image", "push-image"}, (
        f"{service}/cloudbuild.yaml: a step in this set runs without waiting its turn. That is right only for one "
        "that touches nothing another build uses."
    )


@pytest.mark.parametrize("service", CONFIGS)
def test_the_step_runs_the_script_on_this_build(service: str):
    step = steps(service)["wait-turn"]
    assert (ROOT / "infra/cloudbuild/wait_turn.py").is_file()
    parts = (
        'entrypoint: "python3"',  # the image's own entrypoint is gcloud
        '"infra/cloudbuild/wait_turn.py"',
        '"--build=$BUILD_ID"',
        '"--region=${_REGION}"',  # not $LOCATION, which lets a build in another region pass
    )
    for part in parts:
        assert part in step


def test_the_migrate_step_outlasts_its_job():
    """Ending the step does not end the job it started. Cut off too early, the job
    would still migrate while the next build in the queue starts its own."""
    step = steps("api")["migrate"]
    job = int(re.search(r"--task-timeout=(\d+)", step).group(1))
    limit = int(re.search(r'^    timeout: "(\d+)s"$', step, re.MULTILINE).group(1))
    assert limit >= job + 120


def max_wait(service: str) -> int:
    return int(re.search(r"--max-wait=(\d+)", steps(service)["wait-turn"]).group(1))


@pytest.mark.parametrize("service", CONFIGS)
def test_waiting_does_not_eat_the_time_for_the_deploy(service: str):
    """The build's timeout runs on while it queues, so it has to hold both: the
    longest wait and the 20 minutes the build had before there was a queue."""
    timeout = int(
        re.search(r'^timeout: "(\d+)s"$', CONFIGS[service].read_text(encoding="utf-8"), re.MULTILINE).group(1)
    )
    assert timeout - max_wait(service) >= 1200


@pytest.mark.parametrize("service", CONFIGS)
def test_a_hung_step_ends_before_the_next_build_gives_up(service: str):
    """The build's own timeout is an hour because of the waiting. Without a limit
    per step, a hung build would outlast the wait of the one behind it."""
    limits = {
        name: re.search(r'^    timeout: "(\d+)s"$', block, re.MULTILINE)
        for name, block in steps(service).items()
        if name != "wait-turn"
    }
    assert [name for name, limit in limits.items() if limit is None] == []
    assert sum(int(limit.group(1)) for limit in limits.values()) <= max_wait(service)
