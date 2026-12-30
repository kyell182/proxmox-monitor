"""Keeps the AI model that was chosen in the browser."""
import json
import logging
from urllib.parse import urlparse

from assistant.configuration.model import AiInput, AiView
from shared.database import Database
from shared.secret_cipher import SecretCipher, UnreadableSecretError
from shared.settings import AssistantSettings

SCHEMA = "CREATE TABLE IF NOT EXISTS ai_model (id INTEGER PRIMARY KEY CHECK (id = 1), config TEXT NOT NULL)"
KEY_AGAIN = "Vul de sleutel in: de bewaarde gaat niet naar een ander adres"
KEY_UNREADABLE = "De bewaarde sleutel is niet meer te lezen. Vul hem opnieuw in"


class AiRejected(Exception):
    """The wanted AI model is not allowed; the message says why, in Dutch."""


def _origin(url: str) -> tuple[str, str]:
    parsed = urlparse(url)
    return parsed.scheme, parsed.netloc


class AiStore:
    """The AI model chosen in the browser, with its key encrypted."""

    def __init__(self, database: Database, cipher: SecretCipher) -> None:
        self._database = database
        self._cipher = cipher
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def view(self) -> AiView | None:
        stored = self._stored()
        return AiView(url=stored["url"], model=stored["model"], has_key=bool(stored["encrypted_key"])) if stored else None

    def settings(self) -> AssistantSettings | None:
        stored = self._stored()
        if not stored:
            return None
        try:
            return AssistantSettings(stored["url"], stored["model"], self._decrypted(stored["encrypted_key"]))
        except UnreadableSecretError:
            logging.getLogger(__name__).warning("The stored AI key was encrypted with another key file")
            return None

    def resolve(self, wanted: AiInput) -> AssistantSettings:
        """What `wanted` would use, with the stored key when none was typed."""
        try:
            key = wanted.key or self._decrypted(self._kept_key(wanted))
        except UnreadableSecretError as error:
            raise AiRejected(KEY_UNREADABLE) from error
        return AssistantSettings(wanted.url, wanted.model, key)

    def save(self, wanted: AiInput) -> None:
        encrypted = self._cipher.encrypt(wanted.key) if wanted.key else self._kept_key(wanted)
        config = {"url": wanted.url, "model": wanted.model, "encrypted_key": encrypted}
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO ai_model VALUES (1, ?)", (json.dumps(config),))

    def delete(self) -> None:
        with self._database.connect() as connection:
            connection.execute("DELETE FROM ai_model")

    def _kept_key(self, wanted: AiInput) -> str:
        """The stored key, encrypted. Empty when there never was one, which a local server may not need."""
        stored = self._stored()
        if not stored or not stored["encrypted_key"]:
            return ""
        if _origin(stored["url"]) != _origin(wanted.url):
            raise AiRejected(KEY_AGAIN)
        return stored["encrypted_key"]

    def _decrypted(self, encrypted: str) -> str:
        return self._cipher.decrypt(encrypted) if encrypted else ""

    def _stored(self) -> dict | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT config FROM ai_model").fetchone()
        return json.loads(row["config"]) if row else None
