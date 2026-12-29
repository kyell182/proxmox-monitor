"""Copies of a prepared template, with the tag that allows it."""

from typing import ClassVar, Literal

from pydantic import Field

from actions.bases.plain import PlainAction
from actions.cluster.addresses import addressing_for
from actions.cluster.clone_address import require_settable, set_address
from actions.cluster.machine_numbers import first_id_field, number_for
from actions.cluster.machines import tags_of
from actions.cluster.made_machines import mac_in
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules import limits
from actions.rules.balloon import balloon_settings, check_minimum, minimum_memory_field, minimum_text
from actions.rules.capacity import Demand, capacity_warnings, require_room
from actions.rules.fixed_address import WARNING as FIXED_WARNING, Addressing, FixedAddress
from actions.rules.tags import MAX_TAGS, TEMPLATE_TAG, merged
from actions.rules.planning import BYTES_PER_MB, Refusal, check_size, numbered_names
from shared.api_model import ApiModel

class Template(ApiModel):
    vmid: int
    name: str
    node: str
    guest_kind: Literal["qemu", "lxc"]
    memory_mb: int
    cores: int = 0


class CloneWish(ApiModel):
    template: str
    count: int = Field(ge=1, le=limits.MAX_MACHINES)
    name: str = Field(pattern=limits.NAME_PATTERN)
    memory_mb: int | None = Field(default=None, ge=limits.MIN_MEMORY_MB, le=limits.MAX_MEMORY_MB)
    cores: int | None = Field(default=None, ge=1, le=limits.MAX_CORES)
    minimum_memory_mb: int | None = minimum_memory_field()
    start: bool = True
    # Left out: the address stays as the template has it.
    fixed_address: FixedAddress | None = None
    first_id: int | None = first_id_field()
    tags: list[str] = Field(default=[], max_length=MAX_TAGS)


class CloneAction(PlainAction):
    label: ClassVar[str] = "kopie"
    makes_machines: ClassVar[bool] = True
    kind: Literal["clone"] = "clone"
    template: Template
    memory_mb: int | None = None
    cores: int | None = None
    minimum_memory_mb: int | None = None
    start: bool
    fixed: Addressing | None = None
    first_id: int | None = None
    tags: list[str] = []

    @property
    def steps(self) -> list[str]:
        return ["Sjabloon kopiëren", *(["Starten"] if self.start else [])]

    def demand(self, count: int) -> Demand:
        """Only memory: a copy of a template takes hardly any disk at first."""
        memory = self.memory_mb or self.template.memory_mb
        return Demand(self.template.node, count * memory if self.start else 0)

    async def target(self, writer: ProxmoxWriter, position: int) -> int:
        return await number_for(writer, self.first_id, position)

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        writer = backend.writer
        template = self.template
        require_room(await writer.resources(), self.demand(1))
        backend.tell("Sjabloon kopiëren")
        warnings = await writer.clone(template.node, template.guest_kind, template.vmid, vmid, name)
        if template.guest_kind == "lxc":
            backend.made.add(vmid, name, mac_in(await writer.config(template.node, "lxc", vmid)))
        backend.exists()
        changes = {key: value for key, value in (("memory", self.memory_mb), ("cores", self.cores)) if value}
        changes.update(balloon_settings(self.minimum_memory_mb))
        if self.tags:
            # The copy has the tags of the template, and those stay.
            config = await writer.config(template.node, template.guest_kind, vmid)
            changes["tags"] = merged(config.get("tags", ""), self.tags)
        if changes:
            await writer.configure(template.node, template.guest_kind, vmid, changes)
        if self.fixed:
            await set_address(writer, template.node, template.guest_kind, vmid, self.fixed, name)
        if self.start:
            backend.tell("Starten")
            warnings += await writer.start(template.node, template.guest_kind, vmid)
        return Outcome(warnings)


def templates_in(resources: list[dict], pool: str) -> list[Template]:
    """Only templates with the tag, inside the pool of the AI."""
    return [
        Template(vmid=item["vmid"], name=item.get("name", str(item["vmid"])), node=item["node"], guest_kind=item["type"],
                 memory_mb=item.get("maxmem", 0) // BYTES_PER_MB,
                 cores=int(item.get("maxcpu", 0)))
        for item in resources
        if item.get("type") in ("qemu", "lxc") and item.get("template") and item.get("pool") == pool
        and TEMPLATE_TAG in tags_of(item)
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
        ("Geheugen per machine", memory + minimum_text(action.minimum_memory_mb)),
        ("Processors", str(action.cores) if action.cores else "zoals het sjabloon"),
        ("Netwerk", action.fixed.describe() if action.fixed else "zoals het sjabloon"),
        ("Starten", "ja" if action.start else "nee"),
    ]


async def plan_clone(wish: CloneWish, writer: ProxmoxWriter) -> dict:
    resources = await writer.resources()
    template = _find(templates_in(resources, writer.pool), wish.template)
    check_size(writer.limits, wish.memory_mb or template.memory_mb, wish.cores or template.cores)
    if wish.minimum_memory_mb and template.guest_kind != "qemu":
        raise Refusal("Een minimumgeheugen kan alleen bij een VM, niet bij een container.")
    check_minimum(wish.minimum_memory_mb, wish.memory_mb or template.memory_mb)
    action = CloneAction(template=template, memory_mb=wish.memory_mb, cores=wish.cores, start=wish.start,
                         minimum_memory_mb=wish.minimum_memory_mb)
    names = numbered_names(wish.name, wish.count, resources)
    demand = action.demand(wish.count)
    require_room(resources, demand)
    if wish.fixed_address:
        await require_settable(writer, template.node, template.guest_kind, template.vmid)
    action.fixed = await addressing_for(writer, wish.fixed_address, names, resources)
    return {"action": action, "names": names, "changes": _changes(action, names),
            "warnings": capacity_warnings(resources, demand) + ([FIXED_WARNING] if action.fixed else [])}
