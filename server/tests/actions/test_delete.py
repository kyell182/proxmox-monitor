import asyncio

import httpx
import pytest

from actions.ai_tools import AiActions
from actions.proposal.answers import Answers
from actions.rules.planning import Refusal
from tests.actions.test_actions import FakeProxmox, service_with

MAC = "BC:24:11:00:00:01"


def container(vmid: int, name: str, status: str = "stopped", tags: str = "") -> dict:
    return {"type": "lxc", "vmid": vmid, "name": name, "node": "pve1", "status": status, "tags": tags}


class Containers(FakeProxmox):
    def __init__(self) -> None:
        super().__init__(resources=[
            container(101, "proef-01"), container(102, "proef-02"), container(103, "draait", "running"),
            container(104, "jellyfin"), container(105, "schild", tags="ai-protected"),
        ])
        self.mac = MAC

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path.removeprefix("/api2/json")
        if path == "/access/permissions":
            return httpx.Response(200, json={"data": {request.url.params["path"]: {"VM.Allocate": 1}}})
        if request.method == "GET" and path.endswith("/config"):
            return httpx.Response(200, json={"data": {"net0": f"name=eth0,bridge=vmbr0,hwaddr={self.mac},ip=dhcp"}})
        return super().__call__(request)


def made_by_the_monitor(proxmox: Containers, tmp_path):
    service = service_with(proxmox, tmp_path)
    for vmid, name in ((101, "proef-01"), (102, "proef-02"), (103, "draait"), (105, "schild")):
        service.made.add(vmid, name, MAC)
    return service


def delete(service, *machines: str, typed: str | None = None):
    async def run():
        proposal_id = (await AiActions(service, "test").propose_delete(list(machines)))["voorstel"]["id"]
        if typed is not None:
            service.approve(proposal_id, "beheer", Answers(confirm_name=typed))
            await service.finish()
        return service.get(proposal_id)

    return asyncio.run(run())


@pytest.mark.parametrize("machine", ["jellyfin", "draait", "schild", "bestaat-niet"])
def test_refuses_what_may_not_go(tmp_path, machine):
    proxmox = Containers()
    with pytest.raises(Refusal):
        delete(made_by_the_monitor(proxmox, tmp_path), machine)
    assert proxmox.changes == []


def test_another_machine_with_the_same_number_and_name_stays(tmp_path):
    proxmox = Containers()
    service = made_by_the_monitor(proxmox, tmp_path)
    proxmox.mac = "BC:24:11:99:99:99"
    with pytest.raises(Refusal, match="niet door de monitor"):
        delete(service, "proef-01")


def test_deletes_only_after_the_name_is_typed(tmp_path):
    proxmox = Containers()
    service = made_by_the_monitor(proxmox, tmp_path)
    with pytest.raises(Refusal, match="proef-01"):
        delete(service, "proef-01", typed="")
    assert proxmox.changes == []
    assert delete(service, "proef-01", typed="proef-01").state == "done"
    assert proxmox.changes == [("DELETE", "/nodes/pve1/lxc/101", {})]
    assert not service.made.is_this(101, "proef-01", MAC)


def test_several_are_confirmed_with_how_many(tmp_path):
    proxmox = Containers()
    done = delete(made_by_the_monitor(proxmox, tmp_path), "proef-01", "proef-02", typed="verwijder 2")
    assert done.confirm_name == "verwijder 2" and done.state == "done" and len(proxmox.changes) == 2


def test_a_new_container_is_remembered_as_made(tmp_path):
    async def run():
        proxmox = Containers()
        proxmox.resources.append({"type": "node", "node": "pve1"})
        service = service_with(proxmox, tmp_path)
        wish = {"besturingssysteem": "debian-13", "aantal": 1, "naam": "nieuw"}
        proposal_id = (await AiActions(service, "test").propose_containers(**wish))["voorstel"]["id"]
        service.approve(proposal_id, "beheer", Answers(password="heel-geheim"))
        await service.finish()
        return service, service.get(proposal_id)

    service, done = asyncio.run(run())
    assert service.made.is_this(done.results[0].vmid, "nieuw", MAC)


def test_the_no_delete_tag_keeps_a_machine_also_when_it_comes_after_the_proposal(tmp_path):
    proxmox = Containers()
    service = made_by_the_monitor(proxmox, tmp_path)
    proxmox.resources[0]["tags"] = "ai-no-delete"
    with pytest.raises(Refusal, match="ai-no-delete"):
        delete(service, "proef-01")

    proxmox.resources[0]["tags"] = ""

    async def run():
        proposal_id = (await AiActions(service, "test").propose_delete(["proef-01"]))["voorstel"]["id"]
        proxmox.resources[0]["tags"] = "ai-no-delete"
        service.approve(proposal_id, "beheer", Answers(confirm_name="proef-01"))
        await service.finish()
        return service.get(proposal_id)

    assert asyncio.run(run()).state == "failed" and proxmox.changes == []
