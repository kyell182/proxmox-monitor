import asyncio

from connections.reader import ConnectionReader
from connections.single_source import SingleSource


class Unreachable:
    async def fetch(self):
        raise OSError("down")


def test_a_proxmox_that_is_down_from_the_start_is_shown_as_silent():
    source = SingleSource("home", ConnectionReader("home", "Thuis", Unreachable()))
    [site] = asyncio.run(source.fetch())
    assert (site.name, site.agent_online) == ("Thuis", False)
    assert asyncio.run(source.history("other", "day")) is None
