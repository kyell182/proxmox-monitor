import asyncio

from fastapi.testclient import TestClient

from main import create_app
from proxmox.rrd_history import ProxmoxHistory, merge
from shared.settings import load_settings
from sites.demo_source import DemoSource

GIB = 1024**3


class FakeClient:
    def __init__(self):
        self.calls: list[str] = []

    async def cluster_resources(self):
        return [
            {"type": "node", "node": "a", "status": "online"},
            {"type": "node", "node": "b", "status": "online"},
            {"type": "node", "node": "c", "status": "offline"},
            {"type": "storage", "node": "a", "storage": "local-lvm", "status": "available"},
            {"type": "storage", "node": "a", "storage": "ceph", "shared": 1, "status": "available"},
            {"type": "storage", "node": "b", "storage": "ceph", "shared": 1, "status": "available"},
        ]

    async def rrd_data(self, path: str, timeframe: str):
        self.calls.append(path)
        if "storage" in path:
            return [{"time": 60, "used": 1 * GIB, "total": 4 * GIB}]
        return [{"time": 60, "cpu": 0.2, "memused": 2 * GIB, "memtotal": 4 * GIB, "netin": 1000, "netout": 500}]


def test_merge_joins_nodes_and_storages_per_moment():
    nodes = [
        [{"time": 60, "cpu": 0.2, "memused": 2, "memtotal": 4, "netin": 100, "netout": 10}],
        [{"time": 60, "cpu": 0.4, "memused": 2, "memtotal": 4, "netin": 300, "netout": 30}],
    ]
    storages = [[{"time": 60, "used": 1, "total": 4}], [{"time": 60, "used": 3, "total": 4}]]
    (point,) = merge(nodes, storages)
    assert round(point.cpu, 2) == 0.3 and point.memory == 0.5 and point.storage == 0.5
    assert point.download_bits_per_second == 400 * 8 and point.upload_bits_per_second == 40 * 8


def test_merge_skips_moments_without_figures_and_handles_nothing():
    assert merge([], []) == []
    rows = [[{"time": 60, "cpu": None, "memtotal": None}, {"time": 120, "cpu": 0.1, "memused": 1, "memtotal": 2}]]
    assert [point.time for point in merge(rows, [])] == [120]


def test_history_reads_online_nodes_and_a_shared_storage_once():
    client = FakeClient()
    points = asyncio.run(ProxmoxHistory(client, "homelab").history("homelab", "day"))
    assert sorted(client.calls) == ["/nodes/a", "/nodes/a/storage/ceph", "/nodes/a/storage/local-lvm", "/nodes/b"]
    assert points[0].memory == 0.5 and points[0].storage == 0.25


def test_history_is_cached_for_a_short_while():
    clock, client = [0.0], FakeClient()
    history = ProxmoxHistory(client, "homelab", lambda: clock[0])
    asyncio.run(history.history("homelab", "day"))
    first_round = len(client.calls)
    asyncio.run(history.history("homelab", "day"))
    assert len(client.calls) == first_round
    clock[0] = 31
    asyncio.run(history.history("homelab", "day"))
    assert len(client.calls) == 2 * first_round


def test_history_does_not_know_another_site():
    assert asyncio.run(ProxmoxHistory(FakeClient(), "homelab").history("elders", "day")) is None


def test_route_returns_the_timeframe_and_refuses_unknown_ones():
    with TestClient(create_app(load_settings({}), DemoSource())) as client:
        body = client.get("/api/sites/demo/history?timeframe=week").json()
        assert body == {"siteId": "demo", "timeframe": "week", "points": []}
        assert client.get("/api/sites/elders/history").status_code == 404
        assert client.get("/api/sites/demo/history?timeframe=eeuw").status_code == 422


def test_a_program_reads_the_graphs_with_the_read_key_only():
    env = {"OIDC_ISSUER": "https://auth.example/o/x/", "OIDC_CLIENT_ID": "id", "OIDC_CLIENT_SECRET": "secret",
           "SESSION_SECRET": "s" * 32, "PUBLIC_URL": "https://monitor.example", "READ_KEY": "k" * 40}
    with TestClient(create_app(load_settings(env), DemoSource())) as client:
        for path in ("/api/sites/demo/history", "/api/sites/demo/history/lines?subject=lxc/100"):
            assert client.get(path).status_code == 401
            assert client.get(path, headers={"Authorization": f"Bearer {'k' * 40}"}).status_code == 200
