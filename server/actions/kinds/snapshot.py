"""A snapshot of existing machines. Only making one: rolling back would throw work away."""

import time
from typing import ClassVar, Literal

from pydantic import Field

from actions.bases.several_machines import SeveralMachinesAction
from actions.cluster.machines import Machine, find_again, find_machines
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules import limits
from shared.api_model import ApiModel

NEEDED = ("VM.Snapshot",)
NAME_PATTERN = r"^$|^[A-Za-z][A-Za-z0-9_-]{1,39}$"
DESCRIPTION = "Gemaakt door Proxmox Monitor"
WARNING = "Een momentopname staat op dezelfde schijf en is geen back-up. Verwijderen doe je in Proxmox."


class SnapshotWish(ApiModel):
    machines: list[str] = Field(min_length=1, max_length=limits.MAX_MACHINES)
    name: str = Field(default="", pattern=NAME_PATTERN)


class SnapshotAction(SeveralMachinesAction):
    label: ClassVar[str] = "momentopname"
    kind: Literal["snapshot"] = "snapshot"
    snapshot: str
    machines: list[Machine]

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        machine = self.entry(vmid)
        await find_again(backend.writer, machine, NEEDED)
        return Outcome(await backend.writer.snapshot(machine.node, machine.guest_kind, vmid, self.snapshot, DESCRIPTION))


async def plan_snapshot(wish: SnapshotWish, writer: ProxmoxWriter) -> dict:
    resources = await writer.resources()
    machines = [machine for machine, _ in await find_machines(writer, resources, wish.machines, NEEDED)]
    names = [machine.name for machine in machines]
    snapshot = wish.name or time.strftime("ai-%Y%m%d-%H%M")
    return {"action": SnapshotAction(snapshot=snapshot, machines=machines), "names": names, "warnings": [WARNING],
            "changes": [("Actie", "momentopname maken"), ("Naam", snapshot), ("Machines", ", ".join(names))]}
