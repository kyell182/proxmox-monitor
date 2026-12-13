"""A backup of existing machines, now. Older backups are never pruned by it."""

from typing import Literal

from pydantic import Field

from actions import limits
from actions.answers import Answers
from actions.backend import Backend
from actions.machines import Machine, find_again, find_machines
from actions.outcome import Outcome
from actions.planning import Refusal
from actions.proxmox_writer import ProxmoxWriter
from shared.api_model import ApiModel

NEEDED = ("VM.Backup",)
NOT_SET_UP = "Back-ups starten staat uit. Een beheerder kiest de opslag met ACTIONS_BACKUP_STORAGE."
WARNING = "Een back-up vraagt ruimte en belast de server zolang hij loopt. Oudere back-ups blijven staan."


class BackupWish(ApiModel):
    machines: list[str] = Field(min_length=1, max_length=limits.MAX_MACHINES)


class BackupAction(ApiModel):
    kind: Literal["backup"] = "backup"
    storage: str
    machines: list[Machine]

    @property
    def needs_password(self) -> bool:
        return False

    @property
    def allows_username(self) -> bool:
        return False

    async def target(self, writer: ProxmoxWriter, name: str) -> int:
        return next(machine.vmid for machine in self.machines if machine.name == name)

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        machine = next(machine for machine in self.machines if machine.vmid == vmid)
        await find_again(backend.writer, machine, NEEDED)
        return Outcome(await backend.writer.backup(machine.node, vmid, self.storage))


async def plan_backup(wish: BackupWish, writer: ProxmoxWriter) -> dict:
    if not writer.backup_storage:
        raise Refusal(NOT_SET_UP)
    resources = await writer.resources()
    machines = [machine for machine, _ in await find_machines(writer, resources, wish.machines, NEEDED)]
    names = [machine.name for machine in machines]
    return {"action": BackupAction(storage=writer.backup_storage, machines=machines), "names": names, "warnings": [WARNING],
            "changes": [("Actie", "nu een back-up maken"), ("Opslag", writer.backup_storage), ("Machines", ", ".join(names))]}
