import asyncio

import httpx
import pytest

from agent.monitor_client import MonitorClient
from agent.runner import MAX_BACKOFF_SECONDS, AgentRunner
from history.point import HistoryPoint
from sites.demo_source import DemoSource

POINT = HistoryPoint(time=1, cpu=0, memory=0, storage=0, download_bits_per_second=0, upload_bits_per_second=0)


class RecordingMonitor:
    def __init__(self):
        self.sites, self.histories = [], []

    async def send_site(self, site):
        self.sites.append(site.id)

    async def send_history(self, timeframe, points):
        self.histories.append(timeframe)


class Source(DemoSource):
    async def history(self, site_id, timeframe):
        return [POINT]


class Clock:
    now = 0.0

    def __call__(self):
        return self.now


def runner(monitor, source=None, clock=None, sleep=None):
    return AgentRunner(source or Source(), monitor, 5, 300, clock or Clock(), sleep or (lambda seconds: asyncio.sleep(0)))


def test_the_first_round_sends_the_site_and_all_history():
    monitor = RecordingMonitor()
    asyncio.run(runner(monitor).run_once())
    assert monitor.sites == ["demo"]
    assert monitor.histories == ["hour", "day", "week", "month", "year"]


def test_history_is_sent_again_only_when_it_is_due():
    monitor, clock = RecordingMonitor(), Clock()
    agent = runner(monitor, clock=clock)

    async def rounds():
        await agent.run_once()
        clock.now = 10
        await agent.run_once()
        clock.now = 400
        await agent.run_once()

    asyncio.run(rounds())
    assert monitor.sites == ["demo"] * 3
    assert len(monitor.histories) == 10


def test_the_hour_and_day_graphs_are_refreshed_every_minute():
    monitor, clock = RecordingMonitor(), Clock()
    agent = runner(monitor, clock=clock)

    async def rounds():
        await agent.run_once()
        monitor.histories.clear()
        clock.now = 61
        await agent.run_once()

    asyncio.run(rounds())
    assert monitor.histories == ["hour", "day"]


def test_failed_history_is_tried_again_next_round():
    class Flaky(RecordingMonitor):
        failures = 1

        async def send_history(self, timeframe, points):
            if self.failures:
                self.failures -= 1
                raise RuntimeError("network")
            await super().send_history(timeframe, points)

    monitor = Flaky()
    agent = runner(monitor)

    async def rounds():
        with pytest.raises(RuntimeError):
            await agent.run_once()
        await agent.run_once()

    asyncio.run(rounds())
    assert monitor.histories == ["hour", "day", "week", "month", "year"]


def test_the_loop_survives_errors_and_waits_longer_each_time():
    delays: list[float] = []

    class Down(RecordingMonitor):
        async def send_site(self, site):
            raise ConnectionError("no route")

    async def stop_after_a_while(seconds):
        delays.append(seconds)
        if len(delays) == 8:
            raise asyncio.CancelledError

    agent = runner(Down(), sleep=stop_after_a_while)
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(agent.run_forever())
    assert delays[:3] == [10, 20, 40]
    assert max(delays) == MAX_BACKOFF_SECONDS


def test_the_client_sends_the_token_and_the_site_as_camel_case_json():
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(204)

    client = MonitorClient("https://monitor.example.org", "secret-token", transport=httpx.MockTransport(handler))
    site = asyncio.run(DemoSource().fetch())[0]

    async def send():
        await client.send_site(site)
        await client.send_history("day", [POINT])

    asyncio.run(send())
    report, history = seen
    assert str(report.url) == "https://monitor.example.org/api/agent/report"
    assert report.headers["authorization"] == "Bearer secret-token"
    assert b'"agentOnline":true' in report.content
    assert str(history.url).endswith("/api/agent/history/day")
    assert b'"downloadBitsPerSecond"' in history.content


def test_a_refusal_by_the_monitor_is_an_error():
    client = MonitorClient("https://m.example.org", "t", transport=httpx.MockTransport(lambda request: httpx.Response(401)))
    site = asyncio.run(DemoSource().fetch())[0]
    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(client.send_site(site))
