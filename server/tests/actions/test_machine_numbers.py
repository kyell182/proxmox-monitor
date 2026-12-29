import asyncio

import httpx
import pytest

from actions.cluster.machine_numbers import number_for, numbered
from actions.rules.planning import Refusal


class Writer:
    def __init__(self, taken=()):
        self.taken = set(taken)

    async def next_id(self):
        return 105

    async def is_free(self, vmid):
        return vmid not in self.taken


class Action:
    first_id = None


def planned():
    return {"action": Action(), "names": ["les-01", "les-02", "les-03"], "changes": []}


def test_the_machines_count_up_from_the_asked_number():
    result = asyncio.run(numbered(planned(), 500, Writer()))

    assert result["action"].first_id == 500 and result["changes"] == [("Nummer", "500 t/m 502")]
    assert asyncio.run(number_for(Writer(), 500, 2)) == 502


def test_without_a_number_proxmox_picks_one():
    assert asyncio.run(numbered(planned(), None, Writer()))["changes"] == []
    assert asyncio.run(number_for(Writer(), None, 2)) == 105


def test_a_taken_number_is_refused_and_named():
    with pytest.raises(Refusal, match="501"):
        asyncio.run(numbered(planned(), 500, Writer(taken=[501])))


def test_a_number_taken_after_approving_is_refused_too():
    with pytest.raises(Refusal, match="500"):
        asyncio.run(number_for(Writer(taken=[500]), 500, 0))
