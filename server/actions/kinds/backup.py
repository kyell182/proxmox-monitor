"""A backup of existing machines, now. Older backups are never pruned by it."""

from typing import ClassVar, Literal

from pydantic import Field

from actions.bases.several_machines import SeveralMachinesAction
from actions.cluster.machines import Machine, find_again, find_machines
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules import limits
from actions.rules.planning import Refusal
from shared.api_model import ApiModel

NEEDED = ("VM.Backup",)
NOT_SET_UP = "Back-ups starten staat uit. Een beheerder kiest de opslag met ACTIONS_BACKUP_STORAGE."
WARNING = "Een back-up vraagt ruimte en belast de server zolang hij loopt. Oudere back-ups blijven staan."


class BackupWish(ApiModel):
    machines: list[str] = Field(min_length=1, max_length=limits.MAX_MACHINES)


class BackupAction(SeveralMachinesAction):
    label: ClassVar[str] = "back-up"
    kind: Literal["backup"] = "backup"
    storage: str
    machines: list[Machine]

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        machine = self.entry(vmid)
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
