"""The traffic between guests that was reported last. Kept in memory only."""
import time
from typing import Callable

from sites.model import Flow

# The collector reports every 10 seconds; older figures would show talk that has ended.
FRESH_SECONDS = 30


class FlowStore:
    """The latest traffic between guests, as each node of a site reported it."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._reports: dict[tuple[str, str], tuple[float, list[Flow]]] = {}

    def receive(self, site_id: str, node: str, flows: list[Flow]) -> None:
        self._reports[(site_id, node)] = (self._clock(), flows)

    def flows(self, site_id: str) -> list[Flow]:
        """Traffic between two nodes is seen by both, so the highest figure counts, not the sum."""
        highest: dict[tuple[str, str], Flow] = {}
        now = self._clock()
        for (site, _), (received_at, flows) in self._reports.items():
            if site != site_id or now - received_at > FRESH_SECONDS:
                continue
            for flow in flows:
                key = (flow.source, flow.target)
                if key not in highest or flow.bits_per_second > highest[key].bits_per_second:
                    highest[key] = flow
        return list(highest.values())
