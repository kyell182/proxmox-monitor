"""Other tags on existing machines. A tag that fences in the AI can be given here, never taken away."""

from typing import ClassVar, Literal

from pydantic import Field

from actions.bases.several_machines import SeveralMachinesAction
from actions.cluster.machines import Machine, find_again, find_machines, tags_of
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules import limits
from actions.rules.planning import Refusal
from actions.rules.tags import MAX_TAGS, SCRIPT_TAG, checked_new, checked_removed, warnings_for
from shared.api_model import ApiModel

NEEDED = ("VM.Config.Options",)


class TagsWish(ApiModel):
    machines: list[str] = Field(min_length=1, max_length=limits.MAX_MACHINES)
    add: list[str] = Field(default=[], max_length=MAX_TAGS)
    remove: list[str] = Field(default=[], max_length=MAX_TAGS)


class Retagged(ApiModel):
    machine: Machine
    old: list[str]
    new: list[str]


class TagsAction(SeveralMachinesAction):
    label: ClassVar[str] = "tags"
    kind: Literal["tags"] = "tags"
    machines: list[Retagged]

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        item = self.entry(vmid)
        resource = await find_again(backend.writer, item.machine, NEEDED)
        if current_tags(resource) != item.old:
            raise Refusal("De tags zijn intussen anders. Doe het voorstel opnieuw.")
        changes = {"tags": ";".join(item.new)} if item.new else {"delete": "tags"}
        await backend.writer.configure(item.machine.node, item.machine.guest_kind, vmid, changes)
        return Outcome()


def current_tags(resource: dict) -> list[str]:
    return sorted({tag.strip().lower() for tag in tags_of(resource) if tag.strip()})


def _retagged(machine: Machine, resource: dict, add: list[str], remove: list[str]) -> Retagged:
    old = current_tags(resource)
    return Retagged(machine=machine, old=old, new=sorted(set(old) - set(remove) | set(add)))


def _warnings(items: list[Retagged], add: list[str], remove: list[str], always_on_tag: str) -> list[str]:
    warnings = warnings_for(add)
    if always_on_tag in remove and any(always_on_tag in item.old for item in items):
        warnings.append(f"Zonder {always_on_tag} is het niet meer ernstig als de machine uitvalt.")
    return warnings


def _risky(items: list[Retagged], always_on_tag: str) -> list[Retagged]:
    """Ask for the name: without the always-on tag turning it off later no longer does, and the script tag
    opens a container that was closed."""
    return [item for item in items
            if (always_on_tag in item.old and always_on_tag not in item.new)
            or (SCRIPT_TAG in item.new and SCRIPT_TAG not in item.old)]


def _plan(items: list[Retagged], add: list[str], remove: list[str], always_on_tag: str) -> dict:
    changed = [item for item in items if item.old != item.new]
    if not changed:
        raise Refusal("Deze tags staan al zo.")
    unprotects = [item for item in changed if always_on_tag in item.old and always_on_tag not in item.new]
    risky = _risky(changed, always_on_tag)
    if risky and len(changed) > 1:
        raise Refusal(f"Doe '{risky[0].machine.name}' apart: deze wijziging vraagt een eigen bevestiging.")
    rows = [(item.machine.name, f"{', '.join(item.old) or 'geen tags'} → {', '.join(item.new) or 'geen tags'}") for item in changed]
    return {"action": TagsAction(machines=changed), "names": [item.machine.name for item in changed],
            "changes": [("Actie", "tags aanpassen"), *rows],
            "warnings": _warnings(changed, add, remove, always_on_tag),
            "confirm_name": risky[0].machine.name if risky else None}


async def plan_tags(wish: TagsWish, writer: ProxmoxWriter) -> dict:
    add, remove = checked_new(wish.add), checked_removed(wish.remove)
    if not add and not remove:
        raise Refusal("Noem minstens één tag om toe te voegen of weg te halen.")
    resources = await writer.resources()
    found = await find_machines(writer, resources, wish.machines, NEEDED)
    items = [_retagged(machine, resource, add, remove) for machine, resource in found]
    return _plan(items, add, remove, writer.always_on_tag)
