"""Every proposal and what became of it; this is also the log of who approved what."""

from actions.proposal.model import Proposal
from shared.database import Database

SCHEMA = """
CREATE TABLE IF NOT EXISTS {table} (
    id TEXT PRIMARY KEY, created_at INTEGER NOT NULL, state TEXT NOT NULL, content TEXT NOT NULL)
"""
RECENT = 20
# Counted apart, so that rejected attempts never push waiting proposals out of sight.
RECENT_BLOCKED = 10


def newest(proposals: list[Proposal]) -> list[Proposal]:
    """Of a list that is newest first."""
    blocked = [proposal for proposal in proposals if proposal.state == "blocked"][:RECENT_BLOCKED]
    others = [proposal for proposal in proposals if proposal.state != "blocked"][:RECENT]
    return sorted([*others, *blocked], key=lambda proposal: proposal.created_at, reverse=True)


class ProposalStore:
    def __init__(self, database: Database, table: str = "ai_proposals") -> None:
        """The table is a name from the code, never from a request."""
        self.database = database
        self._table = table
        with database.connect() as connection:
            connection.execute(SCHEMA.format(table=table))

    def add(self, proposal: Proposal) -> None:
        with self.database.connect() as connection:
            connection.execute(f"INSERT INTO {self._table} VALUES (?, ?, ?, ?)",
                               (proposal.id, proposal.created_at, proposal.state, proposal.model_dump_json()))

    def save(self, proposal: Proposal) -> None:
        with self.database.connect() as connection:
            connection.execute(f"UPDATE {self._table} SET state = ?, content = ? WHERE id = ?",
                               (proposal.state, proposal.model_dump_json(), proposal.id))

    def claim(self, proposal_id: str, state: str) -> bool:
        """Moves a waiting proposal to another state, only once however often it is asked."""
        with self.database.connect() as connection:
            changed = connection.execute(f"UPDATE {self._table} SET state = ? WHERE id = ? AND state = 'waiting'",
                                         (state, proposal_id))
            return changed.rowcount == 1

    def get(self, proposal_id: str) -> Proposal | None:
        with self.database.connect() as connection:
            row = connection.execute(f"SELECT state, content FROM {self._table} WHERE id = ?", (proposal_id,)).fetchone()
        return _read(row) if row else None

    def running(self) -> list[Proposal]:
        with self.database.connect() as connection:
            rows = connection.execute(f"SELECT state, content FROM {self._table} WHERE state = 'running'").fetchall()
        return [_read(row) for row in rows]

    def recent(self) -> list[Proposal]:
        query = (f"SELECT state, content FROM {self._table} WHERE (state = 'blocked') = ? "
                 "ORDER BY created_at DESC, rowid DESC LIMIT ?")
        with self.database.connect() as connection:
            rows = [*connection.execute(query, (False, RECENT)), *connection.execute(query, (True, RECENT_BLOCKED))]
        return sorted((_read(row) for row in rows), key=lambda proposal: proposal.created_at, reverse=True)


def _read(row) -> Proposal:
    return Proposal.model_validate_json(row["content"]).model_copy(update={"state": row["state"]})
