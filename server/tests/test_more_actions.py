"""Disks, snapshots to go back to, scripts in existing containers and the monitor's own rules."""

import asyncio
import json
from dataclasses import replace
from typing import get_args

import httpx
import pytest

from actions.ai_tools import AiActions
from actions.answers import Answers
from actions.guest.access import GuestAccess
from actions.guest.known_hosts import KnownHosts
from actions.guest.script_key import ScriptKey
from actions.monitor.reason_words import REASON_WORDS
from actions.monitor.settings import MonitorSettings
from actions.planning import Refusal
from actions.reach import Reach
from alerts.model import AlertRuleInput
from alerts.rule_store import RuleStore
from attention.model import Reason
from attention.thresholds import ThresholdStore
from shared.database import Database
from tests.test_actions import PROXMOX, FakeProxmox, service_with
from tests.test_manage import carry_out, guest

RIGHTS = {"VM.PowerMgmt": 1, "VM.Config.Disk": 1, "VM.Snapshot": 1}


class Server(FakeProxmox):
    def __init__(self) -> None:
        super().__init__(resources=[
            guest(101, "web", tags="ai-scripts"), guest(102, "db"),
            {"type": "storage", "storage": "local-lvm", "node": "pve1", "disk": 0, "maxdisk": 10 * 1024**3},
        ])
        self.taken_at = 1_700_000_000

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path.removeprefix("/api2/json")
        if path == "/access/permissions":
            return httpx.Response(200, json={"data": {request.url.params["path"]: RIGHTS}})
        if request.method == "GET" and path.endswith("/config"):
            config = {"rootfs": "local-lvm:vm-101-disk-0,size=8G", "net0": "name=eth0,hwaddr=AA:BB:CC:DD:EE:FF"}
            return httpx.Response(200, json={"data": config})
        if request.method == "GET" and path.endswith("/snapshot"):
            found = [{"name": "voor-update", "snaptime": self.taken_at}, {"name": "current"}]
            return httpx.Response(200, json={"data": found})
        if path.endswith("/interfaces"):
            return httpx.Response(200, json={"data": [{"name": "eth0", "inet": "10.0.0.5/24"}]})
        return super().__call__(request)


class Containers(GuestAccess):
    """Plays the containers: remembers what ran and answers with one fingerprint."""

    def __init__(self) -> None:
        self.ran, self.fingerprint = [], "SHA256:eerste"

    async def run_in(self, address, key, script, trusts) -> str:
        assert trusts(self.fingerprint), "andere machine"
        self.ran.append((address, script))
        return "klaar"


def monitor_in(tmp_path) -> MonitorSettings:
    database = Database(tmp_path / "monitor.db")
    return MonitorSettings(RuleStore(database), ThresholdStore(database), lambda: [])


def make(tmp_path, proxmox=None, scripts: bool = True):
    service = service_with(proxmox or Server(), tmp_path, settings=replace(PROXMOX, scripts=scripts))
    database = Database(tmp_path / "test.db")
    service.reach = Reach(ScriptKey(tmp_path / "script.key"), KnownHosts(database), monitor_in(tmp_path))
    service.access = Containers()
    return service


def proposal_of(service, call):
    return service.get(asyncio.run(call)["voorstel"]["id"])


def test_grows_the_disk_only_after_the_name_is_typed(tmp_path):
    proxmox = Server()
    service = make(tmp_path, proxmox)
    proposal = proposal_of(service, AiActions(service, "test").propose_disk("web", 16))
    assert ("Schijf", "rootfs: 8 GB → 16 GB") in proposal.changes and proxmox.changes == []
    with pytest.raises(Refusal):
        carry_out(service, proposal)
    assert carry_out(service, proposal, "web").state == "done"
    assert proxmox.changes == [("PUT", "/nodes/pve1/lxc/101/resize", {"disk": "rootfs", "size": "16G"})]


@pytest.mark.parametrize("size", [4, 8, 200])
def test_a_disk_cannot_shrink_or_grow_without_limit(tmp_path, size):
    with pytest.raises(Refusal):
        asyncio.run(AiActions(make(tmp_path), "test").propose_disk("web", size))


def test_goes_back_only_to_the_snapshot_that_was_shown(tmp_path):
    proxmox = Server()
    service = make(tmp_path, proxmox)
    ai = AiActions(service, "test")
    assert [item["naam"] for item in asyncio.run(ai.snapshots("web"))["momentopnames"]] == ["voor-update"]
    proposal = proposal_of(service, ai.propose_rollback("web", "voor-update"))
    proxmox.taken_at += 60
    assert carry_out(service, proposal, "web").state == "failed"
    assert proxmox.changes == []


def test_runs_the_shown_script_in_an_opened_container(tmp_path):
    service = make(tmp_path)
    proposal = proposal_of(service, AiActions(service, "test").propose_script("web", "apt-get update", "Ververst."))
    assert proposal.confirm_name == "web" and service.access.ran == []
    assert carry_out(service, proposal, "web").results[0].output == "klaar"
    assert service.access.ran == [("10.0.0.5", "apt-get update\n")]


@pytest.mark.parametrize("machine, scripts", [("db", True), ("web", False)])
def test_no_script_without_the_tag_or_with_scripts_off(tmp_path, machine, scripts):
    with pytest.raises(Refusal):
        asyncio.run(AiActions(make(tmp_path, scripts=scripts), "test").propose_script(machine, "id"))


def test_another_machine_answering_is_not_trusted(tmp_path):
    hosts = KnownHosts(Database(tmp_path / "test.db"))
    assert hosts.trusts(101, "AA", "een") and hosts.trusts(101, "AA", "een")
    assert not hosts.trusts(101, "AA", "twee")
    # A new network card means the number was given to another container.
    assert hosts.trusts(101, "BB", "twee")


def test_the_key_stays_the_same(tmp_path):
    key = ScriptKey(tmp_path / "script.key")
    assert key.public() == ScriptKey(tmp_path / "script.key").public() and key.public().startswith("ssh-ed25519 ")


def test_a_new_rule_mails_who_already_gets_mail_without_telling_the_ai(tmp_path):
    service = make(tmp_path)
    rules = service.reach.monitor.rules
    rules.add(AlertRuleInput(name="Eigen", reasons=["node_offline"], recipients=["iemand@example.org"]))
    ai = AiActions(service, "test")
    answers = [asyncio.run(ai.monitor.propose_rule("Vol", ["storage_high"])), asyncio.run(ai.monitor.overview())]
    assert "iemand@" not in json.dumps(answers)
    proposal = service.get(answers[0]["voorstel"]["id"])
    assert carry_out(service, proposal).state == "done"
    assert next(rule for rule in rules.all() if rule.name == "Vol").recipients == ["iemand@example.org"]


def test_changes_the_limits_after_approval(tmp_path):
    service = make(tmp_path)
    proposal = proposal_of(service, AiActions(service, "test").monitor.propose_thresholds(opslag_procent=80))
    assert service.reach.monitor.thresholds.get().storage_percent == 90
    assert carry_out(service, proposal).state == "done"
    assert service.reach.monitor.thresholds.get().storage_percent == 80


def test_every_problem_kind_has_words_for_the_card():
    assert set(REASON_WORDS) == set(get_args(Reason))
