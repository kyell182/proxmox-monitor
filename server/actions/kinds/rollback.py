"""Back to an earlier snapshot. Everything that changed since is lost."""

import time
from typing import Literal

from pydantic import Field

from actions.answers import Answers
from actions.backend import Backend
from actions.machines import Machine, find_again, find_machine
from actions.outcome import Outcome
from actions.planning import Refusal
from actions.proxmox_writer import ProxmoxWriter
from shared.api_model import ApiModel

NEEDED = ("VM.Snapshot",)
LOST = "Alles wat sinds deze momentopname veranderde gaat verloren. De machine kan daarna uit staan."


class RollbackWish(ApiModel):
    machine: str
    snapshot: str = Field(min_length=1, max_length=40)


class RollbackAction(ApiModel):
    kind: Literal["rollback"] = "rollback"
    machine: Machine
    snapshot: str
    taken_at: int

    @property
    def needs_password(self) -> bool:
        return False

    @property
    def allows_username(self) -> bool:
        return False

    async def target(self, writer: ProxmoxWriter, name: str) -> int:
        return self.machine.vmid

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        writer, machine = backend.writer, self.machine
        await find_again(writer, machine, NEEDED)
        # A snapshot can be removed and another made under the same name.
        found = await snapshots_of(writer, machine)
        if found.get(self.snapshot, {}).get("snaptime") != self.taken_at:
            raise Refusal("De momentopname is intussen anders. Doe het voorstel opnieuw.")
        return Outcome(await writer.rollback(machine.node, machine.guest_kind, vmid, self.snapshot))


async def snapshots_of(writer: ProxmoxWriter, machine: Machine) -> dict[str, dict]:
    """Without `current`, which is not a snapshot but the machine as it is now."""
    found = await writer.snapshots(machine.node, machine.guest_kind, machine.vmid)
    return {item["name"]: item for item in found if item["name"] != "current"}


def moment(seconds: int) -> str:
    return time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(seconds))


async def plan_rollback(wish: RollbackWish, writer: ProxmoxWriter) -> dict:
    machine, _ = await find_machine(writer, await writer.resources(), wish.machine, NEEDED)
    found = await snapshots_of(writer, machine)
    if wish.snapshot not in found:
        raise Refusal(f"'{machine.name}' heeft geen momentopname '{wish.snapshot}'. Wel: {', '.join(found) or 'geen'}.")
    taken = found[wish.snapshot].get("snaptime", 0)
    return {"action": RollbackAction(machine=machine, snapshot=wish.snapshot, taken_at=taken), "names": [machine.name],
            "changes": [("Actie", "terugzetten naar een momentopname"), ("Machine", f"{machine.name} ({machine.vmid})"),
                        ("Momentopname", f"{wish.snapshot}, gemaakt op {moment(taken)}")],
            "warnings": [LOST], "confirm_name": machine.name}
