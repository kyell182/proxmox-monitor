"""A limit on the number of questions per hour."""
import time
from collections import deque
from typing import Callable

SECONDS_PER_HOUR = 3600


class HourlyLimit:
    """Keeps a stuck page or an eager user from using up the AI cluster."""

    def __init__(self, per_hour: int, now: Callable[[], float] = time.monotonic) -> None:
        self._per_hour = per_hour
        self._now = now
        self._times: deque[float] = deque()

    def take(self) -> bool:
        now = self._now()
        while self._times and now - self._times[0] >= SECONDS_PER_HOUR:
            self._times.popleft()
        if len(self._times) >= self._per_hour:
            return False
        self._times.append(now)
        return True
