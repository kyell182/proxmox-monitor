"""A snapshot of existing machines. Only making one: rolling back would throw work away."""

import time
from typing import Literal

from pydantic import Field

from actions import limits
from actions.answers import Answers
from actions.backend import Backend
from actions.machines import Machine, find_again, find_machines
from actions.outcome import Outcome
from actions.proxmox_writer import ProxmoxWriter
from shared.api_model import ApiModel

NEEDED = ("VM.Snapshot",)
NAME_PATTERN = r"^$|^[A-Za-z][A-Za-z0-9_-]{1,39}$"
DESCRIPTION = "Gemaakt door Proxmox Monitor"
WARNING = "Een momentopname staat op dezelfde schijf en is geen back-up. Verwijderen doe je in Proxmox."


class SnapshotWish(ApiModel):
    machines: list[str] = Field(min_length=1, max_length=limits.MAX_MACHINES)
    name: str = Field(default="", pattern=NAME_PATTERN)


class SnapshotAction(ApiModel):
    kind: Literal["snapshot"] = "snapshot"
    snapshot: str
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
        return Outcome(await backend.writer.snapshot(machine.node, machine.guest_kind, vmid, self.snapshot, DESCRIPTION))


async def plan_snapshot(wish: SnapshotWish, writer: ProxmoxWriter) -> dict:
    resources = await writer.resources()
    machines = [machine for machine, _ in await find_machines(writer, resources, wish.machines, NEEDED)]
    names = [machine.name for machine in machines]
    snapshot = wish.name or time.strftime("ai-%Y%m%d-%H%M")
    return {"action": SnapshotAction(snapshot=snapshot, machines=machines), "names": names, "warnings": [WARNING],
            "changes": [("Actie", "momentopname maken"), ("Naam", snapshot), ("Machines", ", ".join(names))]}
