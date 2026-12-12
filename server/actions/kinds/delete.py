"""Removing containers again: only ones the monitor made, and only when they are off."""

from typing import Literal

from pydantic import Field

from actions import limits
from actions.answers import Answers
from actions.backend import Backend
from actions.machines import Machine, find_again, find_machine
from actions.made_machines import MadeMachines, mac_in
from actions.outcome import Outcome
from actions.planning import Refusal
from actions.proxmox_writer import ProxmoxWriter
from shared.api_model import ApiModel

NEEDED = ("VM.Allocate",)
WARNING = "Dit wist de container met alle gegevens erin en kan niet ongedaan gemaakt worden. Back-ups blijven bestaan."


class DeleteWish(ApiModel):
    machines: list[str] = Field(min_length=1, max_length=limits.MAX_MACHINES)


async def _check_may_go(writer: ProxmoxWriter, made: MadeMachines, machine: Machine, resource: dict) -> None:
    if machine.guest_kind != "lxc":
        raise Refusal(f"'{machine.name}' is een VM. Alleen containers kunnen zo verwijderd worden.")
    if resource.get("status") != "stopped":
        raise Refusal(f"'{machine.name}' staat aan. Zet hem eerst uit.")
    if not made.is_this(machine.vmid, machine.name, mac_in(await writer.config(machine.node, "lxc", machine.vmid))):
        raise Refusal(f"'{machine.name}' is niet door de monitor aangemaakt en blijft staan.")


class DeleteAction(ApiModel):
    kind: Literal["delete"] = "delete"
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
        resource = await find_again(backend.writer, machine, NEEDED)
        await _check_may_go(backend.writer, backend.made, machine, resource)
        warnings = await backend.writer.delete_container(machine.node, vmid)
        backend.made.forget(vmid)
        return Outcome(warnings)


async def plan_delete(wish: DeleteWish, writer: ProxmoxWriter, made: MadeMachines) -> dict:
    resources = await writer.resources()
    found = [await find_machine(writer, resources, wanted, NEEDED) for wanted in dict.fromkeys(wish.machines)]
    for machine, resource in found:
        await _check_may_go(writer, made, machine, resource)
    machines = [machine for machine, _ in found]
    names = [machine.name for machine in machines]
    listed = ", ".join(f"{machine.name} ({machine.vmid})" for machine in machines)
    return {"action": DeleteAction(machines=machines), "names": names, "warnings": [WARNING],
            "changes": [("Actie", "verwijderen"), ("Machines", listed)],
            # One machine is confirmed with its name, several with how many go.
            "confirm_name": names[0] if len(names) == 1 else f"verwijder {len(names)}"}
