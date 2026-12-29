"""New VMs from a cloud image: Linux is already on it, cloud-init sets it up at the first start."""

from typing import Literal

from pydantic import Field

from actions.cluster.addresses import addressing_for
from actions.cluster.made_machines import mac_in
from actions.cluster.network import bridge_warnings
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.guest.access import GuestError
from actions.guest.cloud_init import cloud_init_settings
from actions.guest.time_zone import with_time_zone
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules import limits
from actions.rules.capacity import Demand, capacity_warnings, require_room
from actions.rules.fixed_address import WARNING as FIXED_WARNING, Addressing, FixedAddress
from actions.rules.planning import Refusal, check_size, numbered_names
from actions.rules.script import clean_explanation, clean_script
from actions.rules.script_rows import script_rows
from actions.rules.vlan_tag import new_vlan_tags
from shared.api_model import ApiModel

DISK = "scsi0"
# The steps of one machine, as the card shows them.
CREATING = "VM aanmaken"
STARTING = "Starten"
WAITING = "Wachten op het netwerk"
INSTALLING = "Software installeren"
# Smaller than this the image itself does not fit.
MIN_VM_DISK_GB = 5


class VmWish(ApiModel):
    image: str = Field(min_length=3)
    count: int = Field(ge=1, le=limits.MAX_MACHINES)
    name: str = Field(pattern=limits.NAME_PATTERN)
    memory_mb: int = Field(default=2048, ge=512, le=limits.MAX_MEMORY_MB)
    cores: int = Field(default=2, ge=1, le=limits.MAX_CORES)
    disk_gb: int = Field(default=10, ge=MIN_VM_DISK_GB, le=limits.MAX_DISK_GB)
    vlan: int | None = Field(default=None, ge=1, le=4094)
    start: bool = True
    # Left out: the address comes from DHCP.
    fixed_address: FixedAddress | None = None
    script: str = ""
    explanation: str = ""


class VmAction(ApiModel):
    kind: Literal["vm"] = "vm"
    node: str
    image: str
    # From the settings, never chosen by the AI.
    storage: str
    bridge: str
    snippet: str = ""
    memory_mb: int
    cores: int
    disk_gb: int
    vlan: int | None = None
    start: bool
    fixed: Addressing | None = None
    script: str = ""

    @property
    def needs_password(self) -> bool:
        return True

    @property
    def allows_username(self) -> bool:
        return True

    @property
    def steps(self) -> list[str]:
        if not self.start:
            return [CREATING]
        return [CREATING, STARTING, *([WAITING, INSTALLING] if self.script else [])]

    def demand(self, count: int) -> Demand:
        memory = count * self.memory_mb if self.start else 0
        return Demand(self.node, memory, self.storage, count * self.disk_gb)

    async def target(self, writer: ProxmoxWriter, position: int) -> int:
        return await writer.next_id()

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        writer = backend.writer
        if self.script and not writer.allows_scripts:
            raise Refusal("Scripts staan intussen uit.")
        # Again for every machine: the server may have filled up since the proposal.
        require_room(await writer.resources(), self.demand(1))
        key = backend.access.new_key() if self.script else None
        backend.tell(CREATING)
        warnings = await self._create(backend, vmid, name, answers, key)
        done = [f"Gebruiker {answers.username} aangemaakt."]
        if not self.start:
            return Outcome([*warnings, *done])
        backend.tell(STARTING)
        warnings += await writer.start(self.node, "qemu", vmid)
        if not key:
            return Outcome([*warnings, *done])
        output = await self._run_script(backend, vmid, key, answers.username)
        return Outcome([*warnings, "Script uitgevoerd.", *done], output)

    async def _create(self, backend: Backend, vmid: int, name: str, answers: Answers, key) -> list[str]:
        writer = backend.writer
        public = key.export_public_key().decode().strip() if key else ""
        address = self.fixed.interface(name) if self.fixed else "ip=dhcp"
        dns = self.fixed.dns if self.fixed else ""
        login = cloud_init_settings(answers.username, answers.password, public, self.snippet, address, dns)
        warnings = await writer.create_vm(self.node, {**self._settings(vmid, name, writer.pool), **login})
        # Right away, so that a machine of which the rest fails can be cleared too.
        backend.made.add(vmid, name, mac_in(await writer.config(self.node, "qemu", vmid)))
        backend.exists()
        return warnings + await writer.resize(self.node, "qemu", vmid, DISK, f"{self.disk_gb}G")

    def _settings(self, vmid: int, name: str, pool: str) -> dict:
        network = f"virtio,bridge={self.bridge}" + (f",tag={self.vlan}" if self.vlan else "")
        return {"vmid": vmid, "name": name, "pool": pool, "ostype": "l26", "cpu": "x86-64-v2-AES",
                "cores": self.cores, "memory": self.memory_mb, "net0": network, "scsihw": "virtio-scsi-pci",
                DISK: f"{self.storage}:0,import-from={self.image}", "ide2": f"{self.storage}:cloudinit",
                # Cloud images write what happens at the start to the serial port.
                "boot": f"order={DISK}", "serial0": "socket", **new_vlan_tags(self.vlan)}

    async def _run_script(self, backend: Backend, vmid: int, key, username: str) -> str:
        try:
            backend.tell(WAITING)
            address = await backend.writer.vm_address(self.node, vmid)
            backend.tell(INSTALLING)
            return await backend.access.run_in_new_vm(address, username, key, self.script)
        except Exception as error:  # The VM exists by now, which the person has to know.
            message = f"De VM is aangemaakt, maar het inrichten lukte niet. Reden: {error}"
            raise GuestError(message, getattr(error, "output", "")) from error


def _short(volume: str) -> str:
    return volume.rsplit("/", 1)[-1]


def _find(found: dict[str, str], wanted: str) -> tuple[str, str]:
    """The newest matching image and the node that has it."""
    matches = sorted(volume for volume in found if wanted.strip().lower() in _short(volume).lower())
    if not matches:
        known = ", ".join(sorted(map(_short, found))) or "geen"
        raise Refusal(f"Geen beeld dat past bij '{wanted}'. Aanwezig: {known}. Een beheerder zet beelden in "
                      "Proxmox klaar onder de inhoudssoort Import.")
    return matches[-1], found[matches[-1]]


def _changes(action: VmAction, names: list[str]) -> list[tuple[str, str]]:
    return [
        ("Actie", "VM's aanmaken"),
        ("Machines", f"{len(names)} × nieuwe VM: {', '.join(names)}"),
        ("Beeld", f"{_short(action.image)} op {action.node}"),
        ("Geheugen per machine", f"{action.memory_mb} MB"),
        ("Processors", str(action.cores)),
        ("Schijf", f"{action.disk_gb} GB op {action.storage}"),
        ("Netwerk", f"{action.bridge}, {f'VLAN {action.vlan}' if action.vlan else 'geen VLAN'}, "
                    f"{action.fixed.describe() if action.fixed else 'adres via DHCP'}"),
        ("Bij de eerste start", f"gebruiker en wachtwoord{f', {_short(action.snippet)}' if action.snippet else ''}"),
        ("Starten", "ja" if action.start else "nee"),
    ]


def _checked_script(wish: VmWish, writer: ProxmoxWriter) -> str:
    script = clean_script(wish.script)
    if not script:
        return ""
    if not writer.allows_scripts:
        raise Refusal("Scripts staan uit. Een beheerder zet ze aan met ACTIONS_SCRIPTS=on.")
    if not writer.vm_snippet:
        raise Refusal("Een script in een VM kan pas als een beheerder ACTIONS_VM_SNIPPET instelt.")
    if not wish.start:
        raise Refusal("Een script kan alleen draaien in een VM die start.")
    return script


async def _network_warnings(writer: ProxmoxWriter, action: VmAction) -> list[str]:
    warnings = await bridge_warnings(writer, action.node, action.bridge, action.vlan)
    warnings += [FIXED_WARNING] if action.fixed else []
    if action.vlan and action.start and not action.fixed:
        warnings.append(f"Het adres komt via DHCP. Deelt niemand in VLAN {action.vlan} adressen uit, dan blijft de "
                        "VM zonder netwerk.")
    return warnings


async def plan_vm(wish: VmWish, writer: ProxmoxWriter) -> dict:
    script = _checked_script(wish, writer)
    check_size(writer.limits, wish.memory_mb, wish.cores, wish.disk_gb)
    if wish.vlan and wish.vlan not in writer.vlans:
        raise Refusal(f"VLAN {wish.vlan} is niet toegelaten. Een beheerder kiest de VLAN's onder Instellingen → AI.")
    resources = await writer.resources()
    volume, node = _find(await writer.images(resources), wish.image)
    script = with_time_zone(script, await writer.time_zone(node))
    action = VmAction(node=node, image=volume, storage=writer.storage, bridge=writer.bridge, snippet=writer.vm_snippet,
                      memory_mb=wish.memory_mb, cores=wish.cores, disk_gb=wish.disk_gb, vlan=wish.vlan,
                      start=wish.start, script=script)
    names = numbered_names(wish.name, wish.count, resources)
    action.fixed = await addressing_for(writer, wish.fixed_address, names, resources)
    demand = action.demand(wish.count)
    require_room(resources, demand)
    changes = _changes(action, names) + script_rows(script, clean_explanation(wish.explanation))
    return {"action": action, "names": names, "changes": changes, "script": script, "requires_username": True,
            "confirm_name": names[0] if script else None,
            "warnings": capacity_warnings(resources, demand) + await _network_warnings(writer, action)}
