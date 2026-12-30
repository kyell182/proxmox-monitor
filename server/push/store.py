"""Keeps the push settings and devices."""
import json

from push.keys import new_key_pair
from push.model import Device
from shared.database import Database
from shared.secret_cipher import SecretCipher

SCHEMA = (
    "CREATE TABLE IF NOT EXISTS push_state (id INTEGER PRIMARY KEY CHECK (id = 1), config TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS push_devices (endpoint TEXT PRIMARY KEY, config TEXT NOT NULL)",
)


class PushStore:
    """Whether push is on, the key pair (private half encrypted) and the devices that asked for messages."""

    def __init__(self, database: Database, cipher: SecretCipher) -> None:
        self._database = database
        self._cipher = cipher
        with database.connect() as connection:
            for statement in SCHEMA:
                connection.execute(statement)

    def is_enabled(self) -> bool:
        return self._state().get("is_enabled", False)

    def public_key(self) -> str:
        return self._state().get("public_key", "")

    def private_key(self) -> str:
        """Raises when it was stored with another key."""
        return self._cipher.decrypt(self._state()["encrypted_private_key"])

    def switch(self, is_enabled: bool) -> None:
        state = self._state()
        # The pair is made once; a new one would cut off every device.
        if is_enabled and "public_key" not in state:
            private, public = new_key_pair()
            state |= {"public_key": public, "encrypted_private_key": self._cipher.encrypt(private)}
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO push_state VALUES (1, ?)",
                               (json.dumps({**state, "is_enabled": is_enabled}),))

    def devices(self) -> list[Device]:
        with self._database.connect() as connection:
            rows = connection.execute("SELECT config FROM push_devices").fetchall()
        return [Device.model_validate_json(row["config"]) for row in rows]

    def add(self, device: Device) -> None:
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO push_devices VALUES (?, ?)",
                               (device.endpoint, device.model_dump_json()))

    def remove(self, endpoint: str) -> None:
        with self._database.connect() as connection:
            connection.execute("DELETE FROM push_devices WHERE endpoint = ?", (endpoint,))

    def _state(self) -> dict:
        with self._database.connect() as connection:
            row = connection.execute("SELECT config FROM push_state").fetchone()
        return json.loads(row["config"]) if row else {}
