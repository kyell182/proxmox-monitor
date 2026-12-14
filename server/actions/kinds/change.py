"""Another amount of memory or processors for an existing machine."""

from typing import Literal

from pydantic import Field, model_validator

from actions import limits
from actions.machines import Machine, find_again, find_machine, tags_of
from actions.answers import Answers
from actions.backend import Backend
from actions.outcome import Outcome
from actions.planning import BYTES_PER_MB, Refusal, check_size, memory_warnings
from actions.proxmox_writer import ProxmoxWriter
from shared.api_model import ApiModel

PRIVILEGES = {"memory": "VM.Config.Memory", "cores": "VM.Config.CPU"}
LABELS = {"memory": ("Geheugen", " MB"), "cores": ("Processorkernen", "")}
# The owner sized this machine on purpose; an AI leaves it alone.
FIXED_SIZE_TAG = "no-optimize"
# What Proxmox uses when the configuration says nothing.
DEFAULT_MEMORY_MB = 512


class ChangeWish(ApiModel):
    machine: str
    memory_mb: int | None = Field(default=None, ge=limits.MIN_MEMORY_MB, le=limits.MAX_MEMORY_MB)
    cores: int | None = Field(default=None, ge=1, le=limits.MAX_CORES)

    @model_validator(mode="after")
    def _something_changes(self) -> "ChangeWish":
        if self.memory_mb is None and self.cores is None:
            raise ValueError("nothing to change")
        return self


def current_settings(config: dict, keys) -> dict[str, int | None]:
    # A VM can write its memory as "current=2048".
    memory = int(str(config.get("memory", DEFAULT_MEMORY_MB)).split("=")[-1])
    cores = config.get("cores")
    values = {"memory": memory, "cores": int(cores) if cores else None}
    return {key: values[key] for key in keys}


class ChangeAction(ApiModel):
    kind: Literal["change"] = "change"
    machine: Machine
    old: dict[str, int | None]
    new: dict[str, int]

    @property
    def needs_password(self) -> bool:
        return False

    @property
    def allows_username(self) -> bool:
        return False

    async def target(self, writer: ProxmoxWriter, name: str) -> int:
        return self.machine.vmid

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        writer = backend.writer
        machine = self.machine
        await find_again(writer, machine, tuple(PRIVILEGES[key] for key in self.new))
        config = await writer.config(machine.node, machine.guest_kind, vmid)
        if current_settings(config, self.old) != self.old:
            raise Refusal("De instellingen zijn intussen anders. Doe het voorstel opnieuw.")
        await writer.configure(machine.node, machine.guest_kind, vmid, self.new)
        return Outcome()


def _changes(action: ChangeAction) -> list[tuple[str, str]]:
    rows = [("Actie", "instellingen aanpassen"), ("Machine", f"{action.machine.name} ({action.machine.vmid})")]
    for key, value in action.new.items():
        label, unit = LABELS[key]
        old = f"{action.old[key]}{unit}" if action.old[key] is not None else "alle"
        rows.append((label, f"{old} → {value}{unit}"))
    return rows


def _warnings(action: ChangeAction, resources: list[dict], resource: dict) -> list[str]:
    if resource.get("status") != "running":
        return []
    extra = action.new.get("memory", 0) - resource.get("maxmem", 0) // BYTES_PER_MB
    warnings = memory_warnings(resources, action.machine.node, extra) if "memory" in action.new and extra > 0 else []
    if action.machine.guest_kind == "qemu":
        warnings.append("Bij een VM die aanstaat geldt dit pas na een herstart.")
    return warnings


async def plan_change(wish: ChangeWish, writer: ProxmoxWriter) -> dict:
    new = {key: value for key, value in (("memory", wish.memory_mb), ("cores", wish.cores)) if value}
    check_size(writer.limits, wish.memory_mb, wish.cores)
    resources = await writer.resources()
    machine, resource = await find_machine(writer, resources, wish.machine, tuple(PRIVILEGES[key] for key in new))
    if FIXED_SIZE_TAG in tags_of(resource):
        raise Refusal(f"'{machine.name}' heeft de tag {FIXED_SIZE_TAG}: geheugen en cores blijven zoals ze zijn.")
    old = current_settings(await writer.config(machine.node, machine.guest_kind, machine.vmid), new)
    if old == new:
        raise Refusal(f"'{machine.name}' heeft deze instellingen al.")
    action = ChangeAction(machine=machine, old=old, new=new)
    return {"action": action, "names": [machine.name], "changes": _changes(action),
            "warnings": _warnings(action, resources, resource)}
