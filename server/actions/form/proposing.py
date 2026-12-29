"""Turns a filled-in form into the same proposal an AI would make, so that the same limits, the second AI and
the approval of a person apply."""

from dataclasses import replace

from actions.ai_tools import AiActions
from actions.form.keyboard import keyboard_script
from actions.form.order import Order
from actions.form.packages import install_script
from actions.kinds.auto_install import AutoInstallWish, plan_auto_install
from actions.kinds.clone import CloneWish, plan_clone
from actions.kinds.container import ContainerWish, plan_container
from actions.kinds.iso_vm import IsoVmWish, plan_iso_vm
from actions.kinds.vm import VmWish, plan_vm
from actions.proposal.service import ActionService
from actions.rules.planning import Refusal
from review.asking import Asking

ASKED_BY = "formulier"
KINDS = {"vm": (VmWish, plan_vm, "image"), "container": (ContainerWish, plan_container, "os_template"),
         "clone": (CloneWish, plan_clone, "template"), "iso": (IsoVmWish, plan_iso_vm, "iso"),
         "autoinstall": (AutoInstallWish, plan_auto_install, "iso")}


def _script(order: Order) -> str:
    installing = install_script(order.source, order.packages)
    # A container has no keyboard of its own: its console is a terminal in your own browser.
    layout = order.keyboard if order.kind == "vm" else ""
    keys = keyboard_script(order.source, layout, updated=bool(installing))
    return "\n".join(part for part in (installing, keys, order.script.strip()) if part)


def _kind(order: Order) -> str:
    return "autoinstall" if order.kind == "iso" and order.auto else order.kind


def _wish(order: Order):
    wish_type, _, source_field = KINDS[_kind(order)]
    values = order.model_dump(exclude={"kind", "source", "packages", "script", "keyboard", "auto", "exercise"}, exclude_none=True)
    values[source_field] = order.source
    if order.fixed_address and _kind(order) not in ("vm", "container"):
        raise Refusal("Een vast adres kan bij een container en bij een VM uit een cloud-image.")
    if _kind(order) != "container":
        del values["nesting"]
    if _kind(order) in ("clone", "iso"):
        if order.packages or order.script.strip():
            raise Refusal("Pakketten en scripts kunnen niet bij een kopie of bij zelf installeren.")
        return wish_type(**values)
    if _kind(order) == "autoinstall":
        values["keyboard"] = order.keyboard
    return wish_type(**values, script=_script(order))


def _described(order: Order) -> str:
    """What the second AI compares the proposal with, instead of a question. Everything that was filled in,
    or it takes a size or a setting for something nobody asked."""
    filled = [f"{order.count} × {order.kind} van {order.source}", f"naam {order.name}"]
    filled += [f"geheugen {order.memory_mb} MB"] if order.memory_mb else []
    filled += [f"processors {order.cores}"] if order.cores else []
    filled += [f"schijf {order.disk_gb} GB"] if order.disk_gb else []
    filled += [f"VLAN {order.vlan}" if order.vlan else "geen VLAN", "starten" if order.start else "niet starten"]
    if fixed := order.fixed_address:
        filled.append(f"vast adres vanaf {fixed.ip}, gateway {fixed.gateway}" + (f", DNS {fixed.dns}" if fixed.dns else ""))
    if order.kind == "container" and not order.nesting:
        filled.append("nesting uit")
    if _kind(order) == "autoinstall":
        filled.append(f"automatisch installeren met toetsenbord {order.keyboard or 'us'} (hoort er altijd bij: "
                      "OpenSSH-server, guest agent en de hele schijf)")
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
    planner = KINDS[_kind(order)][1]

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
