"""The Dutch words for amounts and durations in the e-mails. Durations instead of clock times,
because the server does not know the time zone of the reader."""

from alerts.planning.tracked import Tracked

MINUTE = 60
HOUR = 60 * MINUTE
DAY = 24 * HOUR


def duration(seconds: float) -> str:
    if seconds < HOUR:
        return f"{max(1, round(seconds / MINUTE))} min"
    if seconds < 2 * DAY:
        return f"{round(seconds / HOUR)} uur"
    return f"{round(seconds / DAY)} dagen"


def lasting(entry: Tracked, now: float) -> str:
    return f"al {duration(now - entry.first_seen)}"


def lasted(entry: Tracked, now: float) -> str:
    ended = entry.gone_since if entry.gone_since is not None else now
    return f"duurde {duration(ended - entry.first_seen)}"


def counted(amount: int, one: str, more: str) -> str:
    return f"{amount} {one if amount == 1 else more}"
