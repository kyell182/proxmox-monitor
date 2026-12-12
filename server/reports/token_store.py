import hashlib
import secrets
import time
from typing import Callable

from shared.database import Database

SITE_ID_PATTERN = r"^[a-z0-9][a-z0-9_-]{0,39}$"

SCHEMA = """
CREATE TABLE IF NOT EXISTS agent_tokens (site_id TEXT PRIMARY KEY, token_hash TEXT NOT NULL UNIQUE, created_at INTEGER NOT NULL)
"""


def hash_token(token: str) -> str:
    """Only this hash is stored, so a leaked database cannot be used to report."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class TokenStore:
    """Which token may report for which site. Revoking works at once."""

    def __init__(self, database: Database, clock: Callable[[], float] = time.time) -> None:
        self._database = database
        self._clock = clock
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def sites(self) -> dict[str, int]:
        """Site id -> when its token was made."""
        with self._database.connect() as connection:
            rows = connection.execute("SELECT site_id, created_at FROM agent_tokens ORDER BY site_id").fetchall()
        return {row["site_id"]: row["created_at"] for row in rows}

    def create(self, site_id: str) -> str:
        """The new token. It is returned only here and cannot be read back later."""
        token = secrets.token_urlsafe(32)
        with self._database.connect() as connection:
            connection.execute("INSERT INTO agent_tokens VALUES (?, ?, ?)", (site_id, hash_token(token), int(self._clock())))
        return token

    def revoke(self, site_id: str) -> bool:
        with self._database.connect() as connection:
            return connection.execute("DELETE FROM agent_tokens WHERE site_id = ?", (site_id,)).rowcount > 0

    def site_for(self, token: str) -> str | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT site_id FROM agent_tokens WHERE token_hash = ?", (hash_token(token),)).fetchone()
        return row["site_id"] if row else None
