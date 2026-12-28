"""Counts rejected proposals, so that the first AI cannot keep adjusting. The monitor counts, never an AI."""

import time
from typing import Callable, Protocol

WINDOW_SECONDS = 600


class Tally(Protocol):
    def used(self) -> int: ...

    def add(self) -> None: ...

    def passed(self) -> None: ...


class QuestionTally:
    """For one question to the assistant: everything that was rejected while answering it."""

    def __init__(self) -> None:
        self._rejected = 0

    def used(self) -> int:
        return self._rejected

    def add(self) -> None:
        self._rejected += 1

    def passed(self) -> None:
        """A later job in the same question does not get new attempts."""


class RecentTallies:
    """Programs ask no questions: there it counts per kind of action, within ten minutes."""

    def __init__(self, now: Callable[[], float] = time.monotonic) -> None:
        self._now = now
        self._rejected: dict[tuple[str, str], list[float]] = {}

    def of(self, asked_by: str, kind: str) -> "RecentTally":
        return RecentTally(self, (asked_by, kind))

    def recent(self, key: tuple[str, str]) -> list[float]:
        fresh = [moment for moment in self._rejected.get(key, []) if self._now() - moment < WINDOW_SECONDS]
        self._rejected[key] = fresh
        return fresh

    def add(self, key: tuple[str, str]) -> None:
        self._rejected[key] = [*self.recent(key), self._now()]

    def clear(self, key: tuple[str, str]) -> None:
        self._rejected.pop(key, None)


class RecentTally:
    def __init__(self, book: RecentTallies, key: tuple[str, str]) -> None:
        self._book = book
        self._key = key

    def used(self) -> int:
        return len(self._book.recent(self._key))

    def add(self) -> None:
        self._book.add(self._key)

    def passed(self) -> None:
        self._book.clear(self._key)
