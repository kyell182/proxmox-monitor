import asyncio

import httpx

from agent.line_sender import RESEND_SECONDS, LineSender
from agent.monitor_client import MonitorClient
from agent.runner import AgentRunner
from history.point import LinePoint
from main import create_app
from reports.line_store import MAX_WANTED_PER_SITE, WANTED_SECONDS, LineStore
from shared.settings import load_settings
from sites.demo_source import DemoSource

POINT = LinePoint(time=1, cpu=0.5)


class Clock:
    now = 0.0

    def __call__(self):
        return self.now


class Source(DemoSource):
    async def lines(self, site_id, timeframe, subjects):
        return {subject: [POINT] for subject in subjects}


class Receiver:
    def __init__(self):
        self.sent = []

    async def send_lines(self, timeframe, lines):
        self.sent.append((timeframe, list(lines)))


def test_only_what_is_wanted_is_kept_and_only_while_someone_looks():
    clock = Clock()
    store = LineStore(clock)
    store.want("school", "day", ["qemu/100"])
    store.receive("school", "day", {"qemu/100": [POINT], "qemu/999": [POINT]})
    assert store.read("school", "day", ["qemu/100", "qemu/999"]) == {"qemu/100": [POINT]}

    clock.now = WANTED_SECONDS + 1
    assert store.wanted("school") == {}
    assert store.read("school", "day", ["qemu/100"]) == {}


def test_a_site_cannot_ask_for_endlessly_much():
    store = LineStore(Clock())
    store.want("school", "day", [f"qemu/{number}" for number in range(MAX_WANTED_PER_SITE + 50)])
    assert len(store.wanted("school")["day"]) == MAX_WANTED_PER_SITE


def test_lines_are_sent_again_only_after_a_while():
    clock, receiver = Clock(), Receiver()
    sender = LineSender(Source(), receiver, clock)

    async def rounds():
        for now in (0.0, 5.0, RESEND_SECONDS):
            clock.now = now
            await sender.send("school", {"day": ["qemu/100"]})

    asyncio.run(rounds())
    assert receiver.sent == [("day", ["qemu/100"])] * 2


def test_the_monitor_gets_a_line_from_the_agent_after_asking(tmp_path):
    env = {"SOURCE": "none", "DATA_DIR": str(tmp_path), "ENCRYPTION_KEY_FILE": str(tmp_path / "secret.key")}
    app = create_app(load_settings(env))
    token = app.state.token_store.create("demo")
    transport = httpx.ASGITransport(app=app)

    async def round_trip():
        monitor = MonitorClient("http://localhost", token, transport=transport)
        agent = AgentRunner(Source(), monitor, 5, 300)
        async with httpx.AsyncClient(transport=transport, base_url="http://localhost") as browser:
            address = "/api/sites/demo/history/lines?timeframe=day&subject=qemu/100"
            await agent.run_once()
            first = (await browser.get(address)).json()["lines"]
            await agent.run_once()
            second = (await browser.get(address)).json()["lines"]
        await monitor.close()
        return first, second

    first, second = asyncio.run(round_trip())
    assert first == {}
    assert second["qemu/100"][0]["cpu"] == 0.5
