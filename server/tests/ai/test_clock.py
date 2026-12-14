import asyncio
import json
from datetime import datetime, timezone

from assistant.clock import location_clocks, read_clock
from assistant.toolbox import Toolbox
from proxmox.node_time import NodeTime, NodeTimeReader
from tests.attention.test_attention import site

LATE = datetime(2026, 12, 31, 23, 30, tzinfo=timezone.utc)
NODES = [{"type": "node", "node": "pve1", "status": "online"}]


class Snapshot:
    def __init__(self, *sites) -> None:
        self._sites = list(sites)

    def sites(self) -> list:
        return self._sites


class Client:
    def __init__(self, answer: dict | None) -> None:
        self.answer, self.asked = answer, 0

    async def node_time(self, node: str) -> dict:
        self.asked += 1
        if self.answer is None:
            raise RuntimeError("no right")
        return self.answer


def test_tells_the_time_where_the_person_is():
    assert read_clock(60, LATE) == {"datum": "2027-01-01", "dag": "vrijdag", "uur": "00:30", "tijdzone": "UTC+01:00"}
    assert read_clock(-300, LATE)["uur"] == "18:30"


def test_tells_the_time_of_every_location():
    tokyo = site(id="t", name="Tokio", time_zone="Asia/Tokyo", utc_offset_minutes=540)
    there, unknown = location_clocks([tokyo, site(id="u", name="Elders")], LATE)
    assert (there["uur"], there["tijdzone"]) == ("08:30", "Asia/Tokyo (UTC+09:00)")
    assert unknown == {"locatie": "Elders", "uur": "onbekend"}


def test_the_assistant_has_a_clock_for_the_user_and_the_chosen_location():
    snapshot = Snapshot(site(id="a", name="A", utc_offset_minutes=0), site(id="b", name="B"))
    toolbox = Toolbox(snapshot, site_id="a", utc_offset=60)
    assert "klok" in [tool["function"]["name"] for tool in toolbox.definitions]
    told = json.loads(asyncio.run(toolbox.run("klok", "{}")))
    assert told["gebruiker"]["tijdzone"] == "UTC+01:00"
    assert [location["locatie"] for location in told["locaties"]] == ["A"]


def test_reads_the_time_zone_from_proxmox_and_remembers_it():
    client = Client({"time": 1000, "localtime": 1000 - 5 * 3600, "timezone": "America/New_York"})
    reader = NodeTimeReader(client)

    async def twice() -> NodeTime:
        await reader.read(NODES)
        return await reader.read(NODES)

    assert asyncio.run(twice()) == NodeTime("America/New_York", -300) and client.asked == 1


def test_a_token_that_may_not_ask_leaves_the_time_unknown():
    assert asyncio.run(NodeTimeReader(Client(None)).read(NODES)) == NodeTime()
