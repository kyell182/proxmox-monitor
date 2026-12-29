"""Puts what was filled in on its place in the files of an installer: `{{hostname}}` and such. Pure."""

import re
from ipaddress import IPv4Interface

from actions.install.family import Answered

PLACE = re.compile(r"\{\{(\w+)\}\}")
# A value goes into JSON, YAML, a line per command and a shell between single quotes; none of these may end it.
FORBIDDEN = re.compile(r"[\x00-\x1f\x7f\"'\\]")


def fill(text: str, values: dict[str, str]) -> str:
    def put(place: re.Match) -> str:
        name = place[1]
        if name not in values:
            raise ValueError(f"Onbekende invulplek {{{{{name}}}}}.")
        return values[name]

    return PLACE.sub(put, text)


def _plain(answered: Answered) -> dict[str, str]:
    values = {"hostname": answered.hostname, "username": answered.username, "password_hash": answered.password_hash,
              "keyboard": answered.keyboard or "us", "time_zone": answered.time_zone or "Etc/UTC",
              "public_key": answered.public_key}
    if network := answered.network:
        card = IPv4Interface(network.address)
        values |= {"address": network.address, "ip": str(card.ip), "netmask": str(card.netmask),
                   "prefix": str(card.network.prefixlen), "gateway": network.gateway, "dns": network.dns}
    for value in values.values():
        if FORBIDDEN.search(value):
            raise ValueError("A value for the installer cannot have a quote, a backslash or a line break.")
    return values


def values_for(answered: Answered, blocks: dict[str, str]) -> dict[str, str]:
    """Everything a file of an installer may name. `{{network}}` and `{{key}}` are pieces of the installer itself."""
    values = _plain(answered)
    network = blocks.get("network_static" if answered.network else "network_dhcp", "")
    key = blocks.get("key", "") if answered.public_key else ""
    return values | {"network": fill(network, values), "key": fill(key, values)}
