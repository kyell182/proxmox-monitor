"""What is left to do inside a new container once Proxmox has made it."""
from dataclasses import dataclass


@dataclass(frozen=True)
class GuestWork:
    """What has to happen inside a new container."""

    username: str = ""
    password: str = ""
    script: str = ""
