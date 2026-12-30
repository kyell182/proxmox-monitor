"""Keeps the settings of the mail server."""
import json

from alerts.model import MailServer, MailServerInput, MailServerView
from shared.database import Database
from shared.secret_cipher import SecretCipher

SCHEMA = "CREATE TABLE IF NOT EXISTS mail_server (id INTEGER PRIMARY KEY CHECK (id = 1), config TEXT NOT NULL)"
LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")
UNENCRYPTED = "Zonder versleuteling gaat het wachtwoord leesbaar over het netwerk; kies STARTTLS of TLS"
PASSWORD_AGAIN = "Vul het wachtwoord opnieuw in: het bewaarde gaat niet naar een andere server of gebruiker"


class MailRejected(Exception):
    """The wanted mail settings are not allowed; the message says why, in Dutch."""


class MailStore:
    """The one mail server, with its password encrypted."""

    def __init__(self, database: Database, cipher: SecretCipher) -> None:
        self._database = database
        self._cipher = cipher
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def view(self) -> MailServerView | None:
        stored = self._stored()
        if stored is None:
            return None
        encrypted = stored.pop("encrypted_password")
        return MailServerView(**stored, has_password=bool(encrypted))

    def server(self) -> MailServer | None:
        """With the password, to send with. Raises when it was stored with another key."""
        stored = self._stored()
        if stored is None:
            return None
        encrypted = stored.pop("encrypted_password")
        return MailServer(**stored, password=self._cipher.decrypt(encrypted) if encrypted else "")

    def save(self, wanted: MailServerInput) -> None:
        encrypted = self._password_for(wanted)
        if encrypted and wanted.security == "none" and wanted.host not in LOCAL_HOSTS:
            raise MailRejected(UNENCRYPTED)
        config = {**wanted.model_dump(exclude={"password"}), "encrypted_password": encrypted}
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO mail_server VALUES (1, ?)", (json.dumps(config),))

    def _password_for(self, wanted: MailServerInput) -> str:
        if wanted.password:
            return self._cipher.encrypt(wanted.password)
        stored = self._stored()
        if not stored or not stored["encrypted_password"] or not wanted.username:
            return ""
        if (stored["host"], stored["port"], stored["username"]) != (wanted.host, wanted.port, wanted.username):
            raise MailRejected(PASSWORD_AGAIN)
        return stored["encrypted_password"]

    def _stored(self) -> dict | None:
        with self._database.connect() as connection:
            row = connection.execute("SELECT config FROM mail_server").fetchone()
        return json.loads(row["config"]) if row else None
