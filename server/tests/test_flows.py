import asyncio

from fastapi.testclient import TestClient

from main import create_app
from reports.flow_store import FRESH_SECONDS, FlowStore
from reports.tokens import format_line, new_token
from shared.settings import load_settings
from sites.combined_source import CombinedSource
from sites.demo_source import DemoSource
from sites.model import Flow


class Clock:
    now = 100.0

    def __call__(self) -> float:
        return self.now


def flow(bits: float) -> Flow:
    return Flow(source="lxc/1", target="lxc/2", bits_per_second=bits)


def test_flows_are_kept_per_site_and_expire():
    clock = Clock()
    store = FlowStore(clock)
    store.receive("home", "pve1", [flow(8)])
    assert store.flows("home") == [flow(8)]
    assert store.flows("school") == []
    clock.now += FRESH_SECONDS + 1
    assert store.flows("home") == []


def test_traffic_seen_by_two_nodes_is_not_counted_twice():
    store = FlowStore(Clock())
    store.receive("home", "pve1", [flow(800)])
    store.receive("home", "pve2", [flow(900)])
    assert store.flows("home") == [flow(900)]


def test_a_site_read_twice_is_listed_once():
    sites = asyncio.run(CombinedSource([DemoSource(), DemoSource()]).fetch())
    assert [site.id for site in sites] == ["demo"]


def test_reported_flows_show_up_on_the_own_site(tmp_path):
    token = new_token()
    tokens = tmp_path / "tokens.txt"
    tokens.write_text(format_line("demo", token) + "\n")
    app = create_app(load_settings({"AGENT_TOKENS_FILE": str(tokens)}))
    body = {"node": "pve1", "flows": [{"source": "lxc/1", "target": "lxc/2", "bitsPerSecond": 16}]}
    with TestClient(app) as client:
        assert client.post("/api/agent/flows", json=body).status_code == 401
        assert client.post("/api/agent/flows", json=body, headers={"Authorization": f"Bearer {token}"}).status_code == 204
        asyncio.run(app.state.snapshot.refresh())
        site = client.get("/api/sites").json()[0]
    assert site["flows"] == body["flows"]
