"""Switches the assistant on when a model is, or can be, set."""
from fastapi import FastAPI

from actions.ai_tools import AiActions
from actions.proposal.service import ActionService
from assistant.configuration.routes import router as configuration_router
from assistant.configuration.store import AiStore
from assistant.limiter import HourlyLimit
from assistant.provider import AssistantProvider
from assistant.routes import router
from assistant.scope import LocationScope
from assistant.toolbox import Toolbox
from insights.trends import Trends
from shared.settings import AssistantSettings
from sites.snapshot import SiteSnapshot

QUESTIONS_PER_HOUR = 60


def add_assistant(app: FastAPI, snapshot: SiteSnapshot, settings: AssistantSettings | None,
                  actions: ActionService | None = None, trends: Trends | None = None) -> AssistantProvider | None:
    """Adds the assistant and returns the provider of its model, to be closed with the app. Without a
    settings page only server/.env can name a model, and without that there is no assistant."""
    store: AiStore | None = getattr(app.state, "ai_store", None)
    if not settings and not store:
        return None
    app.state.assistant = provider = AssistantProvider(settings, store)
    toolbox = Toolbox(snapshot, AiActions(actions, "assistent") if actions else None, trends=trends)
    remote = getattr(app.state, "remote_proposals", None)
    app.state.scope = LocationScope(toolbox, snapshot, actions.site if actions else None, remote)
    app.state.question_limit = HourlyLimit(QUESTIONS_PER_HOUR)
    app.include_router(router)
    if store:
        app.include_router(configuration_router)
    return provider
