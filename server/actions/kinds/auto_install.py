"""VMs that install Linux from its ISO by themselves. The person gives the account when approving;
the installer gets its answers from the monitor."""

from typing import Literal

from pydantic import Field

from actions.cluster.addresses import addressing_for
from actions.cluster.made_machines import mac_in
from actions.cluster.network import bridge_warnings
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.guest.access import GuestError
from actions.guest.work import GuestWork
from actions.install.families import family_of
from actions.install.family import Answered, Family, StaticNetwork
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


class AutoInstallAction(ApiModel):
    kind: Literal["autoinstall"] = "autoinstall"
    node: str
    iso: str
    storage: str
    bridge: str
    memory_mb: int
    cores: int
    disk_gb: int
    vlan: int | None = None
    keyboard: str
    time_zone: str
    start: bool = True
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
        steps = [*STEPS, f"{self.family.label} installeren"]
        return [*steps, SCRIPT_STEP] if self.script else steps

    @property
    def family(self) -> Family:
        found = family_of(self.iso)
        if found is None:
            raise Refusal("Voor deze ISO is er geen automatische installatie.")
        return found

    def demand(self, count: int) -> Demand:
        return Demand(self.node, count * self.memory_mb, self.storage, count * self.disk_gb)

    async def target(self, writer: ProxmoxWriter, position: int) -> int:
        return await writer.next_id()

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        writer, desk = backend.writer, backend.installs
        if desk is None:
            raise Refusal("Automatisch installeren staat intussen uit.")
        if self.script and not writer.allows_scripts:
            raise Refusal("Scripts staan intussen uit.")
        require_room(await writer.resources(), self.demand(1))
        key = backend.access.new_key() if self.script else None
        public = key.export_public_key().decode().strip() if key else ""
        answered = Answered(name, answers.username, await desk.hash(answers.password), self.keyboard, self.time_zone,
                            public, self._network_of(name))
        backend.tell(STEPS[0])
        warnings = await writer.create_vm(self.node, self._settings(vmid, name, writer.pool))
        backend.made.add(vmid, name, mac_in(await writer.config(self.node, "qemu", vmid)))
        backend.exists()
        backend.tell(STEPS[1])
        warnings += await writer.start(self.node, "qemu", vmid)
        backend.tell(STEPS[2])
        family = self.family
        await desk.hand_over(writer, self.node, vmid, answered, family)
        backend.tell(f"{family.label} installeren")
        # The guest agent only answers from the installed system, after the reboot.
        address = await writer.vm_address(self.node, vmid, INSTALL_SECONDS)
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
        network = f"virtio,bridge={self.bridge}" + (f",tag={self.vlan}" if self.vlan else "")
        return {"vmid": vmid, "name": name, "pool": pool, "ostype": "l26", "cpu": "x86-64-v2-AES",
                "cores": self.cores, "memory": self.memory_mb, "net0": network, "scsihw": "virtio-scsi-pci",
                "agent": 1, DISK: f"{self.storage}:{self.disk_gb}", "ide2": f"{self.iso},media=cdrom",
                "boot": f"order={DISK};ide2", **new_vlan_tags(self.vlan)}


def _short(volume: str) -> str:
    return volume.rsplit("/", 1)[-1]


def _find(found: dict[str, str], wanted: str) -> tuple[str, str]:
    # Only these ISO's have an installer the monitor knows.
    usable = {volume: node for volume, node in found.items() if family_of(volume)}
    matches = sorted(volume for volume in usable if wanted.strip().lower() in _short(volume).lower())
    if not matches:
        known = ", ".join(sorted(map(_short, usable))) or "geen"
        raise Refusal(f"Automatisch installeren kan alleen met een Ubuntu Server- of Debian netinst-ISO. Aanwezig: {known}.")
    return matches[-1], usable[matches[-1]]


def _duration(at_once: int) -> str:
    return f"{at_once} tegelijk" if at_once > 1 else "na elkaar"


def _changes(action: AutoInstallAction, names: list[str], at_once: int) -> list[tuple[str, str]]:
    return [
        ("Actie", "VM's automatisch installeren"),
        ("Machines", f"{len(names)} × nieuwe VM: {', '.join(names)}"),
        ("ISO", f"{_short(action.iso)} op {action.node}"),
        ("Geheugen per machine", f"{action.memory_mb} MB"),
        ("Processors", str(action.cores)),
        ("Schijf", f"{action.disk_gb} GB op {action.storage}"),
        ("Netwerk", f"{action.bridge}, {f'VLAN {action.vlan}' if action.vlan else 'geen VLAN'}, "
                    f"{action.fixed.describe() if action.fixed else 'adres via DHCP'}"),
        ("Installatie", f"vanzelf, met OpenSSH; toetsenbord {action.keyboard or 'us'}, tijdzone {action.time_zone or 'UTC'}"),
        ("Duur", f"reken op een kwartier per machine, {_duration(at_once)}"),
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
    check_size(writer.limits, wish.memory_mb, wish.cores, wish.disk_gb)
    if wish.vlan and wish.vlan not in writer.vlans:
        raise Refusal(f"VLAN {wish.vlan} is niet toegelaten. Een beheerder kiest de VLAN's onder Instellingen → AI.")
    resources = await writer.resources()
    volume, node = _find(await writer.isos(resources), wish.iso)
    action = AutoInstallAction(node=node, iso=volume, storage=writer.storage, bridge=writer.bridge,
                               memory_mb=wish.memory_mb, cores=wish.cores, disk_gb=wish.disk_gb, vlan=wish.vlan,
                               keyboard=wish.keyboard, time_zone=await writer.time_zone(node), script=script)
    names = numbered_names(wish.name, wish.count, resources)
    action.fixed = await addressing_for(writer, wish.fixed_address, names, resources)
    # A new system does not take over the DNS server of Proxmox by itself.
    if action.fixed and not action.fixed.dns:
        action.fixed.dns = await writer.dns_server(node) or action.fixed.gateway
    demand = action.demand(wish.count)
    require_room(resources, demand)
    warnings = capacity_warnings(resources, demand) + await bridge_warnings(writer, node, action.bridge, action.vlan)
    warnings += [action.family.warning] if action.family.warning else []
    warnings += [FIXED_WARNING, INSTALLS_WITH_DHCP] if action.fixed else []
    if action.vlan:
        warnings.append(f"De VM moet vanuit VLAN {action.vlan} de monitor op {writer.install_url} kunnen bereiken.")
    changes = _changes(action, names, writer.limits.parallel) + script_rows(script, clean_explanation(wish.explanation))
    return {"action": action, "names": names, "changes": changes, "script": script, "requires_username": True,
            "confirm_name": names[0] if script else None, "warnings": warnings}
