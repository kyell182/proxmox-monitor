"""Stricter than the disk's own "PASSED", which stays green until it is far too late."""

from typing import TYPE_CHECKING, Literal

from shared.api_model import ApiModel

if TYPE_CHECKING:
    from hardware.model import Disk

WARM_CELSIUS = 55
WORN_PERCENT = 10
HEALTHY_ANSWERS = ("PASSED", "OK")


class DiskVerdict(ApiModel):
    level: Literal["bad", "watch", "good", "unknown"]
    reasons: list[str] = []


def _failures(disk: "Disk") -> list[str]:
    found = []
    if disk.health not in (*HEALTHY_ANSWERS, "UNKNOWN"):
        found.append("SMART meldt een fout")
    if disk.unreadable_sectors:
        found.append(f"{disk.unreadable_sectors} onleesbare blokken")
    if disk.pending_sectors:
        found.append(f"{disk.pending_sectors} twijfelachtige blokken")
    return found


def _worries(disk: "Disk") -> list[str]:
    found = []
    if disk.reallocated_sectors:
        found.append(f"{disk.reallocated_sectors} vervangen blokken")
    if disk.temperature is not None and disk.temperature >= WARM_CELSIUS:
        found.append(f"{disk.temperature} °C is te warm")
    if disk.life_left_percent is not None and disk.life_left_percent < WORN_PERCENT:
        found.append(f"nog {disk.life_left_percent}% levensduur")
    return found


def judge_disk(disk: "Disk") -> DiskVerdict:
    failures, worries = _failures(disk), _worries(disk)
    if failures:
        return DiskVerdict(level="bad", reasons=[*failures, *worries])
    if worries:
        return DiskVerdict(level="watch", reasons=worries)
    tells_nothing = disk.health not in HEALTHY_ANSWERS and disk.temperature is None
    return DiskVerdict(level="unknown" if tells_nothing else "good")
