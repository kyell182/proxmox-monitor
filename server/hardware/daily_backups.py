"""Which guests that want a back-up every day have not had one lately."""

from hardware.backup_retries import FINISHED, guests_in
from hardware.tolerant import or_nothing
from proxmox.client import ProxmoxClient
from proxmox.translator import is_followed, resource_tags

DAILY_TAG = "backup-daily"
# A day plus room for a job that runs late.
ALLOWED_SECONDS = 2 * 86_400
GUEST_KINDS = ("qemu", "lxc")


def _wanting(resources: list[dict]) -> dict[str, str]:
    """Number to id of every guest with the tag."""
    return {str(entry["vmid"]): entry["id"] for entry in resources
            if entry.get("type") in GUEST_KINDS and is_followed(entry) and DAILY_TAG in {tag.lower() for tag in resource_tags(entry)}}


async def _backed_up(client: ProxmoxClient, node: str, since: float) -> set[str] | None:
    """What one server backed up since then; None when that cannot be read."""
    tasks = await or_nothing(client.backup_tasks(node), None, f"the back-ups of {node}")
    if tasks is None:
        return None
    done: set[str] = set()
    for task in (task for task in tasks if task.get("starttime", 0) >= since):
        log = await or_nothing(client.task_log(node, task.get("upid", "")), None, f"a task log of {node}")
        if log is None:
            return None
        done |= guests_in(FINISHED, log)
    return done


async def stale_backups(client: ProxmoxClient, nodes: list[str], resources: list[dict], now: float) -> list[str]:
    """Ids of the guests without a recent back-up. Empty when it cannot be told."""
    wanting = _wanting(resources)
    if not wanting:
        return []
    done: set[str] = set()
    for node in nodes:
        found = await _backed_up(client, node, now - ALLOWED_SECONDS)
        if found is None:
            return []
        done |= found
    return [guest_id for number, guest_id in wanting.items() if number not in done]
