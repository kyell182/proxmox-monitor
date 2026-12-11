import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from proxmox.client import ProxmoxClient
from proxmox.proxmox_source import ProxmoxSource
from shared.settings import SOURCE_PROXMOX, Settings, load_settings, read_env_file
from sites.demo_source import DemoSource
from sites.routes import router as sites_router
from sites.snapshot import SiteSnapshot
from sites.source import SiteSource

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


def create_app(settings: Settings, source: SiteSource | None = None) -> FastAPI:
    built_source, client = (source, None) if source else build_source(settings)
    snapshot = SiteSnapshot(built_source)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        task = asyncio.create_task(_keep_refreshing(snapshot, settings.refresh_seconds))
        yield
        task.cancel()
        if client:
            await client.close()

    app = FastAPI(title="Proxmox Monitor", lifespan=lifespan)
    app.state.snapshot = snapshot
    app.include_router(sites_router)
    if WEB_BUILD.is_dir():
        app.mount("/", StaticFiles(directory=WEB_BUILD, html=True), name="web")
    return app


def create_app_from_environment() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    env = {**read_env_file(Path(__file__).with_name(".env")), **os.environ}
    return create_app(load_settings(env))
