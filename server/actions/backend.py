from dataclasses import dataclass

from actions.guest.access import GuestAccess
from actions.proxmox_writer import ProxmoxWriter


@dataclass(frozen=True)
class Backend:
    """What an approved proposal is carried out with."""

    writer: ProxmoxWriter
    access: GuestAccess
