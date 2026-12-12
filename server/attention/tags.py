"""Tags set in Proxmox that change what gets reported. The monitor only reads them."""

from sites.model import Guest

# A guest with this tag never gives a point of attention.
NO_ALERTS = "no-alerts"
# A guest with this tag does not have to be in a backup job.
NO_BACKUP = "no-backup"


def has_tag(guest: Guest, tag: str) -> bool:
    return any(own.lower() == tag for own in guest.tags)


def is_muted(guest: Guest) -> bool:
    return has_tag(guest, NO_ALERTS)
