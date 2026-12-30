"""What a source has to offer to have graphs."""
from typing import Protocol

from history.point import HistoryPoint, LinePoint


class HistorySource(Protocol):
    """Where the course over time comes from. Proxmox keeps it itself, so it is there from the first minute."""

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None:
        """The points oldest first, or None when this source does not know the site."""
        ...

    async def lines(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None:
        """The points per asked server (`node/pve`), guest (`lxc/100`) or storage (`storage/pve/local`).
        What this source cannot tell is left out; None when it does not know the site."""
        ...
