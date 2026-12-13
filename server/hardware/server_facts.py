"""Turns the node, task and backup answers of Proxmox into the models of the hardware page."""

from attention.tags import NO_BACKUP
from hardware.model import BackupJob, FailedTask, NodeInfo
from proxmox.translator import is_followed, resource_tags


def _used(figures: dict) -> float:
    return figures.get("used", 0) / figures["total"] if figures.get("total") else 0.0


def _expiry(certificates: list[dict]) -> int | None:
    """When the first certificate of the web interface runs out; the cluster CA lasts ten years."""
    dates = [entry["notafter"] for entry in certificates if entry.get("notafter") and "root-ca" not in entry.get("filename", "")]
    return min(dates) if dates else None


def parse_node(node: str, status: dict, services: list[dict], certificates: list[dict]) -> NodeInfo:
    cpu = status.get("cpuinfo", {})
    version = status.get("pveversion", "").split("/")
    return NodeInfo(
        node=node, cpu_model=cpu.get("model", "onbekend"), cpu_threads=cpu.get("cpus", 0),
        memory_bytes=status.get("memory", {}).get("total", 0),
        swap_used=_used(status.get("swap", {})), root_used=_used(status.get("rootfs", {})),
        load_average=float((status.get("loadavg") or ["0"])[0]),
        version=version[1] if len(version) > 1 else "", kernel=status.get("current-kernel", {}).get("release", ""),
        failed_services=[entry.get("name", "") for entry in services if entry.get("active-state") == "failed"],
        certificate_expires_at=_expiry(certificates),
    )


def parse_task(node: str, task: dict) -> FailedTask:
    return FailedTask(
        node=node, kind=task.get("type", ""), target=str(task.get("id", "")),
        started_at=task.get("starttime", 0), message=task.get("status", ""),
    )


def split_without_backup(missing: list[dict], resources: list[dict]) -> tuple[list[str], list[str]]:
    """The names of the guests that miss a back-up, and of those that are meant to have none."""
    tagged = {entry.get("vmid") for entry in resources if NO_BACKUP in {tag.lower() for tag in resource_tags(entry)}}
    hidden = {entry.get("vmid") for entry in resources if not is_followed(entry)}
    names = [(str(guest.get("name") or guest.get("vmid")), guest.get("vmid") in tagged)
             for guest in missing if guest.get("vmid") not in hidden]
    return [name for name, skipped in names if not skipped], [name for name, skipped in names if skipped]


def parse_job(job: dict) -> BackupJob:
    return BackupJob(
        id=str(job.get("id", "")), schedule=job.get("schedule", ""), storage=job.get("storage", ""),
        is_enabled=bool(int(job.get("enabled", 1))),
    )
