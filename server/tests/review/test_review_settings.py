from fastapi.testclient import TestClient

from auth.user import SessionUser
from auth.dependencies import require_admin
from main import create_app
from review.configuration.setting import FIXED, NO_MODEL
from shared.settings import Settings
from shared.settings.review import ReviewSettings
from sites.demo_source import DemoSource
from tests.actions.test_actions import OIDC, OURS

ON = {"enabled": True, "url": "http://localhost:4000", "model": "slim", "key": "geheim-van-de-controle",
      "ownRules": "Geen telnet.", "maxAttempts": 10}


def client(tmp_path, **extra) -> TestClient:
    settings = Settings("demo", 60, None, OIDC, data_dir=str(tmp_path), key_file=str(tmp_path / "key"), **extra)
    app = create_app(settings, DemoSource())
    app.dependency_overrides[require_admin] = lambda: SessionUser(username="beheer", name="beheer", role="admin")
    return TestClient(app, headers=OURS)


def test_is_off_until_an_administrator_turns_it_on(tmp_path):
    page = client(tmp_path)
    assert page.get("/api/settings/review").json()["enabled"] is False

    saved = page.put("/api/settings/review", json=ON).json()

    assert saved["enabled"] and saved["hasKey"] and saved["maxAttempts"] == 10 and saved["ownRules"] == "Geen telnet."
    assert "geheim-van-de-controle" not in str(saved)
    assert "geheim-van-de-controle" not in (tmp_path / "monitor.db").read_bytes().decode("latin-1")


def test_needs_a_model_and_an_address(tmp_path):
    page = client(tmp_path)

    refused = page.put("/api/settings/review", json={"enabled": True, "model": "slim"})

    assert refused.status_code == 422 and refused.json()["detail"] == NO_MODEL
    assert page.put("/api/settings/review", json={**ON, "maxAttempts": 11}).status_code == 422


def test_the_key_never_goes_to_another_address(tmp_path):
    page = client(tmp_path)
    page.put("/api/settings/review", json=ON)

    moved = page.put("/api/settings/review", json={**ON, "url": "https://elders.example", "key": ""})

    assert moved.status_code == 422


def test_what_env_says_cannot_be_turned_off_in_the_browser(tmp_path):
    page = client(tmp_path, review=ReviewSettings("slim", "http://localhost:4000", "", 5))

    refused = page.put("/api/settings/review", json={"enabled": False})

    assert refused.status_code == 422 and refused.json()["detail"] == FIXED
    view = page.get("/api/settings/review").json()
    assert view["enabled"] and view["maxAttempts"] == 5 and view["attemptsFromEnvironment"]
