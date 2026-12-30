"""Keeps the connections that were made in the browser."""
import json
import sqlite3
from dataclasses import asdict

from connections.model import StoredConnection
from shared.database import Database

# `revision` goes up with every change, so the source knows it has to reconnect.
SCHEMA = """
CREATE TABLE IF NOT EXISTS connections (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, urls TEXT NOT NULL, token_id TEXT NOT NULL,
    encrypted_secret TEXT NOT NULL, ca_pem TEXT NOT NULL, always_on_tag TEXT NOT NULL, revision INTEGER NOT NULL
)
"""
SAVE = """
INSERT OR REPLACE INTO connections
VALUES (:id, :name, :urls, :token_id, :encrypted_secret, :ca_pem, :always_on_tag, :revision)
"""


def _from_row(row: sqlite3.Row) -> StoredConnection:
    return StoredConnection(**{**dict(row), "urls": tuple(json.loads(row["urls"]))})


class ConnectionRepository:
    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def all(self) -> list[StoredConnection]:
        with self._database.connect() as connection:
            rows = connection.execute("SELECT * FROM connections ORDER BY name, id").fetchall()
        return [_from_row(row) for row in rows]

    def get(self, connection_id: str) -> StoredConnection | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT * FROM connections WHERE id = ?", (connection_id,)).fetchone()
        return _from_row(row) if row else None

    def save(self, stored: StoredConnection) -> None:
        with self._database.connect() as connection:
            connection.execute(SAVE, {**asdict(stored), "urls": json.dumps(stored.urls)})

    def delete(self, connection_id: str) -> bool:
        with self._database.connect() as connection:
            return connection.execute("DELETE FROM connections WHERE id = ?", (connection_id,)).rowcount > 0
