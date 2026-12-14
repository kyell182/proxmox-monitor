from dataclasses import dataclass

from actions.cluster.made_machines import MadeMachines
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.guest.access import GuestAccess
from actions.proposal.reach import Reach


@dataclass(frozen=True)
class Backend:
    """What an approved proposal is carried out with."""

    writer: ProxmoxWriter
    access: GuestAccess
    made: MadeMachines
    reach: Reach = Reach()
