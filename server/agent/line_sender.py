"""Sends the graphs of single machines that someone is looking at."""
import logging
import time
from typing import Callable, Protocol

from history.point import LinePoint

logger = logging.getLogger(__name__)

# The same pace as the graphs of the page, which ask again every minute.
RESEND_SECONDS = 60.0
# Every subject is a question to Proxmox, so they are asked a few at a time.
GROUP_SIZE = 6


class LineSource(Protocol):
    async def lines(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None: ...


class LineReceiver(Protocol):
    async def send_lines(self, timeframe: str, lines: dict[str, list[LinePoint]]) -> None: ...


class LineSender:
    """Sends the history of the servers, guests and storages that someone is looking at on the monitor."""

    def __init__(self, source: LineSource, monitor: LineReceiver, clock: Callable[[], float] = time.monotonic) -> None:
        self._source = source
        self._monitor = monitor
        self._clock = clock
        self._sent_at: dict[tuple[str, str, str], float] = {}

    async def send(self, site_id: str, wanted: dict[str, list[str]]) -> None:
        self._forget_unwanted(site_id, wanted)
        for timeframe, subjects in wanted.items():
            due = [subject for subject in subjects if self._is_due((site_id, timeframe, subject))]
            for start in range(0, len(due), GROUP_SIZE):
                await self._send_group(site_id, timeframe, due[start:start + GROUP_SIZE])

    def _is_due(self, key: tuple[str, str, str]) -> bool:
        sent_at = self._sent_at.get(key)
        return sent_at is None or self._clock() - sent_at >= RESEND_SECONDS

    def _forget_unwanted(self, site_id: str, wanted: dict[str, list[str]]) -> None:
        """What is asked again later, for instance after the monitor restarted, is sent at once."""
        for key in [key for key in self._sent_at if key[0] == site_id and key[2] not in wanted.get(key[1], [])]:
            del self._sent_at[key]

    async def _send_group(self, site_id: str, timeframe: str, subjects: list[str]) -> None:
        try:
            lines = await self._source.lines(site_id, timeframe, subjects)
            if lines:
                await self._monitor.send_lines(timeframe, lines)
        except Exception:
            # The graphs are extra; the live figures must keep coming.
            logger.exception("Could not send the graphs of %s; trying again next round", ", ".join(subjects))
            return
        for subject in subjects:
            self._sent_at[(site_id, timeframe, subject)] = self._clock()
