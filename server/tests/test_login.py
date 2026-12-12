from fastapi.responses import RedirectResponse
from fastapi.testclient import TestClient

from auth.user import SessionUser
from main import create_app
from shared.settings import HistorySettings, OidcSettings, Settings
from sites.demo_source import DemoSource

OIDC = OidcSettings("http://idp/", "id", "secret", "monitor-admin", "monitor-viewer", "http://localhost:8000", "x" * 32)
HISTORY = HistorySettings(database_path=":memory:", keep_days=30)
SETTINGS = Settings(source="demo", refresh_seconds=60, proxmox=None, oidc=OIDC, history=HISTORY)


class FakeLogin:
    def __init__(self, user: SessionUser | None):
        self._user = user

    async def start(self, request):
        return RedirectResponse("http://idp/authorize")

    async def finish(self, request):
        return self._user


def client_for(user: SessionUser | None = None) -> TestClient:
    return TestClient(create_app(SETTINGS, DemoSource(), FakeLogin(user)), follow_redirects=False)


def test_api_needs_a_login():
    with client_for() as client:
        assert client.get("/api/sites").status_code == 401
        assert client.get("/api/stream").status_code == 401
        assert client.get("/auth/me").status_code == 401


def test_login_sends_the_browser_to_the_provider():
    with client_for() as client:
        response = client.get("/auth/login")
    assert response.status_code == 307 and response.headers["location"] == "http://idp/authorize"


def test_callback_logs_the_user_in():
    user = SessionUser(username="kyell", name="Kyell", role="viewer")
    with client_for(user) as client:
        assert client.get("/auth/callback").status_code == 307
        assert client.get("/auth/me").json() == {"username": "kyell", "name": "Kyell", "role": "viewer"}
        assert client.get("/api/sites").status_code == 200


def test_callback_refuses_a_user_without_group():
    with client_for(None) as client:
        assert client.get("/auth/callback").status_code == 403
        assert client.get("/api/sites").status_code == 401


def test_logout_ends_the_session():
    user = SessionUser(username="kyell", name="Kyell", role="admin")
    with client_for(user) as client:
        client.get("/auth/callback")
        assert client.post("/auth/logout").status_code == 204
        assert client.get("/api/sites").status_code == 401


def test_without_login_configured_the_api_stays_open():
    app = create_app(Settings(source="demo", refresh_seconds=60, proxmox=None, oidc=None, history=HISTORY), DemoSource())
    with TestClient(app) as client:
        assert client.get("/api/sites").status_code == 200
        assert client.get("/auth/me").json()["role"] == "admin"
        assert client.get("/auth/login").status_code == 404


def test_health_check_needs_no_login():
    with client_for() as client:
        assert client.get("/healthz").json() == {"status": "ok"}
