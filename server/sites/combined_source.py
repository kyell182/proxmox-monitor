"""Puts several sources next to each other as if they were one."""
import asyncio
import logging
import time
from typing import Callable, Protocol

from history.point import HistoryPoint, LinePoint
from sites.model import Site

logger = logging.getLogger(__name__)


class MeasuredSource(Protocol):
    async def fetch(self) -> list[Site]: ...

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None: ...

    async def lines(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None: ...


class CombinedSource:
    """Several sources next to each other, for instance a Proxmox read directly plus agents.
    When one fails, only its own sites turn silent."""

    def __init__(self, sources: list[MeasuredSource], clock: Callable[[], float] = time.monotonic) -> None:
        self._sources = sources
        self._clock = clock
        self._last: list[tuple[float, list[Site]]] = [(clock(), []) for _ in sources]

    async def fetch(self) -> list[Site]:
        results = await asyncio.gather(*(source.fetch() for source in self._sources), return_exceptions=True)
        for index, result in enumerate(results):
            if isinstance(result, BaseException):
                logger.error("A source failed; its sites keep their old figures", exc_info=result)
            else:
                self._last[index] = (self._clock(), result)
        sites = [site for index, result in enumerate(results) for site in self._sites_of(index, result)]
        return self._unique(sites)

    @staticmethod
    def _unique(sites: list[Site]) -> list[Site]:
        """An agent must not add a second copy of a site the server already reads itself."""
        by_id: dict[str, Site] = {}
        for site in sites:
            by_id.setdefault(site.id, site)
        return list(by_id.values())

    def _sites_of(self, index: int, result: list[Site] | BaseException) -> list[Site]:
        if not isinstance(result, BaseException):
            return result
        measured_at, sites = self._last[index]
        elapsed = int(self._clock() - measured_at)
        return [site.model_copy(update={"agent_online": False, "seconds_since_report": site.seconds_since_report + elapsed}) for site in sites]

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None:
        for source in self._sources:
            points = await source.history(site_id, timeframe)
            if points is not None:
                return points
        return None

    async def lines(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None:
        for source in self._sources:
            lines = await source.lines(site_id, timeframe, subjects)
            if lines is not None:
                return lines
        return None
