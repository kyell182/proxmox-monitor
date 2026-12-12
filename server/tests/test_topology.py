import asyncio

from proxmox.topology import TopologyReader, parse_nic, parse_nics

RESOURCES = [
    {"type": "node", "node": "pve1", "status": "online"},
    {"type": "lxc", "id": "lxc/101", "node": "pve1", "vmid": 101},
    {"type": "qemu", "id": "qemu/200", "node": "pve1", "vmid": 200},
    {"type": "qemu", "id": "qemu/9000", "node": "pve1", "vmid": 9000, "template": 1},
]


class FakeClient:
    def __init__(self) -> None:
        self.calls = 0

    async def node_network(self, node: str) -> list[dict]:
        self.calls += 1
        return [
            {"iface": "vmbr0", "type": "bridge", "bridge_ports": "nic0", "cidr": "192.168.0.2/24"},
            {"iface": "nic0", "type": "eth"},
        ]

    async def guest_config(self, node: str, kind: str, vmid: int) -> dict:
        if kind == "lxc":
            return {"net0": "name=eth0,bridge=vmbr0,ip=192.168.0.10/24,type=veth"}
        return {"net0": "virtio=AA:BB:CC:DD:EE:FF,bridge=vmbr1,tag=20", "net1": "e1000=11:22,bridge=vmbr0"}

    async def container_interfaces(self, node: str, vmid: int) -> list[dict]:
        return [{"name": "lo", "inet": "127.0.0.1/8"}, {"name": "eth0", "inet": "192.168.0.57/24"}]


class Clock:
    now = 0.0

    def __call__(self) -> float:
        return self.now


def test_container_card_has_a_bridge_and_no_vlan():
    assert parse_nic("name=eth0,bridge=vmbr0,type=veth").vlan is None


def test_vm_card_reads_the_vlan_tag():
    nic = parse_nic("virtio=AA:BB,bridge=vmbr1,tag=20,firewall=1")
    assert (nic.bridge, nic.vlan) == ("vmbr1", 20)


def test_a_trunk_card_reads_the_vlans_it_lets_through():
    assert parse_nic("virtio=AA:BB,bridge=vmbr0,trunks=10;20;30").trunks == "10;20;30"
    assert parse_nic("virtio=AA:BB,bridge=vmbr0,tag=20").trunks is None


def test_a_card_without_bridge_is_skipped():
    assert parse_nics({"net0": "virtio=AA:BB", "memory": "512", "net1": "e1000=1,bridge=vmbr0"}) == [parse_nic("x=1,bridge=vmbr0")]


def test_reader_lists_bridges_and_cards_but_not_templates():
    topology = asyncio.run(TopologyReader(FakeClient()).read(RESOURCES))
    assert [bridge.id for bridge in topology.bridges] == ["pve1/vmbr0"]
    assert topology.bridges[0].ports == ["nic0"]
    assert set(topology.nics) == {"lxc/101", "qemu/200"}
    assert [nic.bridge for nic in topology.nics["qemu/200"]] == ["vmbr1", "vmbr0"]


def test_reader_caches_until_the_time_is_up():
    client, clock = FakeClient(), Clock()
    reader = TopologyReader(client, clock)

    async def run() -> None:
        await reader.read(RESOURCES)
        clock.now = 100
        await reader.read(RESOURCES)
        clock.now = 400
        await reader.read(RESOURCES)

    asyncio.run(run())
    assert client.calls == 2


def test_a_failing_guest_does_not_break_the_rest():
    class Broken(FakeClient):
        async def guest_config(self, node, kind, vmid):
            raise RuntimeError("no rights")

    topology = asyncio.run(TopologyReader(Broken()).read(RESOURCES))
    assert topology.nics["lxc/101"] == []
    assert len(topology.bridges) == 1


def test_card_reads_a_fixed_address():
    assert parse_nic("name=eth0,bridge=vmbr0,ip=192.168.0.10/24").ip == "192.168.0.10"


def test_dhcp_card_takes_the_address_the_container_has():
    card = "name=eth0,bridge=vmbr0,ip=dhcp"
    assert parse_nic(card).ip is None
    assert parse_nic(card, {"eth0": "192.168.0.57"}).ip == "192.168.0.57"


def test_reader_asks_a_running_container_for_its_address():
    class Dhcp(FakeClient):
        async def guest_config(self, node, kind, vmid):
            return {"net0": "name=eth0,bridge=vmbr0,ip=dhcp"}

    running = [{"type": "lxc", "id": "lxc/101", "node": "pve1", "vmid": 101, "status": "running"}]
    topology = asyncio.run(TopologyReader(Dhcp()).read(running))
    assert topology.nics["lxc/101"][0].ip == "192.168.0.57"
