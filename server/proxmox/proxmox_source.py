from proxmox.client import ProxmoxClient
from history.point import HistoryPoint
from proxmox.rates import RateTracker
from proxmox.rrd_history import ProxmoxHistory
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
        self._topology = TopologyReader(client)

    async def fetch(self) -> list[Site]:
        resources = await self._client.cluster_resources()
        rates = self._rates.update(resources)
        topology = await self._topology.read(resources)
        settings = self._settings
        return [translate(resources, rates, settings.site_id, settings.site_name, settings.always_on_tag, topology)]

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None:
        return await self._history.history(site_id, timeframe)
