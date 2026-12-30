"""Keeps a failing channel from being tried over and over."""

class RetryPause:
    """Keeps quiet for a while after a delivery that failed."""

    def __init__(self, seconds: float) -> None:
        self._seconds = seconds
        self._until = 0.0

    def is_waiting(self, now: float) -> bool:
        return now < self._until

    def start(self, now: float) -> None:
        self._until = now + self._seconds
