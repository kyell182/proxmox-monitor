"""Keeps the screens and their links."""
import secrets

from screens.model import ScreenInput, ScreenView
from shared.database import Database
from shared.secret_cipher import SecretCipher, UnreadableSecretError
from shared.tokens import hash_token, new_token

SCHEMA = "CREATE TABLE IF NOT EXISTS screens (id TEXT PRIMARY KEY, config TEXT NOT NULL, token_hash TEXT UNIQUE, token_secret TEXT)"


def _view(screen_id: str, config: str, secret: str | None = None) -> ScreenView:
    fields = ScreenInput.model_validate_json(config).model_dump()
    return ScreenView(id=screen_id, can_copy_link=secret is not None, **fields)


class ScreenStore:
    """The screens and the link of each one: a hash to recognise it, and encrypted to copy it again."""

    def __init__(self, database: Database, cipher: SecretCipher) -> None:
        self._database = database
        self._cipher = cipher
        with database.connect() as connection:
            connection.execute(SCHEMA)
            # Databases from before links could be copied lack the column.
            if "token_secret" not in [column["name"] for column in connection.execute("PRAGMA table_info(screens)")]:
                connection.execute("ALTER TABLE screens ADD COLUMN token_secret TEXT")

    def all(self) -> list[ScreenView]:
        with self._database.connect() as connection:
            rows = connection.execute("SELECT id, config, token_secret FROM screens").fetchall()
        views = (_view(row["id"], row["config"], row["token_secret"]) for row in rows)
        return sorted(views, key=lambda screen: screen.name.lower())

    def add(self, wanted: ScreenInput) -> ScreenView:
        screen_id = secrets.token_hex(4)
        with self._database.connect() as connection:
            connection.execute("INSERT INTO screens (id, config) VALUES (?, ?)", (screen_id, wanted.model_dump_json()))
        return _view(screen_id, wanted.model_dump_json())

    def change(self, screen_id: str, wanted: ScreenInput) -> ScreenView | None:
        """The link stays valid, so a screen that is already running picks up the change."""
        config = wanted.model_dump_json()
        with self._database.connect() as connection:
            changed = connection.execute("UPDATE screens SET config = ? WHERE id = ?", (config, screen_id)).rowcount
        return _view(screen_id, config) if changed else None

    def delete(self, screen_id: str) -> bool:
        with self._database.connect() as connection:
            return connection.execute("DELETE FROM screens WHERE id = ?", (screen_id,)).rowcount > 0

    def issue_link(self, screen_id: str) -> str | None:
        """A new key for the screen; the previous link stops working."""
        token = new_token()
        with self._database.connect() as connection:
            changed = connection.execute(
                "UPDATE screens SET token_hash = ?, token_secret = ? WHERE id = ?",
                (hash_token(token), self._cipher.encrypt(token), screen_id),
            ).rowcount
        return token if changed else None

    def current_link(self, screen_id: str) -> str | None:
        """The key in use, or None when it was made before keys were kept or with another encryption key."""
        with self._database.connect() as connection:
            row = connection.execute("SELECT token_secret FROM screens WHERE id = ?", (screen_id,)).fetchone()
        try:
            return self._cipher.decrypt(row["token_secret"]) if row and row["token_secret"] else None
        except UnreadableSecretError:
            return None

    def by_token(self, token: str) -> ScreenView | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT id, config FROM screens WHERE token_hash = ?", (hash_token(token),)).fetchone()
        return _view(row["id"], row["config"]) if row else None
