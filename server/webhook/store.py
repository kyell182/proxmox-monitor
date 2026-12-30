"""Keeps the address of the webhook and its secret."""
import json
from urllib.parse import urlparse

from shared.database import Database
from shared.secret_cipher import SecretCipher
from webhook.model import WebhookInput, WebhookView

SCHEMA = "CREATE TABLE IF NOT EXISTS webhook (id INTEGER PRIMARY KEY CHECK (id = 1), config TEXT NOT NULL)"
SECRET_AGAIN = "Vul het geheim in: het bewaarde gaat niet naar een ander adres"


class WebhookRejected(Exception):
    """The wanted webhook is not allowed; the message says why, in Dutch."""


def _origin(url: str) -> tuple[str, str]:
    parsed = urlparse(url)
    return parsed.scheme, parsed.netloc


class WebhookStore:
    """The one address that is told things, with its secret encrypted."""

    def __init__(self, database: Database, cipher: SecretCipher) -> None:
        self._database = database
        self._cipher = cipher
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def view(self) -> WebhookView | None:
        stored = self._stored()
        return WebhookView(url=stored["url"], tells_proposals=stored["tells_proposals"]) if stored else None

    def secret(self) -> str:
        """Raises when it was stored with another key."""
        stored = self._stored()
        return self._cipher.decrypt(stored["encrypted_secret"]) if stored else ""

    def save(self, wanted: WebhookInput) -> None:
        config = {**wanted.model_dump(exclude={"secret"}), "encrypted_secret": self._secret_for(wanted)}
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO webhook VALUES (1, ?)", (json.dumps(config),))

    def delete(self) -> None:
        with self._database.connect() as connection:
            connection.execute("DELETE FROM webhook")

    def _secret_for(self, wanted: WebhookInput) -> str:
        if wanted.secret:
            return self._cipher.encrypt(wanted.secret)
        stored = self._stored()
        if not stored or _origin(stored["url"]) != _origin(wanted.url):
            raise WebhookRejected(SECRET_AGAIN)
        return stored["encrypted_secret"]

    def _stored(self) -> dict | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT config FROM webhook").fetchone()
        return json.loads(row["config"]) if row else None
