import json
from dataclasses import asdict

from alerts.tracked import Tracked
from shared.database import Database

SCHEMA = "CREATE TABLE IF NOT EXISTS alert_state (rule_id TEXT PRIMARY KEY, entries TEXT NOT NULL)"


class TrackedStore:
    """What each rule already saw and mailed, so a restart does not mail everything again."""

    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def get(self, rule_id: str) -> dict[str, Tracked]:
        with self._database.connect() as connection:
            row = connection.execute("SELECT entries FROM alert_state WHERE rule_id = ?", (rule_id,)).fetchone()
        entries = [Tracked(**entry) for entry in json.loads(row["entries"])] if row else []
        return {entry.key: entry for entry in entries}

    def save(self, rule_id: str, entries: dict[str, Tracked]) -> None:
        config = json.dumps([asdict(entry) for entry in entries.values()])
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO alert_state VALUES (?, ?)", (rule_id, config))
