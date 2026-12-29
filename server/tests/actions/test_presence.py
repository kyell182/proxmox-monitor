import asyncio

import pytest

from actions.cluster import presence


class Writer:
    def __init__(self, *running):
        self.answers = list(running)

    async def is_running(self, node, vmid):
        return self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]


@pytest.fixture(autouse=True)
def quickly(monkeypatch):
    monkeypatch.setattr(presence, "LOOK_SECONDS", 0.001)


async def after(seconds):
    await asyncio.sleep(seconds)
    return "192.168.0.50"


def wait_for(writer, seconds):
    return asyncio.run(presence.while_running(writer, "pve1", 500, after(seconds)))


def test_gives_what_was_waited_for_while_the_vm_runs():
    assert wait_for(Writer(True), 0.05) == "192.168.0.50"


def test_stops_waiting_when_the_vm_is_gone():
    with pytest.raises(RuntimeError, match="verwijderd of uitgezet"):
        wait_for(Writer(False), 30)


def test_a_short_hiccup_does_not_end_it():
    assert wait_for(Writer(False, False, True), 0.1) == "192.168.0.50"
