"""VMs that install Linux from its ISO by themselves. The person gives the account when approving;
the installer gets its answers from the monitor."""

from time import monotonic
from typing import ClassVar, Literal

from pydantic import Field

from actions.cluster.machine_numbers import first_id_field
from actions.bases.new_machine_plan import check_choices, names_that_fit
from actions.bases.new_vm import DISK, NewVmAction
from actions.cluster.addresses import addressing_for
from actions.cluster.network import bridge_warnings
from actions.cluster.presence import while_running
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.guest.access import GuestError
from actions.guest.work import GuestWork
from actions.install.expected import ROW, duration
from actions.install.families import family_of
from actions.install.family import Answered, Family, StaticNetwork
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules.tags import MAX_TAGS
from actions.rules import limits
from actions.rules.balloon import minimum_memory_field
from actions.rules.capacity import require_room
from actions.rules.fixed_address import WARNING as FIXED_WARNING, FixedAddress
from actions.rules.planning import Refusal
from actions.rules.script import clean_explanation, clean_script
from actions.rules.script_rows import script_rows
from actions.rules.volumes import known_names, newest_match, short_name
from shared.api_model import ApiModel

MIN_MEMORY_MB = 2048
MIN_DISK_GB = 10
STEPS = ["VM aanmaken", "Starten", "Antwoorden doorgeven"]
SCRIPT_STEP = "Software installeren"
# The installation itself, with the security updates, on slow disks: an hour of asking every few seconds.
INSTALL_SECONDS = 3600
INSTALLS_WITH_DHCP = ("Tijdens het installeren heeft de VM nog DHCP nodig; het vaste adres geldt vanaf de eerste start "
                      "van het geïnstalleerde systeem.")


class AutoInstallWish(ApiModel):
    iso: str = Field(min_length=3)
    count: int = Field(ge=1, le=limits.MAX_MACHINES)
    name: str = Field(pattern=limits.NAME_PATTERN)
    memory_mb: int = Field(default=2048, ge=MIN_MEMORY_MB, le=limits.MAX_MEMORY_MB)
    cores: int = Field(default=2, ge=1, le=limits.MAX_CORES)
    disk_gb: int = Field(default=20, ge=MIN_DISK_GB, le=limits.MAX_DISK_GB)
    vlan: int | None = Field(default=None, ge=1, le=4094)
    keyboard: str = Field(default="be", pattern=r"^[a-z]{0,2}$")
    # Left out: the installed system asks DHCP.
    fixed_address: FixedAddress | None = None
    script: str = ""
    explanation: str = ""
    minimum_memory_mb: int | None = minimum_memory_field()
    first_id: int | None = first_id_field()
    tags: list[str] = Field(default=[], max_length=MAX_TAGS)


class AutoInstallAction(NewVmAction):
    label: ClassVar[str] = "VM automatisch installeren"
    makes_machines: ClassVar[bool] = True
    kind: Literal["autoinstall"] = "autoinstall"
    iso: str
    keyboard: str
    time_zone: str
    script: str = ""

    @property
    def needs_password(self) -> bool:
        return True

    @property
    def allows_username(self) -> bool:
        return True

    @property
    def steps(self) -> list[str]:
        steps = [*STEPS, f"{self.family.label} installeren"]
        return [*steps, SCRIPT_STEP] if self.script else steps

    @property
    def family(self) -> Family:
        found = family_of(self.iso)
        if found is None:
            raise Refusal("Voor deze ISO is er geen automatische installatie.")
        return found

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        writer, desk = backend.writer, backend.installs
        if desk is None:
            raise Refusal("Automatisch installeren staat intussen uit.")
        if self.script and not writer.allows_scripts:
            raise Refusal("Scripts staan intussen uit.")
        require_room(await writer.resources(), self.demand(1))
        began = monotonic()
        key = backend.access.new_key() if self.script else None
        public = key.export_public_key().decode().strip() if key else ""
        answered = Answered(name, answers.username, await desk.hash(answers.password), self.keyboard, self.time_zone,
                            public, self._network_of(name))
        backend.tell(STEPS[0])
        warnings = await self.create_vm(backend, vmid, name, self._settings(vmid, name, writer.pool))
        backend.tell(STEPS[1])
        warnings += await writer.start(self.node, "qemu", vmid)
        backend.tell(STEPS[2])
        family = self.family
        await desk.hand_over(writer, self.node, vmid, answered, family)
        backend.tell(f"{family.label} installeren")
        # The guest agent only answers from the installed system, after the reboot.
        address = await while_running(writer, self.node, vmid, writer.vm_address(self.node, vmid, INSTALL_SECONDS))
        if backend.times:
            backend.times.add(family.label, self.storage, int(monotonic() - began))
        done = [*warnings, f"{family.label} is geïnstalleerd."]
        output = await self._run_script(backend, address, key) if key else ""
        return Outcome([*done, "Script uitgevoerd."] if key else done, output,
                       console=writer.console_url(self.node, vmid, name), address=address)

    def _network_of(self, name: str) -> StaticNetwork | None:
        if not self.fixed:
            return None
        return StaticNetwork(self.fixed.by_name[name], self.fixed.gateway, self.fixed.dns)

    async def _run_script(self, backend: Backend, address: str, key) -> str:
        try:
            backend.tell(SCRIPT_STEP)
            return await backend.access.set_up(address, key, GuestWork(script=self.family.first_start + self.script))
        except Exception as error:  # The system is on it by now, which the person has to know.
            message = f"{self.family.label} is geïnstalleerd, maar het inrichten lukte niet. Reden: {error}"
            raise GuestError(message, getattr(error, "output", "")) from error

    def _settings(self, vmid: int, name: str, pool: str) -> dict:
        processor = {"cpu": self.family.processor} if self.family.processor else {}
        return {**self.vm_settings(vmid, name, pool), "agent": 1, DISK: f"{self.storage}:{self.disk_gb}",
                "ide2": f"{self.iso},media=cdrom", "boot": f"order={DISK};ide2", **processor}


def _find(found: dict[str, str], wanted: str) -> tuple[str, str]:
    # Only these ISO's have an installer the monitor knows.
    usable = {volume: node for volume, node in found.items() if family_of(volume)}
    if match := newest_match(usable, wanted):
        return match
    raise Refusal("Automatisch installeren kan alleen met een ISO van Ubuntu Server, Debian netinst, Fedora Server, "
                  f"Rocky Linux, AlmaLinux (minimal of dvd) of een eigen installer. Aanwezig: {known_names(usable)}.")


def _changes(action: AutoInstallAction, names: list[str], at_once: int) -> list[tuple[str, str]]:
    return [
        ("Actie", "VM's automatisch installeren"),
        ("Machines", f"{len(names)} × nieuwe VM: {', '.join(names)}"),
        ("ISO", f"{short_name(action.iso)} op {action.node}"),
        *action.size_rows(),
        action.addressed_network_row(),
        ("Installatie", f"vanzelf, met OpenSSH; toetsenbord {action.keyboard or 'us'}, tijdzone {action.time_zone or 'UTC'}"),
        (ROW, duration(len(names), at_once)),
    ]


def _checked_script(wish: AutoInstallWish, writer: ProxmoxWriter) -> str:
    script = clean_script(wish.script)
    if script and not writer.allows_scripts:
        raise Refusal("Scripts staan uit. Een beheerder zet ze aan met ACTIONS_SCRIPTS=on.")
    return script


async def plan_auto_install(wish: AutoInstallWish, writer: ProxmoxWriter) -> dict:
    if not writer.install_url:
        raise Refusal("Automatisch installeren staat uit: een beheerder moet INSTALL_URL instellen.")
    script = _checked_script(wish, writer)
    check_choices(writer, wish)
    resources = await writer.resources()
    volume, node = _find(await writer.isos(resources), wish.iso)
    action = AutoInstallAction(node=node, iso=volume, storage=writer.storage, bridge=writer.bridge,
                               memory_mb=wish.memory_mb, cores=wish.cores, disk_gb=wish.disk_gb, vlan=wish.vlan, minimum_memory_mb=wish.minimum_memory_mb,
                               keyboard=wish.keyboard, time_zone=await writer.time_zone(node), script=script)
    names, warnings = names_that_fit(action.demand, wish, resources)
    action.fixed = await addressing_for(writer, wish.fixed_address, names, resources)
    # A new system does not take over the DNS server of Proxmox by itself.
    if action.fixed and not action.fixed.dns:
        action.fixed.dns = await writer.dns_server(node) or action.fixed.gateway
    warnings += await bridge_warnings(writer, node, action.bridge, action.vlan)
    warnings += [action.family.warning] if action.family.warning else []
    warnings += [FIXED_WARNING, INSTALLS_WITH_DHCP] if action.fixed else []
    if action.vlan:
        warnings.append(f"De VM moet vanuit VLAN {action.vlan} de monitor op {writer.install_url} kunnen bereiken.")
    changes = _changes(action, names, writer.limits.parallel) + script_rows(script, clean_explanation(wish.explanation))
    return {"action": action, "names": names, "changes": changes, "script": script, "requires_username": True,
            "confirm_name": names[0] if script else None, "warnings": warnings}
