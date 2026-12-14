import asyncio

import httpx
import pytest

from actions.ai_tools import AiActions
from actions.proposal.answers import Answers
from actions.rules.planning import Refusal
from tests.actions.test_actions import PROXMOX, FakeProxmox, service_with

ALL_RIGHTS = {"VM.PowerMgmt": 1, "VM.Config.Memory": 1, "VM.Config.CPU": 1}


def guest(vmid: int, name: str, status: str = "running", tags: str = "") -> dict:
    return {"type": "lxc", "vmid": vmid, "name": name, "node": "pve1", "status": status, "tags": tags,
            "maxmem": 512 * 1024 * 1024, "maxcpu": 1}


class Machines(FakeProxmox):
    """A node with a few containers; the token has rights on all but `vreemd`."""

    def __init__(self) -> None:
        super().__init__(resources=[
            guest(101, "web"), guest(102, "db", "stopped"), guest(103, "proxy", tags="always-on"),
            guest(104, "geheim", tags="ai-protected"), guest(105, "vreemd"),
        ])
        self.memory = 512

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path.removeprefix("/api2/json")
        if path == "/access/permissions":
            asked = request.url.params["path"]
            return httpx.Response(200, json={"data": {asked: {} if asked == "/vms/105" else ALL_RIGHTS}})
        if request.method == "GET" and path.endswith("/config"):
            return httpx.Response(200, json={"data": {"memory": self.memory, "cores": 1}})
        return super().__call__(request)


def propose(proxmox, tmp_path, method: str, *arguments, settings=PROXMOX):
    async def run():
        service = service_with(proxmox, tmp_path, settings=settings)
        answer = await getattr(AiActions(service, "test"), method)(*arguments)
        return service, service.get(answer["voorstel"]["id"])

    return asyncio.run(run())


def carry_out(service, proposal, typed_name: str = ""):
    async def run():
        service.approve(proposal.id, "beheer", Answers(confirm_name=typed_name))
        await service.finish()
        return service.get(proposal.id)

    return asyncio.run(run())


def test_offers_only_machines_with_rights_and_without_protection(tmp_path):
    offered = asyncio.run(AiActions(service_with(Machines(), tmp_path), "test").machines())
    assert [item["naam"] for item in offered["beheerbaar"]] == ["web", "db", "proxy"]


@pytest.mark.parametrize("machines, command", [
    (["geheim"], "afsluiten"), (["vreemd"], "afsluiten"), (["bestaat-niet"], "starten"),
    (["web"], "starten"), (["db"], "afsluiten"), (["web"], "verwijderen"), (["web", "proxy"], "afsluiten"),
])
def test_refuses_what_it_may_not_propose(tmp_path, machines, command):
    with pytest.raises(Refusal):
        propose(Machines(), tmp_path, "propose_power", machines, command)


def test_starting_happens_only_after_approval(tmp_path):
    proxmox = Machines()
    service, proposal = propose(proxmox, tmp_path, "propose_power", ["db"], "starten")
    assert proxmox.changes == [] and proposal.confirm_name is None
    assert carry_out(service, proposal).state == "done"
    assert [path for _, path, _ in proxmox.changes] == ["/nodes/pve1/lxc/102/status/start"]


@pytest.mark.parametrize("machine, command", [("web", "hard_uitzetten"), ("proxy", "afsluiten")])
def test_something_risky_asks_for_the_name(tmp_path, machine, command):
    proxmox = Machines()
    service, proposal = propose(proxmox, tmp_path, "propose_power", [machine], command)
    with pytest.raises(Refusal, match=machine):
        carry_out(service, proposal, "iets anders")
    assert proxmox.changes == []
    assert carry_out(service, proposal, machine).state == "done"


def test_shows_old_and_new_and_changes_exactly_that(tmp_path):
    proxmox = Machines()
    service, proposal = propose(proxmox, tmp_path, "propose_change", "web", 1024)
    assert ("Geheugen", "512 MB → 1024 MB") in proposal.changes
    assert carry_out(service, proposal).state == "done"
    assert proxmox.changes == [("PUT", "/nodes/pve1/lxc/101/config", {"memory": "1024"})]


def test_does_nothing_when_something_changed_in_between(tmp_path):
    proxmox = Machines()
    service, proposal = propose(proxmox, tmp_path, "propose_change", "web", 1024)
    proxmox.memory = 2048
    done = carry_out(service, proposal)
    assert done.state == "failed" and "intussen" in done.results[0].message and proxmox.changes == []


def test_protection_added_after_proposing_still_counts(tmp_path):
    proxmox = Machines()
    service, proposal = propose(proxmox, tmp_path, "propose_power", ["web"], "afsluiten")
    proxmox.resources[0]["tags"] = "ai-protected"
    assert carry_out(service, proposal).state == "failed" and proxmox.changes == []
