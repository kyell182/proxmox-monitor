"""Entry point of the server: reads the settings and puts the app together."""
import asyncio
import logging
import os
from contextlib import asynccontextmanager, nullcontext
from pathlib import Path

from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from actions.install.screen.desk import ScreenDesk
from actions.setup import add_actions
from assistant.setup import add_assistant
from attention.rules import with_attention
from attention.thresholds import Thresholds
from auth.oidc_login import OidcLogin
from auth.routes import router as auth_router
from connections.reader import ConnectionReader
from connections.single_source import SingleSource
from history.routes import router as history_router
from insights.trends import Trends
from management import add_management
from mcp_endpoint.endpoint import add_mcp
from proxmox.client import ProxmoxClient
from proxmox.proxmox_source import ProxmoxSource
from remote.setup import add_proposals
from reports.flow_source import FlowSource
from reports.flow_store import FlowStore
from review.setup import add_review
from shared.settings import SOURCE_DEMO, SOURCE_PROXMOX, Settings, load_settings, read_env_file
from shared.web_files import WebFiles
from sites.combined_source import CombinedSource
from sites.demo_source import DemoSource
from sites.routes import router as sites_router
from sites.snapshot import SiteSnapshot
from sites.source import SiteSource

SESSION_COOKIE = "pm_session"
SESSION_HOURS = 8
SECONDS_PER_HOUR = 3600
WEB_BUILD = Path(__file__).resolve().parent.parent / "web" / "dist"


def build_source(settings: Settings, managed: list) -> tuple[SiteSource, ProxmoxClient | None]:
    """The source from the environment (a Proxmox or demo data) next to what was added in the browser."""
    client = ProxmoxClient(settings.proxmox) if settings.source == SOURCE_PROXMOX and settings.proxmox else None
    parts: list = []
    if client:
        proxmox = settings.proxmox
        reader = ConnectionReader(proxmox.site_id, proxmox.site_name, ProxmoxSource(proxmox, client))
        parts.append(SingleSource(proxmox.site_id, reader))
    elif settings.source == SOURCE_DEMO:
        parts.append(DemoSource())
    parts.extend(managed)
    return (parts[0] if len(parts) == 1 else CombinedSource(parts)), client


async def _keep_refreshing(snapshot: SiteSnapshot, seconds: float) -> None:
    while True:
        await snapshot.refresh()
        await asyncio.sleep(seconds)


def _annotator(app: FastAPI):
    """Adds the points of attention, with the limits set in the browser if there is such a page."""
    store = getattr(app.state, "threshold_store", None)
    return lambda site: with_attention(site, store.get() if store else Thresholds())


def _start_tasks(app: FastAPI, snapshot: SiteSnapshot, seconds: float) -> list[asyncio.Task]:
    tasks = [asyncio.create_task(_keep_refreshing(snapshot, seconds))]
    watcher = getattr(app.state, "alert_watcher", None)
    if watcher:
        tasks.append(asyncio.create_task(watcher.run(snapshot)))
    return tasks


def _add_login(app: FastAPI, settings: Settings, login: OidcLogin | None) -> None:
    app.state.login = login
    app.state.read_key = settings.read_key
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


def _lifespan(app: FastAPI, snapshot: SiteSnapshot, mcp_running, opened: list):
    """Runs the background tasks while the server is up and closes what was opened afterwards."""

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        tasks = _start_tasks(app, snapshot, app.state.settings.refresh_seconds)
        async with mcp_running():
            yield
        for task in tasks:
            task.cancel()
        for one in opened:
            if one:
                await one.close()

    return lifespan


def _add_sites(app: FastAPI, settings: Settings, source: SiteSource | None) -> tuple[SiteSnapshot, SiteSource, list]:
    """Where the sites come from. Also gives back what has to be closed."""
    connections, agents = add_management(app, settings) if settings.data_dir else (None, None)
    managed = [part for part in (connections, agents) if part]
    built_source, client = (source, None) if source else build_source(settings, managed)
    flow_store = FlowStore()
    source_shown = FlowSource(built_source, flow_store) if agents else built_source
    snapshot = SiteSnapshot(source_shown, annotate=_annotator(app))
    app.state.snapshot = snapshot
    app.state.history_source = built_source
    app.state.flow_store = flow_store
    return snapshot, built_source, [client, connections]


def _add_ai(app: FastAPI, settings: Settings, snapshot: SiteSnapshot, source: SiteSource):
    """Proposals, the assistant and /mcp. Gives back what runs /mcp and what has to be closed."""
    review = add_review(app, settings)
    actions = add_actions(app, settings, snapshot)
    add_proposals(app, settings, actions, snapshot)
    trends = Trends(source)
    assistant = add_assistant(app, snapshot, settings.assistant, actions, trends)
    model = settings.actions.screen_model if settings.actions else ""
    if actions and assistant and model:
        actions.screens = ScreenDesk(assistant.settings, model)
    # Without a read key there is no /mcp at all.
    mcp_running = add_mcp(app, snapshot, settings.read_key, actions, trends) if settings.read_key else nullcontext
    return mcp_running, [assistant, actions, review.setting.provider]


def create_app(settings: Settings, source: SiteSource | None = None, login: OidcLogin | None = None) -> FastAPI:
    app = FastAPI(title="Proxmox Monitor")
    app.state.settings = settings
    snapshot, built_source, sources_opened = _add_sites(app, settings, source)
    _add_login(app, settings, login or (OidcLogin(settings.oidc) if settings.oidc else None))
    app.add_api_route("/healthz", lambda: {"status": "ok"}, include_in_schema=False)
    for router in (auth_router, sites_router, history_router):
        app.include_router(router)
    mcp_running, ai_opened = _add_ai(app, settings, snapshot, built_source)
    app.router.lifespan_context = _lifespan(app, snapshot, mcp_running, sources_opened + ai_opened)
    if WEB_BUILD.is_dir():
        app.mount("/", WebFiles(directory=WEB_BUILD, html=True), name="web")
    return app


def create_app_from_environment() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    env = {**read_env_file(Path(__file__).with_name(".env")), **os.environ}
    return create_app(load_settings(env))
