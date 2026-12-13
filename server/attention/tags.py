"""Tags set in Proxmox that change what gets reported. The monitor only reads them."""

from datetime import date

from sites.model import Guest

# A guest with this tag never gives a point of attention.
NO_ALERTS = "no-alerts"
# A guest with this tag does not have to be in a backup job.
NO_BACKUP = "no-backup"
# The monitor and the AI act as if the guest is not there.
NO_MONITOR = "no-monitor"
# Being worked on: no points of attention for now.
MAINTENANCE = "maintenance"
# Every problem with it is an error and is mailed at once.
IMPORTANT = "important"
# Reachable from outside, so a missing back-up is an error.
INTERNET = "internet"
# `until-2027-01-31`: after that day the guest may go.
UNTIL_PREFIX = "until-"


def has_tag(guest: Guest, tag: str) -> bool:
    return any(own.lower() == tag for own in guest.tags)


def is_muted(guest: Guest) -> bool:
    return has_tag(guest, NO_ALERTS) or has_tag(guest, MAINTENANCE)


def expiry_date(tags: list[str]) -> date | None:
    """The day of the first `until-` tag that holds a real date."""
    for tag in (tag.lower() for tag in tags):
        if tag.startswith(UNTIL_PREFIX):
            try:
                return date.fromisoformat(tag.removeprefix(UNTIL_PREFIX))
            except ValueError:
                continue
    return None
