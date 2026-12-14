import pytest
from fastapi.testclient import TestClient

from auth.dependencies import current_user
from auth.user import SessionUser
from main import create_app
from shared.settings import load_settings

WANTED = {"name": "School: ICT", "urls": ["https://pve1:8006/"], "tokenId": "monitor@pve!web", "tokenSecret": "top-secret-value"}


@pytest.fixture
def app(tmp_path):
    env = {"SOURCE": "none", "DATA_DIR": str(tmp_path), "ENCRYPTION_KEY_FILE": str(tmp_path / "secret.key")}
    return create_app(load_settings(env))


def add(client, **changes):
    return client.post("/api/settings/connections", json={**WANTED, **changes})


def test_a_new_connection_gets_an_id_and_never_shows_its_secret(app, tmp_path):
    client = TestClient(app)
    created = add(client)
    assert created.status_code == 201 and created.json()["id"] == "school-ict"
    assert created.json()["urls"] == ["https://pve1:8006"]
    assert "top-secret-value" not in client.get("/api/settings/connections").text
    assert b"top-secret-value" not in (tmp_path / "monitor.db").read_bytes()


def test_the_same_name_twice_gets_two_ids(app):
    client = TestClient(app)
    add(client)
    assert add(client).json()["id"] == "school-ict-2"


@pytest.mark.parametrize("changes", [{"urls": ["http://pve1:8006"]}, {"tokenSecret": ""}, {"caPem": "rubbish"}])
def test_an_unsafe_or_incomplete_connection_is_refused(app, changes):
    assert add(TestClient(app), **changes).status_code == 422


def test_the_secret_is_kept_when_editing_but_not_for_another_address(app):
    client = TestClient(app)
    add(client)
    kept = {**WANTED, "tokenSecret": "", "name": "School"}
    assert client.put("/api/settings/connections/school-ict", json=kept).status_code == 200
    moved = {**kept, "urls": ["https://elsewhere:8006"]}
    assert client.put("/api/settings/connections/school-ict", json=moved).status_code == 422


def test_a_connection_can_be_removed(app):
    client = TestClient(app)
    add(client)
    assert client.delete("/api/settings/connections/school-ict").status_code == 204
    assert client.get("/api/settings/connections").json() == []


def test_an_agent_token_is_shown_once_and_can_be_revoked(app):
    client = TestClient(app)
    issued = client.post("/api/settings/agents", json={"siteId": "janssen"}).json()
    listed = client.get("/api/settings/agents")
    assert [agent["siteId"] for agent in listed.json()] == ["janssen"]
    assert issued["token"] not in listed.text
    assert client.delete("/api/settings/agents/janssen").status_code == 204
    report = client.post("/api/agent/flows", json={"node": "n", "flows": []}, headers={"Authorization": f"Bearer {issued['token']}"})
    assert report.status_code == 401


def test_a_connection_can_get_a_token_for_its_traffic_counter_but_only_one(app):
    client = TestClient(app)
    add(client)
    assert client.post("/api/settings/agents", json={"siteId": "school-ict"}).status_code == 201
    assert client.post("/api/settings/agents", json={"siteId": "school-ict"}).status_code == 422


def test_a_viewer_cannot_see_or_change_settings(app):
    app.dependency_overrides[current_user] = lambda: SessionUser(username="v", name="V", role="viewer")
    client = TestClient(app)
    assert client.get("/api/settings/connections").status_code == 403
    assert add(client).status_code == 403
    assert client.post("/api/settings/agents", json={"siteId": "x"}).status_code == 403
