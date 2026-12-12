"""Turns a ZFS pool as Proxmox describes it into a `Pool`."""

import re

from hardware.model import Pool

REDUNDANT_NAMES = ("mirror", "raidz", "draid")
# Extra devices next to the data; losing them does not lose the pool.
SIDE_GROUPS = ("logs", "cache", "spares")


def _data_groups(detail: dict, name: str) -> list[dict]:
    """The top-level parts the data is spread over. Losing one of them loses the pool."""
    children = detail.get("children", [])
    root = next((child for child in children if child.get("name") == name), None)
    groups = root.get("children", []) if root else children
    return [group for group in groups if group.get("name") not in SIDE_GROUPS]


def _data_errors(text: str) -> int:
    """`No known data errors` is 0, `143 data errors, use '-v' for a list` is 143."""
    found = re.match(r"\s*(\d+) data errors", text or "")
    return int(found.group(1)) if found else 0


def parse_pool(node: str, entry: dict, detail: dict) -> Pool:
    name = entry["name"]
    groups = _data_groups(detail, name)
    return Pool(
        node=node, name=name, health=entry.get("health", "UNKNOWN"),
        used_bytes=entry.get("alloc", 0), size_bytes=entry.get("size", 0),
        data_errors=_data_errors(detail.get("errors", "")),
        has_redundancy=bool(groups) and all(group.get("name", "").startswith(REDUNDANT_NAMES) for group in groups),
        message=(detail.get("status") or "").strip(),
    )
