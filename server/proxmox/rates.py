import time
from typing import Callable

BITS_PER_BYTE = 8

Rates = dict[str, tuple[float, float]]


class RateTracker:
    """Proxmox only gives counters that keep growing; speed is the growth between two samples."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._previous: dict[str, tuple[float, float, float]] = {}

    def update(self, resources: list[dict]) -> Rates:
        now = self._clock()
        rates: Rates = {}
        current: dict[str, tuple[float, float, float]] = {}
        for resource in resources:
            if "netin" not in resource:
                continue
            resource_id = resource["id"]
            current[resource_id] = (now, resource["netin"], resource["netout"])
            rates[resource_id] = self._rate(resource_id, current[resource_id])
        self._previous = current
        return rates

    def _rate(self, resource_id: str, sample: tuple[float, float, float]) -> tuple[float, float]:
        before = self._previous.get(resource_id)
        if before is None:
            return (0.0, 0.0)
        seconds = sample[0] - before[0]
        down, up = sample[1] - before[1], sample[2] - before[2]
        # A counter that went down means the guest restarted; there is no honest speed to show.
        if seconds <= 0 or down < 0 or up < 0:
            return (0.0, 0.0)
        return (down * BITS_PER_BYTE / seconds, up * BITS_PER_BYTE / seconds)
