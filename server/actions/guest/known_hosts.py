"""Which container answered the first time. A script only goes to that same one again."""

from shared.database import Database

SCHEMA = "CREATE TABLE IF NOT EXISTS ai_hosts (vmid INTEGER PRIMARY KEY, mac TEXT NOT NULL, fingerprint TEXT NOT NULL)"


class KnownHosts:
    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def trusts(self, vmid: int, mac: str, fingerprint: str) -> bool:
        """The first time it is remembered. Another network card means another machine with the old number."""
        with self._database.connect() as connection:
            row = connection.execute("SELECT mac, fingerprint FROM ai_hosts WHERE vmid = ?", (vmid,)).fetchone()
            if row and row["mac"] == mac:
                return row["fingerprint"] == fingerprint
            connection.execute("INSERT OR REPLACE INTO ai_hosts VALUES (?, ?, ?)", (vmid, mac, fingerprint))
        return True
