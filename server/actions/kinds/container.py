"""New containers from an operating system template of Proxmox, with chosen settings."""

from typing import Literal

from pydantic import Field

from actions.cluster.addresses import addressing_for
from actions.cluster.made_machines import mac_in
from actions.cluster.network import bridge_warnings
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.guest.access import GuestError
from actions.guest.work import GuestWork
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


class ContainerWish(ApiModel):
    os_template: str = Field(min_length=3)
    count: int = Field(ge=1, le=limits.MAX_MACHINES)
    name: str = Field(pattern=limits.NAME_PATTERN)
    memory_mb: int = Field(default=1024, ge=limits.MIN_MEMORY_MB, le=limits.MAX_MEMORY_MB)
    cores: int = Field(default=1, ge=1, le=limits.MAX_CORES)
    disk_gb: int = Field(default=8, ge=limits.MIN_DISK_GB, le=limits.MAX_DISK_GB)
    vlan: int | None = Field(default=None, ge=1, le=4094)
    start: bool = True
    # Only the form offers turning it off.
    nesting: bool = True
    # Left out: the address comes from DHCP.
    fixed_address: FixedAddress | None = None
    script: str = ""
    explanation: str = ""


class ContainerAction(ApiModel):
    kind: Literal["container"] = "container"
    node: str
    os_template: str
    # From the settings, never chosen by the AI.
    storage: str
    bridge: str
    memory_mb: int
    cores: int
    disk_gb: int
    vlan: int | None = None
    start: bool
    # True for proposals from before this was a choice.
    nesting: bool = True
    fixed: Addressing | None = None
    script: str = ""

    @property
    def needs_password(self) -> bool:
        return True

    @property
    def allows_username(self) -> bool:
        return self.start

    @property
    def steps(self) -> list[str]:
        setting_up = ["Inrichten"] if self.script else []
        return ["Container aanmaken", *(["Starten", *setting_up] if self.start else [])]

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
        # For a user or a script the machine also gets a key of the monitor.
        key = backend.access.new_key() if answers.username or self.script else None
        login = self._login(answers, key)
        backend.tell("Container aanmaken")
        warnings = await writer.create_container(self.node, {**self._settings(vmid, name, writer.pool), **login})
        # Right away, so that a machine of which the rest fails can be cleared too.
        backend.made.add(vmid, name, mac_in(await writer.config(self.node, "lxc", vmid)))
        backend.exists()
        if self.start:
            backend.tell("Starten")
            warnings += await writer.start(self.node, "lxc", vmid)
        if not key:
            return Outcome(warnings)
        backend.tell("Inrichten")
        output = await self._set_up(backend, vmid, key, answers)
        return Outcome([*warnings, *self._report(vmid, answers)], output)

    def _login(self, answers: Answers, key) -> dict:
        # With a username root only gets a password when one was typed.
        root_password = answers.root_password if answers.username else answers.password
        login = {"password": root_password} if root_password else {}
        if key:
            login["ssh-public-keys"] = key.export_public_key().decode().strip()
        return login

    def _settings(self, vmid: int, name: str, pool: str) -> dict:
        address = self.fixed.interface(name) if self.fixed else "ip=dhcp"
        network = f"name=eth0,bridge={self.bridge},{address}" + (f",tag={self.vlan}" if self.vlan else "")
        dns = {"nameserver": self.fixed.dns} if self.fixed and self.fixed.dns else {}
        # Always unprivileged and without mounts or devices: that is the wall to the host.
        features = {"features": "nesting=1"} if self.nesting else {}
        return {"vmid": vmid, "hostname": name, "ostemplate": self.os_template, "pool": pool, "unprivileged": 1,
                "cores": self.cores, "memory": self.memory_mb, "rootfs": f"{self.storage}:{self.disk_gb}",
                # Newer systems do not work without nesting, so it is on unless a person unticks it.
                "net0": network, **dns, **features, **new_vlan_tags(self.vlan)}

    async def _set_up(self, backend: Backend, vmid: int, key, answers: Answers) -> str:
        work = GuestWork(username=answers.username, password=answers.password, script=self.script)
        try:
            address = await backend.writer.address(self.node, vmid)
            return await backend.access.set_up(address, key, work)
        except Exception as error:  # The container exists by now, which the person has to know.
            message = (f"De container is aangemaakt, maar het inrichten lukte niet. Als root beheren: "
                       f"'pct enter {vmid}' op de server. Reden: {error}")
            raise GuestError(message, getattr(error, "output", "")) from error

    def _report(self, vmid: int, answers: Answers) -> list[str]:
        lines = ["Script uitgevoerd."] if self.script else []
        if answers.username:
            root = "root heeft een eigen wachtwoord" if answers.root_password else f"als root beheren: 'pct enter {vmid}' op de server"
            lines.append(f"Gebruiker {answers.username} aangemaakt; {root}.")
        return lines


def _short(volume: str) -> str:
    return volume.rsplit("/", 1)[-1]


def _find(found: dict[str, str], wanted: str) -> tuple[str, str]:
    """The newest matching template and the node that has it."""
    matches = sorted(volume for volume in found if wanted.strip().lower() in _short(volume).lower())
    if not matches:
        known = ", ".join(sorted(map(_short, found))) or "geen"
        raise Refusal(f"Geen besturingssysteem dat past bij '{wanted}'. Aanwezig: {known}.")
    return matches[-1], found[matches[-1]]


def _changes(action: ContainerAction, names: list[str]) -> list[tuple[str, str]]:
    return [
        ("Actie", "containers aanmaken"),
        ("Machines", f"{len(names)} × nieuwe container: {', '.join(names)}"),
        ("Beveiliging", f"afgeschermd van de server (unprivileged), nesting {'aan' if action.nesting else 'uit'}"),
        ("Besturingssysteem", f"{_short(action.os_template)} op {action.node}"),
        ("Geheugen per machine", f"{action.memory_mb} MB"),
        ("Processors", str(action.cores)),
        ("Schijf", f"{action.disk_gb} GB op {action.storage}"),
        ("Netwerk", f"{action.bridge}, {f'VLAN {action.vlan}' if action.vlan else 'geen VLAN'}, "
                    f"{action.fixed.describe() if action.fixed else 'adres via DHCP'}"),
        ("Starten", "ja" if action.start else "nee"),
    ]


def _checked_script(wish: ContainerWish, writer: ProxmoxWriter) -> str:
    script = clean_script(wish.script)
    if script and not writer.allows_scripts:
        raise Refusal("Scripts staan uit. Een beheerder zet ze aan met ACTIONS_SCRIPTS=on.")
    if script and not wish.start:
        raise Refusal("Een script kan alleen draaien in een container die start.")
    return script


async def _network_warnings(writer: ProxmoxWriter, action: ContainerAction) -> list[str]:
    fixed = [FIXED_WARNING] if action.fixed else []
    if not action.vlan:
        return fixed
    warnings = fixed + await bridge_warnings(writer, action.node, action.bridge, action.vlan)
    if action.start and not action.fixed:
        warnings.append(f"Het adres komt via DHCP. Deelt niemand in VLAN {action.vlan} adressen uit, dan blijft de "
                        "container zonder netwerk en lukt het inrichten niet.")
    return warnings


async def plan_container(wish: ContainerWish, writer: ProxmoxWriter) -> dict:
    script = _checked_script(wish, writer)
    check_size(writer.limits, wish.memory_mb, wish.cores, wish.disk_gb)
    # A new machine gets no other VLAN than an existing one could be moved to.
    if wish.vlan and wish.vlan not in writer.vlans:
        raise Refusal(f"VLAN {wish.vlan} is niet toegelaten. Een beheerder kiest de VLAN's onder Instellingen → AI.")
    resources = await writer.resources()
    volume, node = _find(await writer.os_templates(resources), wish.os_template)
    action = ContainerAction(node=node, os_template=volume, storage=writer.storage, bridge=writer.bridge, memory_mb=wish.memory_mb,
                             cores=wish.cores, disk_gb=wish.disk_gb, vlan=wish.vlan, start=wish.start,
                             nesting=wish.nesting, script=script)
    names = numbered_names(wish.name, wish.count, resources)
    action.fixed = await addressing_for(writer, wish.fixed_address, names, resources)
    demand = action.demand(wish.count)
    require_room(resources, demand)
    changes = _changes(action, names) + script_rows(script, clean_explanation(wish.explanation))
    # Something that runs inside a machine is confirmed by typing its name.
    return {"action": action, "names": names, "changes": changes, "script": script, "confirm_name": names[0] if script else None,
            "warnings": capacity_warnings(resources, demand) + await _network_warnings(writer, action)}
