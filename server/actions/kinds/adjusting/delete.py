"""Removing containers and VMs again: only ones the monitor made, and only when they are off."""

from typing import ClassVar, Literal

from pydantic import Field

from actions.bases.several_machines import SeveralMachinesAction
from actions.cluster.machines import Machine, find_again, find_machines, tags_of
from actions.cluster.made_machines import MadeMachines, mac_in
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules import limits
from actions.rules.planning import Refusal
from actions.rules.tags import NO_DELETE_TAG
from shared.api_model import ApiModel

NEEDED = ("VM.Allocate",)
WARNING = "Dit wist de machine met alle gegevens erin en kan niet ongedaan gemaakt worden. Back-ups blijven bestaan."


class DeleteWish(ApiModel):
    machines: list[str] = Field(min_length=1, max_length=limits.MAX_MACHINES)


async def _check_may_go(writer: ProxmoxWriter, made: MadeMachines, machine: Machine, resource: dict) -> None:
    if resource.get("template"):
        raise Refusal(f"'{machine.name}' is een sjabloon en blijft staan.")
    if resource.get("status") != "stopped":
        raise Refusal(f"'{machine.name}' staat aan. Zet hem eerst uit.")
    if NO_DELETE_TAG in tags_of(resource):
        raise Refusal(f"'{machine.name}' heeft de tag {NO_DELETE_TAG} en blijft staan.")
    if not made.is_this(machine.vmid, machine.name, mac_in(await writer.config(machine.node, machine.guest_kind, machine.vmid))):
        raise Refusal(f"'{machine.name}' is niet door de monitor aangemaakt en blijft staan.")


class DeleteAction(SeveralMachinesAction):
    label: ClassVar[str] = "verwijderen"
    kind: Literal["delete"] = "delete"
    machines: list[Machine]

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        machine = self.entry(vmid)
        resource = await find_again(backend.writer, machine, NEEDED)
        await _check_may_go(backend.writer, backend.made, machine, resource)
        warnings = await backend.writer.delete(machine.node, machine.guest_kind, vmid)
        backend.made.forget(vmid)
        return Outcome(warnings)


async def plan_delete(wish: DeleteWish, writer: ProxmoxWriter, made: MadeMachines) -> dict:
    resources = await writer.resources()
    found = await find_machines(writer, resources, wish.machines, NEEDED)
    for machine, resource in found:
        await _check_may_go(writer, made, machine, resource)
    machines = [machine for machine, _ in found]
    names = [machine.name for machine in machines]
    listed = ", ".join(f"{machine.name} ({machine.vmid})" for machine in machines)
    return {"action": DeleteAction(machines=machines), "names": names, "warnings": [WARNING],
            "changes": [("Actie", "verwijderen"), ("Machines", listed)],
            # One machine is confirmed with its name, several with how many go.
            "confirm_name": names[0] if len(names) == 1 else f"verwijder {len(names)}"}
