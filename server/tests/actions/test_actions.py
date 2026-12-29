import asyncio
import json
import time

import httpx
from dataclasses import replace

import pytest
from fastapi.responses import RedirectResponse
from fastapi.testclient import TestClient

from actions.ai_tools import AiActions
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.kinds.creating.clone import templates_in
from actions.proposal.answers import Answers
from actions.proposal.service import VALID_SECONDS, ActionService
from actions.proposal.store import ProposalStore
from actions.rules.planning import Refusal
from assistant.toolbox import Toolbox
from auth.user import SessionUser
from main import create_app
from shared.database import Database
from shared.settings import ActionSettings, OidcSettings, Settings, load_settings
from sites.demo_source import DemoSource

PROXMOX = ActionSettings("https://pve:8006", "ai@pve!actions", "secret", "ai", "local-zfs", "local", "vmbr0")
OIDC = OidcSettings("http://idp/", "id", "secret", "monitor-admin", "monitor-viewer", "http://localhost:8000", "x" * 32)
KEY = "k" * 32
OURS = {"X-Requested-By": "proxmox-monitor"}
DEBIAN = "local:vztmpl/debian-13-standard_13.1-2_amd64.tar.zst"
NEWER_FOR_ARM = "local:vztmpl/debian-13-standard_13.9-1_arm64.tar.zst"
RESOURCES = [
    {"type": "qemu", "vmid": 900, "name": "linux-basis", "node": "pve1", "pool": "ai", "template": 1,
     "tags": "ai-template", "maxmem": 1024 * 1024 * 1024},
    {"type": "qemu", "vmid": 901, "name": "geheim", "node": "pve1", "pool": "andere", "template": 1, "tags": "ai-template"},
    {"type": "lxc", "vmid": 101, "name": "Jellyfin", "node": "pve1"},
    {"type": "node", "node": "pve1", "mem": 0, "maxmem": 16 * 1024 ** 3},
]


class FakeProxmox:
    def __init__(self, exit_status: str = "OK", resources: list[dict] | None = None) -> None:
        self.exit_status = exit_status
        self.resources = RESOURCES if resources is None else resources
        self.changes: list[tuple[str, str, dict]] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path.removeprefix("/api2/json")
        if request.method != "GET":
            data = dict(httpx.QueryParams(request.content.decode()))
            self.changes.append((request.method, path, data))
            return httpx.Response(200, json={"data": "UPID:1"})
        answers = {"/cluster/resources": self.resources, "/cluster/nextid": str(200 + len(self.changes)),
                   "/nodes/pve1/storage/local/content": [{"volid": DEBIAN}, {"volid": NEWER_FOR_ARM}], "/nodes/pve1/network": [],
                   "/nodes/pve1/tasks/UPID:1/log": [{"n": 1, "t": "  WARN: enable nesting"}, {"n": 2, "t": "TASK WARNINGS: 1"}]}
        return httpx.Response(200, json={"data": answers.get(path, {"status": "stopped", "exitstatus": self.exit_status})})


def service_with(proxmox: FakeProxmox, tmp_path, clock=time.time, settings: ActionSettings = PROXMOX,
                 announce=None) -> ActionService:
    writer = ProxmoxWriter(settings, httpx.MockTransport(proxmox))
    return ActionService(writer, ProposalStore(Database(tmp_path / "test.db")), clock, announce=announce)


async def proposed(service: ActionService, coroutine_name: str = "propose_containers", **values) -> str:
    arguments = {"aantal": 1, "naam": "web", **values}
    if coroutine_name == "propose_containers":
        arguments.setdefault("besturingssysteem", "debian-13")
    else:
        arguments.setdefault("sjabloon", "linux-basis")
    return (await getattr(AiActions(service, "test"), coroutine_name)(**arguments))["voorstel"]["id"]


def test_only_tagged_templates_inside_the_pool_can_be_copied():
    assert [template.name for template in templates_in(RESOURCES, "ai")] == ["linux-basis"]


def test_proposing_changes_nothing(tmp_path):
    proxmox = FakeProxmox()
    service = service_with(proxmox, tmp_path)
    proposal = service.get(asyncio.run(proposed(service, aantal=2)))
    assert proposal.state == "waiting" and proposal.names == ["web-01", "web-02"] and proxmox.changes == []
    assert ("Schijf", "8 GB op local-zfs") in proposal.changes


@pytest.mark.parametrize("values", [{"aantal": 21}, {"naam": "Web Server"}, {"geheugen_mb": 100000},
                                    {"besturingssysteem": "windows"}, {"naam": "web", "aantal": 0}])
def test_refuses_what_is_outside_the_borders(tmp_path, values):
    with pytest.raises(Refusal):
        asyncio.run(proposed(service_with(FakeProxmox(), tmp_path), **values))


def test_a_new_container_is_made_as_shown_and_unprivileged(tmp_path):
    async def run():
        service = service_with(proxmox, tmp_path, settings=replace(PROXMOX, vlans=frozenset({20})))
        proposal_id = await proposed(service, geheugen_mb=2048, vlan=20)
        with pytest.raises(Refusal, match="wachtwoord"):
            service.approve(proposal_id, "beheer", Answers(password="kort"))
        service.approve(proposal_id, "beheer", Answers(password="heel-geheim"))
        with pytest.raises(Refusal):
            service.approve(proposal_id, "beheer", Answers(password="heel-geheim"))
        await service.finish()
        return service.get(proposal_id)

    proxmox = FakeProxmox()
    done = asyncio.run(run())
    assert done.state == "done" and done.approved_by == "beheer" and "heel-geheim" not in done.model_dump_json()
    created = proxmox.changes[0][2]
    assert created["features"] == "nesting=1"
    assert created["unprivileged"] == "1" and created["pool"] == "ai" and created["memory"] == "2048"
    assert created["net0"] == "name=eth0,bridge=vmbr0,ip=dhcp,tag=20" and created["password"] == "heel-geheim"


def test_a_task_with_warnings_did_succeed(tmp_path):
    async def run():
        service = service_with(proxmox, tmp_path)
        proposal_id = await proposed(service)
        service.approve(proposal_id, "beheer", Answers(password="heel-geheim"))
        await service.finish()
        return service.get(proposal_id)

    proxmox = FakeProxmox("WARNINGS: 1")
    done = asyncio.run(run())
    assert done.state == "done" and done.results[0].message == "WARN: enable nesting WARN: enable nesting"
    assert proxmox.changes[-1][1].endswith("/status/start")


def test_leaves_out_templates_for_another_processor(tmp_path):
    offered = asyncio.run(AiActions(service_with(FakeProxmox(), tmp_path), "test").templates())
    assert offered["besturingssystemen"] == [DEBIAN.rsplit("/", 1)[-1]]


def test_copies_of_a_template_need_no_password(tmp_path):
    async def run():
        service = service_with(proxmox, tmp_path)
        service.approve(await proposed(service, "propose_copies", geheugen_mb=2048), "beheer")
        await service.finish()

    proxmox = FakeProxmox()
    asyncio.run(run())
    assert [path for _, path, _ in proxmox.changes] == [
        "/nodes/pve1/qemu/900/clone", "/nodes/pve1/qemu/200/config", "/nodes/pve1/qemu/200/status/start"]


def test_an_old_proposal_cannot_be_approved(tmp_path):
    clock = [1000.0]
    service = service_with(FakeProxmox(), tmp_path, lambda: clock[0])
    proposal_id = asyncio.run(proposed(service))
    clock[0] += VALID_SECONDS + 1
    assert service.get(proposal_id).state == "expired"
    with pytest.raises(Refusal):
        service.approve(proposal_id, "beheer", Answers(password="heel-geheim"))


def test_the_assistant_is_told_what_became_of_the_proposals(tmp_path):
    async def run():
        service = service_with(FakeProxmox(), tmp_path)
        toolbox = Toolbox(None, AiActions(service, "assistent"))
        assert toolbox.context() == ""
        proposal_id = await proposed(service)
        waiting = toolbox.context()
        service.approve(proposal_id, "beheer", Answers(password="heel-geheim"))
        await service.finish()
        return waiting, toolbox.context()

    waiting, done = asyncio.run(run())
    assert "web-01 (nieuwe container): wacht op goedkeuring" in waiting
    assert "web-01 (nieuwe container): goedgekeurd en uitgevoerd" in done and "heel-geheim" not in done


def test_the_assistant_can_propose_and_has_no_way_to_approve(tmp_path):
    proxmox = FakeProxmox()
    toolbox = Toolbox(None, AiActions(service_with(proxmox, tmp_path), "assistent"))
    names = [tool["function"]["name"] for tool in toolbox.definitions]
    answer = asyncio.run(toolbox.run("stel_containers_voor", '{"besturingssysteem": "debian", "aantal": 1, "naam": "web"}'))
    assert json.loads(answer)["voorstel"]["state"] == "waiting" and proxmox.changes == []
    assert not any("keur" in name or "approve" in name for name in names)
    assert asyncio.run(toolbox.run("stel_containers_voor", '{"onzin": 1}')).startswith("Ongeldige argumenten")


class Login:
    async def start(self, request):
        return RedirectResponse("http://idp/authorize")

    async def finish(self, request):
        return SessionUser(username="beheer", name="Beheer", role="admin")


def app_client(proxmox: FakeProxmox, oidc: OidcSettings | None = OIDC) -> TestClient:
    settings = Settings("demo", 60, None, oidc, data_dir="data", read_key=KEY, actions=PROXMOX)
    app = create_app(settings, DemoSource(), Login())
    if oidc:
        app.state.actions.writer._http = ProxmoxWriter(PROXMOX, httpx.MockTransport(proxmox))._http
    return TestClient(app, follow_redirects=False)


def ask_mcp(client: TestClient, method: str, params: dict) -> dict:
    headers = {"Authorization": f"Bearer {KEY}", "Accept": "application/json, text/event-stream"}
    body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    return client.post("/mcp", json=body, headers=headers).json()["result"]


def propose_over_mcp(client: TestClient) -> str:
    arguments = {"sjabloon": "linux-basis", "aantal": 1, "naam": "web"}
    result = ask_mcp(client, "tools/call", {"name": "stel_kopieen_voor", "arguments": arguments})
    return json.loads(result["content"][0]["text"])["voorstel"]["id"]


def test_mcp_can_propose_but_has_no_tool_to_approve():
    proxmox = FakeProxmox()
    with app_client(proxmox) as client:
        names = [tool["name"] for tool in ask_mcp(client, "tools/list", {})["tools"]]
        propose_over_mcp(client)
    assert names[8:] == ["sjablonen", "stel_kopieen_voor", "stel_containers_voor", "stel_vms_voor", "voorstel_status",
                         "beheerbare_machines", "stel_aan_uit_voor", "stel_wijziging_voor", "stel_verwijderen_voor",
                         "stel_tags_voor", "stel_vlan_voor", "stel_momentopname_voor", "stel_backup_voor",
                         "momentopnames", "stel_schijf_voor", "stel_terugzetten_voor", "stel_script_voor",
                         "meldregels", "stel_meldregel_voor", "stel_grenzen_voor"]
    assert proxmox.changes == []


def test_only_the_button_of_a_logged_in_administrator_approves():
    proxmox = FakeProxmox()
    with app_client(proxmox) as client:
        url = f"/api/proposals/{propose_over_mcp(client)}/approve"
        assert client.post(url, json={}, headers={**OURS, "Authorization": f"Bearer {KEY}"}).status_code == 401
        client.get("/auth/callback")
        assert client.post(url, json={}).status_code == 403
        assert proxmox.changes == []
        assert client.post(url, json={}, headers=OURS).json()["approvedBy"] == "beheer"
        assert client.post(url, json={}, headers=OURS).status_code == 409


def test_without_login_nothing_can_be_proposed():
    with app_client(FakeProxmox(), oidc=None) as client:
        assert client.get("/api/proposals").status_code == 404
        assert len(ask_mcp(client, "tools/list", {})["tools"]) == 8


def test_reads_the_settings():
    assert load_settings({}).actions is None
    env = {"ACTIONS_TOKEN_ID": "a@pve!b", "ACTIONS_TOKEN_SECRET": "s", "PROXMOX_URL": "https://pve:8006/,https://two"}
    actions = load_settings(env).actions
    assert (actions.url, actions.pool, actions.storage) == ("https://pve:8006", "ai", "local-lvm")


def test_a_program_proposes_with_the_key_and_cannot_approve():
    with app_client(FakeProxmox()) as client:
        bearer = {"Authorization": f"Bearer {KEY}"}
        wish = {"osTemplate": "debian-13", "count": 1, "name": "web"}
        assert client.post("/api/propose/containers", json=wish).status_code == 401
        made = client.post("/api/propose/containers", json=wish, headers=bearer)
        assert made.status_code == 201
        proposal_id = made.json()["voorstel"]["id"]
        assert client.get(f"/api/propose/status/{proposal_id}", headers=bearer).json()["state"] == "waiting"
        assert client.post(f"/api/proposals/{proposal_id}/approve", json={}, headers={**bearer, **OURS}).status_code == 401
        assert client.post("/api/propose/containers", json={**wish, "count": 500}, headers=bearer).status_code == 422
