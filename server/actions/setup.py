import logging
from pathlib import Path

from fastapi import FastAPI

from actions.proxmox_writer import ProxmoxWriter
from actions.routes import router
from actions.service import ActionService
from actions.store import ProposalStore
from shared.database import Database
from shared.settings import Settings

DATABASE_FILE = "monitor.db"


def add_actions(app: FastAPI, settings: Settings) -> ActionService | None:
    """Only with a token for it and with login: without login anyone, an AI too, could approve."""
    if settings.actions is None:
        return None
    if settings.oidc is None:
        logging.getLogger(__name__).warning("AI actions stay off: they need a login (OIDC_ISSUER)")
        return None
    store = ProposalStore(Database(Path(settings.data_dir or "data") / DATABASE_FILE))
    app.state.actions = ActionService(ProxmoxWriter(settings.actions), store)
    app.include_router(router)
    return app.state.actions
