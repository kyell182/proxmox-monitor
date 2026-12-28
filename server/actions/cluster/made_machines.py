"""Which containers the monitor made itself; only those can ever be deleted through it. The network
address of the card is kept too: Proxmox hands a number out again, but never the same card."""

import re

from shared.database import Database

SCHEMA = "CREATE TABLE IF NOT EXISTS ai_machines (vmid INTEGER PRIMARY KEY, name TEXT NOT NULL, mac TEXT NOT NULL)"


def mac_in(config: dict) -> str:
    # A container writes hwaddr=..., a VM names the kind of card: virtio=...
    found = re.search(r"(?:hwaddr|virtio|e1000)=((?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2})", config.get("net0", ""))
    return found.group(1).upper() if found else ""


class MadeMachines:
    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def add(self, vmid: int, name: str, mac: str) -> None:
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO ai_machines VALUES (?, ?, ?)", (vmid, name, mac))

    def is_this(self, vmid: int, name: str, mac: str) -> bool:
        with self._database.connect() as connection:
            row = connection.execute("SELECT name, mac FROM ai_machines WHERE vmid = ?", (vmid,)).fetchone()
        return bool(row) and bool(mac) and (row["name"], row["mac"]) == (name, mac)

    def forget(self, vmid: int) -> None:
        with self._database.connect() as connection:
            connection.execute("DELETE FROM ai_machines WHERE vmid = ?", (vmid,))
