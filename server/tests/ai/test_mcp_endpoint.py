import json

from fastapi.testclient import TestClient

from main import create_app
from shared.settings import Settings
from sites.demo_source import DemoSource

KEY = "k" * 32
HEADERS = {"Authorization": f"Bearer {KEY}", "Accept": "application/json, text/event-stream"}


def client_with(read_key: str | None) -> TestClient:
    settings = Settings(source="demo", refresh_seconds=60, proxmox=None, oidc=None, read_key=read_key)
    return TestClient(create_app(settings, DemoSource()))


def ask(client: TestClient, method: str, params: dict, headers: dict = HEADERS):
    return client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, headers=headers)


def test_offers_only_tools_that_read():
    with client_with(KEY) as client:
        tools = ask(client, "tools/list", {}).json()["result"]["tools"]
    assert [tool["name"] for tool in tools] == ["locaties", "problemen", "gasten", "hardware", "klok",
                                             "verloop", "ranglijst", "verkeer_tussen_machines"]


def test_answers_from_the_snapshot():
    with client_with(KEY) as client:
        result = ask(client, "tools/call", {"name": "locaties", "arguments": {}}).json()["result"]
    assert not result["isError"] and json.loads(result["content"][0]["text"])["location"] == "Demo"


def test_an_unknown_site_is_explained():
    with client_with(KEY) as client:
        result = ask(client, "tools/call", {"name": "problemen", "arguments": {"locatie": "maan"}}).json()["result"]
    assert result["isError"] and "Bekende locaties: Demo" in result["content"][0]["text"]


def test_needs_the_read_key():
    with client_with(KEY) as client:
        for authorization in ("", "Bearer " + "x" * 32):
            assert ask(client, "tools/list", {}, {**HEADERS, "Authorization": authorization}).status_code == 401


def test_does_not_exist_without_a_read_key():
    with client_with(None) as client:
        assert ask(client, "tools/list", {}).status_code in (404, 405)
