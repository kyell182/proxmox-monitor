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
from history.routes import router as history_router
from proxmox.client import ProxmoxClient
from proxmox.proxmox_source import ProxmoxSource
from reports.agent_source import AgentSource
from reports.flow_source import FlowSource
from reports.flow_store import FlowStore
from reports.routes import router as agent_router
from reports.tokens import TokenRegistry
from shared.settings import SOURCE_DEMO, SOURCE_PROXMOX, Settings, load_settings, read_env_file
from sites.combined_source import CombinedSource
from sites.demo_source import DemoSource
from sites.routes import router as sites_router
from sites.snapshot import SiteSnapshot
from sites.source import SiteSource

SESSION_COOKIE = "pm_session"
SESSION_HOURS = 8
SECONDS_PER_HOUR = 3600
WEB_BUILD = Path(__file__).resolve().parent.parent / "web" / "dist"


def build_source(settings: Settings, agents: AgentSource | None) -> tuple[SiteSource, ProxmoxClient | None]:
    """The own source (a Proxmox read directly, or demo data) plus the agents, if they may report."""
    client = ProxmoxClient(settings.proxmox) if settings.source == SOURCE_PROXMOX and settings.proxmox else None
    parts: list = []
    if client:
        parts.append(ProxmoxSource(settings.proxmox, client))
    elif settings.source == SOURCE_DEMO:
        parts.append(DemoSource())
    if agents:
        parts.append(agents)
    return (parts[0] if len(parts) == 1 else CombinedSource(parts)), client


def _add_agents(app: FastAPI, settings: Settings, agents: AgentSource | None) -> None:
    if agents is None or settings.agent_tokens_file is None:
        return
    app.state.agent_source = agents
    app.state.token_registry = TokenRegistry(Path(settings.agent_tokens_file))
    app.include_router(agent_router)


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


def create_app(settings: Settings, source: SiteSource | None = None, login: OidcLogin | None = None) -> FastAPI:
    agents = AgentSource() if settings.agent_tokens_file else None
    built_source, client = (source, None) if source else build_source(settings, agents)
    flow_store = FlowStore()
    measured = FlowSource(built_source, flow_store) if agents else built_source
    snapshot = SiteSnapshot(measured)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        task = asyncio.create_task(_keep_refreshing(snapshot, settings.refresh_seconds))
        yield
        task.cancel()
        if client:
            await client.close()

    app = FastAPI(title="Proxmox Monitor", lifespan=lifespan)
    app.state.snapshot = snapshot
    app.state.history_source = built_source
    app.state.flow_store = flow_store
    _add_login(app, settings, login or (OidcLogin(settings.oidc) if settings.oidc else None))
    app.add_api_route("/healthz", lambda: {"status": "ok"}, include_in_schema=False)
    app.include_router(auth_router)
    app.include_router(sites_router)
    app.include_router(history_router)
    _add_agents(app, settings, agents)
    if WEB_BUILD.is_dir():
        app.mount("/", StaticFiles(directory=WEB_BUILD, html=True), name="web")
    return app


def create_app_from_environment() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    env = {**read_env_file(Path(__file__).with_name(".env")), **os.environ}
    return create_app(load_settings(env))
