from fastapi.testclient import TestClient

from main import create_app
from screens.pairing import CODE_LASTS_SECONDS, FORGOTTEN_AFTER_SECONDS, MOST_WAITING, PairingBook
from shared.settings import load_settings


class Clock:
    now = 0.0

    def __call__(self) -> float:
        return self.now


def test_the_tv_gets_the_key_once_after_its_code_was_typed():
    book = PairingBook()
    code, secret = book.open()

    assert book.ask(secret).token is None
    assert book.couple(code, "key")
    assert not book.couple(code, "another")
    assert book.ask(secret).token == "key"
    assert book.ask(secret) is None


def test_a_code_expires_and_a_tv_that_stopped_asking_is_forgotten():
    clock = Clock()
    book = PairingBook(clock)
    switched_off, _ = book.open()
    _, asking = book.open()

    while clock.now < CODE_LASTS_SECONDS - FORGOTTEN_AFTER_SECONDS:
        clock.now += FORGOTTEN_AFTER_SECONDS - 1
        assert book.ask(asking) is not None
    assert not book.couple(switched_off, "key")
    clock.now = CODE_LASTS_SECONDS
    assert book.ask(asking) is None


def test_only_so_many_codes_wait_at_once_and_old_ones_make_room():
    clock = Clock()
    book = PairingBook(clock)
    codes = [book.open()[0] for _ in range(MOST_WAITING)]

    assert len(set(codes)) == MOST_WAITING
    assert book.open() is None
    clock.now = FORGOTTEN_AFTER_SECONDS
    assert book.open() is not None


def test_an_admin_couples_a_tv_that_has_no_login(tmp_path):
    env = {"SOURCE": "demo", "DATA_DIR": str(tmp_path), "ENCRYPTION_KEY_FILE": str(tmp_path / "secret.key")}
    client = TestClient(create_app(load_settings(env)))
    screen_id = client.post("/api/settings/screens", json={"name": "Gang", "panels": ["map"]}).json()["id"]
    client.post(f"/api/settings/screens/{screen_id}/link")
    pairing = client.post("/api/pair").json()
    tv = {"Authorization": f"Bearer {pairing['secret']}"}

    wrong = "000000" if pairing["code"] != "000000" else "000001"
    assert client.post(f"/api/settings/screens/{screen_id}/pair", json={"code": wrong}).status_code == 404
    assert client.post(f"/api/settings/screens/{screen_id}/pair", json={"code": pairing["code"]}).status_code == 204
    token = client.get("/api/pair", headers=tv).json()["token"]
    assert client.get("/api/screen", headers={"Authorization": f"Bearer {token}"}).status_code == 200
    assert client.get("/api/pair", headers=tv).status_code == 404
