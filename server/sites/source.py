"""What a source of sites has to offer."""
from typing import Protocol

from sites.model import Site


class SiteSource(Protocol):
    """Where the figures come from: a Proxmox cluster, later an agent, or fake data."""

    async def fetch(self) -> list[Site]: ...
