"""What is wrong with disks, pools, backups and certificates."""

from attention.finding import Finding
from hardware.model import Disk, Hardware, Pool

CERTIFICATE_WARNING_DAYS = 30
SECONDS_PER_DAY = 86_400


def _disk_findings(disk: Disk) -> list[Finding]:
    verdict = disk.verdict
    if verdict.level not in ("bad", "watch"):
        return []
    reason, severity = ("disk_failing", "error") if verdict.level == "bad" else ("disk_watch", "warning")
    name = f"{disk.device.replace('/dev/', '')} ({disk.model})"
    return [Finding(reason, severity, f"{disk.node}{disk.device}", name, ", ".join(verdict.reasons))]


def _pool_findings(pool: Pool) -> list[Finding]:
    subject = f"{pool.node}/{pool.name}"
    found = []
    if pool.health != "ONLINE":
        found.append(Finding("pool_degraded", "error", subject, pool.name, pool.health))
    if pool.data_errors:
        found.append(Finding("pool_errors", "error", subject, pool.name, str(pool.data_errors)))
    return found


def _backup_findings(hardware: Hardware) -> list[Finding]:
    found = [Finding("backup_job_off", "warning", job.id, job.storage) for job in hardware.backup_jobs if not job.is_enabled]
    if hardware.without_backup:
        names = ", ".join(hardware.without_backup)
        found.append(Finding("guest_not_backed_up", "warning", "without-backup", names))
    return found


def _certificate_findings(hardware: Hardware, now: float) -> list[Finding]:
    expiring = []
    for node in hardware.nodes:
        if node.certificate_expires_at is None:
            continue
        days = int((node.certificate_expires_at - now) // SECONDS_PER_DAY)
        if days < CERTIFICATE_WARNING_DAYS:
            expiring.append(Finding("certificate_expiring", "warning", node.node, node.node, str(days)))
    return expiring


def hardware_findings(hardware: Hardware, now: float) -> list[Finding]:
    return [
        *(finding for disk in hardware.disks for finding in _disk_findings(disk)),
        *(finding for pool in hardware.pools for finding in _pool_findings(pool)),
        *_backup_findings(hardware),
        *_certificate_findings(hardware, now),
    ]
