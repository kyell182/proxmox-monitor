"""New containers from an operating system template of Proxmox, with chosen settings."""

from typing import Literal

from pydantic import Field

from actions import limits
from actions.answers import Answers
from actions.backend import Backend
from actions.planning import Refusal, memory_warnings, numbered_names
from actions.proxmox_writer import ProxmoxWriter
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

    @property
    def needs_password(self) -> bool:
        return True

    @property
    def allows_username(self) -> bool:
        return self.start

    async def target(self, writer: ProxmoxWriter, name: str) -> int:
        return await writer.next_id()

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> list[str]:
        writer = backend.writer
        # With a username the machine also gets a key of the monitor, and root only a password when one was typed.
        key = backend.accounts.new_key() if answers.username else None
        root_password = answers.root_password if key else answers.password
        login = {"password": root_password} if root_password else {}
        if key:
            login["ssh-public-keys"] = key.export_public_key().decode().strip()
        warnings = await writer.create_container(self.node, {**self._settings(vmid, name, writer.pool), **login})
        if self.start:
            warnings += await writer.start(self.node, "lxc", vmid)
        if key:
            warnings.append(await self._make_user(backend, vmid, key, answers))
        return warnings

    def _settings(self, vmid: int, name: str, pool: str) -> dict:
        network = f"name=eth0,bridge={self.bridge},ip=dhcp" + (f",tag={self.vlan}" if self.vlan else "")
        # Always unprivileged and without mounts or devices: that is the wall to the host.
        return {"vmid": vmid, "hostname": name, "ostemplate": self.os_template, "pool": pool, "unprivileged": 1,
                "cores": self.cores, "memory": self.memory_mb, "rootfs": f"{self.storage}:{self.disk_gb}",
                # Newer systems do not work without nesting; Proxmox itself turns it on for unprivileged containers.
                "net0": network, "features": "nesting=1"}

    async def _make_user(self, backend: Backend, vmid: int, key, answers: Answers) -> str:
        try:
            address = await backend.writer.address(self.node, vmid)
            await backend.accounts.create(address, key, answers.username, answers.password)
        except Exception as error:  # The container exists by now, which the person has to know.
            raise RuntimeError(f"De container is aangemaakt, maar de gebruiker niet. Als root beheren: "
                               f"'pct enter {vmid}' op de server. Reden: {error}") from error
        root = "root heeft een eigen wachtwoord" if answers.root_password else f"als root beheren: 'pct enter {vmid}' op de server"
        return f"Gebruiker {answers.username} aangemaakt; {root}."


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
        ("Machines", f"{len(names)} × nieuwe container: {', '.join(names)}"),
        ("Beveiliging", "unprivileged, nesting aan"),
        ("Besturingssysteem", f"{_short(action.os_template)} op {action.node}"),
        ("Geheugen per machine", f"{action.memory_mb} MB"),
        ("Processors", str(action.cores)),
        ("Schijf", f"{action.disk_gb} GB op {action.storage}"),
        ("Netwerk", f"{action.bridge}, {f'VLAN {action.vlan}' if action.vlan else 'geen VLAN'}, adres via DHCP"),
        ("Starten", "ja" if action.start else "nee"),
    ]


async def plan_container(wish: ContainerWish, writer: ProxmoxWriter) -> dict:
    resources = await writer.resources()
    volume, node = _find(await writer.os_templates(resources), wish.os_template)
    action = ContainerAction(node=node, os_template=volume, storage=writer.storage, bridge=writer.bridge,
                             memory_mb=wish.memory_mb, cores=wish.cores, disk_gb=wish.disk_gb, vlan=wish.vlan, start=wish.start)
    names = numbered_names(wish.name, wish.count, resources)
    return {"action": action, "names": names, "changes": _changes(action, names),
            "warnings": memory_warnings(resources, node, wish.count * wish.memory_mb)}
