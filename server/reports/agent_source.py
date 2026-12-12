import time
from typing import Callable

from history.point import HistoryPoint, LinePoint
from sites.model import Site

STALE_SECONDS = 60


class AgentSource:
    """Sites that agents in other networks report. The server cannot ask them, so a site that
    stops reporting is shown as silent, with its last figures."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._reports: dict[str, tuple[float, Site]] = {}
        self._history: dict[tuple[str, str], list[HistoryPoint]] = {}

    def receive(self, site: Site) -> None:
        self._reports[site.id] = (self._clock(), site)

    def receive_history(self, site_id: str, timeframe: str, points: list[HistoryPoint]) -> None:
        self._history[(site_id, timeframe)] = points

    def forget(self, site_id: str) -> None:
        """Drops a site whose token was revoked, so it does not stay on the page as silent."""
        self._reports.pop(site_id, None)
        for key in [key for key in self._history if key[0] == site_id]:
            del self._history[key]

    def seconds_since(self, site_id: str) -> int | None:
        report = self._reports.get(site_id)
        return int(self._clock() - report[0]) if report else None

    async def fetch(self) -> list[Site]:
        now = self._clock()
        return [self._aged(site, int(now - received_at)) for received_at, site in self._reports.values()]

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None:
        if site_id not in self._reports:
            return None
        return self._history.get((site_id, timeframe), [])

    async def lines(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None:
        """An agent only sends the totals of its site."""
        return {} if site_id in self._reports else None

    @staticmethod
    def _aged(site: Site, seconds: int) -> Site:
        return site.model_copy(update={"agent_online": seconds <= STALE_SECONDS, "seconds_since_report": seconds})
