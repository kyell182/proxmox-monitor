"""From what Proxmox answers to the model of the monitor. No calls here, so it is easy to test."""
from proxmox.rates import Rates
from proxmox.topology import Topology
from attention.tags import NO_MONITOR
from sites.model import ClusterNode, Guest, Nic, Site, Storage

GUEST_TYPES = {"qemu": "vm", "lxc": "container"}


def _fraction(used: float, total: float) -> float:
    return used / total if total else 0.0


def is_followed(resource: dict) -> bool:
    return NO_MONITOR not in {tag.lower() for tag in resource_tags(resource)}


def resource_tags(resource: dict) -> set[str]:
    """In lower case, so `AI-Protected` protects as well. Proxmox can answer with a lone space when a guest has no tags."""
    parts = resource.get("tags", "").replace(",", ";").split(";")
    return {tag.strip().lower() for tag in parts if tag.strip()}


def _node(resource: dict) -> ClusterNode:
    return ClusterNode(
        name=resource["node"],
        is_online=resource.get("status") == "online",
        uptime_seconds=int(resource.get("uptime", 0)),
        cpu=resource.get("cpu", 0.0),
        memory=_fraction(resource.get("mem", 0), resource.get("maxmem", 0)),
        threads=int(resource.get("maxcpu", 0)),
        memory_bytes=resource.get("maxmem", 0),
    )


def _guest(resource: dict, rates: Rates, always_on_tag: str, nics: list[Nic]) -> Guest:
    is_running = resource.get("status") == "running"
    down, up = rates.get(resource["id"], (0.0, 0.0))
    return Guest(
        id=resource["id"],
        name=resource.get("name", resource["id"]),
        kind=GUEST_TYPES[resource["type"]],
        node=resource["node"],
        status="running" if is_running else "stopped",
        cpu=resource.get("cpu", 0.0) if is_running else 0.0,
        memory=_fraction(resource.get("mem", 0), resource.get("maxmem", 0)) if is_running else 0.0,
        disk=_fraction(resource.get("disk", 0), resource.get("maxdisk", 0)),
        download_bits_per_second=down if is_running else 0.0,
        upload_bits_per_second=up if is_running else 0.0,
        always_on=always_on_tag.lower() in resource_tags(resource),
        nics=nics,
        uptime_seconds=int(resource.get("uptime", 0)) if is_running else 0,
        tags=sorted(resource_tags(resource) - {always_on_tag.lower()}),
        cores=int(resource.get("maxcpu", 0)),
        memory_bytes=resource.get("maxmem", 0),
        disk_bytes=resource.get("maxdisk", 0),
    )


def _storages(resources: list[dict]) -> list[Storage]:
    """A shared storage is reported once per node, but it is one storage."""
    seen: set[str] = set()
    storages: list[Storage] = []
    for resource in resources:
        name = resource["storage"]
        key = name if resource.get("shared") else f"{resource['node']}/{name}"
        if key in seen:
            continue
        seen.add(key)
        storages.append(Storage(id=key, name=name, used_bytes=resource.get("disk", 0), total_bytes=resource.get("maxdisk", 0)))
    return storages


def _of_type(resources: list[dict], kind: str) -> list[dict]:
    return [resource for resource in resources if resource.get("type") == kind]


def translate(
    resources: list[dict], rates: Rates, site_id: str, site_name: str, always_on_tag: str, topology: Topology | None = None
) -> Site:
    topology = topology or Topology()
    guests = [r for r in resources if r.get("type") in GUEST_TYPES and not r.get("template") and is_followed(r)]
    return Site(
        id=site_id,
        name=site_name,
        agent_online=True,
        seconds_since_report=0,
        nodes=[_node(r) for r in _of_type(resources, "node")],
        storage=_storages(_of_type(resources, "storage")),
        guests=[_guest(r, rates, always_on_tag, topology.nics.get(r["id"], [])) for r in guests],
        bridges=topology.bridges,
    )
