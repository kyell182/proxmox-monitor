from fastapi import FastAPI

from actions.ai_tools import AiActions
from actions.service import ActionService
from assistant.chat_client import ChatClient
from assistant.limiter import HourlyLimit
from assistant.routes import router
from assistant.scope import LocationScope
from assistant.toolbox import Toolbox
from insights.trends import Trends
from shared.settings import AssistantSettings
from sites.snapshot import SiteSnapshot

QUESTIONS_PER_HOUR = 60


def add_assistant(app: FastAPI, snapshot: SiteSnapshot, settings: AssistantSettings,
                  actions: ActionService | None = None, trends: Trends | None = None) -> ChatClient:
    """Adds the assistant and returns the client, to be closed with the app."""
    client = ChatClient(settings)
    app.state.chat_client = client
    toolbox = Toolbox(snapshot, AiActions(actions, "assistent") if actions else None, trends=trends)
    app.state.scope = LocationScope(client, toolbox, snapshot, actions.site if actions else None)
    app.state.question_limit = HourlyLimit(QUESTIONS_PER_HOUR)
    app.include_router(router)
    return client
