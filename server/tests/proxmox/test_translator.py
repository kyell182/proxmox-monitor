from proxmox.translator import translate
from tests.sample_resources import GIB, RESOURCES

RATES = {"qemu/100": (8000.0, 16000.0)}


def build_site():
    return translate(RESOURCES, RATES, "homelab", "Homelab", "always-on")


def test_nodes_carry_status_and_uptime():
    nodes = {node.name: node for node in build_site().nodes}
    assert nodes["pve1"].is_online and nodes["pve1"].memory == 0.5
    assert nodes["pve1"].uptime_seconds == 3_542_400
    assert not nodes["pve2"].is_online


def test_templates_are_not_guests():
    names = [guest.name for guest in build_site().guests]
    assert "template-debian" not in names
    assert names == ["jellyfin", "proxy", "gezinsbord"]


def test_guest_figures_and_kind():
    guests = {guest.name: guest for guest in build_site().guests}
    assert guests["jellyfin"].kind == "vm" and guests["jellyfin"].memory == 0.5
    assert guests["jellyfin"].download_bits_per_second == 8000.0
    assert guests["gezinsbord"].kind == "container" and guests["gezinsbord"].disk == 0.25


def test_stopped_guest_has_no_figures():
    proxy = next(guest for guest in build_site().guests if guest.name == "proxy")
    assert proxy.status == "stopped" and proxy.cpu == 0 and proxy.memory == 0


def test_tag_marks_always_on():
    guests = {guest.name: guest for guest in build_site().guests}
    assert guests["jellyfin"].always_on and guests["proxy"].always_on
    assert not guests["gezinsbord"].always_on


def test_shared_storage_is_listed_once():
    storages = build_site().storage
    assert [storage.name for storage in storages] == ["local-lvm", "ceph"]
    assert storages[0].used_bytes == 710 * GIB


def test_json_uses_camel_case():
    payload = build_site().model_dump(by_alias=True)
    assert "agentOnline" in payload and "uptimeSeconds" in payload["nodes"][0]


def test_guest_gets_its_network_cards_and_site_its_bridges():
    from proxmox.topology import Topology
    from sites.model import Bridge, Nic

    bridge = Bridge(id="pve1/vmbr0", name="vmbr0", node="pve1", ports=["nic0"])
    guest_id = next(r["id"] for r in RESOURCES if r.get("type") == "lxc")
    topology = Topology(bridges=[bridge], nics={guest_id: [Nic(bridge="vmbr0", vlan=10)]})
    site = translate(RESOURCES, {}, "home", "Home", "always-on", topology)
    assert site.bridges == [bridge]
    assert next(g for g in site.guests if g.id == guest_id).nics[0].vlan == 10


def test_other_tags_are_listed_without_the_always_on_tag():
    resource = {"type": "lxc", "id": "lxc/1", "node": "pve1", "name": "web", "status": "running", "tags": "web;always-on;prod"}
    guest = translate([resource], {}, "home", "Home", "always-on").guests[0]
    assert guest.tags == ["prod", "web"] and guest.always_on


def test_only_a_running_guest_has_an_uptime():
    base = {"type": "lxc", "node": "pve1", "uptime": 120}
    resources = [{**base, "id": "lxc/1", "status": "running"}, {**base, "id": "lxc/2", "status": "stopped"}]
    guests = translate(resources, {}, "home", "Home", "always-on").guests
    assert [guest.uptime_seconds for guest in guests] == [120, 0]


def test_a_blank_tag_is_no_tag():
    resource = {"id": "qemu/1", "type": "qemu", "node": "pve", "status": "stopped", "tags": " "}
    assert translate([resource], {}, "home", "Thuis", "always-on").guests[0].tags == []
