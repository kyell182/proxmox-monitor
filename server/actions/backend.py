from dataclasses import dataclass

from actions.guest.access import GuestAccess
from actions.made_machines import MadeMachines
from actions.proxmox_writer import ProxmoxWriter
from actions.reach import Reach


@dataclass(frozen=True)
class Backend:
    """What an approved proposal is carried out with."""

    writer: ProxmoxWriter
    access: GuestAccess
    made: MadeMachines
    reach: Reach = Reach()
