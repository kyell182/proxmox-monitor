import asyncio
import json

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from pywebpush import WebPushException

from main import create_app
from push.model import Device
from push.sender import PushFailed, PushSender
from push.store import PushStore
from shared.database import Database
from shared.secret_cipher import SecretCipher
from shared.settings import Settings
from sites.demo_source import DemoSource

DEVICE = {"endpoint": "https://fcm.googleapis.com/fcm/send/abc", "keys": {"p256dh": "key", "auth": "secret"}}


def store(tmp_path):
    made = PushStore(Database(tmp_path / "monitor.db"), SecretCipher("test-key-" * 5))
    made.switch(True)
    return made


def test_only_the_push_services_of_browsers_are_accepted():
    for endpoint in ("http://fcm.googleapis.com/x", "https://intern.lan/x", "https://evilpush.apple.com/x"):
        with pytest.raises(ValidationError):
            Device(endpoint=endpoint, keys=DEVICE["keys"])


def test_the_key_pair_stays_when_push_is_switched_off_and_on(tmp_path):
    made = store(tmp_path)
    first = made.public_key()
    made.switch(False)
    made.switch(True)
    assert made.public_key() == first and made.private_key()


def test_a_message_reaches_every_device_with_the_key(tmp_path):
    sent = []
    made = store(tmp_path)
    made.add(Device.model_validate(DEVICE))
    asyncio.run(PushSender(made, post=lambda **wanted: sent.append(wanted)).send("Titel", "Tekst"))
    assert json.loads(sent[0]["data"]) == {"title": "Titel", "body": "Tekst"}
    assert sent[0]["vapid_private_key"] == made.private_key()


def test_a_device_that_is_gone_is_forgotten(tmp_path):
    class Gone:
        status_code = 410

    def refuse(**_):
        raise WebPushException("gone", response=Gone())

    made = store(tmp_path)
    made.add(Device.model_validate(DEVICE))
    with pytest.raises(PushFailed):
        asyncio.run(PushSender(made, post=refuse).send("Titel", "Tekst"))
    assert made.devices() == []


def test_push_is_off_until_someone_switches_it_on(tmp_path):
    settings = Settings("demo", 60, None, None, data_dir=str(tmp_path), key_file=str(tmp_path / "key"))
    with TestClient(create_app(settings, DemoSource())) as client:
        assert client.get("/api/settings/push").json() == {"isEnabled": False, "publicKey": "", "deviceCount": 0, "lastError": None}
        assert client.post("/api/settings/push/devices", json=DEVICE).status_code == 409
        assert client.put("/api/settings/push", json={"isEnabled": True}).json()["publicKey"]
        assert client.post("/api/settings/push/devices", json=DEVICE).json()["deviceCount"] == 1
