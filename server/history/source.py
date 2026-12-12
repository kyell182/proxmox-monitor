from typing import Protocol

from history.point import HistoryPoint


class HistorySource(Protocol):
    """Where the course over time comes from. Proxmox keeps it itself, so it is there from the first minute."""

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None:
        """The points oldest first, or None when this source does not know the site."""
        ...
