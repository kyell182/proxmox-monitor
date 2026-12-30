"""Turns the traffic counters of Proxmox into speeds."""
import time
from dataclasses import dataclass
from typing import Callable

BITS_PER_BYTE = 8
# Proxmox only refreshes its counters about every 10 seconds. Unchanged counters for this long mean no traffic.
STALE_SECONDS = 30.0

Rates = dict[str, tuple[float, float]]
_NO_TRAFFIC = (0.0, 0.0)


@dataclass(frozen=True)
class Sample:
    """The counters at the moment they last changed, and the speed measured from that change."""

    time: float
    netin: float
    netout: float
    rate: tuple[float, float]


class RateTracker:
    """Proxmox only gives counters that keep growing; speed is the growth between two changes."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._samples: dict[str, Sample] = {}

    def update(self, resources: list[dict]) -> Rates:
        now = self._clock()
        samples = {
            resource["id"]: self._next_sample(self._samples.get(resource["id"]), resource, now)
            for resource in resources
            if "netin" in resource
        }
        self._samples = samples
        return {resource_id: sample.rate for resource_id, sample in samples.items()}

    def _next_sample(self, before: Sample | None, resource: dict, now: float) -> Sample:
        netin, netout = resource["netin"], resource["netout"]
        if before is None:
            return Sample(now, netin, netout, _NO_TRAFFIC)
        down, up = netin - before.netin, netout - before.netout
        # A counter that went down means the guest restarted; there is no honest speed to show.
        if down < 0 or up < 0:
            return Sample(now, netin, netout, _NO_TRAFFIC)
        if down == 0 and up == 0:
            return self._unchanged(before, now)
        seconds = now - before.time
        return Sample(now, netin, netout, (down * BITS_PER_BYTE / seconds, up * BITS_PER_BYTE / seconds))

    def _unchanged(self, before: Sample, now: float) -> Sample:
        if now - before.time > STALE_SECONDS:
            return Sample(before.time, before.netin, before.netout, _NO_TRAFFIC)
        return before
