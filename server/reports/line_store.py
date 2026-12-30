"""The history of single machines of agent sites, asked for only while someone looks."""
import time
from typing import Callable

from history.point import LinePoint

# The web page asks again every minute; a little over two rounds without a question means nobody looks.
WANTED_SECONDS = 150.0
# Far more than one screen shows, and a limit on what a logged-in browser can pile up.
MAX_WANTED_PER_SITE = 200

Key = tuple[str, str, str]


class LineStore:
    """The history per server, guest or storage of agent sites: which ones are being looked at,
    and what the agent sent for them."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._wanted: dict[Key, float] = {}
        self._points: dict[Key, list[LinePoint]] = {}

    def want(self, site_id: str, timeframe: str, subjects: list[str]) -> None:
        self._drop_expired()
        for subject in subjects:
            key = (site_id, timeframe, subject)
            if key in self._wanted or sum(known[0] == site_id for known in self._wanted) < MAX_WANTED_PER_SITE:
                self._wanted[key] = self._clock()

    def wanted(self, site_id: str) -> dict[str, list[str]]:
        """Per period the subjects the agent of this site should send."""
        self._drop_expired()
        asked: dict[str, list[str]] = {}
        for site, timeframe, subject in self._wanted:
            if site == site_id:
                asked.setdefault(timeframe, []).append(subject)
        return asked

    def receive(self, site_id: str, timeframe: str, lines: dict[str, list[LinePoint]]) -> None:
        """Only what was asked for is kept, so an agent cannot fill the memory."""
        for subject, points in lines.items():
            if (site_id, timeframe, subject) in self._wanted:
                self._points[(site_id, timeframe, subject)] = points

    def read(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]]:
        keys = {subject: (site_id, timeframe, subject) for subject in subjects}
        return {subject: self._points[key] for subject, key in keys.items() if key in self._points}

    def forget(self, site_id: str) -> None:
        for key in [key for key in self._wanted if key[0] == site_id]:
            self._remove(key)

    def _drop_expired(self) -> None:
        oldest = self._clock() - WANTED_SECONDS
        for key in [key for key, asked_at in self._wanted.items() if asked_at < oldest]:
            self._remove(key)

    def _remove(self, key: Key) -> None:
        del self._wanted[key]
        self._points.pop(key, None)
