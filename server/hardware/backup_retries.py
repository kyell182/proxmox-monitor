"""Whether the guests of a failed back-up have been backed up since.

The task logs tell this: the read-only token may not list the back-up files themselves.
"""

import re

from hardware.tolerant import or_nothing
from proxmox.client import ProxmoxClient

FAILED = re.compile(r"Backup of VM (\d+) failed")
FINISHED = re.compile(r"Finished Backup of VM (\d+)")


def guests_in(pattern: re.Pattern, log: list[dict]) -> set[str]:
    return {found.group(1) for line in log if (found := pattern.search(line.get("t", "")))}


def covered_at(guests: set[str], finished: list[tuple[int, set[str]]]) -> int | None:
    """`finished` holds per task when it started and what it backed up.

    Answers when the last of `guests` got a new back-up, or None while one still has none.
    """
    firsts = [min((at for at, done in finished if guest in done), default=None) for guest in guests]
    return max(firsts) if firsts and None not in firsts else None


class BackupRetries:
    def __init__(self, client: ProxmoxClient) -> None:
        self._client = client

    async def redone_at(self, node: str, failed: dict) -> int | None:
        # A back-up of one guest names it; a job with several only does so in its log.
        guests = {str(failed["id"])} if failed.get("id") else guests_in(FAILED, await self._log(node, failed))
        if not guests:
            return None
        tasks = await or_nothing(self._client.backup_tasks(node), [], f"the back-ups of {node}")
        later = [task for task in tasks if task.get("starttime", 0) > failed.get("starttime", 0)]
        return covered_at(guests, [(task["starttime"], guests_in(FINISHED, await self._log(node, task))) for task in later])

    async def _log(self, node: str, task: dict) -> list[dict]:
        return await or_nothing(self._client.task_log(node, task.get("upid", "")), [], f"a task log of {node}")
