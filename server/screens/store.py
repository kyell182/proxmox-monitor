import secrets

from screens.model import ScreenInput, ScreenView
from shared.database import Database
from shared.tokens import hash_token, new_token

SCHEMA = "CREATE TABLE IF NOT EXISTS screens (id TEXT PRIMARY KEY, config TEXT NOT NULL, token_hash TEXT UNIQUE)"


def _view(screen_id: str, config: str) -> ScreenView:
    return ScreenView(id=screen_id, **ScreenInput.model_validate_json(config).model_dump())


class ScreenStore:
    """The screens and the hash of the link of each one."""

    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def all(self) -> list[ScreenView]:
        with self._database.connect() as connection:
            rows = connection.execute("SELECT id, config FROM screens").fetchall()
        return sorted((_view(row["id"], row["config"]) for row in rows), key=lambda screen: screen.name.lower())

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
            changed = connection.execute("UPDATE screens SET token_hash = ? WHERE id = ?", (hash_token(token), screen_id)).rowcount
        return token if changed else None

    def by_token(self, token: str) -> ScreenView | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT id, config FROM screens WHERE token_hash = ?", (hash_token(token),)).fetchone()
        return _view(row["id"], row["config"]) if row else None
