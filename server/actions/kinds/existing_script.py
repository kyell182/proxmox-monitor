"""A script in a container that already exists. A person opens such a container twice over: with the tag
`ai-scripts`, which an AI cannot set, and with the key of the monitor inside it. One machine at a time."""

from typing import Literal

from pydantic import Field

from actions.answers import Answers
from actions.backend import Backend
from actions.guest.access import GuestError
from actions.guest.script_key import ScriptKey
from actions.machines import SCRIPT_TAG, Machine, find_again, find_machine, tags_of
from actions.made_machines import mac_in
from actions.outcome import Outcome
from actions.planning import Refusal
from actions.proxmox_writer import ProxmoxWriter
from actions.script import clean_explanation, clean_script
from shared.api_model import ApiModel

NEEDED = ("VM.PowerMgmt",)
OFF = "Scripts staan uit. Een beheerder zet ze aan met ACTIONS_SCRIPTS=on."


class ExistingScriptWish(ApiModel):
    machine: str
    script: str = Field(min_length=1)
    explanation: str = ""


class ExistingScriptAction(ApiModel):
    kind: Literal["script"] = "script"
    machine: Machine
    script: str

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
        if not writer.allows_scripts:
            raise Refusal("Scripts staan intussen uit.")
        _check_open(await find_again(writer, machine, NEEDED))
        mac = mac_in(await writer.config(machine.node, "lxc", vmid))
        output = await backend.access.run_in(
            await writer.address(machine.node, vmid), backend.reach.script_key.private(), self.script,
            lambda fingerprint: backend.reach.known_hosts.trusts(vmid, mac, fingerprint))
        return Outcome(["Script uitgevoerd."], output)


def _check_open(resource: dict) -> None:
    name = resource.get("name")
    if SCRIPT_TAG not in tags_of(resource):
        raise Refusal(f"'{name}' staat niet open voor scripts. Een beheerder geeft hem in Proxmox de tag {SCRIPT_TAG} "
                      "en zet de sleutel van de monitor erin (Instellingen → Verbindingen).")
    if resource.get("status") != "running":
        raise Refusal(f"'{name}' staat uit. Een script kan alleen in een machine die draait.")


async def plan_existing_script(wish: ExistingScriptWish, writer: ProxmoxWriter, key: ScriptKey | None) -> dict:
    script = clean_script(wish.script)
    if not writer.allows_scripts or key is None:
        raise Refusal(OFF)
    if not script:
        raise Refusal("Het script is leeg.")
    machine, resource = await find_machine(writer, await writer.resources(), wish.machine, NEEDED)
    if machine.guest_kind != "lxc":
        raise Refusal(f"'{machine.name}' is een VM. Scripts kunnen alleen in containers.")
    _check_open(resource)
    changes = [("Actie", "script uitvoeren"), ("Machine", f"{machine.name} ({machine.vmid})"),
               ("Script", f"{len(script.splitlines())} regels, draait als root en stopt bij de eerste fout")]
    if explanation := clean_explanation(wish.explanation):
        changes.append(("Volgens de AI", explanation))
    return {"action": ExistingScriptAction(machine=machine, script=script), "names": [machine.name], "changes": changes,
            "script": script, "confirm_name": machine.name}
