"""Which guest hangs on which bridge and VLAN, for the map."""
import logging
import re
import time
from dataclasses import dataclass, field
from typing import Callable

from proxmox.client import ProxmoxClient
from sites.model import Bridge, Nic

logger = logging.getLogger(__name__)

# Every card of every guest is one question to Proxmox, so this is not asked with every refresh.
CACHE_SECONDS = 60
GUEST_KINDS = ("qemu", "lxc")
NIC_KEY = re.compile(r"net\d+")


@dataclass
class Topology:
    """How the guests are wired: the bridges of each node and the network cards of each guest."""

    bridges: list[Bridge] = field(default_factory=list)
    nics: dict[str, list[Nic]] = field(default_factory=dict)


def static_ip(address: str | None) -> str | None:
    """`192.168.0.10/24` to `192.168.0.10`. `dhcp` and `manual` say nothing about the address."""
    if not address or address in ("dhcp", "manual"):
        return None
    return address.split("/")[0]


def parse_nic(value: str, addresses: dict[str, str] | None = None) -> Nic | None:
    """Reads a Proxmox card line such as `virtio=AA:BB,bridge=vmbr0,tag=10` or `name=eth0,bridge=vmbr0`."""
    options = dict(part.split("=", 1) for part in value.split(",") if "=" in part)
    bridge = options.get("bridge")
    if not bridge:
        return None
    tag = options.get("tag")
    ip = static_ip(options.get("ip")) or (addresses or {}).get(options.get("name", ""))
    return Nic(bridge=bridge, vlan=int(tag) if tag and tag.isdigit() else None, ip=ip, trunks=options.get("trunks") or None)


def parse_nics(config: dict, addresses: dict[str, str] | None = None) -> list[Nic]:
    cards = [parse_nic(value, addresses) for key, value in sorted(config.items()) if NIC_KEY.fullmatch(key)]
    return [card for card in cards if card]


def _bridge(node: str, entry: dict) -> Bridge:
    ports = entry.get("bridge_ports", "").split()
    return Bridge(id=f"{node}/{entry['iface']}", name=entry["iface"], node=node, ports=ports, address=entry.get("cidr"))


class TopologyReader:
    """Reads the wiring. It rarely changes, so it is cached instead of asked for every refresh."""

    def __init__(self, client: ProxmoxClient, clock: Callable[[], float] = time.monotonic) -> None:
        self._client = client
        self._clock = clock
        self._cached = Topology()
        self._read_at: float | None = None

    async def read(self, resources: list[dict]) -> Topology:
        if self._read_at is not None and self._clock() - self._read_at < CACHE_SECONDS:
            return self._cached
        self._cached = await self._read_all(resources)
        self._read_at = self._clock()
        return self._cached

    async def _read_all(self, resources: list[dict]) -> Topology:
        nodes = [r["node"] for r in resources if r.get("type") == "node" and r.get("status") == "online"]
        guests = [r for r in resources if r.get("type") in GUEST_KINDS and not r.get("template")]
        bridges = [bridge for node in nodes for bridge in await self._bridges(node)]
        nics = {guest["id"]: await self._nics(guest) for guest in guests}
        return Topology(bridges=bridges, nics=nics)

    async def _bridges(self, node: str) -> list[Bridge]:
        try:
            entries = await self._client.node_network(node)
        except Exception:
            logger.exception("Reading the bridges of %s failed", node)
            return []
        return [_bridge(node, entry) for entry in entries if entry.get("type") == "bridge"]

    async def _nics(self, guest: dict) -> list[Nic]:
        try:
            config = await self._client.guest_config(guest["node"], guest["type"], guest["vmid"])
        except Exception:
            logger.exception("Reading the network cards of %s failed", guest["id"])
            return []
        return parse_nics(config, await self._addresses(guest))

    async def _addresses(self, guest: dict) -> dict[str, str]:
        """The addresses a running container really has, which is the only way to know a DHCP one."""
        if guest["type"] != "lxc" or guest.get("status") != "running":
            return {}
        try:
            interfaces = await self._client.container_interfaces(guest["node"], guest["vmid"])
        except Exception:
            logger.exception("Reading the addresses of %s failed", guest["id"])
            return {}
        found = {entry["name"]: static_ip(entry.get("inet")) for entry in interfaces}
        return {name: ip for name, ip in found.items() if ip}
