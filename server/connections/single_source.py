"""Makes one connection usable as a source of sites."""
from connections.reader import ConnectionReader
from history.point import HistoryPoint, LinePoint
from sites.model import Site


class SingleSource:
    """One connection as a source of its own. It shows its location as silent, rather than not at all,
    when the Proxmox is already down as the monitor starts; only then can that be reported."""

    def __init__(self, site_id: str, reader: ConnectionReader) -> None:
        self._site_id = site_id
        self._reader = reader

    async def fetch(self) -> list[Site]:
        return [await self._reader.site()]

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None:
        return await self._reader.history(timeframe) if site_id == self._site_id else None

    async def lines(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None:
        return await self._reader.lines(timeframe, subjects) if site_id == self._site_id else None
