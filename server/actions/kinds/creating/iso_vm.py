"""Empty VMs with an installation ISO in the drive. A person walks through the installer in the console of
Proxmox, so no password or user is asked here."""

from typing import ClassVar, Literal

from pydantic import Field

from actions.cluster.machine_numbers import first_id_field
from actions.bases.new_machine_plan import check_choices, names_that_fit
from actions.bases.new_vm import DISK, NewVmAction
from actions.cluster.network import bridge_warnings
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules.tags import MAX_TAGS
from actions.rules import limits
from actions.rules.balloon import minimum_memory_field
from actions.rules.capacity import require_room
from actions.rules.planning import Refusal
from actions.rules.volumes import known_names, newest_match, short_name
from shared.api_model import ApiModel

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
    minimum_memory_mb: int | None = minimum_memory_field()
    first_id: int | None = first_id_field()
    tags: list[str] = Field(default=[], max_length=MAX_TAGS)


class IsoVmAction(NewVmAction):
    label: ClassVar[str] = "VM om te installeren"
    makes_machines: ClassVar[bool] = True
    kind: Literal["iso"] = "iso"
    iso: str

    @property
    def needs_password(self) -> bool:
        return False

    @property
    def allows_username(self) -> bool:
        return False

    @property
    def steps(self) -> list[str]:
        return [CREATING, STARTING] if self.start else [CREATING]

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        writer = backend.writer
        # Again for every machine: the server may have filled up since the proposal.
        require_room(await writer.resources(), self.demand(1))
        backend.tell(CREATING)
        warnings = await self.create_vm(backend, vmid, name, self._settings(vmid, name, writer.pool))
        if not self.start:
            return Outcome(warnings)
        backend.tell(STARTING)
        warnings += await writer.start(self.node, "qemu", vmid)
        return Outcome([*warnings, "Doorloop de installatie in de console."], console=writer.console_url(self.node, vmid, name))

    def _settings(self, vmid: int, name: str, pool: str) -> dict:
        # The empty disk comes first: it cannot boot yet, so the first start goes to the ISO.
        return {**self.vm_settings(vmid, name, pool), DISK: f"{self.storage}:{self.disk_gb}",
                "ide2": f"{self.iso},media=cdrom", "boot": f"order={DISK};ide2"}


def _find(found: dict[str, str], wanted: str) -> tuple[str, str]:
    if match := newest_match(found, wanted):
        return match
    raise Refusal(f"Geen ISO die past bij '{wanted}'. Aanwezig: {known_names(found)}. Een beheerder zet ISO's klaar in Proxmox.")


def _changes(action: IsoVmAction, names: list[str]) -> list[tuple[str, str]]:
    return [
        ("Actie", "VM's om te installeren"),
        ("Machines", f"{len(names)} × lege VM: {', '.join(names)}"),
        ("ISO", f"{short_name(action.iso)} op {action.node}"),
        *action.size_rows(),
        ("Netwerk", action.network_text()),
        ("Installatie", "doe je zelf in de console van Proxmox"),
        ("Starten", "ja" if action.start else "nee"),
    ]


async def plan_iso_vm(wish: IsoVmWish, writer: ProxmoxWriter) -> dict:
    check_choices(writer, wish)
    resources = await writer.resources()
    volume, node = _find(await writer.isos(resources), wish.iso)
    action = IsoVmAction(node=node, iso=volume, storage=writer.storage, bridge=writer.bridge, memory_mb=wish.memory_mb,
                         cores=wish.cores, disk_gb=wish.disk_gb, vlan=wish.vlan, minimum_memory_mb=wish.minimum_memory_mb, start=wish.start)
    names, warnings = names_that_fit(action.demand, wish, resources)
    return {"action": action, "names": names, "changes": _changes(action, names),
            "warnings": warnings + await bridge_warnings(writer, node, action.bridge, action.vlan)}
