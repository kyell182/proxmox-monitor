import asyncio
from dataclasses import replace
from urllib.parse import unquote

import httpx
import pytest

from actions.ai_tools import AiActions
from actions.cluster.made_machines import mac_in
from actions.proposal.answers import Answers
from actions.rules.planning import Refusal
from tests.actions.test_actions import PROXMOX, FakeProxmox, service_with

IMAGE = "local:import/debian-13-generic-amd64.qcow2"
SNIPPET = "local:snippets/monitor-agent.yaml"
SETTINGS = replace(PROXMOX, scripts=True, vm_snippet=SNIPPET)
LOGIN = Answers(username="les", password="geheim-wachtwoord")
AGENT = {"result": [{"name": "lo", "ip-addresses": [{"ip-address": "127.0.0.1", "ip-address-type": "ipv4"}]},
                    {"name": "ens18", "ip-addresses": [{"ip-address": "10.0.0.7", "ip-address-type": "ipv4"}]}]}


class Images(FakeProxmox):
    def __call__(self, request):
        path = request.url.path.removeprefix("/api2/json")
        answers = {"/nodes/pve1/storage/local/content": [{"volid": IMAGE, "format": "qcow2"}],
                   "/nodes/pve1/qemu/200/config": {"net0": "virtio=BC:24:11:AA:BB:CC,bridge=vmbr0"},
                   "/nodes/pve1/qemu/200/agent/network-get-interfaces": AGENT}
        if request.method == "GET" and path in answers and request.url.params.get("content") != "vztmpl":
            return self.answered(answers[path])
        if request.method == "PUT":
            self.changes.append((request.method, path, {}))
            return self.answered(None)
        return super().__call__(request)

    @staticmethod
    def answered(data):
        return httpx.Response(200, json={"data": data})


class Access:
    def __init__(self) -> None:
        self.ran: list[tuple] = []

    def new_key(self):
        return Key()

    async def run_in_new_vm(self, address, username, key, script):
        self.ran.append((address, username, script))
        return "klaar"


class Key:
    def export_public_key(self):
        return b"ssh-ed25519 AAAA+sleutel monitor"


def made(tmp_path, proxmox, settings=SETTINGS, **values):
    service = service_with(proxmox, tmp_path, settings=settings)
    service.access = Access()
    wish = {"beeld": "debian-13", "aantal": 1, "naam": "web", **values}
    proposal = asyncio.run(AiActions(service, "test").propose_vms(**wish))["voorstel"]
    return service, proposal


def approve(service, proposal_id, answers=LOGIN):
    async def run():
        service.approve(proposal_id, "beheer", answers)
        await service.finish()

    asyncio.run(run())
    return service.get(proposal_id)


def test_a_vm_is_made_from_the_image_with_a_user_of_the_person(tmp_path):
    proxmox = Images()
    service, proposal = made(tmp_path, proxmox)
    assert proposal["requiresUsername"] and proxmox.changes == []

    done = approve(service, proposal["id"])

    assert done.state == "done", done.results
    create, resize, start = proxmox.changes
    assert create[1] == "/nodes/pve1/qemu" and create[2]["scsi0"] == f"local-zfs:0,import-from={IMAGE}"
    assert create[2]["ciuser"] == "les" and create[2]["cicustom"] == f"vendor={SNIPPET}" and "sshkeys" not in create[2]
    assert (resize[0], start[1]) == ("PUT", "/nodes/pve1/qemu/200/status/start")
    # The password is not kept anywhere.
    assert b"geheim-wachtwoord" not in (tmp_path / "test.db").read_bytes()


def test_a_script_runs_as_the_new_user_at_the_address_of_the_guest_agent(tmp_path):
    proxmox = Images()
    service, proposal = made(tmp_path, proxmox, script="apt-get update")

    done = approve(service, proposal["id"], LOGIN.model_copy(update={"confirm_name": "web-01"}))

    assert done.state == "done", done.results
    assert service.access.ran == [("10.0.0.7", "les", "apt-get update\n")]
    assert unquote(proxmox.changes[0][2]["sshkeys"]) == "ssh-ed25519 AAAA+sleutel monitor"
    assert done.results[0].output == "klaar"


@pytest.mark.parametrize("username", ["", "root"])
def test_needs_a_username_that_is_not_root(tmp_path, username):
    service, proposal = made(tmp_path, Images())

    with pytest.raises(Refusal, match="gebruikersnaam"):
        approve(service, proposal["id"], Answers(username=username, password="geheim-wachtwoord"))


def test_without_the_snippet_there_are_no_scripts(tmp_path):
    with pytest.raises(Refusal, match="ACTIONS_VM_SNIPPET"):
        made(tmp_path, Images(), settings=replace(SETTINGS, vm_snippet=""), script="apt-get update")


def test_says_which_images_there_are(tmp_path):
    with pytest.raises(Refusal, match="debian-13-generic-amd64.qcow2"):
        made(tmp_path, Images(), beeld="windows")


def test_the_card_of_a_vm_is_recognised():
    assert mac_in({"net0": "virtio=bc:24:11:aa:bb:cc,bridge=vmbr0,tag=5"}) == "BC:24:11:AA:BB:CC"
    assert mac_in({"net0": "name=eth0,hwaddr=BC:24:11:AA:BB:CC,ip=dhcp"}) == "BC:24:11:AA:BB:CC"


def test_a_vm_the_monitor_made_can_be_removed_again(tmp_path):
    class Stopped(Images):
        def __call__(self, request):
            path = request.url.path.removeprefix("/api2/json")
            if path == "/access/permissions":
                return self.answered({"/vms/200": {"VM.Allocate": 1}})
            if request.method == "DELETE":
                self.changes.append((request.method, path, {}))
                return self.answered("UPID:1")
            return super().__call__(request)

    vm = {"type": "qemu", "vmid": 200, "name": "web-01", "node": "pve1", "pool": "ai", "status": "stopped"}
    proxmox = Stopped()
    proxmox.resources = [*proxmox.resources, vm]
    service = service_with(proxmox, tmp_path, settings=SETTINGS)
    service.made.add(200, "web-01", "BC:24:11:AA:BB:CC")
    proposal = asyncio.run(AiActions(service, "test").propose_delete(["web-01"]))["voorstel"]

    done = approve(service, proposal["id"], Answers(confirm_name="web-01"))

    assert done.state == "done", done.results
    assert proxmox.changes == [("DELETE", "/nodes/pve1/qemu/200", {})]


def test_the_steps_can_be_followed_and_are_gone_afterwards(tmp_path):
    service, proposal = made(tmp_path, Images(), script="apt-get install -y nginx")
    steps = []
    told = service._carry_out._tell
    service._carry_out._tell = lambda running, name, step: (steps.append(step), told(running, name, step))

    done = approve(service, proposal["id"], Answers(username="les", password="geheim-wachtwoord", confirm_name="web-01"))

    assert [step for step in steps if step] == ["VM aanmaken", "Starten", "Wachten op het netwerk", "Software installeren"] == done.steps
    assert done.state == "done" and done.busy == {}
