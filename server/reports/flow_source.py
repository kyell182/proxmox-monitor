"""Lays the traffic between guests over the sites."""
from history.point import HistoryPoint, LinePoint
from reports.flow_store import FlowStore
from sites.combined_source import MeasuredSource
from sites.model import Site


class FlowSource:
    """Adds the reported traffic between guests to the sites of another source."""

    def __init__(self, source: MeasuredSource, store: FlowStore) -> None:
        self._source = source
        self._store = store

    async def fetch(self) -> list[Site]:
        sites = await self._source.fetch()
        return [site.model_copy(update={"flows": self._store.flows(site.id)}) for site in sites]

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None:
        return await self._source.history(site_id, timeframe)

    async def lines(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None:
        return await self._source.lines(site_id, timeframe, subjects)
