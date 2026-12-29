"""Fixed addresses for new machines. Pure. The first one is typed, the others count up from it."""

from ipaddress import IPv4Address, IPv4Interface, IPv4Network

from pydantic import Field

from actions.rules.planning import Refusal
from shared.api_model import ApiModel

MIN_PREFIX, MAX_PREFIX = 8, 30
WARNING = ("Vaste adressen moeten buiten het DHCP-bereik van je router liggen, anders kan een ander toestel hetzelfde "
           "adres krijgen. De monitor kan dat bereik niet zien.")


class FixedAddress(ApiModel):
    """As it is asked for."""

    # With the size of the network, such as 192.168.0.50/24.
    ip: str = Field(max_length=18)
    gateway: str = Field(max_length=15)
    # Empty: the same as the server uses.
    dns: str = Field(default="", max_length=15)


class Addressing(ApiModel):
    """As it is carried out: one address per machine."""

    by_name: dict[str, str]
    gateway: str
    dns: str = ""

    def interface(self, name: str) -> str:
        """The way Proxmox writes it, for a network card or for cloud-init."""
        return f"ip={self.by_name[name]},gw={self.gateway}"

    def describe(self) -> str:
        each = ", ".join(f"{name} {address}" for name, address in self.by_name.items())
        dns = f", DNS {self.dns}" if self.dns else ""
        return f"vast adres: {each}; gateway {self.gateway}{dns}"


def assign(fixed: FixedAddress, names: list[str]) -> Addressing:
    first = _interface(fixed.ip)
    gateway = _address(fixed.gateway, "gateway")
    if gateway not in first.network:
        raise Refusal(f"De gateway {gateway} ligt niet in het netwerk {first.network}.")
    addresses = [_host(first.ip + position, first.network) for position in range(len(names))]
    if gateway in addresses:
        raise Refusal(f"Het adres van de gateway ({gateway}) zit tussen de adressen voor de machines.")
    by_name = {name: f"{address}/{first.network.prefixlen}" for name, address in zip(names, addresses)}
    dns = str(_address(fixed.dns, "DNS-server")) if fixed.dns.strip() else ""
    return Addressing(by_name=by_name, gateway=str(gateway), dns=dns)


def require_free(addressing: Addressing, used: dict[str, str]) -> None:
    """`used`: address -> who has it."""
    for address in addressing.by_name.values():
        plain = address.split("/")[0]
        if plain in used:
            raise Refusal(f"Het adres {plain} is al van {used[plain]}.")


def _interface(typed: str) -> IPv4Interface:
    try:
        interface = IPv4Interface(typed.strip())
    except ValueError:
        interface = None
    if interface is None or "/" not in typed or not MIN_PREFIX <= interface.network.prefixlen <= MAX_PREFIX:
        raise Refusal("Geef het adres met de grootte van het netwerk erachter, zoals 192.168.0.50/24.")
    return interface


def _address(typed: str, what: str) -> IPv4Address:
    try:
        address = IPv4Address(typed.strip())
    except ValueError:
        raise Refusal(f"'{typed}' is geen geldig adres voor de {what}.") from None
    if address.is_loopback or address.is_multicast or address.is_unspecified or address.is_link_local:
        raise Refusal(f"Het adres {address} kan niet als {what}.")
    return address


def _host(address: IPv4Address, network: IPv4Network) -> IPv4Address:
    if address not in network or address in (network.network_address, network.broadcast_address):
        raise Refusal(f"Het adres {address} is niet bruikbaar in {network}: begin lager of maak er minder.")
    return address
