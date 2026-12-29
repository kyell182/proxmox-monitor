"""Turns a filled-in form into the same proposal an AI would make, so that the same limits, the second AI and
the approval of a person apply."""

from dataclasses import replace

from actions.ai_tools import AiActions
from actions.form.keyboard import keyboard_script
from actions.form.order import Order
from actions.form.packages import install_script
from actions.kinds.registry import BY_NAME
from actions.proposal.service import ActionService
from actions.rules.planning import Refusal
from review.asking import Asking

ASKED_BY = "formulier"
def _script(order: Order) -> str:
    installing = install_script(order.source, order.packages)
    # A container has no keyboard of its own: its console is a terminal in your own browser.
    layout = order.keyboard if order.kind == "vm" else ""
    keys = keyboard_script(order.source, layout, updated=bool(installing))
    return "\n".join(part for part in (installing, keys, order.script.strip()) if part)


def _kind(order: Order) -> str:
    if order.kind == "iso" and order.by_ai:
        return "screeninstall"
    return "autoinstall" if order.kind == "iso" and order.auto else order.kind


def _wish(order: Order):
    kind = BY_NAME[_kind(order)]
    values = order.model_dump(exclude={"kind", "source", "packages", "script", "keyboard", "auto", "exercise", "by_ai", "hints", "desktop", "ssh"}, exclude_none=True)
    values[kind.source_field] = order.source
    if order.fixed_address and _kind(order) in ("iso", "screeninstall"):
        raise Refusal("Bij zelf installeren vul je het adres in het installatieprogramma in.")
    if _kind(order) != "container":
        del values["nesting"]
    elif order.minimum_memory_mb:
        raise Refusal("Een minimumgeheugen kan alleen bij een VM, niet bij een container.")
    if _kind(order) == "screeninstall":
        values["hints"], values["desktop"], values["ssh"] = order.hints, order.desktop, order.ssh
    if _kind(order) in ("clone", "iso"):
        if order.packages or order.script.strip():
            raise Refusal("Pakketten en scripts kunnen niet bij een kopie of bij zelf installeren.")
        return kind.wish(**values)
    if _kind(order) == "autoinstall":
        values["keyboard"] = order.keyboard
    return kind.wish(**values, script=_script(order))


def _described(order: Order) -> str:
    """What the second AI compares the proposal with, instead of a question. Everything that was filled in,
    or it takes a size or a setting for something nobody asked."""
    filled = [f"{order.count} × {order.kind} van {order.source}", f"naam {order.name}"]
    filled += [f"geheugen {order.memory_mb} MB"] if order.memory_mb else []
    filled += [f"minimumgeheugen {order.minimum_memory_mb} MB (ballooning)"] if order.minimum_memory_mb else []
    filled += [f"processors {order.cores}"] if order.cores else []
    filled += [f"schijf {order.disk_gb} GB"] if order.disk_gb else []
    filled += [f"VLAN {order.vlan}" if order.vlan else "geen VLAN", "starten" if order.start else "niet starten"]
    filled += [f"nummers vanaf {order.first_id}"] if order.first_id else []
    filled += [f"tags {', '.join(order.tags)}"] if order.tags else []
    if fixed := order.fixed_address:
        filled.append(f"vast adres vanaf {fixed.ip}, gateway {fixed.gateway}" + (f", DNS {fixed.dns}" if fixed.dns else ""))
    if order.kind == "container" and not order.nesting:
        filled.append("nesting uit")
    if _kind(order) == "autoinstall":
        filled.append(f"automatisch installeren met toetsenbord {order.keyboard or 'us'} (hoort er altijd bij: "
                      "OpenSSH-server, guest agent en de hele schijf)")
    if _kind(order) == "screeninstall":
        filled.append("een AI installeert door het scherm te bedienen")
        filled.append("met grafisch bureaublad" if order.desktop else "zonder grafisch bureaublad (tenzij het systeem niet anders kan)")
        filled += ["met een SSH-server"] if order.ssh else []
        filled += [f"aanwijzingen voor die AI: {order.hints}"] if order.hints else []
    if order.kind == "vm" and order.keyboard:
        filled.append(f"toetsenbord {order.keyboard} (daarvoor zet de monitor keyboard-configuration in het script)")
    if order.packages:
        filled.append(f"pakketten: {', '.join(order.packages)} (daarvan maakt de monitor het installatiescript)")
    if order.script.strip():
        filled.append("met een eigen script, door de beheerder zelf in het formulier getypt of gekozen")
    if order.exercise:
        filled.append("als oefening met bewuste fouten")
    return f"Ingevuld in het formulier: {', '.join(filled)}."


def asking_for(order: Order) -> Asking:
    """What the second AI holds a form against."""
    # The exercise is a flag of its own and not only words: a question to an AI can never set it.
    return replace(Asking.about([_described(order)]), exercise=order.exercise)


async def propose_order(service: ActionService, order: Order) -> str:
    """The id of the proposal that now waits."""
    if order.exercise and not service.writer.allows_exercises:
        raise Refusal("Oefeningen met bewuste fouten staan uit. Een beheerder zet ze aan met ACTIONS_EXERCISES=on.")
    planner = BY_NAME[_kind(order)].plan

    async def plan(wish, writer) -> dict:
        planned = await planner(wish, writer)
        if order.packages:
            planned["changes"].append(("Pakketten", ", ".join(order.packages)))
        if order.kind == "vm" and order.keyboard:
            planned["changes"].append(("Toetsenbord", order.keyboard))
        if order.exercise:
            planned["changes"].append(("Oefening", "met bewuste fouten: die keurt de controle niet af"))
        return planned

    actions = AiActions(service, ASKED_BY, asking_for(order))
    return (await actions.propose(_wish(order), plan))["voorstel"]["id"]
