import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from auth.oidc_login import OidcLogin
from auth.routes import router as auth_router
from history.recorder import HistoryRecorder
from history.routes import router as history_router
from history.store import HistoryStore
from proxmox.client import ProxmoxClient
from proxmox.proxmox_source import ProxmoxSource
from shared.settings import SOURCE_PROXMOX, Settings, load_settings, read_env_file
from sites.demo_source import DemoSource
from sites.routes import router as sites_router
from sites.snapshot import SiteSnapshot
from sites.source import SiteSource

SESSION_COOKIE = "pm_session"
SESSION_HOURS = 8
SECONDS_PER_HOUR = 3600
WEB_BUILD = Path(__file__).resolve().parent.parent / "web" / "dist"


def build_source(settings: Settings) -> tuple[SiteSource, ProxmoxClient | None]:
    if settings.source != SOURCE_PROXMOX or settings.proxmox is None:
        return DemoSource(), None
    client = ProxmoxClient(settings.proxmox)
    return ProxmoxSource(settings.proxmox, client), client


async def _keep_refreshing(snapshot: SiteSnapshot, seconds: float) -> None:
    while True:
        await snapshot.refresh()
        await asyncio.sleep(seconds)


def _add_login(app: FastAPI, settings: Settings, login: OidcLogin | None) -> None:
    app.state.login = login
    oidc = settings.oidc
    if oidc is None:
        return
    app.add_middleware(
        SessionMiddleware,
        secret_key=oidc.session_secret,
        session_cookie=SESSION_COOKIE,
        max_age=SESSION_HOURS * SECONDS_PER_HOUR,
        same_site="lax",
        https_only=oidc.public_url.startswith("https://"),
    )


def _open_history(settings: Settings) -> HistoryStore:
    path = settings.history.database_path
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    return HistoryStore(path)


def create_app(settings: Settings, source: SiteSource | None = None, login: OidcLogin | None = None) -> FastAPI:
    built_source, client = (source, None) if source else build_source(settings)
    snapshot = SiteSnapshot(built_source)

    store = _open_history(settings)
    recorder = HistoryRecorder(store, settings.history.keep_days)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        tasks = [
            asyncio.create_task(_keep_refreshing(snapshot, settings.refresh_seconds)),
            asyncio.create_task(recorder.run(snapshot)),
        ]
        yield
        for task in tasks:
            task.cancel()
        store.close()
        if client:
            await client.close()

    app = FastAPI(title="Proxmox Monitor", lifespan=lifespan)
    app.state.snapshot = snapshot
    app.state.history_store = store
    _add_login(app, settings, login or (OidcLogin(settings.oidc) if settings.oidc else None))
    app.add_api_route("/healthz", lambda: {"status": "ok"}, include_in_schema=False)
    app.include_router(auth_router)
    app.include_router(sites_router)
    app.include_router(history_router)
    if WEB_BUILD.is_dir():
        app.mount("/", StaticFiles(directory=WEB_BUILD, html=True), name="web")
    return app


def create_app_from_environment() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    env = {**read_env_file(Path(__file__).with_name(".env")), **os.environ}
    return create_app(load_settings(env))
