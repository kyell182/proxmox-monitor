import json

import httpx
import pytest
from fastapi.testclient import TestClient

from assistant.chat_client import ChatClient
from assistant.limiter import HourlyLimit
from assistant.provider import AssistantProvider
from main import create_app
from shared.settings import AssistantSettings, Settings, load_settings
from sites.demo_source import DemoSource

AI = AssistantSettings("https://ai.example/v1", "qwen", "secret")
QUESTION = {"messages": [{"role": "user", "content": "Is er iets mis?"}]}


def stream_of(*deltas: dict) -> httpx.Response:
    lines = [f"data: {json.dumps({'choices': [{'delta': delta}]})}" for delta in deltas]
    return httpx.Response(200, text="\n\n".join([*lines, "data: [DONE]"]))


def wants(name: str, arguments: str) -> httpx.Response:
    first = {"index": 0, "id": "call-1", "function": {"name": name, "arguments": arguments[:3]}}
    rest = {"index": 0, "function": {"arguments": arguments[3:]}}
    return stream_of({"tool_calls": [first]}, {"tool_calls": [rest]})


def client_with(replies: list, seen: list) -> TestClient:
    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content or b"null"))
        return replies.pop(0)

    app = create_app(Settings("demo", 60, None, None, assistant=AI), DemoSource())
    client = ChatClient(AI, httpx.MockTransport(handle))
    app.state.assistant = AssistantProvider(AI, None, lambda _: client)
    return TestClient(app)


def events_of(response) -> list[dict]:
    return [json.loads(line) for line in response.text.splitlines()]


def test_looks_up_what_the_model_asks_and_streams_the_answer():
    seen: list = []
    replies = [wants("locaties", '{"x": 1}'), stream_of({"content": "Alles "}, {"content": "goed."})]
    with client_with(replies, seen) as client:
        events = events_of(client.post("/api/assistant", json=QUESTION))
    assert events == [{"type": "tool", "name": "locaties"}, {"type": "text", "text": "Alles "}, {"type": "text", "text": "goed."}]
    result = seen[1]["messages"][-1]
    assert result["tool_call_id"] == "call-1" and json.loads(result["content"])[0]["location"] == "Demo"


def test_runs_a_tool_call_the_model_wrote_in_its_thinking():
    seen: list = []
    written = "Even kijken.<tool_call> <function=gasten> <parameter=status> stopped </parameter> </function> </tool_call>"
    replies = [stream_of({"reasoning_content": written}), stream_of({"content": "Niets staat uit."})]
    with client_with(replies, seen) as client:
        events = events_of(client.post("/api/assistant", json=QUESTION))
    assert events[0] == {"type": "tool", "name": "gasten"} and events[-1]["text"] == "Niets staat uit."
    assert seen[1]["messages"][-2]["tool_calls"][0]["function"]["arguments"] == '{"status": "stopped"}'


@pytest.mark.parametrize("reply", [stream_of({"content": "\n"}), httpx.Response(200, text='data: {"error": {}}')])
def test_an_empty_or_broken_off_reply_is_said_out_loud(reply):
    with client_with([reply], []) as client:
        events = events_of(client.post("/api/assistant", json=QUESTION))
    assert events[-1]["type"] == "error"


def test_says_why_the_ai_server_broke_off(caplog):
    broken = httpx.Response(200, text='data: {"error": {"message": "context length exceeded"}}')
    with client_with([broken], []) as client:
        events = events_of(client.post("/api/assistant", json=QUESTION))
    assert "context length exceeded" in events[-1]["message"]
    assert "context length exceeded" in caplog.text


def test_keeps_addresses_and_serial_numbers_from_the_model():
    seen: list = []
    with client_with([wants("gasten", "{}"), stream_of({"content": "ok"})], seen) as client:
        client.post("/api/assistant", json=QUESTION)
    assert '"ip"' not in seen[1]["messages"][-1]["content"]


def test_a_refusal_of_the_model_is_explained():
    with client_with([httpx.Response(401)], []) as client:
        events = events_of(client.post("/api/assistant", json=QUESTION))
    assert events[0]["type"] == "error" and "401" in events[0]["message"]


def test_a_login_page_instead_of_the_api_is_explained():
    with client_with([httpx.Response(302, headers={"location": "https://login.example/"})], []) as client:
        events = events_of(client.post("/api/assistant", json=QUESTION))
    assert "aanmeldpagina" in events[0]["message"]


def model_list(*names: str) -> httpx.Response:
    return httpx.Response(200, json={"data": [{"id": name} for name in names]})


def test_offers_the_chat_models_of_the_key_with_the_configured_one_first():
    with client_with([model_list("big", "text-embed", "qwen")], []) as client:
        offered = client.get("/api/assistant").json()
        assert (offered["model"], offered["models"]) == ("qwen", ["qwen", "big"])


def test_asks_the_chosen_model_and_refuses_an_unknown_one():
    seen: list = []
    with client_with([model_list("big"), stream_of({"content": "ok"})], seen) as client:
        client.post("/api/assistant", json={**QUESTION, "model": "big"})
    assert seen[-1]["model"] == "big"
    with client_with([model_list("big")], seen) as client:
        assert client.post("/api/assistant", json={**QUESTION, "model": "other"}).status_code == 422


def test_does_not_exist_without_an_ai_address():
    with TestClient(create_app(Settings("demo", 60, None, None), DemoSource())) as client:
        assert client.get("/api/assistant").status_code == 404


def test_reads_the_settings():
    assert load_settings({}).assistant is None
    env = {"AI_URL": "http://10.0.0.5:4000/v1/", "AI_MODEL": "m"}
    assert load_settings(env).assistant.url == "http://10.0.0.5:4000/v1"
    full = {"AI_URL": "https://ai.example/v1/chat/completions", "AI_MODEL": "m"}
    assert load_settings(full).assistant.url == "https://ai.example/v1"


@pytest.mark.parametrize("env", [{"AI_URL": "http://ai.example/v1", "AI_MODEL": "m"}, {"AI_URL": "https://ai.example/v1"}])
def test_refuses_plain_http_across_the_internet_and_a_missing_model(env):
    with pytest.raises(ValueError):
        load_settings(env)


def test_the_hourly_limit_frees_up_again():
    clock = [0.0]
    limit = HourlyLimit(1, lambda: clock[0])
    assert limit.take() and not limit.take()
    clock[0] = 3600
    assert limit.take()
