"""Which existing machines the AI may manage: what the token was given rights on in Proxmox, per
machine or through its pool, and never one with the protection tag."""

from typing import Literal

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.rules.planning import Refusal
from proxmox.translator import is_followed, resource_tags
from shared.api_model import ApiModel

PROTECTED_TAG = "ai-protected"
# Only a person can set it; without it no script goes into an existing container.
SCRIPT_TAG = "ai-scripts"
# The machine can be managed, but its network stays as a person set it.
FIXED_VLAN_TAG = "ai-no-vlan"
# What a right in Proxmox lets the AI propose, in words.
ABILITIES = {"VM.PowerMgmt": "aan en uit", "VM.Config.Memory": "geheugen", "VM.Config.CPU": "processors",
             "VM.Config.Options": "tags", "VM.Config.Disk": "schijf vergroten",
             "VM.Snapshot": "momentopname maken en terugzetten", "VM.Backup": "back-up", "VM.Config.Network": "VLAN"}
GUEST_KINDS = ("qemu", "lxc")


class Machine(ApiModel):
    vmid: int
    name: str
    node: str
    guest_kind: Literal["qemu", "lxc"]


def tags_of(resource: dict) -> list[str]:
    return list(resource_tags(resource))


def guests_in(resources: list[dict]) -> list[dict]:
    return [item for item in resources if item.get("type") in GUEST_KINDS and not item.get("template") and is_followed(item)]


def _machine(resource: dict) -> Machine:
    return Machine(vmid=resource["vmid"], name=resource.get("name", str(resource["vmid"])),
                   node=resource["node"], guest_kind=resource["type"])


def _match(resources: list[dict], wanted: str) -> dict:
    text = wanted.strip().lower()
    found = [item for item in guests_in(resources) if text in (item.get("name", "").lower(), str(item["vmid"]))]
    if len(found) == 1:
        return found[0]
    if found:
        raise Refusal(f"Meerdere machines heten '{wanted}'. Gebruik het nummer.")
    raise Refusal(f"Geen machine '{wanted}' die de AI mag beheren.")


async def find_machine(writer: ProxmoxWriter, resources: list[dict], wanted: str,
                       privileges: tuple[str, ...]) -> tuple[Machine, dict]:
    resource = _match(resources, wanted)
    if PROTECTED_TAG in tags_of(resource):
        raise Refusal(f"'{wanted}' is beschermd met de tag {PROTECTED_TAG}.")
    if not set(privileges) <= await writer.privileges(resource["vmid"]):
        raise Refusal(f"De AI heeft in Proxmox geen recht om '{wanted}' te beheren.")
    return _machine(resource), resource


async def find_machines(writer: ProxmoxWriter, resources: list[dict], wanted: list[str],
                        privileges: tuple[str, ...]) -> list[tuple[Machine, dict]]:
    found = [await find_machine(writer, resources, name, privileges) for name in dict.fromkeys(wanted)]
    # Asked for by name and by number, it is still one machine.
    return list({machine.vmid: (machine, resource) for machine, resource in found}.values())


def _takes_scripts(writer: ProxmoxWriter, resource: dict, privileges: set[str]) -> bool:
    return (writer.allows_scripts and resource.get("type") == "lxc" and SCRIPT_TAG in tags_of(resource)
            and "VM.PowerMgmt" in privileges)


def _is_switched_off(writer: ProxmoxWriter, resource: dict, right: str) -> bool:
    if right == "VM.Backup":
        return not writer.backup_storage
    return right == "VM.Config.Network" and (not writer.vlans or FIXED_VLAN_TAG in tags_of(resource))


def _abilities(writer: ProxmoxWriter, resource: dict, privileges: set[str]) -> list[str]:
    abilities = [words for right, words in ABILITIES.items()
                 if right in privileges and not _is_switched_off(writer, resource, right)]
    return abilities + (["script"] if _takes_scripts(writer, resource, privileges) else [])


async def manageable(writer: ProxmoxWriter, resources: list[dict]) -> list[tuple[dict, list[str]]]:
    """Every machine the AI may propose something for, with what exactly."""
    found = []
    for item in guests_in(resources):
        if PROTECTED_TAG in tags_of(item):
            continue
        if abilities := _abilities(writer, item, await writer.privileges(item["vmid"])):
            found.append((item, abilities))
    return found


async def find_again(writer: ProxmoxWriter, machine: Machine, privileges: tuple[str, ...]) -> dict:
    """The same machine at the moment of carrying out. A number can be given to another machine."""
    found, resource = await find_machine(writer, await writer.resources(), str(machine.vmid), privileges)
    if found != machine:
        raise Refusal("Er is intussen iets veranderd aan deze machine. Doe het voorstel opnieuw.")
    return resource
