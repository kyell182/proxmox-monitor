"""The history of single servers, guests and storages, only for the ones asked for."""
import asyncio
import time
from typing import Callable

from history.point import LinePoint
from proxmox.client import ProxmoxClient

BITS_PER_BYTE = 8
CACHE_SECONDS = 30.0
GUEST_TYPES = ("qemu", "lxc")


def _share(row: dict, used: str, total: str) -> float | None:
    if row.get(used) is None or not row.get(total):
        return None
    return row[used] / row[total]


def _bits(row: dict, key: str) -> float | None:
    return None if row.get(key) is None else row[key] * BITS_PER_BYTE


def _machine_point(row: dict, used: str, total: str) -> LinePoint:
    return LinePoint(
        time=int(row["time"]),
        cpu=row.get("cpu"),
        memory=_share(row, used, total),
        download_bits_per_second=_bits(row, "netin"),
        upload_bits_per_second=_bits(row, "netout"),
    )


def line_point(subject: str, row: dict) -> LinePoint:
    """Proxmox names the figures of a server, a guest and a storage differently."""
    if subject.startswith("storage/"):
        return LinePoint(time=int(row["time"]), storage=_share(row, "used", "total"))
    if subject.startswith("node/"):
        return _machine_point(row, "memused", "memtotal")
    return _machine_point(row, "mem", "maxmem")


def known_paths(resources: list[dict]) -> dict[str, str]:
    """Where Proxmox keeps the history of each subject. Only what is in this list is ever asked."""
    paths: dict[str, str] = {}
    for resource in resources:
        kind, node = resource.get("type"), resource.get("node")
        if kind == "node":
            paths[f"node/{node}"] = f"/nodes/{node}"
        elif kind in GUEST_TYPES:
            paths[resource["id"]] = f"/nodes/{node}/{resource['id']}"
        elif kind == "storage":
            name = resource["storage"]
            key = name if resource.get("shared") else f"{node}/{name}"
            paths.setdefault(f"storage/{key}", f"/nodes/{node}/storage/{name}")
    return paths


class ProxmoxLines:
    """The history of single servers, guests and storages, read only when someone asks for them."""

    def __init__(self, client: ProxmoxClient, site_id: str, clock: Callable[[], float] = time.monotonic) -> None:
        self._client = client
        self._site_id = site_id
        self._clock = clock
        self._cache: dict[tuple[str, str], tuple[float, list[LinePoint]]] = {}

    async def lines(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None:
        if site_id != self._site_id:
            return None
        paths = known_paths(await self._client.cluster_resources())
        asked = [subject for subject in subjects if subject in paths]
        points = await asyncio.gather(*(self._read(subject, paths[subject], timeframe) for subject in asked))
        return dict(zip(asked, points))

    async def _read(self, subject: str, path: str, timeframe: str) -> list[LinePoint]:
        cached = self._cache.get((subject, timeframe))
        if cached and self._clock() - cached[0] < CACHE_SECONDS:
            return cached[1]
        points = [line_point(subject, row) for row in await self._client.rrd_data(path, timeframe)]
        self._cache[(subject, timeframe)] = (self._clock(), points)
        return points
