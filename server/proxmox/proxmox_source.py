"""A source of sites that asks a Proxmox directly; the agent uses it too."""
from hardware.reader import HardwareReader
from proxmox.client import ProxmoxClient
from proxmox.node_time import NodeTimeReader
from history.point import HistoryPoint, LinePoint
from proxmox.rates import RateTracker
from proxmox.rrd_history import ProxmoxHistory
from proxmox.rrd_lines import ProxmoxLines
from proxmox.topology import TopologyReader
from proxmox.translator import translate
from shared.settings import ProxmoxSettings
from sites.model import Site


class ProxmoxSource:
    """Reads one Proxmox cluster (or single node) directly."""

    def __init__(self, settings: ProxmoxSettings, client: ProxmoxClient, rates: RateTracker | None = None) -> None:
        self._settings = settings
        self._client = client
        self._rates = rates or RateTracker()
        self._history = ProxmoxHistory(client, settings.site_id)
        self._lines = ProxmoxLines(client, settings.site_id)
        self._topology = TopologyReader(client)
        self._hardware = HardwareReader(client)
        self._time = NodeTimeReader(client)

    async def fetch(self) -> list[Site]:
        resources = await self._client.cluster_resources()
        rates = self._rates.update(resources)
        topology = await self._topology.read(resources)
        settings = self._settings
        site = translate(resources, rates, settings.site_id, settings.site_name, settings.always_on_tag, topology)
        own = await self._time.read(resources)
        read_apart = {"hardware": self._hardware.latest(resources), "time_zone": own.time_zone,
                      "utc_offset_minutes": own.utc_offset_minutes}
        return [site.model_copy(update=read_apart)]

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None:
        return await self._history.history(site_id, timeframe)

    async def lines(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None:
        return await self._lines.lines(site_id, timeframe, subjects)
