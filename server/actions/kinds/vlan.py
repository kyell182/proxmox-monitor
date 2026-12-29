"""Another VLAN for existing machines: only one an admin allowed, and never for a machine with the tag
that keeps its network as it is. The proposal keeps no card line, which can hold addresses."""

import hashlib
from typing import ClassVar, Literal

from pydantic import Field

from actions.bases.several_machines import SeveralMachinesAction
from actions.cluster.machines import FIXED_VLAN_TAG, Machine, find_again, find_machines, tags_of
from actions.cluster.network import bridge_warnings
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules import limits
from actions.rules.planning import Refusal
from actions.rules.vlan_tag import vlan_tag, with_vlan_tag
from shared.api_model import ApiModel

NEEDED = ("VM.Config.Network",)
NO_VLAN = 0
HIGHEST_VLAN = 4094


class VlanWish(ApiModel):
    machines: list[str] = Field(min_length=1, max_length=limits.MAX_MACHINES)
    # 0 takes the machine out of its VLAN.
    vlan: int = Field(ge=NO_VLAN, le=HIGHEST_VLAN)
    card: str = Field(default="net0", pattern=r"^net\d{1,2}$")


class Rewired(ApiModel):
    machine: Machine
    old: int
    # Of the card line at the time of proposing, to see that nothing changed since.
    fingerprint: str


class VlanAction(SeveralMachinesAction):
    label: ClassVar[str] = "VLAN"
    kind: Literal["vlan"] = "vlan"
    card: str
    vlan: int
    machines: list[Rewired]

    async def run(self, backend: Backend, vmid: int, name: str, answers: Answers) -> Outcome:
        item = self.entry(vmid)
        _check_allowed(backend.writer, self.vlan)
        _check_open(item.machine.name, await find_again(backend.writer, item.machine, NEEDED))
        line = await _card_line(backend.writer, item.machine, self.card)
        if _fingerprint(line) != item.fingerprint:
            raise Refusal("De netwerkkaart is intussen anders. Doe het voorstel opnieuw.")
        changes = {self.card: with_vlan(line, self.vlan)}
        await backend.writer.configure(item.machine.node, item.machine.guest_kind, vmid, changes)
        return Outcome(await _set_tag(backend.writer, item.machine, self.vlan))


def with_vlan(line: str, vlan: int) -> str:
    """The same card line with another tag; everything else, such as the MAC address, stays."""
    parts = [part for part in line.split(",") if not part.startswith("tag=")]
    return ",".join(parts + ([f"tag={vlan}"] if vlan else []))


def _options(line: str) -> dict[str, str]:
    return dict(part.split("=", 1) for part in line.split(",") if "=" in part)


def _fingerprint(line: str) -> str:
    return hashlib.sha256(line.encode()).hexdigest()


def _words(vlan: int) -> str:
    return f"VLAN {vlan}" if vlan else "geen VLAN"


def _check_allowed(writer: ProxmoxWriter, vlan: int) -> None:
    if not writer.vlans:
        raise Refusal("VLAN's aanpassen staat uit: een beheerder heeft geen VLAN's toegelaten (Instellingen → AI, of ACTIONS_VLANS).")
    if vlan not in writer.vlans:
        allowed = ", ".join(_words(one) for one in sorted(writer.vlans))
        raise Refusal(f"{_words(vlan)} is niet toegelaten. De AI mag alleen kiezen uit: {allowed}.")


def _check_open(name: str, resource: dict) -> None:
    if FIXED_VLAN_TAG in tags_of(resource):
        raise Refusal(f"'{name}' heeft de tag {FIXED_VLAN_TAG}: het netwerk blijft zoals het is.")


async def _card_line(writer: ProxmoxWriter, machine: Machine, card: str) -> str:
    line = (await writer.config(machine.node, machine.guest_kind, machine.vmid)).get(card)
    if not line:
        raise Refusal(f"'{machine.name}' heeft geen netwerkkaart {card}.")
    if "trunks" in _options(line):
        raise Refusal(f"'{machine.name}' heeft een trunk op {card}. Die stel je zelf in, in Proxmox.")
    return line


async def _set_tag(writer: ProxmoxWriter, machine: Machine, vlan: int) -> list[str]:
    """Keeps the tag that shows the VLAN in Proxmox in step. A call of its own: without the right for tags the
    VLAN is still changed. Returns what to warn about."""
    tags = (await writer.config(machine.node, machine.guest_kind, machine.vmid)).get("tags", "")
    wanted = with_vlan_tag(tags, vlan)
    if wanted == tags:
        return []
    change = {"tags": wanted} if wanted else {"delete": "tags"}
    try:
        await writer.configure(machine.node, machine.guest_kind, machine.vmid, change)
    except RuntimeError:
        return ["Het VLAN is aangepast, de vlan-tag niet: daarvoor is het recht VM.Config.Options nodig."]
    return []


async def _warnings(writer: ProxmoxWriter, machine: Machine, line: str, vlan: int) -> list[str]:
    options = _options(line)
    warnings = []
    if options.get("ip") not in (None, "dhcp", "manual"):
        warnings.append(f"{machine.name} heeft een vast IP-adres; dat past waarschijnlijk niet in een ander netwerk.")
    bridge = options.get("bridge", "")
    return warnings + await bridge_warnings(writer, machine.node, bridge, vlan)


async def _rewired(writer: ProxmoxWriter, machine: Machine, wish: VlanWish) -> tuple[Rewired, list[str]] | None:
    """One machine that would really change, with what to warn about; None when it is there already."""
    line = await _card_line(writer, machine, wish.card)
    old = int(_options(line).get("tag", NO_VLAN))
    if old == wish.vlan:
        return None
    item = Rewired(machine=machine, old=old, fingerprint=_fingerprint(line))
    return item, await _warnings(writer, machine, line, wish.vlan)


def _plan(wish: VlanWish, items: list[Rewired], warnings: list[str]) -> dict:
    names = [item.machine.name for item in items]
    reach = "Daarna kan de machine onbereikbaar zijn."
    if wish.vlan:
        reach = f"De switch en router moeten VLAN {wish.vlan} doorlaten, anders is de machine onbereikbaar."
    rows = [(item.machine.name, f"{_words(item.old)} → {_words(wish.vlan)}") for item in items]
    return {"action": VlanAction(card=wish.card, vlan=wish.vlan, machines=items), "names": names,
            "changes": [("Actie", "VLAN aanpassen"), ("Netwerkkaart", wish.card), *rows,
                        ("Tag in Proxmox", vlan_tag(wish.vlan) or "vlan-tag weg")],
            "warnings": [reach, *dict.fromkeys(warnings)],
            # Cutting a machine off is easily done and hard to notice, so a name is typed.
            "confirm_name": names[0]}


async def plan_vlan(wish: VlanWish, writer: ProxmoxWriter) -> dict:
    _check_allowed(writer, wish.vlan)
    found = await find_machines(writer, await writer.resources(), wish.machines, NEEDED)
    for machine, resource in found:
        _check_open(machine.name, resource)
    planned = [(resource, await _rewired(writer, machine, wish)) for machine, resource in found]
    changed = [(resource, result) for resource, result in planned if result]
    if not changed:
        raise Refusal("Dit VLAN staat al zo.")
    important = [result[0] for resource, result in changed if writer.always_on_tag in tags_of(resource)]
    if important and len(changed) > 1:
        raise Refusal(f"'{important[0].machine.name}' hoort altijd aan te staan: stel dat VLAN apart voor.")
    return _plan(wish, [item for _, (item, _) in changed], [text for _, (_, texts) in changed for text in texts])
