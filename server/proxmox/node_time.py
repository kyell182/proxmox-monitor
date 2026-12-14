"""In which time zone a location is, as its own Proxmox says. So no setting and no time zone tables are needed."""

import logging
import time
from dataclasses import dataclass
from typing import Callable

from proxmox.client import ProxmoxClient

logger = logging.getLogger(__name__)

# Long enough to spare Proxmox, short enough to follow the change to summer time.
CACHE_SECONDS = 600
SECONDS_PER_MINUTE = 60


@dataclass(frozen=True)
class NodeTime:
    time_zone: str | None = None
    # How far the clock there is ahead of UTC.
    utc_offset_minutes: int | None = None


class NodeTimeReader:
    def __init__(self, client: ProxmoxClient, clock: Callable[[], float] = time.monotonic) -> None:
        self._client = client
        self._clock = clock
        self._cached = NodeTime()
        self._read_at: float | None = None

    async def read(self, resources: list[dict]) -> NodeTime:
        if self._read_at is not None and self._clock() - self._read_at < CACHE_SECONDS:
            return self._cached
        self._cached = await self._ask(resources)
        self._read_at = self._clock()
        return self._cached

    async def _ask(self, resources: list[dict]) -> NodeTime:
        """The servers of one location share a time zone, so the first that answers will do."""
        for node in (r["node"] for r in resources if r.get("type") == "node" and r.get("status") == "online"):
            try:
                told = await self._client.node_time(node)
                offset = round((told["localtime"] - told["time"]) / SECONDS_PER_MINUTE)
                return NodeTime(told.get("timezone"), offset)
            except Exception:
                logger.exception("Reading the time of %s failed", node)
        return NodeTime()
