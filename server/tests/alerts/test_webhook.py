import asyncio
import json
from dataclasses import replace

import httpx
import pytest
from fastapi.testclient import TestClient

from actions.ai_tools import AiActions
from alerts.model import AlertRuleInput
from alerts.planning.tracked_store import TrackedStore
from alerts.rule_store import RuleStore
from alerts.watcher import AlertWatcher
from attention.rules import with_attention
from attention.thresholds import Thresholds
from main import create_app
from shared.database import Database
from shared.secret_cipher import SecretCipher
from shared.settings import load_settings
from tests.actions.test_actions import PROXMOX, FakeProxmox, service_with
from tests.attention.test_attention import guest, site
from webhook.alert_channel import WebhookChannel
from webhook.model import WebhookInput
from webhook.proposal_notice import ProposalNotice
from webhook.sender import WebhookSender
from webhook.store import WebhookRejected, WebhookStore

SECRET = "een-lang-geheim-123"
URL = "https://n8n.example/webhook/monitor"


class Receiver:
    """Plays n8n."""

    def __init__(self) -> None:
        self.status, self.requests = 200, []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return httpx.Response(self.status)

    def messages(self) -> list[dict]:
        return [json.loads(request.content) for request in self.requests]


def stored(tmp_path, **fields) -> tuple[WebhookStore, Receiver, WebhookSender]:
    store = WebhookStore(Database(tmp_path / "monitor.db"), SecretCipher("k" * 40))
    store.save(WebhookInput(**{"url": URL, "secret": SECRET, **fields}))
    receiver = Receiver()
    return store, receiver, WebhookSender(store, httpx.MockTransport(receiver), link="https://monitor.example")


def test_a_rule_tells_the_webhook_once_and_again_after_a_failure(tmp_path):
    store, receiver, sender = stored(tmp_path)
    database = Database(tmp_path / "monitor.db")
    rules = RuleStore(database)
    for starter in rules.all():
        rules.delete(starter.id)
    rules.add(AlertRuleInput(name="Alles", reasons=["always_on_stopped"], delay_minutes=0, use_webhook=True))
    now = [0.0]
    watcher = AlertWatcher(rules, TrackedStore(database), [WebhookChannel(store, sender)], lambda: now[0])
    down = with_attention(site(guests=[guest(status="stopped", always_on=True)]), Thresholds())

    # Fails, waits a minute, succeeds, and then stays quiet.
    for moment, status in ((0, 500), (30, 200), (90, 200), (120, 200)):
        now[0], receiver.status = moment, status
        asyncio.run(watcher.check([down]))

    assert len(receiver.requests) == 2
    message = receiver.messages()[-1]
    assert (message["event"], message["rule"], message["new"][0]["location"]) == ("problems", "Alles", "Thuis")
    assert "proxy staat uit" in message["text"]
    assert receiver.requests[-1].headers["X-Monitor-Secret"] == SECRET


def propose(tmp_path, **webhook) -> list[dict]:
    store, receiver, sender = stored(tmp_path, **webhook)
    notice = ProposalNotice(store, sender)

    async def run():
        service = service_with(FakeProxmox(), tmp_path, settings=replace(PROXMOX, scripts=True), announce=notice)
        await AiActions(service, "API").propose_containers("debian-13", 1, "web", script="echo geheim", uitleg="zegt iets")
        await notice.finish()

    asyncio.run(run())
    return receiver.messages()


def test_a_waiting_proposal_is_told_without_its_script(tmp_path):
    [message] = propose(tmp_path)
    assert message["event"] == "proposal_waiting"
    assert message["proposal"]["hasScript"] and "echo geheim" not in json.dumps(message)


def test_proposals_are_not_told_when_that_is_off(tmp_path):
    assert propose(tmp_path, tells_proposals=False) == []


@pytest.mark.parametrize("url", ["http://n8n.example/hook", "ftp://10.0.0.5/hook", "geen adres"])
def test_refuses_an_unsafe_address(url):
    with pytest.raises(ValueError):
        WebhookInput(url=url, secret=SECRET)


@pytest.mark.parametrize("url", ["http://192.168.0.20:5678/webhook/x", "http://n8n:5678/webhook/x", URL])
def test_allows_https_and_plain_http_inside_the_own_network(url):
    assert WebhookInput(url=url, secret=SECRET).url == url


def test_the_kept_secret_does_not_go_to_another_address(tmp_path):
    store, _, _ = stored(tmp_path)
    store.save(WebhookInput(url=URL + "-anders"))
    assert store.secret() == SECRET
    with pytest.raises(WebhookRejected):
        store.save(WebhookInput(url="https://elders.example/hook"))


def test_the_settings_page_never_gets_the_secret(tmp_path):
    env = {"SOURCE": "demo", "DATA_DIR": str(tmp_path), "ENCRYPTION_KEY_FILE": str(tmp_path / "secret.key")}
    client = TestClient(create_app(load_settings(env)))
    assert client.get("/api/settings/webhook").json() is None
    saved = client.put("/api/settings/webhook", json={"url": URL, "secret": SECRET}).json()
    assert saved == {"url": URL, "tellsProposals": True, "lastError": None}
    assert SECRET.encode() not in (tmp_path / "monitor.db").read_bytes()
    assert client.delete("/api/settings/webhook").status_code == 204
    assert client.post("/api/settings/webhook/test").status_code == 422
