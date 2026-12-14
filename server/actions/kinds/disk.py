"""A bigger disk for an existing machine. Proxmox cannot make one smaller again."""

import re
from typing import Literal

from pydantic import Field

from actions.answers import Answers
from actions.backend import Backend
from actions.machines import Machine, find_again, find_machine
from actions.outcome import Outcome
from actions.planning import Refusal
from actions.proxmox_writer import ProxmoxWriter
from shared.api_model import ApiModel

NEEDED = ("VM.Config.Disk",)
VM_DISKS = ("scsi0", "virtio0", "sata0", "ide0")
GB_PER_UNIT = {"M": 1 / 1024, "G": 1, "T": 1024}
BYTES_PER_GB = 1024**3
FINAL = "Een schijf kan daarna niet meer kleiner gemaakt worden."
INSIDE_VM = "In de VM zelf moet de partitie daarna nog vergroot worden."


class DiskWish(ApiModel):
    machine: str
    size_gb: int = Field(ge=1, le=4096)


class DiskAction(ApiModel):
    kind: Literal["disk"] = "disk"
    machine: Machine
    disk: str
    old_gb: float
    new_gb: int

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
        config = await writer.config(machine.node, machine.guest_kind, vmid)
        if size_of(config.get(self.disk, "")) != self.old_gb:
            raise Refusal("De schijf is intussen anders. Doe het voorstel opnieuw.")
        return Outcome(await writer.resize(machine.node, machine.guest_kind, vmid, self.disk, f"{self.new_gb}G"))


def size_of(volume: str) -> float:
    """The size in GB out of `local-lvm:vm-101-disk-0,size=8G`."""
    found = re.search(r"size=(\d+(?:\.\d+)?)([MGT])", volume)
    return float(found.group(1)) * GB_PER_UNIT[found.group(2)] if found else 0.0


def _main_disk(machine: Machine, config: dict) -> str:
    """The disk the system is on."""
    names = ("rootfs",) if machine.guest_kind == "lxc" else VM_DISKS
    for name in names:
        volume = config.get(name, "")
        if "media=cdrom" not in volume and size_of(volume):
            return name
    raise Refusal(f"Van '{machine.name}' is de schijf niet te vinden.")


def _space_warnings(resources: list[dict], node: str, volume: str, growth_gb: float) -> list[str]:
    storage = volume.split(":", 1)[0]
    found = next((item for item in resources if item.get("type") == "storage" and item.get("storage") == storage
                  and item.get("node") == node), None)
    if not found or "maxdisk" not in found:
        return []
    free = (found["maxdisk"] - found.get("disk", 0)) / BYTES_PER_GB
    return [f"Op {storage} is nu {free:.0f} GB vrij."] if growth_gb > free else []


async def plan_disk(wish: DiskWish, writer: ProxmoxWriter) -> dict:
    resources = await writer.resources()
    machine, _ = await find_machine(writer, resources, wish.machine, NEEDED)
    config = await writer.config(machine.node, machine.guest_kind, machine.vmid)
    disk = _main_disk(machine, config)
    old = size_of(config[disk])
    # One proposal cannot fill a whole storage.
    growth = writer.limits.disk_gb
    if not old < wish.size_gb <= old + growth:
        raise Refusal(f"De schijf van '{machine.name}' is {old:g} GB. Kies meer dan dat en hoogstens {old + growth:g} GB.")
    warnings = [FINAL, *([INSIDE_VM] if machine.guest_kind == "qemu" else []),
                *_space_warnings(resources, machine.node, config[disk], wish.size_gb - old)]
    return {"action": DiskAction(machine=machine, disk=disk, old_gb=old, new_gb=wish.size_gb), "names": [machine.name],
            "changes": [("Actie", "schijf vergroten"), ("Machine", f"{machine.name} ({machine.vmid})"),
                        ("Schijf", f"{disk}: {old:g} GB → {wish.size_gb} GB")],
            "warnings": warnings, "confirm_name": machine.name}
