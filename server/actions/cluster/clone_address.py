"""Gives a copy of a template a fixed address: in the network card of a container, or in the cloud-init settings
of a VM."""

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.rules.fixed_address import Addressing
from actions.rules.planning import Refusal


async def require_settable(writer: ProxmoxWriter, node: str, kind: str, template: int) -> None:
    config = await writer.config(node, kind, template)
    if kind == "lxc" and "net0" not in config:
        raise Refusal("Dit sjabloon heeft geen netwerkkaart; een vast adres kan niet.")
    if kind == "qemu" and not any("cloudinit" in str(value) for value in config.values()):
        raise Refusal("Een vast adres kan bij deze kopie niet: het sjabloon heeft geen cloud-init-schijf.")


async def set_address(writer: ProxmoxWriter, node: str, kind: str, vmid: int, addressing: Addressing, name: str) -> None:
    if kind == "qemu":
        changes = {"ipconfig0": addressing.interface(name)}
    else:
        card = (await writer.config(node, kind, vmid))["net0"]
        changes = {"net0": _with_address(card, addressing.interface(name))}
    if addressing.dns:
        changes["nameserver"] = addressing.dns
    await writer.configure(node, kind, vmid, changes)


def _with_address(card: str, address: str) -> str:
    kept = [part for part in card.split(",") if not part.startswith(("ip=", "gw="))]
    return ",".join([*kept, address])
