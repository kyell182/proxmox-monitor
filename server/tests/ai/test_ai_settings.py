import json

import httpx
import pytest
from fastapi.testclient import TestClient

from assistant.chat_client import ChatClient
from main import create_app
from shared.settings import AssistantSettings, Settings
from sites.demo_source import DemoSource

WANTED = {"url": "https://ai.example/v1/chat/completions", "model": "qwen", "key": "sk-geheim"}


class Gateway:
    """Plays the AI server."""

    def __init__(self) -> None:
        self.status, self.requests = 200, []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        answer = json.dumps({"choices": [{"delta": {"content": "ok"}}]})
        return httpx.Response(self.status, text=f"data: {answer}\n\ndata: [DONE]")

    def connect(self, settings: AssistantSettings) -> ChatClient:
        return ChatClient(settings, httpx.MockTransport(self))


def app_with(tmp_path, fixed: AssistantSettings | None = None) -> tuple[TestClient, Gateway]:
    app = create_app(Settings("demo", 60, None, None, data_dir=str(tmp_path), key_file=str(tmp_path / "key"),
                              assistant=fixed), DemoSource())
    gateway = Gateway()
    app.state.assistant.connect = gateway.connect
    return TestClient(app), gateway


def test_a_model_chosen_in_the_browser_answers_without_a_restart(tmp_path):
    client, gateway = app_with(tmp_path)
    with client:
        assert client.get("/api/assistant").status_code == 404
        saved = client.put("/api/settings/ai", json=WANTED).json()
        assert saved == {"url": "https://ai.example/v1", "model": "qwen", "hasKey": True, "fromEnvironment": False}
        assert client.get("/api/assistant").json()["model"] == "qwen"
        client.delete("/api/settings/ai")
        assert client.get("/api/assistant").status_code == 404
    assert gateway.requests[0].headers["Authorization"] == "Bearer sk-geheim"


def test_the_key_is_kept_but_never_given_back_or_sent_elsewhere(tmp_path):
    client, gateway = app_with(tmp_path)
    with client:
        client.put("/api/settings/ai", json=WANTED)
        assert "sk-geheim" not in client.get("/api/settings/ai").text
        assert client.put("/api/settings/ai", json={**WANTED, "model": "other", "key": ""}).status_code == 200
        elsewhere = {**WANTED, "url": "https://evil.example/v1", "key": ""}
        assert client.put("/api/settings/ai", json=elsewhere).status_code == 422
        assert client.post("/api/settings/ai/test", json=elsewhere).status_code == 422
    assert gateway.requests == []
    assert b"sk-geheim" not in (tmp_path / "monitor.db").read_bytes()


def test_tries_what_is_typed_without_saving_it(tmp_path):
    client, gateway = app_with(tmp_path)
    with client:
        assert client.post("/api/settings/ai/test", json=WANTED).status_code == 204
        assert json.loads(gateway.requests[0].content)["tools"]
        gateway.status = 401
        assert client.post("/api/settings/ai/test", json=WANTED).status_code == 422
        assert client.get("/api/settings/ai").json() is None


@pytest.mark.parametrize("url", ["http://ai.example/v1", "ftp://ai", "geen adres"])
def test_refuses_an_address_without_protection(tmp_path, url):
    client, _ = app_with(tmp_path)
    with client:
        assert client.put("/api/settings/ai", json={**WANTED, "url": url}).status_code == 422


def test_the_model_from_the_environment_cannot_be_changed_here(tmp_path):
    client, _ = app_with(tmp_path, AssistantSettings("https://fixed.example/v1", "vast", "sk-vast"))
    with client:
        assert client.get("/api/settings/ai").json()["fromEnvironment"] is True
        assert client.put("/api/settings/ai", json=WANTED).status_code == 409
        assert client.delete("/api/settings/ai").status_code == 409


def test_says_what_is_on_and_how_to_turn_on_the_rest(tmp_path):
    client, _ = app_with(tmp_path)
    with client:
        client.put("/api/settings/ai", json=WANTED)
        features = {feature["title"]: feature for feature in client.get("/api/settings/overview").json()}
    assert features["Assistent"]["isOn"] is True
    assert features["Login"]["isOn"] is False and "OIDC_ISSUER" in features["Login"]["note"]
    assert features["AI-opdrachten"]["isOn"] is False
    assert "sk-geheim" not in json.dumps(features)


def test_a_key_that_cannot_be_read_any_more_is_no_server_error(tmp_path):
    client, _ = app_with(tmp_path)
    with client:
        client.put("/api/settings/ai", json=WANTED)
    # A new key file, as after losing its volume.
    (tmp_path / "key").unlink()
    client, _ = app_with(tmp_path)
    with client:
        assert client.get("/api/assistant").status_code == 404
        assert client.get("/api/settings/overview").status_code == 200
        assert client.post("/api/settings/ai/test", json={**WANTED, "key": ""}).status_code == 422
