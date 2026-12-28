from dataclasses import replace

import httpx
import pytest
from fastapi.testclient import TestClient

from actions.rules.planning import Refusal
from auth.dependencies import current_user
from auth.user import SessionUser
from main import create_app
from shared.settings import Settings, load_actions
from sites.demo_source import DemoSource
from tests.actions.test_actions import OIDC, PROXMOX, FakeProxmox
from tests.actions.test_manage import carry_out, guest, propose

SETTINGS = replace(PROXMOX, vlans=frozenset({0, 10, 20}))
RIGHTS = {"VM.Config.Network": 1}
CARD = "name=eth0,bridge=vmbr0,hwaddr=AA:BB:CC:DD:EE:FF,ip=192.168.0.5/24,tag=10"


class Network(FakeProxmox):
    def __init__(self) -> None:
        super().__init__(resources=[
            guest(101, "web"), guest(102, "db"), guest(103, "vast", tags="ai-no-vlan"), guest(104, "proxy", tags="always-on"),
        ])
        self.card = CARD

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path.removeprefix("/api2/json")
        if path == "/access/permissions":
            return httpx.Response(200, json={"data": {request.url.params["path"]: RIGHTS}})
        if request.method == "GET" and path.endswith("/config"):
            return httpx.Response(200, json={"data": {"net0": self.card}})
        if request.method == "GET" and path.endswith("/network"):
            return httpx.Response(200, json={"data": [{"iface": "vmbr0", "type": "bridge"}]})
        return super().__call__(request)


def test_changes_only_the_tag_and_only_after_approval(tmp_path):
    proxmox = Network()
    service, proposal = propose(proxmox, tmp_path, "propose_vlan", ["web"], 20, settings=SETTINGS)
    assert proxmox.changes == [] and proposal.confirm_name == "web"
    assert ("web", "VLAN 10 → VLAN 20") in proposal.changes
    assert carry_out(service, proposal, "web").state == "done"
    [(method, path, data), tagged] = proxmox.changes
    assert (method, path) == ("PUT", "/nodes/pve1/lxc/101/config")
    assert data == {"net0": CARD.replace("tag=10", "tag=20")} and tagged[2] == {"tags": "vlan20"}


def test_taking_a_machine_out_of_its_vlan_drops_the_tag(tmp_path):
    proxmox = Network()
    service, proposal = propose(proxmox, tmp_path, "propose_vlan", ["web"], 0, settings=SETTINGS)
    carry_out(service, proposal, "web")
    assert proxmox.changes[0][2] == {"net0": CARD.replace(",tag=10", "")}


def test_warns_without_showing_addresses(tmp_path):
    _, proposal = propose(Network(), tmp_path, "propose_vlan", ["web"], 20, settings=SETTINGS)
    assert any("vast IP-adres" in text for text in proposal.warnings)
    assert any("VLAN aware" in text for text in proposal.warnings)
    assert "192.168" not in proposal.model_dump_json()


@pytest.mark.parametrize("machines, vlan, reason", [
    (["web"], 99, "niet toegelaten"), (["vast"], 20, "ai-no-vlan"), (["web"], 10, "al zo"), (["web", "proxy"], 20, "apart"),
])
def test_refuses_what_it_may_not_propose(tmp_path, machines, vlan, reason):
    with pytest.raises(Refusal, match=reason):
        propose(Network(), tmp_path, "propose_vlan", machines, vlan, settings=SETTINGS)


def test_is_off_without_allowed_vlans(tmp_path):
    with pytest.raises(Refusal, match="ACTIONS_VLANS"):
        propose(Network(), tmp_path, "propose_vlan", ["web"], 20)


def test_a_tag_or_card_changed_after_proposing_still_counts(tmp_path):
    proxmox = Network()
    service, proposal = propose(proxmox, tmp_path, "propose_vlan", ["web"], 20, settings=SETTINGS)
    proxmox.resources[0]["tags"] = "ai-no-vlan"
    assert carry_out(service, proposal, "web").state == "failed" and proxmox.changes == []
    proxmox.resources[0]["tags"] = ""
    service, proposal = propose(proxmox, tmp_path / "again", "propose_vlan", ["web"], 20, settings=SETTINGS)
    proxmox.card = CARD + ",firewall=1"
    assert carry_out(service, proposal, "web").state == "failed" and proxmox.changes == []


def test_new_containers_stay_within_the_allowed_vlans(tmp_path):
    with pytest.raises(Refusal, match="niet toegelaten"):
        propose(Network(), tmp_path, "propose_containers", "debian-13", 1, "les", 1024, 1, 8, 99, settings=SETTINGS)


def test_reads_the_allowed_vlans_from_the_settings():
    env = {"ACTIONS_TOKEN_ID": "a@pve!b", "ACTIONS_TOKEN_SECRET": "s", "ACTIONS_PROXMOX_URL": "https://pve", "ACTIONS_VLANS": "0, 10,20"}
    assert load_actions(env).vlans == {0, 10, 20}
    with pytest.raises(ValueError):
        load_actions({**env, "ACTIONS_VLANS": "10,beheer"})


def settings_page(tmp_path, actions=PROXMOX) -> TestClient:
    settings = Settings("demo", 60, None, OIDC, data_dir=str(tmp_path), key_file=str(tmp_path / "key"), actions=actions)
    app = create_app(settings, DemoSource())
    app.dependency_overrides[current_user] = lambda: SessionUser(username="beheer", name="Beheer", role="admin")
    return TestClient(app)


def test_an_admin_types_the_allowed_vlans_and_they_are_kept(tmp_path):
    client = settings_page(tmp_path)
    assert client.get("/api/settings/vlans").json() == {"vlans": [], "fromEnvironment": False}
    assert client.put("/api/settings/vlans", json={"vlans": [10, 0, 10]}).json()["vlans"] == [0, 10]
    assert client.app.state.actions.writer.vlans == {0, 10}
    assert settings_page(tmp_path).get("/api/settings/vlans").json()["vlans"] == [0, 10]
    assert client.put("/api/settings/vlans", json={"vlans": [5000]}).status_code == 422


def test_what_env_says_cannot_be_changed_on_the_page(tmp_path):
    client = settings_page(tmp_path, SETTINGS)
    assert client.get("/api/settings/vlans").json() == {"vlans": [0, 10, 20], "fromEnvironment": True}
    assert client.put("/api/settings/vlans", json={"vlans": [30]}).status_code == 409
    assert client.app.state.actions.writer.vlans == {0, 10, 20}


def test_a_viewer_and_a_monitor_without_actions_change_nothing(tmp_path):
    client = settings_page(tmp_path, None)
    assert client.get("/api/settings/vlans").json() is None
    assert client.put("/api/settings/vlans", json={"vlans": [10]}).status_code == 409
    client.app.dependency_overrides[current_user] = lambda: SessionUser(username="v", name="V", role="viewer")
    assert client.put("/api/settings/vlans", json={"vlans": [10]}).status_code == 403
