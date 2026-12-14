import asyncio

from sites.combined_source import CombinedSource
from sites.demo_source import DemoSource


class Broken:
    async def fetch(self):
        raise RuntimeError("down")

    async def history(self, site_id, timeframe):
        return None


class Flaky:
    def __init__(self):
        self.broken = False
        self._demo = DemoSource()

    async def fetch(self):
        if self.broken:
            raise RuntimeError("down")
        sites = await self._demo.fetch()
        return [site.model_copy(update={"id": "flaky"}) for site in sites]

    async def history(self, site_id, timeframe):
        return [] if site_id == "flaky" else None


class Clock:
    now = 0.0

    def __call__(self):
        return self.now


def test_sites_of_all_sources_are_listed():
    combined = CombinedSource([DemoSource(), Flaky()])
    assert [site.id for site in asyncio.run(combined.fetch())] == ["demo", "flaky"]


def test_a_failing_source_only_silences_its_own_sites():
    clock = Clock()
    flaky = Flaky()
    combined = CombinedSource([DemoSource(), flaky], clock)

    async def run():
        await combined.fetch()
        flaky.broken = True
        clock.now = 40
        return await combined.fetch()

    sites = {site.id: site for site in asyncio.run(run())}
    assert sites["demo"].agent_online
    assert not sites["flaky"].agent_online
    assert sites["flaky"].seconds_since_report == 40


def test_a_source_that_never_worked_adds_nothing():
    assert [site.id for site in asyncio.run(CombinedSource([DemoSource(), Broken()]).fetch())] == ["demo"]


def test_history_comes_from_the_source_that_knows_the_site():
    combined = CombinedSource([Broken(), Flaky()])
    assert asyncio.run(combined.history("flaky", "day")) == []
    assert asyncio.run(combined.history("unknown", "day")) is None
