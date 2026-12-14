import asyncio

from history.point import HistoryPoint
from reports.agent_source import STALE_SECONDS, AgentSource
from sites.demo_source import DemoSource


class Clock:
    now = 1000.0

    def __call__(self) -> float:
        return self.now


def a_site():
    return asyncio.run(DemoSource().fetch())[0]


def test_a_fresh_report_is_online():
    source = AgentSource(Clock())
    source.receive(a_site())
    site = asyncio.run(source.fetch())[0]
    assert site.agent_online and site.seconds_since_report == 0


def test_a_site_that_stops_reporting_turns_silent_with_its_last_figures():
    clock = Clock()
    source = AgentSource(clock)
    source.receive(a_site())
    clock.now += STALE_SECONDS + 30
    site = asyncio.run(source.fetch())[0]
    assert not site.agent_online
    assert site.seconds_since_report == STALE_SECONDS + 30
    assert site.guests[0].name == "demo-vm"


def test_a_new_report_replaces_the_old_one():
    clock = Clock()
    source = AgentSource(clock)
    source.receive(a_site())
    clock.now += 500
    source.receive(a_site())
    assert asyncio.run(source.fetch())[0].agent_online


def test_history_is_only_known_for_a_reported_site():
    source = AgentSource(Clock())
    assert asyncio.run(source.history("demo", "day")) is None
    source.receive(a_site())
    assert asyncio.run(source.history("demo", "day")) == []
    point = HistoryPoint(time=1, cpu=0.1, memory=0.2, storage=0.3, download_bits_per_second=1, upload_bits_per_second=2)
    source.receive_history("demo", "day", [point])
    assert asyncio.run(source.history("demo", "day")) == [point]
