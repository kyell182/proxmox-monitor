import asyncio

from fastapi.testclient import TestClient

from main import create_app
from proxmox.rrd_lines import ProxmoxLines, known_paths
from proxmox.translator import translate
from shared.settings import load_settings
from sites.demo_source import DemoSource

RESOURCES = [
    {"type": "node", "node": "a", "status": "online", "maxcpu": 8, "maxmem": 16},
    {"type": "lxc", "node": "a", "id": "lxc/100", "status": "running", "maxcpu": 2, "maxmem": 4, "maxdisk": 32},
    {"type": "storage", "node": "a", "storage": "local", "status": "available"},
    {"type": "storage", "node": "a", "storage": "ceph", "shared": 1, "status": "available"},
]


class FakeClient:
    def __init__(self):
        self.calls: list[str] = []

    async def cluster_resources(self):
        return RESOURCES

    async def rrd_data(self, path: str, timeframe: str):
        self.calls.append(path)
        if "storage" in path:
            return [{"time": 60, "used": 1, "total": 4}]
        if "lxc" in path:
            return [{"time": 60, "cpu": 0.1, "mem": 1, "maxmem": 4, "netin": 10}]
        return [{"time": 60, "cpu": 0.2, "memused": 8, "memtotal": 16, "netin": 100, "netout": 50}]


def read(subjects, client=None):
    return asyncio.run(ProxmoxLines(client or FakeClient(), "homelab").lines("homelab", "day", subjects))


def test_each_kind_of_subject_has_its_own_figures():
    lines = read(["node/a", "lxc/100", "storage/a/local"])
    assert lines["node/a"][0].memory == 0.5 and lines["node/a"][0].download_bits_per_second == 800
    assert lines["lxc/100"][0].memory == 0.25 and lines["lxc/100"][0].upload_bits_per_second is None
    assert lines["storage/a/local"][0].storage == 0.25


def test_only_known_subjects_are_asked_of_proxmox():
    client = FakeClient()
    assert read(["node/../access", "lxc/999", "storage/ceph"], client).keys() == {"storage/ceph"}
    assert client.calls == ["/nodes/a/storage/ceph"]
    assert known_paths(RESOURCES)["lxc/100"] == "/nodes/a/lxc/100"


def test_the_site_carries_what_was_given_out():
    site = translate(RESOURCES, {}, "homelab", "Thuis", "always-on")
    assert (site.nodes[0].threads, site.nodes[0].memory_bytes) == (8, 16)
    assert (site.guests[0].cores, site.guests[0].memory_bytes, site.guests[0].disk_bytes) == (2, 4, 32)


def test_route_refuses_too_many_lines_and_unknown_sites():
    with TestClient(create_app(load_settings({}), DemoSource())) as client:
        assert client.get("/api/sites/demo/history/lines?subject=node/pve1").json()["lines"] == {}
        assert client.get("/api/sites/elders/history/lines?subject=node/pve1").status_code == 404
        many = "&".join(f"subject=lxc/{number}" for number in range(7))
        assert client.get(f"/api/sites/demo/history/lines?{many}").status_code == 422
