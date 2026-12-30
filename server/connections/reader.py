"""Reads one Proxmox without letting a slow one hold up the others."""
import asyncio
import logging
import time
from typing import Callable

from history.point import HistoryPoint, LinePoint
from sites.combined_source import MeasuredSource
from sites.model import Site

logger = logging.getLogger(__name__)

# A cluster that answers slowly must not hold up the figures of the others.
PATIENCE_SECONDS = 3.0


class ConnectionReader:
    """Reads one connection and keeps its last figures, to show them when it stops answering.
    Without a source (its secret cannot be read) the location stays silent."""

    def __init__(self, site_id: str, name: str, source: MeasuredSource | None, clock: Callable[[], float] = time.monotonic) -> None:
        self._source = source
        self._clock = clock
        self._site = Site(id=site_id, name=name, agent_online=False, seconds_since_report=0, nodes=[], storage=[], guests=[])
        self._measured_at = clock()
        self._is_answering = False
        self._has_reported_failure = False
        self._task: asyncio.Task | None = None

    async def site(self) -> Site:
        if self._source and (self._task is None or self._task.done()):
            self._task = asyncio.create_task(self._measure())
        if self._task:
            await asyncio.wait({self._task}, timeout=PATIENCE_SECONDS)
        if self._is_answering:
            return self._site
        silent_for = int(self._clock() - self._measured_at)
        return self._site.model_copy(update={"agent_online": False, "seconds_since_report": silent_for})

    async def history(self, timeframe: str) -> list[HistoryPoint] | None:
        return await self._source.history(self._site.id, timeframe) if self._source else []

    async def lines(self, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None:
        return await self._source.lines(self._site.id, timeframe, subjects) if self._source else {}

    async def _measure(self) -> None:
        try:
            self._site = (await self._source.fetch())[0]
            self._measured_at = self._clock()
            self._is_answering = True
            self._has_reported_failure = False
        except Exception:
            # Once per outage: a cluster that is down would else fill the log every few seconds.
            if not self._has_reported_failure:
                logger.exception("Reading %s failed; keeping the old figures", self._site.id)
            self._has_reported_failure = True
            self._is_answering = False
