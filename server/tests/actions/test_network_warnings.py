from dataclasses import replace

import httpx

from tests.actions.test_actions import PROXMOX, FakeProxmox, service_with
from tests.actions.test_limits import containers


class Bridged(FakeProxmox):
    def __init__(self, vlan_aware: int) -> None:
        super().__init__()
        self.vlan_aware = vlan_aware

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/nodes/pve1/network"):
            return httpx.Response(200, json={"data": [{"iface": "vmbr0", "bridge_vlan_aware": self.vlan_aware}]})
        return super().__call__(request)


def warnings_for(tmp_path, vlan_aware: int, **values) -> str:
    service = service_with(Bridged(vlan_aware), tmp_path, settings=replace(PROXMOX, vlans=frozenset({10})))
    return " ".join(containers(service, 1, **values)["voorstel"]["warnings"])


def test_warns_about_a_vlan_the_bridge_and_dhcp_may_not_serve(tmp_path):
    text = warnings_for(tmp_path, 0, vlan=10)
    assert "niet op 'VLAN aware'" in text and "DHCP" in text


def test_says_nothing_about_the_network_without_a_vlan(tmp_path):
    text = warnings_for(tmp_path, 0)
    assert "VLAN" not in text and "DHCP" not in text
