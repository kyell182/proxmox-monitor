"""Every proposal and what became of it; this is also the log of who approved what."""

from actions.model import Proposal
from shared.database import Database

SCHEMA = """
CREATE TABLE IF NOT EXISTS ai_proposals (
    id TEXT PRIMARY KEY, created_at INTEGER NOT NULL, state TEXT NOT NULL, content TEXT NOT NULL)
"""
RECENT = 20


class ProposalStore:
    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def add(self, proposal: Proposal) -> None:
        with self._database.connect() as connection:
            connection.execute("INSERT INTO ai_proposals VALUES (?, ?, ?, ?)",
                               (proposal.id, proposal.created_at, proposal.state, proposal.model_dump_json()))

    def save(self, proposal: Proposal) -> None:
        with self._database.connect() as connection:
            connection.execute("UPDATE ai_proposals SET state = ?, content = ? WHERE id = ?",
                               (proposal.state, proposal.model_dump_json(), proposal.id))

    def claim(self, proposal_id: str, state: str) -> bool:
        """Moves a waiting proposal to another state, only once however often it is asked."""
        with self._database.connect() as connection:
            changed = connection.execute("UPDATE ai_proposals SET state = ? WHERE id = ? AND state = 'waiting'",
                                         (state, proposal_id))
            return changed.rowcount == 1

    def get(self, proposal_id: str) -> Proposal | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT state, content FROM ai_proposals WHERE id = ?", (proposal_id,)).fetchone()
        return _read(row) if row else None

    def recent(self) -> list[Proposal]:
        with self._database.connect() as connection:
            rows = connection.execute(
                "SELECT state, content FROM ai_proposals ORDER BY created_at DESC, rowid DESC LIMIT ?", (RECENT,)).fetchall()
        return [_read(row) for row in rows]


def _read(row) -> Proposal:
    return Proposal.model_validate_json(row["content"]).model_copy(update={"state": row["state"]})
