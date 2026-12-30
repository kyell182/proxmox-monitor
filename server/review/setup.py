"""Puts the gate with the second AI in front of all proposals."""
from pathlib import Path

from fastapi import FastAPI

from review.configuration.routes import router
from review.configuration.setting import ReviewSetting
from review.gate import ReviewGate
from shared.database import Database
from shared.settings import AssistantSettings, Settings

DATABASE_FILE = "monitor.db"


def add_review(app: FastAPI, settings: Settings) -> ReviewGate:
    """Before the proposals: they all go through this gate. Without DATA_DIR only server/.env configures it."""
    ai_store = getattr(app.state, "ai_store", None)

    def assistant() -> AssistantSettings | None:
        return settings.assistant or (ai_store.settings() if ai_store else None)

    cipher = getattr(app.state, "cipher", None)
    database = Database(Path(settings.data_dir) / DATABASE_FILE) if cipher else None
    app.state.review_gate = gate = ReviewGate(ReviewSetting(settings.review, assistant, database, cipher))
    if database:
        app.include_router(router)
    return gate
