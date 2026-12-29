"""Which fixed addresses are taken, as far as the token of the monitor can see, and the ones for new machines."""

import re

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.rules.fixed_address import Addressing, FixedAddress, assign, require_free

# `ip=192.168.0.10/24` in a network card of a container or in the cloud-init settings of a VM.
FIXED = re.compile(r"(?:^|,)ip=(\d+\.\d+\.\d+\.\d+)/")
CARD = re.compile(r"^(net|ipconfig)\d+$")


async def addressing_for(writer: ProxmoxWriter, fixed: FixedAddress | None, names: list[str],
                         resources: list[dict]) -> Addressing | None:
    """None: the machines ask DHCP."""
    if not fixed:
        return None
    addressing = assign(fixed, names)
    require_free(addressing, await used_addresses(writer, resources))
    return addressing


async def used_addresses(writer: ProxmoxWriter, resources: list[dict]) -> dict[str, str]:
    used: dict[str, str] = {}
    for item in resources:
        if item.get("type") == "node":
            for card in await writer.network_cards(item["node"]):
                if card.get("address"):
                    used[card["address"]] = f"de server {item['node']}"
        elif item.get("type") in ("lxc", "qemu"):
            used.update(await _of_guest(writer, item))
    return used


async def _of_guest(writer: ProxmoxWriter, item: dict) -> dict[str, str]:
    try:
        config = await writer.config(item["node"], item["type"], item["vmid"])
    except RuntimeError:  # The token may not look at this machine.
        return {}
    found = (FIXED.search(str(value)) for key, value in config.items() if CARD.match(key))
    return {match.group(1): item.get("name", str(item["vmid"])) for match in found if match}
