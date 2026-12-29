"""Ballooning: a VM may give memory back to the server when that runs short, down to a minimum."""

from pydantic import Field

from actions.rules import limits
from actions.rules.planning import Refusal


def minimum_memory_field():
    """Left out: the machine keeps all of its memory."""
    return Field(default=None, ge=limits.MIN_MEMORY_MB, le=limits.MAX_MEMORY_MB)


def check_minimum(minimum_mb: int | None, memory_mb: int) -> None:
    if minimum_mb and minimum_mb > memory_mb:
        raise Refusal(f"Het minimumgeheugen ({minimum_mb} MB) is meer dan het geheugen ({memory_mb} MB).")


def balloon_settings(minimum_mb: int | None) -> dict:
    return {"balloon": minimum_mb} if minimum_mb else {}


def minimum_text(minimum_mb: int | None) -> str:
    return f", minimaal {minimum_mb} MB (ballooning)" if minimum_mb else ""
