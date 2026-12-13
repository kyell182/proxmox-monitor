"""Other tags on existing machines. The tags that fence in the AI itself are out of its reach."""

import re
from typing import Literal

from pydantic import Field

from actions import limits
from actions.answers import Answers
from actions.backend import Backend
from actions.machines import Machine, find_again, find_machines, tags_of
from actions.outcome import Outcome
from actions.planning import Refusal
from actions.proxmox_writer import ProxmoxWriter
from shared.api_model import ApiModel

NEEDED = ("VM.Config.Options",)
OWN_PREFIX = "ai-"
TAG_PATTERN = r"^[a-z0-9_][a-z0-9_+.-]{0,29}$"
MAX_TAGS = 10
WARNINGS = {
    ("add", "no-alerts"): "Met no-alerts geeft deze machine nooit meer een melding.",
    ("add", "no-backup"): "Met no-backup meldt de monitor niet meer dat er geen back-up is.",
}


class TagsWish(ApiModel):
    machines: list[str] = Field(min_length=1, max_length=limits.MAX_MACHINES)
    add: list[str] = Field(default=[], max_length=MAX_TAGS)
    remove: list[str] = Field(default=[], max_length=MAX_TAGS)


class Retagged(ApiModel):
    machine: Machine
    old: list[str]
    new: list[str]


class TagsAction(ApiModel):
    kind: Literal["tags"] = "tags"
    machines: list[Retagged]

    @property
    def needs_password(self) -> bool:
        return False

    @property
    def allows_username(self) -> bool:
        return False

    async def target(self, writer: ProxmoxWriter, name: str) -> int:
        return next(item.machine.vmid for item in self.machines if item.machine.name == name)

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        item = next(item for item in self.machines if item.machine.vmid == vmid)
        resource = await find_again(backend.writer, item.machine, NEEDED)
        if current_tags(resource) != item.old:
            raise Refusal("De tags zijn intussen anders. Doe het voorstel opnieuw.")
        changes = {"tags": ";".join(item.new)} if item.new else {"delete": "tags"}
        await backend.writer.configure(item.machine.node, item.machine.guest_kind, vmid, changes)
        return Outcome()


def current_tags(resource: dict) -> list[str]:
    return sorted({tag.strip().lower() for tag in tags_of(resource) if tag.strip()})


def _checked(tags: list[str]) -> list[str]:
    cleaned = [tag.strip().lower() for tag in tags]
    for tag in cleaned:
        if tag.startswith(OWN_PREFIX):
            raise Refusal(f"Tags die met '{OWN_PREFIX}' beginnen regelen wat de AI mag. Die zet alleen een mens, in Proxmox.")
        if not re.fullmatch(TAG_PATTERN, tag):
            raise Refusal(f"'{tag}' is geen geldige tag: kleine letters, cijfers, - _ + en punt, zonder spaties.")
    return cleaned


def _retagged(machine: Machine, resource: dict, add: list[str], remove: list[str]) -> Retagged:
    old = current_tags(resource)
    return Retagged(machine=machine, old=old, new=sorted(set(old) - set(remove) | set(add)))


def _warnings(items: list[Retagged], add: list[str], remove: list[str], always_on_tag: str) -> list[str]:
    warnings = [text for (_, tag), text in WARNINGS.items() if tag in add]
    if always_on_tag in remove and any(always_on_tag in item.old for item in items):
        warnings.append(f"Zonder {always_on_tag} is het niet meer ernstig als de machine uitvalt.")
    return warnings


def _plan(items: list[Retagged], add: list[str], remove: list[str], always_on_tag: str) -> dict:
    changed = [item for item in items if item.old != item.new]
    if not changed:
        raise Refusal("Deze tags staan al zo.")
    unprotects = [item for item in changed if always_on_tag in item.old and always_on_tag not in item.new]
    # Without the tag, turning it off later no longer asks for its name, so this does.
    if unprotects and len(changed) > 1:
        raise Refusal(f"Haal {always_on_tag} van '{unprotects[0].machine.name}' apart weg: het vraagt een eigen bevestiging.")
    rows = [(item.machine.name, f"{', '.join(item.old) or 'geen tags'} → {', '.join(item.new) or 'geen tags'}") for item in changed]
    return {"action": TagsAction(machines=changed), "names": [item.machine.name for item in changed],
            "changes": [("Actie", "tags aanpassen"), *rows],
            "warnings": _warnings(changed, add, remove, always_on_tag),
            "confirm_name": unprotects[0].machine.name if unprotects else None}


async def plan_tags(wish: TagsWish, writer: ProxmoxWriter) -> dict:
    add, remove = _checked(wish.add), _checked(wish.remove)
    if not add and not remove:
        raise Refusal("Noem minstens één tag om toe te voegen of weg te halen.")
    resources = await writer.resources()
    found = await find_machines(writer, resources, wish.machines, NEEDED)
    items = [_retagged(machine, resource, add, remove) for machine, resource in found]
    return _plan(items, add, remove, writer.always_on_tag)
