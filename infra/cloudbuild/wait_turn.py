"""Hold a deploy until every older deploy of the same service has finished.

Cloud Build starts one build per push and has no "one at a time" switch for a
trigger. Two quick merges therefore built side by side, and whichever promoted
LAST stayed live — which can be the older commit. They also share three things
that hold only one build's state at a time: the `candidate` tag, the
`kurrentschrift-migrate` job and the `:latest` image tag. On 2026-12-10 three
API builds overlapped, and the middle one failed.

Both deploy configs (`api/cloudbuild.yaml`, `app/cloudbuild.yaml`) run this as
their `wait-turn` step, after the image is pushed and before anything shared is
touched. Building stays parallel; only the part that must not overlap queues.

The queue needs no lock, because a build that gets stuck or cancelled could
never release one. The order is the builds' own creation time: a build waits
for older ones only, so two builds never wait for each other, and a failed
build leaves the queue by ending.

If the list of builds cannot be read, this fails and nothing is deployed. The
alternative, going on without an answer, is the old race with a green check on
top. The build account needs `cloudbuild.builds.list` for it (role
`roles/cloudbuild.builds.viewer`).

It runs under the plain `python3` of the `gcloud` builder image (3.10 in
December 2026), so: standard library only, and nothing newer than that.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from collections.abc import Callable
from typing import Any


Build = dict[str, Any]

# `gcloud builds list --ongoing` leaves out PENDING, the state before QUEUED. A
# build that is only pending still deploys later, so it counts as in the queue.
UNFINISHED = ("PENDING", "QUEUED", "WORKING")

POLL_SECONDS = 10
# In a row, so about a minute at the poll above: long enough for an API hiccup,
# short enough that a missing permission is reported while someone is watching.
MAX_LIST_FAILURES = 6
# A quiet log for twenty minutes looks like a hung build.
HEARTBEAT_SECONDS = 60

# "Run it again" alone would be bad advice: a build started again is the newest in
# the queue and still holds its old commit. "Of this service", because a later
# commit that touches only the other one starts no build here.
STOPPED = (
    "Nothing was deployed. Run this build again only if no newer build of this service has deployed or is "
    "waiting. A newer one already contains this commit, and this one would put the older state back live."
)


class ListError(Exception):
    """The builds could not be listed, or the answer cannot be right."""


def list_unfinished(region: str) -> list[Build]:
    """Every build in the region that has not ended yet, this one included."""
    command = [
        "gcloud",
        "builds",
        "list",
        f"--region={region}",
        f"--filter=status=({' '.join(UNFINISHED)})",
        "--limit=unlimited",
        "--format=json",
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=60, check=True)
        return json.loads(result.stdout)
    except subprocess.CalledProcessError as error:
        raise ListError(error.stderr.strip() or f"gcloud ended with {error.returncode}") from error
    except (subprocess.TimeoutExpired, json.JSONDecodeError) as error:
        raise ListError(str(error)) from error


def age(build: Build) -> tuple[str, str, str]:
    """Sort key, oldest first; the id settles a tie so that the order is total.

    `createTime` is RFC 3339 in UTC with a VARIABLE number of decimals, so the
    raw strings do not sort: `…:31Z` would land after `…:31.5Z`.
    """
    seconds, _, decimals = build["createTime"].rstrip("Z").partition(".")
    return seconds, decimals.ljust(9, "0"), build["id"]


def same_service(a: Build, b: Build) -> bool:
    """Whether two builds deploy the same service.

    The trigger decides for a merge. The service name is there for a build
    without one, a `gcloud builds submit --region=…` by hand.
    """
    trigger = a.get("buildTriggerId")
    service = a.get("substitutions", {}).get("_SERVICE_NAME")
    return bool(
        (trigger and trigger == b.get("buildTriggerId"))
        or (service and service == b.get("substitutions", {}).get("_SERVICE_NAME"))
    )


def builds_ahead(build_id: str, unfinished: list[Build]) -> list[Build]:
    """The older unfinished deploys of this build's service, oldest first.

    This build is running, so it has to be in the list itself. If it is not, it
    runs somewhere else than the builds it should queue with, and "no older
    build" would be an answer to a different question. That is what happens to a
    `gcloud builds submit` without `--region`: it runs in `global`.
    """
    own = next((build for build in unfinished if build["id"] == build_id), None)
    if own is None:
        raise ListError(
            f"build {build_id} is missing from the unfinished builds of the region the triggers build in. "
            "Submitted by hand, it needs that region too: gcloud builds submit --region=…"
        )
    if not same_service(own, own):
        raise ListError(f"build {build_id} has neither a trigger nor a _SERVICE_NAME, so its queue is unknown")
    return sorted((b for b in unfinished if same_service(own, b) and age(b) < age(own)), key=age)


def describe(build: Build) -> str:
    commit = build.get("substitutions", {}).get("SHORT_SHA") or "no commit"
    return f"{build['id']} ({commit}, {build['status']})"


def wait_for_turn(
    build_id: str,
    fetch: Callable[[], list[Build]],
    max_wait: float,
    *,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> bool:
    """Block until no older deploy of the service is left; False if that never came."""
    start = clock()
    failures = 0
    last_said = ""
    last_said_at = start
    while True:
        try:
            ahead = builds_ahead(build_id, fetch())
        except ListError as error:
            failures += 1
            print(f"could not read the queue ({failures}/{MAX_LIST_FAILURES}): {error}", flush=True)
            if failures == MAX_LIST_FAILURES:
                print(
                    "If the message above is about a permission, the account this build runs as needs "
                    f"roles/cloudbuild.builds.viewer. {STOPPED}",
                    flush=True,
                )
                return False
            sleep(POLL_SECONDS)
            continue
        failures = 0
        waited = clock() - start
        if not ahead:
            print(f"no older deploy of this service is left, going on after {waited:.0f} s", flush=True)
            return True
        names = ", ".join(describe(build) for build in ahead)
        if waited >= max_wait:
            print(f"Still behind {names} after {waited:.0f} s, so look at that build first. {STOPPED}", flush=True)
            return False
        if names != last_said or clock() - last_said_at >= HEARTBEAT_SECONDS:
            print(f"waiting for {names}", flush=True)
            last_said, last_said_at = names, clock()
        sleep(POLL_SECONDS)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Wait until every older deploy of this service has finished.")
    parser.add_argument("--build", required=True, help="id of the running build ($BUILD_ID)")
    parser.add_argument("--region", required=True, help="region the triggers build in")
    parser.add_argument("--max-wait", type=float, required=True, help="seconds after which to give up")
    args = parser.parse_args(argv)
    return 0 if wait_for_turn(args.build, lambda: list_unfinished(args.region), args.max_wait) else 1


if __name__ == "__main__":
    sys.exit(main())
