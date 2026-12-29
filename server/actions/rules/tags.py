"""Which tags a proposal may put on a machine. The tags that start with `ai-` fence in the AI: they may be given,
on the card that a person approves, but no proposal ever takes one away. Pure."""

import re

from actions.rules.planning import Refusal
from actions.rules.vlan_tag import vlan_tag

OWN_PREFIX = "ai-"
PROTECTED_TAG = "ai-protected"
# Everything else stays possible, only removing the machine is refused.
NO_DELETE_TAG = "ai-no-delete"
# Without it, and the key of the monitor, no script goes into an existing container.
SCRIPT_TAG = "ai-scripts"
# The machine can be managed, but its network stays as a person set it.
FIXED_VLAN_TAG = "ai-no-vlan"
TEMPLATE_TAG = "ai-template"
# A made-up `ai-` tag would look like a fence and do nothing.
KNOWN_OWN_TAGS = (PROTECTED_TAG, NO_DELETE_TAG, SCRIPT_TAG, FIXED_VLAN_TAG, TEMPLATE_TAG)
TAG_PATTERN = r"^[a-z0-9_][a-z0-9_+.-]{0,29}$"
MAX_TAGS = 10
WARNINGS = {
    "no-alerts": "Met no-alerts geeft een machine nooit meer een melding.",
    "no-backup": "Met no-backup meldt de monitor niet meer dat er geen back-up is.",
    "no-monitor": "Met no-monitor ziet de monitor de machine niet meer.",
    PROTECTED_TAG: "Met ai-protected kan de AI daarna niets meer voorstellen voor de machine, ook niet terugdraaien.",
    SCRIPT_TAG: "Met ai-scripts mag de AI scripts voorstellen voor de container. Een beheerder keurt elk script goed.",
    TEMPLATE_TAG: "Met ai-template mag de AI voorstellen om de machine te kopiëren.",
}


def checked_new(tags: list[str]) -> list[str]:
    """Cleaned tags to put on a machine."""
    cleaned = sorted({tag.strip().lower() for tag in tags if tag.strip()})
    for tag in cleaned:
        if not re.fullmatch(TAG_PATTERN, tag):
            raise Refusal(f"'{tag}' is geen geldige tag: kleine letters, cijfers, - _ + en punt, zonder spaties.")
        if tag.startswith(OWN_PREFIX) and tag not in KNOWN_OWN_TAGS:
            raise Refusal(f"'{tag}' bestaat niet. Deze tags met '{OWN_PREFIX}' zijn er: {', '.join(KNOWN_OWN_TAGS)}.")
    return cleaned


def checked_removed(tags: list[str]) -> list[str]:
    cleaned = checked_new(tags)
    if any(tag.startswith(OWN_PREFIX) for tag in cleaned):
        raise Refusal(f"Tags die met '{OWN_PREFIX}' beginnen regelen wat de AI mag. Weghalen doet alleen een mens, in Proxmox.")
    return cleaned


def warnings_for(tags: list[str]) -> list[str]:
    return [text for tag, text in WARNINGS.items() if tag in tags]


def merged(existing: str, added: list[str]) -> str:
    """The tags as Proxmox writes them, with the new ones beside those that were there."""
    kept = [tag for tag in re.split(r"[;, ]+", existing) if tag]
    return ";".join(kept + [tag for tag in added if tag not in kept])


def tag_settings(tags: list[str], vlan: int | None) -> dict[str, str]:
    """What a new machine gets; nothing when there is no tag to give."""
    text = merged(vlan_tag(vlan), tags)
    return {"tags": text} if text else {}


def tagged(planned: dict, tags: list[str]) -> dict:
    """Puts the asked tags on a planned proposal for new machines."""
    if cleaned := checked_new(tags):
        planned["action"].tags = cleaned
        planned["changes"].append(("Tags", ", ".join(cleaned)))
        planned["warnings"] = [*planned["warnings"], *warnings_for(cleaned)]
    return planned
