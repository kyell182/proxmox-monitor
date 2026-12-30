"""Whether an address stays inside an own network, where plain http is accepted."""
from ipaddress import ip_address


def is_private_host(host: str) -> bool:
    if host == "localhost" or host.endswith(".localhost"):
        return True
    try:
        return ip_address(host).is_private
    except ValueError:
        return False
