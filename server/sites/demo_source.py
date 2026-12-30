"""Made-up data to try the monitor with."""
from history.point import HistoryPoint, LinePoint
from sites.model import Bridge, ClusterNode, Guest, Nic, Site, Storage

GIB = 1024**3


class DemoSource:
    """Fixed fake data, so the server can run without a Proxmox."""

    async def fetch(self) -> list[Site]:
        guest = Guest(
            id="qemu/100", name="demo-vm", kind="vm", node="pve1", status="running",
            cpu=0.2, memory=0.5, disk=0.0, download_bits_per_second=1_000_000,
            upload_bits_per_second=500_000, always_on=True, nics=[Nic(bridge="vmbr0")],
            cores=2, memory_bytes=4 * GIB, disk_bytes=32 * GIB,
        )
        return [
            Site(
                id="demo", name="Demo", agent_online=True, seconds_since_report=0,
                nodes=[ClusterNode(name="pve1", is_online=True, uptime_seconds=86_400 * 3, cpu=0.2, memory=0.5, threads=8, memory_bytes=16 * GIB)],
                storage=[Storage(id="local-lvm", name="local-lvm", used_bytes=100 * GIB, total_bytes=500 * GIB)],
                guests=[guest],
                bridges=[Bridge(id="pve1/vmbr0", name="vmbr0", node="pve1", ports=["nic0"], address="10.0.0.2/24")],
            )
        ]

    async def history(self, site_id: str, timeframe: str) -> list[HistoryPoint] | None:
        return [] if site_id == "demo" else None

    async def lines(self, site_id: str, timeframe: str, subjects: list[str]) -> dict[str, list[LinePoint]] | None:
        return {} if site_id == "demo" else None
