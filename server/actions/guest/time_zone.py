"""Gives a new VM the clock of its Proxmox server; a cloud image runs on UTC. Pure."""

import re

# It goes into a script that runs as root, so only what a time zone name can hold.
ZONE_PATTERN = r"[A-Za-z0-9_+\-]+(/[A-Za-z0-9_+\-]+)*"


def with_time_zone(script: str, zone: str) -> str:
    """A VM without a script gets none for this alone."""
    if not script or not re.fullmatch(ZONE_PATTERN, zone):
        return script
    file = f"/usr/share/zoneinfo/{zone}"
    return f"[ -e {file} ] && ln -sfn {file} /etc/localtime && echo {zone} > /etc/timezone\n{script}"
