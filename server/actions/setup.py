import logging
from pathlib import Path

from fastapi import FastAPI

from actions.cluster.location import ActionSite
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.education.routes import router as education_router
from actions.education.setting import EducationSetting
from actions.endpoints.key_routes import router as key_router
from actions.endpoints.program_routes import router as program_router
from actions.form.recipes import RecipeStore
from actions.form.routes import router as form_router
from actions.guest.known_hosts import KnownHosts
from actions.guest.script_key import ScriptKey
from actions.limit_setting.routes import router as limit_router
from actions.limit_setting.setting import LimitSetting
from actions.monitor.settings import MonitorSettings
from actions.proposal.reach import Reach
from actions.proposal.service import ActionService
from actions.proposal.store import ProposalStore
from actions.vlans.routes import router as vlan_router
from actions.vlans.setting import VlanSetting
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
    # Always there, so the settings page can tell that the actions are off.
    app.include_router(vlan_router)
    app.include_router(limit_router)
    app.include_router(education_router)
    if settings.actions is None:
        return None
    if settings.oidc is None:
        logging.getLogger(__name__).warning("AI actions stay off: they need a login (OIDC_ISSUER)")
        return None
    database = Database(Path(settings.data_dir or "data") / DATABASE_FILE)
    store = ProposalStore(database)
    writer = ProxmoxWriter(settings.actions)
    app.state.vlan_setting = VlanSetting(database, writer)
    app.state.limit_setting = LimitSetting(database, writer, settings.actions.limits is not None)
    app.state.education = EducationSetting(database)
    site = ActionSite(snapshot, writer, settings.actions.site_id)
    app.state.actions = ActionService(writer, store, site=site, announce=getattr(app.state, "proposal_notice", None),
                                      reach=_reach(app, settings, database, snapshot),
                                      review=getattr(app.state, "review_gate", None))
    app.state.recipes = RecipeStore(database)
    app.include_router(form_router)
    if settings.actions.scripts:
        app.include_router(key_router)
    # Without a key no program can propose, as there is no /mcp then either.
    if settings.read_key:
        app.include_router(program_router)
    return app.state.actions
