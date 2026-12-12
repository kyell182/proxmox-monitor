import asyncio
import time
from typing import Callable

from history.point import point_of
from history.store import HistoryStore
from sites.model import Site
from sites.snapshot import SiteSnapshot

RECORD_INTERVAL_SECONDS = 60
PRUNE_INTERVAL_SECONDS = 3600
SECONDS_PER_DAY = 86_400


class HistoryRecorder:
    """Writes one point per site per minute, only while the site reports. Old points are removed."""

    def __init__(self, store: HistoryStore, keep_days: int, clock: Callable[[], float] = time.time) -> None:
        self._store = store
        self._keep_seconds = keep_days * SECONDS_PER_DAY
        self._clock = clock
        self._last_prune = 0.0

    def record(self, sites: list[Site]) -> None:
        now = int(self._clock())
        for site in sites:
            if site.agent_online and self._is_due(site.id, now):
                self._store.add(site.id, point_of(site, now))
        self._prune(now)

    def _is_due(self, site_id: str, now: int) -> bool:
        last = self._store.last_time(site_id)
        return last is None or now - last >= RECORD_INTERVAL_SECONDS

    def _prune(self, now: int) -> None:
        if now - self._last_prune < PRUNE_INTERVAL_SECONDS:
            return
        self._store.delete_before(now - self._keep_seconds)
        self._last_prune = now

    async def run(self, snapshot: SiteSnapshot) -> None:
        with snapshot.subscribe() as queue:
            while True:
                sites = await queue.get()
                await asyncio.to_thread(self.record, sites)
