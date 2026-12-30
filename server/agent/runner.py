"""The loop of the agent: read the local Proxmox and report it."""
import asyncio
import logging
import time
from typing import Awaitable, Callable, Protocol

from agent.line_sender import LineReceiver, LineSender, LineSource
from history.point import TIMEFRAMES, HistoryPoint
from sites.model import Site

logger = logging.getLogger(__name__)

MAX_BACKOFF_SECONDS = 60.0
# The graphs of the last hour and day would visibly lag behind with the slower pace of the long ones.
RECENT_TIMEFRAMES = ("hour", "day")
RECENT_HISTORY_SECONDS = 60.0


class LocalSource(LineSource, Protocol):
    async def fetch(self) -> list[Site]: ...

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None: ...


class Monitor(LineReceiver, Protocol):
    async def send_site(self, site: Site) -> dict[str, list[str]]: ...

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
        self._history_sent_at: dict[tuple[str, str], float] = {}
        self._lines = LineSender(source, monitor, clock)

    async def run_once(self) -> None:
        sites = await self._source.fetch()
        wanted = {site.id: await self._monitor.send_site(site) for site in sites}
        for site in sites:
            await self._send_due_history(site.id)
            await self._lines.send(site.id, wanted[site.id] or {})

    def _is_due(self, site_id: str, timeframe: str) -> bool:
        sent_at = self._history_sent_at.get((site_id, timeframe))
        every = min(RECENT_HISTORY_SECONDS, self._history_every) if timeframe in RECENT_TIMEFRAMES else self._history_every
        return sent_at is None or self._clock() - sent_at >= every

    async def _send_due_history(self, site_id: str) -> None:
        for timeframe in TIMEFRAMES:
            if not self._is_due(site_id, timeframe):
                continue
            points = await self._source.history(site_id, timeframe)
            if points is not None:
                await self._monitor.send_history(timeframe, points)
            self._history_sent_at[(site_id, timeframe)] = self._clock()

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
