"""Turns what Proxmox says about a disk into a `Disk`."""

import re

from hardware.model import Disk

REALLOCATED, HOURS, REPORTED_UNREADABLE, AIRFLOW, TEMPERATURE, PENDING, OFFLINE_UNREADABLE = 5, 9, 187, 190, 194, 197, 198
# NVMe disks answer with text instead of a table.
NVME_FIELDS = {"temperature": r"Temperature:\s+(\d+)", "power_on_hours": r"Power On Hours:\s+([\d,.]+)",
               "unreadable_sectors": r"Media and Data Integrity Errors:\s+([\d,.]+)"}


def _number(text) -> int | None:
    """The first number: `31 (0 7 38 30 0)` is 31."""
    found = re.match(r"\s*(\d+)", str(text))
    return int(found.group(1)) if found else None


def _table(rows: list[dict]) -> dict:
    raw = {_number(row.get("id")): _number(row.get("raw")) for row in rows}
    unreadable = [raw[key] for key in (REPORTED_UNREADABLE, OFFLINE_UNREADABLE) if raw.get(key) is not None]
    return {
        "temperature": raw.get(TEMPERATURE, raw.get(AIRFLOW)),
        "power_on_hours": raw.get(HOURS),
        "reallocated_sectors": raw.get(REALLOCATED),
        "pending_sectors": raw.get(PENDING),
        "unreadable_sectors": max(unreadable) if unreadable else None,
    }


def _text(text: str) -> dict:
    found = {name: re.search(pattern, text) for name, pattern in NVME_FIELDS.items()}
    return {name: int(re.sub(r"\D", "", match.group(1))) for name, match in found.items() if match}


def parse_disk(node: str, entry: dict, smart: dict) -> Disk:
    wear = entry.get("wearout")
    readings = _table(smart["attributes"]) if smart.get("attributes") else _text(smart.get("text", ""))
    return Disk(
        node=node, device=entry["devpath"], model=entry.get("model", "onbekend"), serial=entry.get("serial", ""),
        size_bytes=entry.get("size", 0), kind=entry.get("type", "unknown"),
        health=smart.get("health") or entry.get("health") or "UNKNOWN",
        life_left_percent=int(wear) if isinstance(wear, (int, float)) else None, **readings,
    )
