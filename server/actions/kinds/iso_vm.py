"""Empty VMs with an installation ISO in the drive. A person walks through the installer in the console of
Proxmox, so no password or user is asked here."""

from typing import Literal

from pydantic import Field

from actions.cluster.made_machines import mac_in
from actions.cluster.network import bridge_warnings
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules import limits
from actions.rules.capacity import Demand, capacity_warnings, require_room
from actions.rules.planning import Refusal, check_size, numbered_names
from actions.rules.vlan_tag import new_vlan_tags
from shared.api_model import ApiModel

DISK = "scsi0"
CREATING = "VM aanmaken"
STARTING = "Starten"


class IsoVmWish(ApiModel):
    iso: str = Field(min_length=3)
    count: int = Field(ge=1, le=limits.MAX_MACHINES)
    name: str = Field(pattern=limits.NAME_PATTERN)
    memory_mb: int = Field(default=2048, ge=512, le=limits.MAX_MEMORY_MB)
    cores: int = Field(default=2, ge=1, le=limits.MAX_CORES)
    disk_gb: int = Field(default=20, ge=limits.MIN_DISK_GB, le=limits.MAX_DISK_GB)
    vlan: int | None = Field(default=None, ge=1, le=4094)
    start: bool = True


class IsoVmAction(ApiModel):
    kind: Literal["iso"] = "iso"
    node: str
    iso: str
    # From the settings, never chosen by the AI.
    storage: str
    bridge: str
    memory_mb: int
    cores: int
    disk_gb: int
    vlan: int | None = None
    start: bool

    @property
    def needs_password(self) -> bool:
        return False

    @property
    def allows_username(self) -> bool:
        return False

    @property
    def steps(self) -> list[str]:
        return [CREATING, STARTING] if self.start else [CREATING]

    def demand(self, count: int) -> Demand:
        memory = count * self.memory_mb if self.start else 0
        return Demand(self.node, memory, self.storage, count * self.disk_gb)

    async def target(self, writer: ProxmoxWriter, position: int) -> int:
        return await writer.next_id()

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        writer = backend.writer
        # Again for every machine: the server may have filled up since the proposal.
        require_room(await writer.resources(), self.demand(1))
        backend.tell(CREATING)
        warnings = await writer.create_vm(self.node, self._settings(vmid, name, writer.pool))
        # Right away, so that a machine of which the rest fails can be cleared too.
        backend.made.add(vmid, name, mac_in(await writer.config(self.node, "qemu", vmid)))
        backend.exists()
        if not self.start:
            return Outcome(warnings)
        backend.tell(STARTING)
        warnings += await writer.start(self.node, "qemu", vmid)
        return Outcome([*warnings, "Doorloop de installatie in de console."], console=writer.console_url(self.node, vmid, name))

    def _settings(self, vmid: int, name: str, pool: str) -> dict:
        network = f"virtio,bridge={self.bridge}" + (f",tag={self.vlan}" if self.vlan else "")
        # The empty disk comes first: it cannot boot yet, so the first start goes to the ISO.
        return {"vmid": vmid, "name": name, "pool": pool, "ostype": "l26", "cpu": "x86-64-v2-AES",
                "cores": self.cores, "memory": self.memory_mb, "net0": network, "scsihw": "virtio-scsi-pci",
                DISK: f"{self.storage}:{self.disk_gb}", "ide2": f"{self.iso},media=cdrom",
                "boot": f"order={DISK};ide2", **new_vlan_tags(self.vlan)}


def _short(volume: str) -> str:
    return volume.rsplit("/", 1)[-1]


def _find(found: dict[str, str], wanted: str) -> tuple[str, str]:
    matches = sorted(volume for volume in found if wanted.strip().lower() in _short(volume).lower())
    if not matches:
        known = ", ".join(sorted(map(_short, found))) or "geen"
        raise Refusal(f"Geen ISO die past bij '{wanted}'. Aanwezig: {known}. Een beheerder zet ISO's klaar in Proxmox.")
    return matches[-1], found[matches[-1]]


def _changes(action: IsoVmAction, names: list[str]) -> list[tuple[str, str]]:
    return [
        ("Actie", "VM's om te installeren"),
        ("Machines", f"{len(names)} × lege VM: {', '.join(names)}"),
        ("ISO", f"{_short(action.iso)} op {action.node}"),
        ("Geheugen per machine", f"{action.memory_mb} MB"),
        ("Processors", str(action.cores)),
        ("Schijf", f"{action.disk_gb} GB op {action.storage}"),
        ("Netwerk", f"{action.bridge}, {f'VLAN {action.vlan}' if action.vlan else 'geen VLAN'}"),
        ("Installatie", "doe je zelf in de console van Proxmox"),
        ("Starten", "ja" if action.start else "nee"),
    ]


async def plan_iso_vm(wish: IsoVmWish, writer: ProxmoxWriter) -> dict:
    check_size(writer.limits, wish.memory_mb, wish.cores, wish.disk_gb)
    if wish.vlan and wish.vlan not in writer.vlans:
        raise Refusal(f"VLAN {wish.vlan} is niet toegelaten. Een beheerder kiest de VLAN's onder Instellingen → AI.")
    resources = await writer.resources()
    volume, node = _find(await writer.isos(resources), wish.iso)
    action = IsoVmAction(node=node, iso=volume, storage=writer.storage, bridge=writer.bridge, memory_mb=wish.memory_mb,
                         cores=wish.cores, disk_gb=wish.disk_gb, vlan=wish.vlan, start=wish.start)
    names = numbered_names(wish.name, wish.count, resources)
    demand = action.demand(wish.count)
    require_room(resources, demand)
    return {"action": action, "names": names, "changes": _changes(action, names),
            "warnings": capacity_warnings(resources, demand) + await bridge_warnings(writer, node, action.bridge, action.vlan)}
