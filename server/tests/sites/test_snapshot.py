import asyncio

from sites.demo_source import DemoSource
from sites.snapshot import SiteSnapshot


class FlakySource:
    def __init__(self):
        self.is_down = False
        self._demo = DemoSource()

    async def fetch(self):
        if self.is_down:
            raise ConnectionError("proxmox unreachable")
        return await self._demo.fetch()


def test_failed_refresh_keeps_figures_and_marks_site_silent():
    clock = [0.0]
    source = FlakySource()
    snapshot = SiteSnapshot(source, lambda: clock[0])
    asyncio.run(snapshot.refresh())
    source.is_down = True
    asyncio.run(snapshot.refresh())
    clock[0] = 90.0
    (site,) = snapshot.sites()
    assert not site.agent_online and site.seconds_since_report == 90
    assert site.guests[0].name == "demo-vm"


def test_recovery_makes_site_online_again():
    source = FlakySource()
    snapshot = SiteSnapshot(source, lambda: 0.0)
    asyncio.run(snapshot.refresh())
    source.is_down = True
    asyncio.run(snapshot.refresh())
    source.is_down = False
    asyncio.run(snapshot.refresh())
    assert snapshot.sites()[0].agent_online
