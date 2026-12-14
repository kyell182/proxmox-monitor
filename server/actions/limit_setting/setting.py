"""How much an AI may ask for at once. What .env says stays; else an administrator types it on the settings
page. No AI tool reaches this."""

import json
from dataclasses import asdict

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.rules.planning import Refusal
from shared.action_limits import ActionLimits
from shared.database import Database

SCHEMA = "CREATE TABLE IF NOT EXISTS action_limits (id INTEGER PRIMARY KEY CHECK (id = 1), limits TEXT NOT NULL)"
FIXED = "De grenzen staan in server/.env (ACTIONS_MAX_...). Haal die regels daar weg om ze hier in te stellen."


class LimitSetting:
    def __init__(self, database: Database, writer: ProxmoxWriter, is_fixed: bool) -> None:
        self._database = database
        self._writer = writer
        self.is_fixed = is_fixed
        with database.connect() as connection:
            connection.execute(SCHEMA)
        if not is_fixed:
            writer.limits = self._stored()

    def current(self) -> ActionLimits:
        return self._writer.limits

    def change(self, limits: ActionLimits) -> None:
        if self.is_fixed:
            raise Refusal(FIXED)
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO action_limits VALUES (1, ?)", (json.dumps(asdict(limits)),))
        self._writer.limits = limits

    def _stored(self) -> ActionLimits:
        with self._database.connect() as connection:
            row = connection.execute("SELECT limits FROM action_limits").fetchone()
        return ActionLimits(**json.loads(row["limits"])) if row else ActionLimits()
