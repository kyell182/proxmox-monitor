"""Turning existing machines on and off."""

from typing import Literal

from pydantic import Field

from actions import limits
from actions.machines import Machine, find_again, find_machine, tags_of
from actions.answers import Answers
from actions.backend import Backend
from actions.outcome import Outcome
from actions.planning import Refusal
from actions.proxmox_writer import ProxmoxWriter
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


class PowerAction(ApiModel):
    kind: Literal["power"] = "power"
    command: Command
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
        writer = backend.writer
        machine = next(machine for machine in self.machines if machine.vmid == vmid)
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
    found = [await find_machine(writer, resources, wanted, NEEDED) for wanted in dict.fromkeys(wish.machines)]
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
