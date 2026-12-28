"""Whether new machines still fit, so that a server or its storage is never filled up. Pure.
Counted when a proposal is made and again before every machine that is made."""

from dataclasses import dataclass

from actions.rules.planning import BYTES_PER_MB, Refusal

# The part of memory and storage that stays free for the server itself.
RESERVE = 0.1
BYTES_PER_GB = 1024**3
UNKNOWN = "Vrij geheugen van de server is niet te zien met dit token, dus niet gecontroleerd of het past."


@dataclass(frozen=True)
class Demand:
    """What new machines ask of one server. Without a storage the disk is not counted."""

    node: str
    memory_mb: int
    storage: str = ""
    disk_gb: int = 0


def _node(resources: list[dict], name: str) -> dict:
    return next((item for item in resources if item.get("type") == "node" and item.get("node") == name), {})


def memory_room(resources: list[dict], name: str) -> int | None:
    """In MB, after the reserve. None when the token cannot see it."""
    node = _node(resources, name)
    if "maxmem" not in node or "mem" not in node:
        return None
    return max(0, int(node["maxmem"] * (1 - RESERVE) - node["mem"]) // BYTES_PER_MB)


def storage_room(resources: list[dict], node: str, storage: str) -> int | None:
    """In GB, after the reserve. None when the token cannot see it."""
    found = next((item for item in resources if item.get("type") == "storage" and item.get("node") == node
                  and item.get("storage") == storage), None)
    if not found or "maxdisk" not in found:
        return None
    return max(0, int(found["maxdisk"] * (1 - RESERVE) - found.get("disk", 0)) // BYTES_PER_GB)


def _check_memory(resources: list[dict], demand: Demand) -> None:
    room = memory_room(resources, demand.node)
    if not demand.memory_mb or room is None:
        return
    if demand.memory_mb > room:
        raise Refusal(f"Past niet op {demand.node}: {demand.memory_mb} MB geheugen nodig, {room} MB beschikbaar "
                      f"({RESERVE:.0%} blijft vrij voor de server). Kies minder of kleinere machines.")


def _check_storage(resources: list[dict], demand: Demand) -> None:
    room = storage_room(resources, demand.node, demand.storage)
    if room is None:
        return
    if demand.disk_gb > room:
        raise Refusal(f"Past niet op {demand.storage}: {demand.disk_gb} GB schijf nodig, {room} GB beschikbaar "
                      f"({RESERVE:.0%} blijft vrij). Kies minder of kleinere machines.")


def require_room(resources: list[dict], demand: Demand) -> None:
    _check_memory(resources, demand)
    _check_storage(resources, demand)


def capacity_warnings(resources: list[dict], demand: Demand) -> list[str]:
    """What fits today but deserves a look: machines that together were promised more memory than there is."""
    node = _node(resources, demand.node)
    if "maxmem" not in node or "mem" not in node:
        return [UNKNOWN]
    given = sum(item.get("maxmem", 0) for item in resources if item.get("type") in ("qemu", "lxc")
                and item.get("node") == demand.node and item.get("status") == "running")
    total = (given // BYTES_PER_MB) + demand.memory_mb
    if not demand.memory_mb or total <= node["maxmem"] // BYTES_PER_MB:
        return []
    return [f"Alle machines op {demand.node} samen krijgen dan {total} MB geheugen, meer dan de server heeft "
            f"({node['maxmem'] // BYTES_PER_MB} MB)."]
