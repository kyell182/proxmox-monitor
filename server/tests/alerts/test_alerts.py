import asyncio

import pytest
from fastapi.testclient import TestClient

from alerts.channels.mail_channel import MailChannel
from alerts.channels.mail_store import MailStore
from alerts.channels.mailer import Mailer
from alerts.channels.smtp import MailFailed
from alerts.model import AlertRuleInput, MailServerInput
from alerts.planning.tracked_store import TrackedStore
from alerts.rule_store import RuleStore
from alerts.watcher import AlertWatcher
from attention.rules import with_attention
from attention.thresholds import Thresholds
from auth.dependencies import current_user
from auth.user import SessionUser
from main import create_app
from shared.database import Database
from shared.secret_cipher import SecretCipher
from shared.settings import load_settings
from tests.attention.test_attention import guest, site

MAIL = {"host": "mail.example", "port": 587, "security": "starttls", "username": "bot", "password": "geheim-123", "sender": "bot@example.org"}


class Setup:
    """A watcher with one rule, a clock to turn and a mail box instead of a mail server."""

    def __init__(self, tmp_path, **rule):
        database = Database(tmp_path / "monitor.db")
        store = MailStore(database, SecretCipher("k" * 40))
        store.save(MailServerInput(**MAIL))
        self.sent, self.failing, self.now = [], False, 0.0
        rules = RuleStore(database)
        for starter in rules.all():
            rules.delete(starter.id)
        wanted = {"name": "Alles", "reasons": ["always_on_stopped", "agent_offline"], "recipients": ["a@example.org"], **rule}
        rules.add(AlertRuleInput(**wanted))
        self.watcher = AlertWatcher(rules, TrackedStore(database), [MailChannel(Mailer(store, self._send))], lambda: self.now)

    def _send(self, server, message):
        if self.failing:
            raise MailFailed("kapot")
        self.sent.append(message)

    def check(self, minutes, *sites):
        self.now = minutes * 60
        asyncio.run(self.watcher.check([with_attention(each, Thresholds()) for each in sites]))
        return len(self.sent)


down = site(guests=[guest(status="stopped", always_on=True)])
fine = site(guests=[guest()])
silent = site(agent_online=False)


def test_one_mail_after_the_delay_and_one_when_it_is_solved(tmp_path):
    setup = Setup(tmp_path)
    assert setup.check(0, down) == 0
    assert setup.check(5, down) == 1
    assert setup.check(60, down) == 1
    assert setup.sent[0]["Subject"] == "Proxmox Monitor: proxy staat uit (Thuis)"
    assert setup.check(61, fine) == 1
    assert setup.check(66, fine) == 2
    assert "opgelost" in setup.sent[1]["Subject"]


def test_a_short_problem_like_a_restart_mails_nothing(tmp_path):
    setup = Setup(tmp_path)
    setup.check(0, down)
    setup.check(2, fine)
    assert setup.check(30, down) == 0


def test_a_silent_site_does_not_count_as_solved(tmp_path):
    setup = Setup(tmp_path, reasons=["always_on_stopped"])
    setup.check(0, down)
    setup.check(5, down)
    setup.check(10, silent)
    assert setup.check(60, silent) == 1
    assert setup.check(61, down) == 1


def test_a_failed_mail_is_tried_again(tmp_path):
    setup = Setup(tmp_path, delay_minutes=0)
    setup.failing = True
    assert setup.check(0, down) == 0
    setup.failing = False
    assert setup.check(1, down) == 0
    assert setup.check(6, down) == 1


@pytest.mark.parametrize("rule", [{"site_ids": ["school"]}, {"recipients": []}, {"is_enabled": False}])
def test_nothing_goes_out_for_another_location_without_receiver_or_when_off(tmp_path, rule):
    assert Setup(tmp_path, delay_minutes=0, **rule).check(0, down) == 0


@pytest.fixture
def app(tmp_path):
    env = {"SOURCE": "demo", "DATA_DIR": str(tmp_path), "ENCRYPTION_KEY_FILE": str(tmp_path / "secret.key")}
    return create_app(load_settings(env))


def test_the_password_is_never_shown_and_does_not_follow_another_server(app, tmp_path):
    client = TestClient(app)
    assert client.get("/api/settings/alerts/mail").json() is None
    saved = client.put("/api/settings/alerts/mail", json=MAIL).json()
    assert saved["hasPassword"] and "password" not in saved
    assert b"geheim-123" not in (tmp_path / "monitor.db").read_bytes()
    assert client.put("/api/settings/alerts/mail", json={**MAIL, "password": ""}).status_code == 200
    assert client.put("/api/settings/alerts/mail", json={**MAIL, "password": "", "host": "evil.example"}).status_code == 422
    assert client.put("/api/settings/alerts/mail", json={**MAIL, "security": "none"}).status_code == 422


def test_one_starter_rule_waits_for_a_receiver_and_stays_gone_once_removed(app, tmp_path):
    client = TestClient(app)
    [starter] = client.get("/api/settings/alerts/rules").json()
    assert starter["recipients"] == [] and starter["delayMinutes"] == 5
    assert client.delete(f"/api/settings/alerts/rules/{starter['id']}").status_code == 204
    assert RuleStore(Database(tmp_path / "monitor.db")).all() == []


def test_a_wrong_address_is_refused_in_dutch(app):
    wanted = {"name": "x", "reasons": ["node_offline"], "recipients": ["geen-adres"]}
    answer = TestClient(app).post("/api/settings/alerts/rules", json=wanted)
    assert answer.status_code == 422 and "geen e-mailadres" in answer.text


def test_a_viewer_cannot_read_or_change_the_alerts(app):
    app.dependency_overrides[current_user] = lambda: SessionUser(username="v", name="V", role="viewer")
    client = TestClient(app)
    assert client.get("/api/settings/alerts/mail").status_code == 403
    assert client.put("/api/settings/thresholds", json={}).status_code == 403


def test_the_sites_carry_their_points_of_attention_with_the_chosen_limits(app):
    client = TestClient(app)
    asyncio.run(app.state.snapshot.refresh())
    assert client.get("/api/sites").json()[0]["attention"] == []
    client.put("/api/settings/thresholds", json={"memoryPercent": 50, "storagePercent": 90})
    assert [item["reason"] for item in client.get("/api/sites").json()[0]["attention"]] == ["memory_high"]
