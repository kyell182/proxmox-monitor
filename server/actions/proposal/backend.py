"""Everything an approved proposal may use, handed to it as one object."""
from dataclasses import dataclass
from typing import Callable

from actions.cluster.made_machines import MadeMachines
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.guest.access import GuestAccess
from actions.install.desk import InstallDesk
from actions.install.screen.desk import ScreenDesk
from actions.install.times import InstallTimes
from actions.proposal.reach import Reach


@dataclass(frozen=True)
class Backend:
    """What an approved proposal is carried out with."""

    writer: ProxmoxWriter
    access: GuestAccess
    made: MadeMachines
    reach: Reach = Reach()
    # Says what is being done, so that a person can follow along.
    tell: Callable[[str], None] = lambda step: None
    # None while installing by itself is off.
    installs: InstallDesk | None = None
    # None while installing by an AI is off.
    screens: ScreenDesk | None = None
    # How long installations took, for the next estimate.
    times: InstallTimes | None = None
    # Says that the new machine is there, so that the next one can get its number.
    exists: Callable[[], None] = lambda: None
