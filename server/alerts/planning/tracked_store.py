"""Keeps the memory of the rules over a restart."""
import json
from dataclasses import asdict

from alerts.planning.memory import RuleMemory
from alerts.planning.tracked import Tracked
from shared.database import Database

SCHEMA = "CREATE TABLE IF NOT EXISTS alert_state (rule_id TEXT PRIMARY KEY, entries TEXT NOT NULL)"


def _memory(stored) -> RuleMemory:
    # The first version stored only the list of problems.
    data = {"entries": stored} if isinstance(stored, list) else stored
    entries = [Tracked(**entry) for entry in data["entries"]]
    return RuleMemory({entry.key: entry for entry in entries}, set(data.get("watched", [])))


class TrackedStore:
    """What each rule already saw and mailed, so a restart does not mail everything again."""

    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def get(self, rule_id: str) -> RuleMemory:
        with self._database.connect() as connection:
            row = connection.execute("SELECT entries FROM alert_state WHERE rule_id = ?", (rule_id,)).fetchone()
        return _memory(json.loads(row["entries"])) if row else RuleMemory()

    def save(self, rule_id: str, memory: RuleMemory) -> None:
        entries = [asdict(entry) for entry in memory.entries.values()]
        config = json.dumps({"entries": entries, "watched": sorted(memory.watched)})
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO alert_state VALUES (?, ?)", (rule_id, config))
