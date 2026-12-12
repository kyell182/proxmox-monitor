import asyncio

import pytest
from fastapi.testclient import TestClient

from main import create_app
from shared.settings import Settings, load_settings
from sites.demo_source import DemoSource

tokens: dict[str, str] = {}


@pytest.fixture
def client(tmp_path):
    env = {"SOURCE": "none", "DATA_DIR": str(tmp_path), "ENCRYPTION_KEY_FILE": str(tmp_path / "secret.key")}
    app = create_app(load_settings(env))
    tokens["school"] = app.state.token_store.create("school")
    with TestClient(app) as test_client:
        yield test_client


def a_site(site_id="school"):
    site = asyncio.run(DemoSource().fetch())[0]
    return site.model_copy(update={"id": site_id, "name": "School"}).model_dump(by_alias=True)


def bearer(token=None):
    return {"Authorization": f"Bearer {token or tokens['school']}"}


def test_a_report_without_token_is_refused(client):
    assert client.post("/api/agent/report", json=a_site()).status_code == 401


def test_a_report_with_a_wrong_token_is_refused(client):
    assert client.post("/api/agent/report", json=a_site(), headers=bearer("wrong")).status_code == 401


def test_a_token_cannot_report_for_another_site(client):
    response = client.post("/api/agent/report", json=a_site("janssen"), headers=bearer())
    assert response.status_code == 403


def test_a_reported_site_shows_up_in_the_list(client):
    assert client.post("/api/agent/report", json=a_site(), headers=bearer()).json() == {"wanted": {}}
    asyncio.run(client.app.state.snapshot.refresh())
    sites = client.get("/api/sites").json()
    assert [site["id"] for site in sites] == ["school"]
    assert sites[0]["agentOnline"] is True


def test_history_is_stored_for_the_site_of_the_token(client):
    client.post("/api/agent/report", json=a_site(), headers=bearer())
    point = {"time": 5, "cpu": 0.1, "memory": 0.2, "storage": 0.3, "downloadBitsPerSecond": 1, "uploadBitsPerSecond": 2}
    assert client.put("/api/agent/history/day", json=[point], headers=bearer()).status_code == 204
    body = client.get("/api/sites/school/history?timeframe=day").json()
    assert body["points"][0]["time"] == 5


def test_history_needs_the_token_too(client):
    assert client.put("/api/agent/history/day", json=[]).status_code == 401


def test_an_unknown_timeframe_is_refused(client):
    assert client.put("/api/agent/history/decade", json=[], headers=bearer()).status_code == 422


def test_without_a_database_there_is_no_agent_route():
    app = create_app(Settings(source="demo", refresh_seconds=60, proxmox=None, oidc=None), DemoSource())
    with TestClient(app) as client:
        assert client.post("/api/agent/report", json=a_site()).status_code in (404, 405)
