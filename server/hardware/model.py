"""The hardware of a location: disks, pools, backups, facts about the servers and failed tasks."""
from pydantic import computed_field

from hardware.verdict import DiskVerdict, judge_disk
from shared.api_model import ApiModel


class Disk(ApiModel):
    node: str
    device: str
    model: str
    serial: str
    size_bytes: int
    kind: str
    # What Proxmox says ("PASSED", "UNKNOWN", ...). The page judges more strictly than that.
    health: str
    # None when the disk does not tell, as is usual for USB disks.
    temperature: int | None = None
    power_on_hours: int | None = None
    life_left_percent: int | None = None
    reallocated_sectors: int | None = None
    pending_sectors: int | None = None
    unreadable_sectors: int | None = None

    @computed_field
    @property
    def verdict(self) -> DiskVerdict:
        return judge_disk(self)


class Pool(ApiModel):
    node: str
    name: str
    health: str
    used_bytes: int
    size_bytes: int
    data_errors: int
    # Whether a disk may die without losing the pool (mirror or raidz).
    has_redundancy: bool
    message: str = ""


class NodeInfo(ApiModel):
    node: str
    cpu_model: str
    cpu_threads: int
    memory_bytes: int
    swap_used: float
    root_used: float
    load_average: float
    version: str
    kernel: str
    failed_services: list[str] = []
    certificate_expires_at: int | None = None


class BackupJob(ApiModel):
    id: str
    schedule: str
    storage: str
    is_enabled: bool


class FailedTask(ApiModel):
    node: str
    kind: str
    target: str
    started_at: int
    message: str
    # For a failed back-up: when its guests were backed up after all.
    redone_at: int | None = None


class Hardware(ApiModel):
    nodes: list[NodeInfo] = []
    disks: list[Disk] = []
    pools: list[Pool] = []
    backup_jobs: list[BackupJob] = []
    # Names of guests that are in no backup job at all.
    without_backup: list[str] = []
    # The same, but left out on purpose with the tag `no-backup`.
    skipped_backup: list[str] = []
    # Ids of guests with the tag `backup-daily` without a recent back-up.
    stale_backups: list[str] = []
    failed_tasks: list[FailedTask] = []
