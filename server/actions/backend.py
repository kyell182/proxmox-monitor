from dataclasses import dataclass

from actions.guest.accounts import GuestAccounts
from actions.proxmox_writer import ProxmoxWriter


@dataclass(frozen=True)
class Backend:
    """What an approved proposal is carried out with."""

    writer: ProxmoxWriter
    accounts: GuestAccounts
