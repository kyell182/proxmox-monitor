"""Collects the hardware of one Proxmox, apart from the live figures."""
import asyncio
import time
from typing import Callable

from hardware.backup_retries import BackupRetries
from hardware.daily_backups import stale_backups
from hardware.model import Disk, FailedTask, Hardware, NodeInfo, Pool
from hardware.server_facts import parse_job, parse_node, parse_task, split_without_backup
from hardware.smart import parse_disk
from hardware.tolerant import or_nothing
from hardware.zfs import parse_pool
from proxmox.client import ProxmoxClient
from proxmox.translator import is_followed

# Disks change slowly and asking them wakes them up.
CACHE_SECONDS = 600
SHOWN_FAILED_TASKS = 10
FAILED_TASK_DAYS = 7
SECONDS_PER_DAY = 86_400


class HardwareReader:
    """Reads disks, pools, backups and server facts in the background, so it never delays the live figures."""

    def __init__(self, client: ProxmoxClient, clock: Callable[[], float] = time.monotonic, now: Callable[[], float] = time.time) -> None:
        self._client = client
        self._clock = clock
        self._now = now
        self._latest: Hardware | None = None
        self._read_at: float | None = None
        self._task: asyncio.Task | None = None

    def latest(self, resources: list[dict]) -> Hardware | None:
        is_old = self._read_at is None or self._clock() - self._read_at >= CACHE_SECONDS
        if is_old and (self._task is None or self._task.done()):
            self._task = asyncio.create_task(self._refresh(resources))
        return self._latest

    async def _refresh(self, resources: list[dict]) -> None:
        self._latest = await self.read(resources)
        self._read_at = self._clock()

    async def read(self, resources: list[dict]) -> Hardware:
        nodes = [r["node"] for r in resources if r.get("type") == "node" and r.get("status") == "online"]
        jobs = await or_nothing(self._client.backup_jobs(), [], "the backup jobs")
        missing = await or_nothing(self._client.guests_without_backup(), [], "the guests without backup")
        without_backup, skipped_backup = split_without_backup(missing, resources)
        return Hardware(
            nodes=[await self._node(node) for node in nodes],
            disks=[disk for node in nodes for disk in await self._disks(node)],
            pools=[pool for node in nodes for pool in await self._pools(node)],
            backup_jobs=[parse_job(job) for job in jobs],
            without_backup=without_backup,
            skipped_backup=skipped_backup,
            stale_backups=await stale_backups(self._client, nodes, resources, self._now()),
            failed_tasks=await self._failed_tasks(nodes, {str(r.get('vmid')) for r in resources if not is_followed(r)}),
        )

    async def _node(self, node: str) -> NodeInfo:
        status = await or_nothing(self._client.node_status(node), {}, f"the status of {node}")
        services = await or_nothing(self._client.node_services(node), [], f"the services of {node}")
        certificates = await or_nothing(self._client.node_certificates(node), [], f"the certificates of {node}")
        return parse_node(node, status or {}, services, certificates)

    async def _disks(self, node: str) -> list[Disk]:
        entries = await or_nothing(self._client.disks(node), [], f"the disks of {node}")
        return [await self._disk(node, entry) for entry in entries]

    async def _disk(self, node: str, entry: dict) -> Disk:
        smart = await or_nothing(self._client.disk_smart(node, entry["devpath"]), {}, f"SMART of {entry['devpath']}")
        return parse_disk(node, entry, smart or {})

    async def _pools(self, node: str) -> list[Pool]:
        entries = await or_nothing(self._client.zfs_pools(node), [], f"the ZFS pools of {node}")
        pools = []
        for entry in entries:
            detail = await or_nothing(self._client.zfs_pool(node, entry["name"]), {}, f"pool {entry['name']}")
            pools.append(parse_pool(node, entry, detail or {}))
        return pools

    async def _failed_tasks(self, nodes: list[str], hidden: set[str]) -> list[FailedTask]:
        since = self._now() - FAILED_TASK_DAYS * SECONDS_PER_DAY
        found = []
        for node in nodes:
            tasks = await or_nothing(self._client.failed_tasks(node), [], f"the tasks of {node}")
            found += [await self._failed_task(node, task) for task in tasks
                      if task.get("starttime", 0) >= since and str(task.get("id", "")) not in hidden]
        return sorted(found, key=lambda task: task.started_at, reverse=True)[:SHOWN_FAILED_TASKS]

    async def _failed_task(self, node: str, task: dict) -> FailedTask:
        failed = parse_task(node, task)
        if failed.kind != "vzdump":
            return failed
        redone_at = await BackupRetries(self._client).redone_at(node, task)
        return failed.model_copy(update={"redone_at": redone_at})
