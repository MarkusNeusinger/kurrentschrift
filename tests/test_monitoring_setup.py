"""`infra/monitoring/setup.sh`, run against a stand-in `gcloud`.

The owner runs the script once, by hand, against the real project; nothing else
ever does. Two things are worth holding before that. What the uptime checks look
for must be what the site and the API answer, or a harmless rename sends an
outage mail. And a second run must update what the first one made, or every
change of a threshold leaves another set of alerts behind.

The stand-in answers the lookups from a file and records every call, along with
the policy it was handed. Whether Google accepts the policies is not decided
here: that was rehearsed with the real `gcloud` against a stand-in API
(infra/monitoring/README.md), and the first real run has the last word.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import Response

from api.machine_reads import READY_PATH
from api.routers import health
from tests.test_machine_reads_nginx import UPTIME_CHECK, writes_a_line


ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "infra" / "monitoring" / "setup.sh"
CHANNEL = "projects/kurrentschrift/notificationChannels/1"

runs_the_script = pytest.mark.skipif(
    os.name == "nt" or shutil.which("bash") is None, reason="running the script needs bash on the PATH"
)

GCLOUD_STAND_IN = r"""#!/usr/bin/env bash
# Records the call and the policy file it names; answers a lookup from the file of that name, a create with an id.
here=$(dirname "$0")
{ printf '%s\037' "$@"; printf '\036'; } >> "$here/calls"
for word in "$@"; do
  case "$word" in
    --policy-from-file=*) cat "${word#*=}" >> "$here/policies"; printf '\036' >> "$here/policies" ;;
    --filter=*) cat "$here/found" ;;
  esac
done
case "$*" in
  *"channels create"*) echo "projects/kurrentschrift/notificationChannels/1" ;;
  *"uptime create"*) echo "made-$$" ;;
  *"channels describe"*) cat "$here/address" ;;
  *"get-value account"*) cat "$here/account" ;;
esac
"""

CURL_STAND_IN = r"""#!/usr/bin/env bash
# The two watched pages; the file beside it says what each of them answers.
cat "$(dirname "$0")/$(basename "${@: -1}")"
"""


@dataclass(frozen=True)
class Outcome:
    returncode: int
    output: str
    calls: list[list[str]]
    policies: list[dict]

    def made(self, *words: str) -> list[list[str]]:
        """The calls that carry these words in this order, side by side."""
        return [c for c in self.calls if any(tuple(c[i : i + len(words)]) == words for i in range(len(c)))]


def _run(
    tmp_path: Path,
    *arguments: str,
    found: str = "",
    ready: str = '{"status":"ready"}',
    account: str = "",
    address: str = "",
) -> Outcome:
    """The script with `gcloud` and `curl` replaced.

    `found` is what every lookup prints, `account` who is logged in, `address` what the alerts' channel mails to.
    """
    folder = tmp_path / "bin"
    folder.mkdir()
    for name, source in (("gcloud", GCLOUD_STAND_IN), ("curl", CURL_STAND_IN)):
        (folder / name).write_text(source, encoding="utf-8")
        (folder / name).chmod(0o755)
    (folder / "found").write_text(found, encoding="utf-8")
    (folder / "ready").write_text(ready, encoding="utf-8")
    (folder / "account").write_text(account, encoding="utf-8")
    (folder / "address").write_text(address, encoding="utf-8")
    (folder / "index.html").write_text((ROOT / "app" / "index.html").read_text(encoding="utf-8"), encoding="utf-8")
    done = subprocess.run(
        ["bash", str(SCRIPT), *arguments],
        # Nothing of the caller's environment but the PATH: no login, no project.
        env={"PATH": f"{folder}{os.pathsep}{os.environ['PATH']}", "TMPDIR": str(tmp_path)},
        capture_output=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )

    def records(name: str) -> list[str]:
        file = folder / name
        return file.read_text(encoding="utf-8").split("\x1e")[:-1] if file.exists() else []

    calls = [record.split("\x1f")[:-1] for record in records("calls")]
    return Outcome(
        done.returncode, done.stdout + done.stderr, calls, [json.loads(text) for text in records("policies")]
    )


def _flag(call: list[str], name: str) -> str:
    return next(word.partition("=")[2] for word in call if word.startswith(f"{name}="))


# --- what the checks look for ------------------------------------------------


def _checks() -> dict[str, tuple[str, str]]:
    """Host -> (path, text) of every uptime check the script creates."""
    text = SCRIPT.read_text(encoding="utf-8")
    found = re.findall(r"^\w+=\$\(uptime_check \S+ (\S+) (\S+) '([^']+)'\)$", text, re.MULTILINE)
    return {host: (path, expected) for host, path, expected in found}


def test_the_site_check_finds_its_text_in_the_page_that_is_served() -> None:
    path, expected = _checks()["kurrentschrift.ink"]
    assert path == "/index.html"
    assert expected in (ROOT / "app" / "index.html").read_text(encoding="utf-8")


def test_the_api_check_finds_its_text_in_the_ready_answer() -> None:
    path, expected = _checks()["api.kurrentschrift.ink"]
    assert path in {route.path for route in health.router.routes}

    async def answers(_statement: object) -> None:
        return None

    body = asyncio.run(health.ready(Response(), SimpleNamespace(execute=answers)))
    assert expected in json.dumps(body, separators=(",", ":"))  # the separators Starlette's JSONResponse uses


def test_neither_check_is_counted_as_a_reader() -> None:
    # Hundreds of requests a day that Cloudflare may verify as a bot's. Each writer of the crawler statistics
    # knows its check by the path, so moving one here without the other fills the statistics with ourselves.
    paths = {host: path for host, (path, _) in _checks().items()}
    assert paths["api.kurrentschrift.ink"] == READY_PATH
    assert not writes_a_line(
        user_agent=UPTIME_CHECK, request_uri=paths["kurrentschrift.ink"], category="Monitoring & Analytics"
    )


def test_the_script_checks_the_same_answers_before_it_starts() -> None:
    probes = re.findall(r"^answers \"https://([^/]+)(/\S+)\" '([^']+)'$", SCRIPT.read_text(encoding="utf-8"), re.M)
    assert {host: (path, expected) for host, path, expected in probes} == _checks()


# --- running it --------------------------------------------------------------


@runs_the_script
def test_a_first_run_creates_two_checks_and_three_alerts(tmp_path: Path) -> None:
    done = _run(tmp_path, "me@example.org")
    assert done.returncode == 0, done.output
    (channel,) = done.made("channels", "create")
    assert _flag(channel, "--channel-labels") == "email_address=me@example.org"
    assert len(done.made("uptime", "create")) == 2
    assert len(done.made("policies", "create")) == 3
    assert done.made("uptime", "update") == done.made("policies", "update") == []
    assert len({policy["displayName"] for policy in done.policies}) == 3
    for policy in done.policies:
        assert policy["notificationChannels"] == [CHANNEL], policy["displayName"]
    # Each uptime alert watches a check that this run made, and not the same one twice.
    watched = {
        m[1] for p in done.policies if (m := re.search(r'check_id="(made-\d+)"', json.dumps(p).replace("\\", "")))
    }
    assert len(watched) == 2


@runs_the_script
def test_one_failing_probe_of_a_deploys_smoke_test_is_not_a_server_error_mail(tmp_path: Path) -> None:
    # The smoke test asks a revision that no visitor gets, and curl asks again up to `--retry` times.
    (policy,) = [p for p in _run(tmp_path, "me@example.org").policies if "server errors" in p["displayName"]]
    allowed = policy["conditions"][0]["conditionThreshold"]["thresholdValue"]
    for service in ("api", "app"):
        build = (ROOT / service / "cloudbuild.yaml").read_text(encoding="utf-8")
        assert allowed >= int(re.search(r'RETRY="--retry (\d+) ', build)[1]) + 1, service


@runs_the_script
def test_a_second_run_updates_and_creates_nothing(tmp_path: Path) -> None:
    done = _run(tmp_path, "me@example.org", found="there-already\n")
    assert done.returncode == 0, done.output
    assert [call for call in done.calls if "create" in call] == []
    assert len(done.made("uptime", "update", "there-already")) == 2
    assert len(done.made("policies", "update", "there-already")) == 3


@runs_the_script
def test_a_name_that_exists_twice_stops_the_run(tmp_path: Path) -> None:
    done = _run(tmp_path, "me@example.org", found="one\ntwo\n")
    assert done.returncode != 0
    assert "more than one" in done.output
    assert [call for call in done.calls if {"create", "update", "delete"} & set(call)] == []


@runs_the_script
@pytest.mark.parametrize("ready", ['{"detail":"Not Found"}', ""])
def test_an_api_that_is_not_ready_stops_the_run_before_it_touches_anything(tmp_path: Path, ready: str) -> None:
    done = _run(tmp_path, "me@example.org", ready=ready)
    assert done.returncode != 0
    assert "/health/ready" in done.output
    assert done.calls == []


@runs_the_script
def test_the_test_mail_is_added_by_the_flag_and_removed_without_it(tmp_path: Path) -> None:
    for folder in ("with", "without"):
        (tmp_path / folder).mkdir()
    flagged = _run(tmp_path / "with", "--test-mail", "me@example.org")
    assert flagged.returncode == 0, flagged.output
    assert [p["displayName"] for p in flagged.policies][3:] == ["Kurrentschrift test mail"]
    plain = _run(tmp_path / "without", "me@example.org", found="there-already\n")
    (removed,) = plain.made("policies", "delete", "there-already")
    lookup = plain.calls[plain.calls.index(removed) - 1]
    assert _flag(lookup, "--filter") == 'displayName="Kurrentschrift test mail"'


@runs_the_script
@pytest.mark.parametrize("arguments", [["nonsense"], [""], ["me@example.org", "you@example.org"]])
def test_without_one_address_nothing_happens(tmp_path: Path, arguments: list[str]) -> None:
    done = _run(tmp_path, *arguments)
    assert done.returncode != 0
    assert done.calls == []


@runs_the_script
def test_a_first_run_without_an_address_mails_the_account(tmp_path: Path) -> None:
    done = _run(tmp_path, account="account@example.org")
    assert done.returncode == 0, done.output
    (channel,) = done.made("channels", "create")
    assert _flag(channel, "--channel-labels") == "email_address=account@example.org"


@runs_the_script
def test_a_later_run_without_an_address_leaves_the_mails_where_they_go(tmp_path: Path) -> None:
    done = _run(tmp_path, found="there-already\n", account="account@example.org", address="first@example.org")
    assert done.returncode == 0, done.output
    # The stand-in answers whatever it is asked, so the questions are held here: all alerts, and their channels.
    asked = next(call for call in done.made("policies", "list") if "--flatten=notificationChannels[]" in call)
    assert _flag(asked, "--format") == "value(notificationChannels)"
    prefix = re.fullmatch(r'displayName ~ "\^(.+)"', _flag(asked, "--filter"))[1]
    assert all(policy["displayName"].startswith(prefix) for policy in done.policies)
    (asked,) = done.made("channels", "describe", "there-already")
    assert _flag(asked, "--format") == "value(labels.email_address)"
    (lookup,) = done.made("channels", "list")
    assert _flag(lookup, "--filter") == 'labels.email_address="first@example.org"'
    assert "account@example.org" not in done.output
    # An address on the command line still wins.
    (tmp_path / "moved").mkdir()
    moved = _run(tmp_path / "moved", "new@example.org", found="there-already\n", address="first@example.org")
    (lookup,) = moved.made("channels", "list")
    assert _flag(lookup, "--filter") == 'labels.email_address="new@example.org"'


@runs_the_script
def test_a_later_run_does_not_drop_a_channel_that_was_added_by_hand(tmp_path: Path) -> None:
    done = _run(tmp_path, found="one\n\ntwo\none\n", account="account@example.org", address="first@example.org")
    assert done.returncode != 0
    assert "name the address" in done.output
    assert [call for call in done.calls if {"create", "update", "delete"} & set(call)] == []


@runs_the_script
def test_without_a_login_nothing_is_made(tmp_path: Path) -> None:
    done = _run(tmp_path)
    assert done.returncode != 0
    assert "no e-mail address" in done.output
    assert [call for call in done.calls if {"create", "update", "delete"} & set(call)] == []
