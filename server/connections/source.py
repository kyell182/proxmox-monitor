"""The sites of all connections made in the browser, kept in step with what is saved."""
import asyncio
import logging
from dataclasses import dataclass
from typing import Callable

from connections.model import StoredConnection
from connections.reader import ConnectionReader
from connections.repository import ConnectionRepository
from connections.service import ConnectionService
from history.point import HistoryPoint, LinePoint
from proxmox.client import ProxmoxClient
from proxmox.proxmox_source import ProxmoxSource
from shared.secret_cipher import UnreadableSecretError
from shared.settings import ProxmoxSettings
from sites.model import Site

logger = logging.getLogger(__name__)


@dataclass
class _Open:
    revision: int
    reader: ConnectionReader
    client: ProxmoxClient | None


class ConnectionsSource:
    """The sites of the connections made in the browser. A change there is picked up at the next refresh."""

    def __init__(
        self, repository: ConnectionRepository, service: ConnectionService,
        client_factory: Callable[[ProxmoxSettings], ProxmoxClient] = ProxmoxClient,
    ) -> None:
        self._repository = repository
        self._service = service
        self._client_factory = client_factory
        self._open: dict[str, _Open] = {}

    async def fetch(self) -> list[Site]:
        await self._follow_changes(self._repository.all())
        return list(await asyncio.gather(*(entry.reader.site() for entry in self._open.values())))

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None:
        known = self._open.get(site_id)
        return await known.reader.history(timeframe) if known else None

    async def lines(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None:
        known = self._open.get(site_id)
        return await known.reader.lines(timeframe, subjects) if known else None

    async def close(self) -> None:
        for connection_id in list(self._open):
            await self._drop(connection_id)

    async def _follow_changes(self, stored: list[StoredConnection]) -> None:
        current = {connection.id: connection.revision for connection in stored}
        for connection_id, entry in list(self._open.items()):
            if current.get(connection_id) != entry.revision:
                await self._drop(connection_id)
        for connection in stored:
            if connection.id not in self._open:
                self._open[connection.id] = self._connect(connection)

    def _connect(self, connection: StoredConnection) -> _Open:
        try:
            settings = self._service.settings_of(connection)
            client = self._client_factory(settings)
        except (UnreadableSecretError, ValueError, OSError):
            logger.exception("The connection %s cannot be used", connection.id)
            return _Open(connection.revision, ConnectionReader(connection.id, connection.name, None), None)
        reader = ConnectionReader(connection.id, connection.name, ProxmoxSource(settings, client))
        return _Open(connection.revision, reader, client)

    async def _drop(self, connection_id: str) -> None:
        entry = self._open.pop(connection_id)
        if entry.client:
            await entry.client.close()
