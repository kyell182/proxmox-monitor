"""Copies of a prepared template, with the tag that allows it."""

from typing import Literal

from pydantic import Field

from actions import limits
from actions.answers import Answers
from actions.backend import Backend
from actions.capacity import Demand, capacity_warnings, require_room
from actions.outcome import Outcome
from actions.made_machines import mac_in
from actions.planning import BYTES_PER_MB, Refusal, check_size, numbered_names
from actions.proxmox_writer import ProxmoxWriter
from shared.api_model import ApiModel

TEMPLATE_TAG = "ai-template"


class Template(ApiModel):
    vmid: int
    name: str
    node: str
    guest_kind: Literal["qemu", "lxc"]
    memory_mb: int


class CloneWish(ApiModel):
    template: str
    count: int = Field(ge=1, le=limits.MAX_MACHINES)
    name: str = Field(pattern=limits.NAME_PATTERN)
    memory_mb: int | None = Field(default=None, ge=limits.MIN_MEMORY_MB, le=limits.MAX_MEMORY_MB)
    cores: int | None = Field(default=None, ge=1, le=limits.MAX_CORES)
    start: bool = True


class CloneAction(ApiModel):
    kind: Literal["clone"] = "clone"
    template: Template
    memory_mb: int | None = None
    cores: int | None = None
    start: bool

    @property
    def needs_password(self) -> bool:
        return False

    @property
    def allows_username(self) -> bool:
        return False

    def demand(self, count: int) -> Demand:
        """Only memory: a copy of a template takes hardly any disk at first."""
        memory = self.memory_mb or self.template.memory_mb
        return Demand(self.template.node, count * memory if self.start else 0)

    async def target(self, writer: ProxmoxWriter, name: str) -> int:
        return await writer.next_id()

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        writer = backend.writer
        template = self.template
        require_room(await writer.resources(), self.demand(1))
        warnings = await writer.clone(template.node, template.guest_kind, template.vmid, vmid, name)
        if template.guest_kind == "lxc":
            backend.made.add(vmid, name, mac_in(await writer.config(template.node, "lxc", vmid)))
        changes = {key: value for key, value in (("memory", self.memory_mb), ("cores", self.cores)) if value}
        if changes:
            await writer.configure(template.node, template.guest_kind, vmid, changes)
        if self.start:
            warnings += await writer.start(template.node, template.guest_kind, vmid)
        return Outcome(warnings)


def templates_in(resources: list[dict], pool: str) -> list[Template]:
    """Only templates with the tag, inside the pool of the AI."""
    return [
        Template(vmid=item["vmid"], name=item.get("name", str(item["vmid"])), node=item["node"], guest_kind=item["type"],
                 memory_mb=item.get("maxmem", 0) // BYTES_PER_MB)
        for item in resources
        if item.get("type") in ("qemu", "lxc") and item.get("template") and item.get("pool") == pool
        and TEMPLATE_TAG in item.get("tags", "").split(";")
    ]


def _find(templates: list[Template], wanted: str) -> Template:
    for template in templates:
        if wanted.strip().lower() in (template.name.lower(), str(template.vmid)):
            return template
    known = ", ".join(template.name for template in templates) or "geen"
    raise Refusal(f"Onbekend sjabloon '{wanted}'. Bekende sjablonen: {known}.")


def _changes(action: CloneAction, names: list[str]) -> list[tuple[str, str]]:
    template = action.template
    memory = f"{template.memory_mb} MB" + (f" → {action.memory_mb} MB" if action.memory_mb else "")
    return [
        ("Actie", "sjabloon kopiëren"),
        ("Machines", f"{len(names)} × {'VM' if template.guest_kind == 'qemu' else 'container'}: {', '.join(names)}"),
        ("Kopie van", f"{template.name} op {template.node}"),
        ("Geheugen per machine", memory),
        ("Processors", str(action.cores) if action.cores else "zoals het sjabloon"),
        ("Starten", "ja" if action.start else "nee"),
    ]


async def plan_clone(wish: CloneWish, writer: ProxmoxWriter) -> dict:
    check_size(writer.limits, wish.memory_mb, wish.cores)
    resources = await writer.resources()
    template = _find(templates_in(resources, writer.pool), wish.template)
    action = CloneAction(template=template, memory_mb=wish.memory_mb, cores=wish.cores, start=wish.start)
    names = numbered_names(wish.name, wish.count, resources)
    demand = action.demand(wish.count)
    require_room(resources, demand)
    return {"action": action, "names": names, "changes": _changes(action, names),
            "warnings": capacity_warnings(resources, demand)}
