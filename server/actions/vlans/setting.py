"""Which VLANs an AI may choose. What .env says stays; else an administrator types it on the settings page.
No AI tool reaches this."""

import json

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.rules.planning import Refusal
from shared.database import Database

SCHEMA = "CREATE TABLE IF NOT EXISTS allowed_vlans (id INTEGER PRIMARY KEY CHECK (id = 1), vlans TEXT NOT NULL)"
FIXED = "De VLAN's staan in server/.env (ACTIONS_VLANS). Haal die regel daar weg om ze hier in te stellen."


class VlanSetting:
    def __init__(self, database: Database, writer: ProxmoxWriter) -> None:
        self._database = database
        self._writer = writer
        self.is_fixed = bool(writer.vlans)
        with database.connect() as connection:
            connection.execute(SCHEMA)
        if not self.is_fixed:
            writer.vlans = self._stored()

    def current(self) -> list[int]:
        return sorted(self._writer.vlans)

    def change(self, vlans: list[int]) -> None:
        if self.is_fixed:
            raise Refusal(FIXED)
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO allowed_vlans VALUES (1, ?)", (json.dumps(sorted(set(vlans))),))
        self._writer.vlans = frozenset(vlans)

    def _stored(self) -> frozenset[int]:
        with self._database.connect() as connection:
            row = connection.execute("SELECT vlans FROM allowed_vlans").fetchone()
        return frozenset(json.loads(row["vlans"])) if row else frozenset()
