"""The history that Proxmox keeps itself, added up to one line per location."""
import asyncio
import time
from typing import Callable

from history.point import HistoryPoint
from proxmox.client import ProxmoxClient

BITS_PER_BYTE = 8
CACHE_SECONDS = 30.0


def _values(rows: list[dict], key: str) -> dict[int, float]:
    return {int(row["time"]): row[key] for row in rows if row.get(key) is not None}


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _sum_at(series: list[dict[int, float]], moment: int) -> float:
    return sum(values.get(moment, 0.0) for values in series)


def merge(node_rows: list[list[dict]], storage_rows: list[list[dict]]) -> list[HistoryPoint]:
    """Joins the history of all nodes and storages into one line per site, moment by moment."""
    cpu = [_values(rows, "cpu") for rows in node_rows]
    mem_used = [_values(rows, "memused") for rows in node_rows]
    mem_total = [_values(rows, "memtotal") for rows in node_rows]
    net_in = [_values(rows, "netin") for rows in node_rows]
    net_out = [_values(rows, "netout") for rows in node_rows]
    used = [_values(rows, "used") for rows in storage_rows]
    total = [_values(rows, "total") for rows in storage_rows]
    io_wait = [_values(rows, "iowait") for rows in node_rows]
    swap_used = [_values(rows, "swapused") for rows in node_rows]
    swap_total = [_values(rows, "swaptotal") for rows in node_rows]
    moments = sorted(set().union(*cpu, *mem_total)) if node_rows else []
    return [
        HistoryPoint(
            time=moment,
            cpu=_mean([values[moment] for values in cpu if moment in values]),
            memory=_sum_at(mem_used, moment) / _sum_at(mem_total, moment) if _sum_at(mem_total, moment) else 0.0,
            storage=_sum_at(used, moment) / _sum_at(total, moment) if _sum_at(total, moment) else 0.0,
            download_bits_per_second=_sum_at(net_in, moment) * BITS_PER_BYTE,
            upload_bits_per_second=_sum_at(net_out, moment) * BITS_PER_BYTE,
            io_wait=_mean([values[moment] for values in io_wait if moment in values]),
            swap=_sum_at(swap_used, moment) / _sum_at(swap_total, moment) if _sum_at(swap_total, moment) else 0.0,
        )
        for moment in moments
    ]


class ProxmoxHistory:
    """History of one Proxmox site, read from the round-robin data Proxmox keeps itself."""

    def __init__(self, client: ProxmoxClient, site_id: str, clock: Callable[[], float] = time.monotonic) -> None:
        self._client = client
        self._site_id = site_id
        self._clock = clock
        self._cache: dict[str, tuple[float, list[HistoryPoint]]] = {}

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None:
        if site_id != self._site_id:
            return None
        cached = self._cache.get(timeframe)
        if cached and self._clock() - cached[0] < CACHE_SECONDS:
            return cached[1]
        points = await self._read(timeframe)
        self._cache[timeframe] = (self._clock(), points)
        return points

    async def _read(self, timeframe: str) -> list[HistoryPoint]:
        resources = await self._client.cluster_resources()
        nodes = [r["node"] for r in resources if r["type"] == "node" and r.get("status") == "online"]
        storages = _distinct_storages(resources)
        node_rows = await asyncio.gather(*(self._client.rrd_data(f"/nodes/{node}", timeframe) for node in nodes))
        storage_rows = await asyncio.gather(
            *(self._client.rrd_data(f"/nodes/{node}/storage/{name}", timeframe) for node, name in storages)
        )
        return merge(list(node_rows), list(storage_rows))


def _distinct_storages(resources: list[dict]) -> list[tuple[str, str]]:
    """A shared storage is the same on every node, so one node is enough."""
    seen: set[str] = set()
    result: list[tuple[str, str]] = []
    for resource in resources:
        if resource["type"] != "storage" or resource.get("status") == "unknown":
            continue
        key = resource["storage"] if resource.get("shared") else f"{resource['node']}/{resource['storage']}"
        if key not in seen:
            seen.add(key)
            result.append((resource["node"], resource["storage"]))
    return result
