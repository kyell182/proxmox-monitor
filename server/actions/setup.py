import logging
from pathlib import Path

from fastapi import FastAPI

from actions.guest.known_hosts import KnownHosts
from actions.guest.script_key import ScriptKey
from actions.key_routes import router as key_router
from actions.location import ActionSite
from actions.monitor.settings import MonitorSettings
from actions.program_routes import router as program_router
from actions.proxmox_writer import ProxmoxWriter
from actions.reach import Reach
from actions.routes import router
from actions.service import ActionService
from actions.store import ProposalStore
from shared.database import Database
from shared.settings import Settings
from sites.snapshot import SiteSnapshot

DATABASE_FILE = "monitor.db"
SCRIPT_KEY_FILE = "script.key"


def _reach(app: FastAPI, settings: Settings, database: Database, snapshot: SiteSnapshot) -> Reach:
    scripts = settings.actions.scripts
    rules = getattr(app.state, "rule_store", None)
    return Reach(
        script_key=ScriptKey(Path(settings.key_file).parent / SCRIPT_KEY_FILE) if scripts else None,
        known_hosts=KnownHosts(database) if scripts else None,
        monitor=MonitorSettings(rules, app.state.threshold_store, snapshot.sites) if rules else None,
    )


def add_actions(app: FastAPI, settings: Settings, snapshot: SiteSnapshot) -> ActionService | None:
    """Only with a token for it and with login: without login anyone, an AI too, could approve."""
    if settings.actions is None:
        return None
    if settings.oidc is None:
        logging.getLogger(__name__).warning("AI actions stay off: they need a login (OIDC_ISSUER)")
        return None
    database = Database(Path(settings.data_dir or "data") / DATABASE_FILE)
    store = ProposalStore(database)
    writer = ProxmoxWriter(settings.actions)
    site = ActionSite(snapshot, writer, settings.actions.site_id)
    app.state.actions = ActionService(writer, store, site=site, announce=getattr(app.state, "proposal_notice", None),
                                      reach=_reach(app, settings, database, snapshot))
    app.include_router(router)
    if settings.actions.scripts:
        app.include_router(key_router)
    # Without a key no program can propose, as there is no /mcp then either.
    if settings.read_key:
        app.include_router(program_router)
    return app.state.actions
