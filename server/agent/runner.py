import asyncio
import logging
import time
from typing import Awaitable, Callable, Protocol

from history.point import TIMEFRAMES, HistoryPoint
from sites.model import Site

logger = logging.getLogger(__name__)

MAX_BACKOFF_SECONDS = 60.0


class LocalSource(Protocol):
    async def fetch(self) -> list[Site]: ...

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None: ...


class Monitor(Protocol):
    async def send_site(self, site: Site) -> None: ...

    async def send_history(self, timeframe: str, points: list[HistoryPoint]) -> None: ...


class AgentRunner:
    """Asks the local Proxmox and sends the answer to the monitor, again and again."""

    def __init__(
        self,
        source: LocalSource,
        monitor: Monitor,
        interval_seconds: float,
        history_seconds: float,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self._source = source
        self._monitor = monitor
        self._interval = interval_seconds
        self._history_every = history_seconds
        self._clock = clock
        self._sleep = sleep
        self._history_sent_at: float | None = None

    async def run_once(self) -> None:
        sites = await self._source.fetch()
        for site in sites:
            await self._monitor.send_site(site)
        if self._history_is_due():
            await self._send_history(sites)

    def _history_is_due(self) -> bool:
        return self._history_sent_at is None or self._clock() - self._history_sent_at >= self._history_every

    async def _send_history(self, sites: list[Site]) -> None:
        for site in sites:
            for timeframe in TIMEFRAMES:
                points = await self._source.history(site.id, timeframe)
                if points is not None:
                    await self._monitor.send_history(timeframe, points)
        self._history_sent_at = self._clock()

    async def run_forever(self) -> None:
        delay = self._interval
        while True:
            try:
                await self.run_once()
                delay = self._interval
            except Exception:
                logger.exception("Reporting failed; trying again in %.0f seconds", delay)
                delay = min(delay * 2, MAX_BACKOFF_SECONDS)
            await self._sleep(delay)
