"""Which of the monitored locations the proposals are carried out on. The actions token belongs to one
Proxmox; an AI must not be able to make it look like another one."""

import httpx

from actions.cluster.proxmox_writer import ProxmoxWriter
from sites.model import Site
from sites.snapshot import SiteSnapshot


class ActionSite:
    def __init__(self, snapshot: SiteSnapshot, writer: ProxmoxWriter, configured: str | None = None) -> None:
        self._snapshot = snapshot
        self._writer = writer
        self._configured = configured

    async def find(self) -> Site | None:
        """The configured location, or else the only one with exactly the servers the token sees."""
        sites = self._snapshot.sites()
        if self._configured:
            return next((site for site in sites if site.id == self._configured), None)
        try:
            resources = await self._writer.resources()
        except (RuntimeError, httpx.HTTPError):
            return None
        servers = {item["node"] for item in resources if item.get("type") == "node"}
        matches = [site for site in sites if servers and {node.name for node in site.nodes} == servers]
        return matches[0] if len(matches) == 1 else None
