"""Which model reviews and how. What server/.env says stays; the rest an administrator chooses on the
settings page. No AI tool reaches this."""

import json
from typing import Callable
from urllib.parse import urlparse

from actions.rules.planning import Refusal
from assistant.chat_client import ChatError
from assistant.provider import AssistantProvider
from review.configuration.model import ReviewInput, ReviewView
from shared.database import Database
from shared.secret_cipher import SecretCipher, UnreadableSecretError
from shared.settings import AssistantSettings
from shared.settings.review import DEFAULT_ATTEMPTS, ReviewSettings

SCHEMA = "CREATE TABLE IF NOT EXISTS ai_review (id INTEGER PRIMARY KEY CHECK (id = 1), config TEXT NOT NULL)"
NO_MODEL = "Kies eerst een model voor de controle, en stel de assistent in of geef een eigen adres."
FIXED = "De controle staat in server/.env (REVIEW_MODEL). Haal die regel daar weg om ze hier uit te zetten."
KEY_AGAIN = "Vul de sleutel in: de bewaarde gaat niet naar een ander adres."


def _origin(url: str) -> tuple[str, str]:
    parsed = urlparse(url)
    return parsed.scheme, parsed.netloc


class ReviewSetting:
    def __init__(self, fixed: ReviewSettings, assistant: Callable[[], AssistantSettings | None],
                 database: Database | None = None, cipher: SecretCipher | None = None) -> None:
        self._fixed = fixed
        self._assistant = assistant
        self._database = database
        self._cipher = cipher
        self.provider = AssistantProvider(None, self)
        if database:
            with database.connect() as connection:
                connection.execute(SCHEMA)

    @property
    def can_be_stored(self) -> bool:
        return self._database is not None

    def is_on(self) -> bool:
        return bool(self._fixed.model) or self._stored().enabled

    def max_attempts(self) -> int:
        return self._fixed.max_attempts or self._stored().max_attempts

    def own_rules(self) -> str:
        return self._stored().own_rules

    def settings(self) -> AssistantSettings | None:
        """The model that reviews, or None when none can be used."""
        if self._fixed.model:
            return self._beside_assistant(self._fixed.url, self._fixed.model, self._fixed.key)
        stored = self._stored()
        return self._beside_assistant(stored.url, stored.model, self._decrypted(stored.key))

    async def client(self):
        wanted = self.settings()
        if wanted is None:
            raise ChatError(NO_MODEL)
        return await self.provider.client(), wanted.model

    def view(self) -> ReviewView:
        stored = self._stored()
        fixed = self._fixed
        return ReviewView(
            enabled=self.is_on(), url=fixed.url if fixed.model else stored.url, model=fixed.model or stored.model,
            has_key=bool(fixed.key if fixed.model else stored.key), own_rules=stored.own_rules,
            max_attempts=self.max_attempts(), model_from_environment=bool(fixed.model),
            attempts_from_environment=fixed.max_attempts is not None,
        )

    def resolve(self, wanted: ReviewInput) -> AssistantSettings:
        """What `wanted` would use, with the stored key when none was typed."""
        if self._fixed.model:
            found = self.settings()
        else:
            key = wanted.key or self._decrypted(self._kept_key(wanted))
            found = self._beside_assistant(wanted.url, wanted.model, key)
        if found is None:
            raise Refusal(NO_MODEL)
        return found

    def change(self, wanted: ReviewInput) -> None:
        if self._fixed.model and not wanted.enabled:
            raise Refusal(FIXED)
        if wanted.enabled:
            self.resolve(wanted)
        encrypted = self._cipher.encrypt(wanted.key) if wanted.key else self._kept_key(wanted)
        config = wanted.model_copy(update={"key": encrypted}).model_dump()
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO ai_review VALUES (1, ?)", (json.dumps(config),))

    def _beside_assistant(self, url: str, model: str, key: str) -> AssistantSettings | None:
        if not model:
            return None
        if url:
            return AssistantSettings(url, model, key)
        assistant = self._assistant()
        return AssistantSettings(assistant.url, model, assistant.key) if assistant else None

    def _kept_key(self, wanted: ReviewInput) -> str:
        """The stored key, still encrypted; it only goes to the address it was typed for."""
        stored = self._stored()
        if not stored.key or not wanted.url:
            return ""
        if _origin(stored.url) != _origin(wanted.url):
            raise Refusal(KEY_AGAIN)
        return stored.key

    def _decrypted(self, encrypted: str) -> str:
        try:
            return self._cipher.decrypt(encrypted) if encrypted else ""
        except UnreadableSecretError:
            return ""

    def _stored(self) -> ReviewInput:
        """What the page saved, with the key still encrypted."""
        row = None
        if self._database:
            with self._database.connect() as connection:
                row = connection.execute("SELECT config FROM ai_review").fetchone()
        if not row:
            return ReviewInput(enabled=False, max_attempts=DEFAULT_ATTEMPTS)
        return ReviewInput.model_construct(**json.loads(row["config"]))
