import asyncio
import json

import pytest

from assistant.toolbox import Toolbox
from history.point import HistoryPoint, LinePoint
from insights.figures import storage_forecast
from insights.flows import traffic
from insights.trends import InsightRefused, Trends

DAY = 86400


def point(day: int, storage: float, cpu: float = 0.5) -> HistoryPoint:
    return HistoryPoint(time=day * DAY, cpu=cpu, memory=0.25, storage=storage,
                        download_bits_per_second=2_000_000, upload_bits_per_second=0)


class History:
    async def history(self, site_id, timeframe):
        return [point(0, 0.5, 0.1), point(10, 0.6, 0.3)]

    async def lines(self, site_id, timeframe, subjects):
        load = {"lxc/1": 0.1, "lxc/2": 0.9}
        return {subject: [LinePoint(time=0, cpu=load.get(subject, 0.0))] for subject in subjects}


def guest(number: int, name: str, status: str = "running") -> dict:
    return {"id": f"lxc/{number}", "name": name, "status": status}


SITE = {
    "id": "home", "name": "Home", "nodes": [{"name": "pve"}],
    "guests": [guest(1, "rustig"), guest(2, "druk"), guest(3, "uit", "stopped")],
    "flows": [{"source": "lxc/1", "target": "lxc/2", "bitsPerSecond": 1_500_000}],
}


def test_sums_up_a_period_and_says_when_the_storage_is_full():
    answer = asyncio.run(Trends(History()).course([SITE], period="maand"))
    assert answer["processorProcent"] == {"nu": 30.0, "gemiddeld": 20.0, "hoogste": 30.0}
    assert "40 dagen" in answer["voorspelling"]


def test_too_short_a_period_predicts_nothing():
    assert storage_forecast([point(0, 0.5), point(1, 0.6)]) is None


def test_ranks_the_running_machines_the_busiest_first():
    answer = asyncio.run(Trends(History()).ranking([SITE]))
    assert [row["naam"] for row in answer["drukste"]] == ["druk", "rustig"]


@pytest.mark.parametrize("arguments", [{"names": ["bestaat-niet"]}, {"period": "eeuw"}])
def test_says_why_it_cannot_answer(arguments):
    with pytest.raises(InsightRefused):
        asyncio.run(Trends(History()).course([SITE], **arguments))


def test_names_who_talks_to_whom():
    [answer] = traffic([SITE])
    assert answer["verkeer"] == [{"van": "rustig", "naar": "druk", "mbit": 1.5}]


class Nothing:
    def sites(self):
        return []


class Agent(History):
    """Sends the lines of a machine only after they were asked for."""

    def __init__(self) -> None:
        self.arrived = False

    async def lines(self, site_id, timeframe, subjects):
        return await super().lines(site_id, timeframe, subjects) if self.arrived else {}


def test_waits_for_the_lines_of_a_location_with_an_agent():
    agent, waited = Agent(), []

    async def pause(seconds):
        waited.append(seconds)
        agent.arrived = True

    answer = asyncio.run(Trends(agent, pause).ranking([SITE]))
    assert [row["naam"] for row in answer["drukste"]] == ["druk", "rustig"] and len(waited) == 1


def test_the_assistant_hears_why_instead_of_failing():
    toolbox = Toolbox(Nothing(), trends=Trends(History()))
    assert "verloop" in [tool["function"]["name"] for tool in toolbox.definitions]
    assert "Noem één locatie" in asyncio.run(toolbox.run("verloop", json.dumps({})))
