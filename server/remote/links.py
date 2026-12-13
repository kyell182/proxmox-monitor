"""Which proposal of which agent a proposal in the monitor stands for. The monitor gives its own number,
so that one location can never touch the proposals of another."""

from shared.database import Database

SCHEMA = """
CREATE TABLE IF NOT EXISTS ai_remote_links (
    id TEXT PRIMARY KEY, site_id TEXT NOT NULL, remote_id TEXT NOT NULL)
"""


class RemoteLinks:
    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def add(self, proposal_id: str, site_id: str, remote_id: str) -> None:
        with self._database.connect() as connection:
            connection.execute("INSERT INTO ai_remote_links VALUES (?, ?, ?)", (proposal_id, site_id, remote_id))

    def target(self, proposal_id: str) -> tuple[str, str] | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT site_id, remote_id FROM ai_remote_links WHERE id = ?", (proposal_id,)).fetchone()
        return (row["site_id"], row["remote_id"]) if row else None

    def find(self, site_id: str, remote_id: str) -> str | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT id FROM ai_remote_links WHERE site_id = ? AND remote_id = ? ORDER BY rowid DESC",
                                     (site_id, remote_id)).fetchone()
        return row["id"] if row else None
