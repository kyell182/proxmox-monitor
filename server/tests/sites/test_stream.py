import asyncio
import json

from sites.demo_source import DemoSource
from sites.snapshot import SiteSnapshot
from sites.stream import site_events


async def connected() -> bool:
    return False


def payload(event: str) -> list[dict]:
    return json.loads(event.removeprefix("data: "))


def test_first_event_holds_the_current_sites():
    async def run():
        snapshot = SiteSnapshot(DemoSource())
        await snapshot.refresh()
        return await anext(site_events(snapshot, connected))

    event = asyncio.run(run())
    assert event.startswith("data: ") and event.endswith("\n\n")
    assert payload(event)[0]["agentOnline"] is True


def test_a_refresh_is_pushed_to_the_listener():
    async def run():
        snapshot = SiteSnapshot(DemoSource())
        events = site_events(snapshot, connected)
        await anext(events)
        await snapshot.refresh()
        return await anext(events)

    assert payload(asyncio.run(run()))[0]["name"] == "Demo"


def test_silence_sends_a_heartbeat():
    async def run():
        events = site_events(SiteSnapshot(DemoSource()), connected, heartbeat_seconds=0.01)
        await anext(events)
        return await anext(events)

    assert asyncio.run(run()) == ": heartbeat\n\n"


def test_stream_ends_when_the_client_leaves():
    async def gone() -> bool:
        return True

    async def run():
        return [event async for event in site_events(SiteSnapshot(DemoSource()), gone)]

    assert len(asyncio.run(run())) == 1
