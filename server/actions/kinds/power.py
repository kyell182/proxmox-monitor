"""Turning existing machines on and off."""

from typing import ClassVar, Literal

from pydantic import Field

from actions.bases.several_machines import SeveralMachinesAction
from actions.cluster.machines import Machine, find_again, find_machines, tags_of
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules import limits
from actions.rules.planning import Refusal
from shared.api_model import ApiModel

Command = Literal["starten", "afsluiten", "herstarten", "hard_uitzetten"]
# What Proxmox calls it, and the state the machine has to be in.
COMMANDS = {"starten": ("start", "stopped"), "afsluiten": ("shutdown", "running"),
            "herstarten": ("reboot", "running"), "hard_uitzetten": ("stop", "running")}
TURNS_OFF = ("afsluiten", "hard_uitzetten")
NEEDED = ("VM.PowerMgmt",)


class PowerWish(ApiModel):
    machines: list[str] = Field(min_length=1, max_length=limits.MAX_MACHINES)
    command: Command


class PowerAction(SeveralMachinesAction):
    label: ClassVar[str] = "aan of uit"
    kind: Literal["power"] = "power"
    command: Command
    machines: list[Machine]

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        writer = backend.writer
        machine = self.entry(vmid)
        command, needed_state = COMMANDS[self.command]
        if (await find_again(writer, machine, NEEDED)).get("status") != needed_state:
            raise Refusal("De machine staat intussen anders (aan of uit). Doe het voorstel opnieuw.")
        return Outcome(await writer.power(machine.node, machine.guest_kind, vmid, command))


def _must_be_typed(command: Command, resource: dict, always_on_tag: str) -> bool:
    return command == "hard_uitzetten" or (command in TURNS_OFF and always_on_tag in tags_of(resource))


def _check_state(command: Command, resource: dict) -> None:
    needed_state = COMMANDS[command][1]
    if resource.get("status") != needed_state:
        raise Refusal(f"'{resource.get('name')}' staat {'al aan' if needed_state == 'stopped' else 'uit'}.")


async def plan_power(wish: PowerWish, writer: ProxmoxWriter) -> dict:
    resources = await writer.resources()
    found = await find_machines(writer, resources, wish.machines, NEEDED)
    for _, resource in found:
        _check_state(wish.command, resource)
    dangerous = [machine for machine, resource in found if _must_be_typed(wish.command, resource, writer.always_on_tag)]
    if dangerous and len(found) > 1:
        raise Refusal(f"Stel dit voor '{dangerous[0].name}' apart voor: het vraagt een eigen bevestiging.")
    names = [machine.name for machine, _ in found]
    warnings = ["Hard uitzetten is de stekker eruit trekken: niet opgeslagen gegevens gaan verloren."] if wish.command == "hard_uitzetten" else []
    return {"action": PowerAction(command=wish.command, machines=[machine for machine, _ in found]), "names": names,
            "changes": [("Actie", wish.command.replace("_", " ")), ("Machines", ", ".join(names))],
            "warnings": warnings, "confirm_name": dangerous[0].name if dangerous else None}
