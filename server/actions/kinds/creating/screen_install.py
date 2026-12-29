"""One VM on which an AI installs the system of an ISO by looking at its screen: for systems without an answer
file. The person approving gives the account; the monitor types it, the AI only names where."""

from typing import ClassVar, Literal

from pydantic import Field

from actions.bases.new_machine_plan import check_choices, names_that_fit
from actions.bases.new_vm import DISK, NewVmAction
from actions.cluster.machine_numbers import first_id_field
from actions.cluster.network import bridge_warnings
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.install.screen.console.keys import keys_for
from actions.install.screen.prompt import instructions_for
from actions.install.screen.systems import system_of
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules import limits
from actions.rules.balloon import minimum_memory_field
from actions.rules.capacity import require_room
from actions.rules.planning import Refusal
from actions.rules.tags import MAX_TAGS
from actions.rules.volumes import known_names, newest_match, short_name
from shared.api_model import ApiModel

STEPS = ["VM aanmaken", "Starten", "De AI installeert"]
MIN_MEMORY_MB = 2048
MIN_DISK_GB = 10
MAX_HINTS = 500
EXPERIMENTAL = ("Experimenteel: een AI bedient het scherm van de nieuwe VM. Dat kan mislukken, en de beelden van dat "
                "scherm gaan naar je AI-server. Controleer het resultaat in de console.")


class ScreenInstallWish(ApiModel):
    iso: str = Field(min_length=3)
    # One at a time while it is experimental.
    count: int = Field(default=1, ge=1, le=1)
    name: str = Field(pattern=limits.NAME_PATTERN)
    memory_mb: int = Field(default=4096, ge=MIN_MEMORY_MB, le=limits.MAX_MEMORY_MB)
    cores: int = Field(default=2, ge=1, le=limits.MAX_CORES)
    disk_gb: int = Field(default=30, ge=MIN_DISK_GB, le=limits.MAX_DISK_GB)
    vlan: int | None = Field(default=None, ge=1, le=4094)
    start: bool = True
    # A graphical desktop on the installed system, where the DVD leaves the choice.
    desktop: bool = False
    # What the person wants on top; it goes to the AI, so never a password.
    hints: str = Field(default="", max_length=MAX_HINTS)
    minimum_memory_mb: int | None = minimum_memory_field()
    first_id: int | None = first_id_field()
    tags: list[str] = Field(default=[], max_length=MAX_TAGS)


class ScreenInstallAction(NewVmAction):
    label: ClassVar[str] = "VM door de AI geïnstalleerd"
    makes_machines: ClassVar[bool] = True
    kind: Literal["screeninstall"] = "screeninstall"
    iso: str
    hints: str = ""
    desktop: bool = False

    @property
    def needs_password(self) -> bool:
        return True

    @property
    def allows_username(self) -> bool:
        return True

    @property
    def steps(self) -> list[str]:
        return STEPS

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        writer, desk = backend.writer, backend.screens
        if desk is None:
            raise Refusal("Installeren door de AI staat intussen uit.")
        # Everything that can be known to fail is asked before a VM is made.
        _require_typeable(answers)
        require_room(await writer.resources(), self.demand(1))
        vision = await desk.vision()
        try:
            backend.tell(STEPS[0])
            warnings = await self.create_vm(backend, vmid, name, self._settings(vmid, name, writer.pool))
            backend.tell(STEPS[1])
            warnings += await writer.start(self.node, "qemu", vmid)
            backend.tell(STEPS[2])
            system = system_of(self.iso)
            words = instructions_for(system.instructions, name, self.desktop or system.always_desktop, self.hints)
            account = {"USERNAME": answers.username, "PASSWORD": answers.password}
            ending = await desk.install(writer, self.node, vmid, vision, words, account)
        finally:
            await vision.close()
        if not ending.done:
            raise RuntimeError(f"De AI kon de installatie niet afmaken. {ending.reason} De VM blijft staan: neem het over "
                               "in de console van Proxmox of verwijder haar.")
        done = f"De AI meldt dat {system.label} geïnstalleerd is. Controleer het in de console."
        return Outcome([*warnings, done], console=writer.console_url(self.node, vmid, name))

    def _settings(self, vmid: int, name: str, pool: str) -> dict:
        # The empty disk comes first: it cannot boot yet, so the first start goes to the ISO.
        return {**self.vm_settings(vmid, name, pool), DISK: f"{self.storage}:{self.disk_gb}",
                "ide2": f"{self.iso},media=cdrom", "boot": f"order={DISK};ide2"}


def _require_typeable(answers: Answers) -> None:
    try:
        keys_for(answers.username + answers.password)
    except ValueError as error:
        raise Refusal(str(error)) from error


def _find(found: dict[str, str], wanted: str) -> tuple[str, str]:
    if match := newest_match(found, wanted):
        return match
    raise Refusal(f"Geen ISO die past bij '{wanted}'. Aanwezig: {known_names(found)}.")


def _changes(action: ScreenInstallAction, names: list[str]) -> list[tuple[str, str]]:
    hints = [("Aanwijzingen voor de AI", action.hints)] if action.hints else []
    system = system_of(action.iso)
    desktop = "altijd (dit systeem kent niet anders)" if system.always_desktop else "ja" if action.desktop else "nee"
    return [
        ("Actie", "VM door de AI laten installeren"),
        ("Machines", f"1 × nieuwe VM: {', '.join(names)}"),
        ("ISO", f"{short_name(action.iso)} op {action.node}"),
        *action.size_rows(),
        ("Netwerk", action.network_text()),
        ("Installatie", f"de AI bedient het scherm: {system.label}; duurt al snel 20 tot 60 minuten"),
        ("Bureaublad", desktop),
        *hints,
    ]


async def plan_screen_install(wish: ScreenInstallWish, writer: ProxmoxWriter) -> dict:
    if not writer.screen_model:
        raise Refusal("Installeren door de AI staat uit: een beheerder moet ACTIONS_SCREEN_MODEL instellen.")
    check_choices(writer, wish)
    resources = await writer.resources()
    volume, node = _find(await writer.isos(resources), wish.iso)
    action = ScreenInstallAction(node=node, iso=volume, storage=writer.storage, bridge=writer.bridge, hints=wish.hints.strip(), desktop=wish.desktop,
                                 memory_mb=wish.memory_mb, cores=wish.cores, disk_gb=wish.disk_gb, vlan=wish.vlan,
                                 minimum_memory_mb=wish.minimum_memory_mb)
    names, warnings = names_that_fit(action.demand, wish, resources)
    warnings += await bridge_warnings(writer, node, action.bridge, action.vlan)
    return {"action": action, "names": names, "changes": _changes(action, names), "requires_username": True,
            "warnings": [EXPERIMENTAL, *warnings]}
