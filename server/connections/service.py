"""Creating, changing and removing connections, and what is not allowed there."""
import re
from typing import Callable

from connections.model import ConnectionInput, ConnectionView, StoredConnection
from connections.repository import ConnectionRepository
from shared.secret_cipher import SecretCipher, UnreadableSecretError
from shared.settings import ProxmoxSettings


class ConnectionRejected(Exception):
    """The change cannot be made; the message is for the person."""


def slug(name: str, taken: set[str]) -> str:
    """The id of the location, made from its name: `School: ICT` becomes `school-ict`."""
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "locatie"
    candidate, number = base, 1
    while candidate in taken:
        number += 1
        candidate = f"{base}-{number}"
    return candidate


def _settings(stored: StoredConnection, secret: str) -> ProxmoxSettings:
    return ProxmoxSettings(
        url=stored.urls[0], fallback_urls=stored.urls[1:], token_id=stored.token_id, token_secret=secret,
        site_id=stored.id, site_name=stored.name, ca_file=None, ca_pem=stored.ca_pem or None,
        always_on_tag=stored.always_on_tag,
    )


def _record(connection_id: str, wanted: ConnectionInput, encrypted_secret: str, revision: int = 1) -> StoredConnection:
    return StoredConnection(
        id=connection_id, name=wanted.name, urls=tuple(wanted.urls), token_id=wanted.token_id,
        encrypted_secret=encrypted_secret, ca_pem=wanted.ca_pem, always_on_tag=wanted.always_on_tag, revision=revision,
    )


class ConnectionService:
    """The rules for the Proxmox connections made in the browser."""

    def __init__(self, repository: ConnectionRepository, cipher: SecretCipher, taken_ids: Callable[[], set[str]]) -> None:
        self._repository = repository
        self._cipher = cipher
        self._taken_ids = taken_ids

    def views(self) -> list[ConnectionView]:
        return [self._view(stored) for stored in self._repository.all()]

    def create(self, wanted: ConnectionInput) -> ConnectionView:
        if not wanted.token_secret:
            raise ConnectionRejected("Vul het geheim van het token in")
        secret = self._cipher.encrypt(wanted.token_secret)
        return self._store(_record(slug(wanted.name, self._taken_ids()), wanted, secret))

    def update(self, connection_id: str, wanted: ConnectionInput) -> ConnectionView:
        stored = self._existing(connection_id)
        secret = self._cipher.encrypt(wanted.token_secret) if wanted.token_secret else self._kept_secret(stored, wanted)
        return self._store(_record(stored.id, wanted, secret, stored.revision + 1))

    def delete(self, connection_id: str) -> None:
        if not self._repository.delete(connection_id):
            raise ConnectionRejected("Deze verbinding bestaat niet meer")

    def settings_of(self, stored: StoredConnection) -> ProxmoxSettings:
        return _settings(stored, self._cipher.decrypt(stored.encrypted_secret))

    def settings_to_check(self, wanted: ConnectionInput, connection_id: str | None) -> ProxmoxSettings:
        """The settings in the form, before they are saved."""
        secret = wanted.token_secret
        if not secret:
            if connection_id is None:
                raise ConnectionRejected("Vul het geheim van het token in")
            secret = self._cipher.decrypt(self._kept_secret(self._existing(connection_id), wanted))
        return _settings(_record(connection_id or "check", wanted, ""), secret)

    def _existing(self, connection_id: str) -> StoredConnection:
        stored = self._repository.get(connection_id)
        if stored is None:
            raise ConnectionRejected("Deze verbinding bestaat niet meer")
        return stored

    def _kept_secret(self, stored: StoredConnection, wanted: ConnectionInput) -> str:
        """A stored secret is only ever sent to the addresses it was entered for."""
        if not set(wanted.urls) <= set(stored.urls):
            raise ConnectionRejected("Bij een ander adres moet je het geheim van het token opnieuw invullen")
        return stored.encrypted_secret

    def _store(self, stored: StoredConnection) -> ConnectionView:
        self._repository.save(stored)
        return self._view(stored)

    def _view(self, stored: StoredConnection) -> ConnectionView:
        try:
            self._cipher.decrypt(stored.encrypted_secret)
            is_readable = True
        except UnreadableSecretError:
            is_readable = False
        return ConnectionView(
            id=stored.id, name=stored.name, urls=list(stored.urls), token_id=stored.token_id,
            ca_pem=stored.ca_pem, always_on_tag=stored.always_on_tag, secret_readable=is_readable,
        )
