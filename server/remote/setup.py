"""Puts together what proposals for agent locations and the form for new machines need."""
from pathlib import Path

from fastapi import FastAPI

from actions.endpoints.routes import router as proposals_router
from actions.form.recipes import RecipeStore
from actions.form.routes import router as form_router
from actions.proposal.service import ActionService
from remote.command_queue import CommandQueue
from remote.desk import ProposalDesk
from remote.form import FormDesk
from remote.proposals import RemoteProposals
from remote.routes import router as command_router
from shared.database import Database
from shared.settings import Settings
from sites.snapshot import SiteSnapshot

DATABASE_FILE = "monitor.db"


def _remote(app: FastAPI, settings: Settings) -> RemoteProposals:
    app.state.command_queue = queue = CommandQueue()
    database = Database(Path(settings.data_dir) / DATABASE_FILE)
    app.state.remote_proposals = RemoteProposals(queue, database, announce=getattr(app.state, "proposal_notice", None),
                                                 review=getattr(app.state, "review_gate", None))
    app.include_router(command_router)
    return app.state.remote_proposals


def _add_form(app: FastAPI, settings: Settings, desk: FormDesk) -> None:
    app.state.form = desk
    app.state.recipes = RecipeStore(Database(Path(settings.data_dir or "data") / DATABASE_FILE))
    app.include_router(form_router)


def add_proposals(app: FastAPI, settings: Settings, local: ActionService | None, snapshot: SiteSnapshot) -> None:
    """The page where a person decides, and what agents can be asked. Only with login: without it anyone,
    an AI too, could approve. Agents need the settings page, which gives them their token."""
    can_have_agents = settings.oidc and getattr(app.state, "agent_source", None)
    remote = _remote(app, settings) if can_have_agents else None
    if local or remote:
        app.state.desk = ProposalDesk(local, remote)
        app.include_router(proposals_router)
        _add_form(app, settings, FormDesk(local, remote, snapshot))
