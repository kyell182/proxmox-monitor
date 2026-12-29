import asyncio
from types import SimpleNamespace

from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.carry_out import CarryOut, Job
from actions.proposal.outcome import Outcome
from shared.action_limits import ActionLimits


class SlowMaking:
    """An action of which the machines take a moment after they exist."""

    kind = "vm"
    makes_machines = True

    def __init__(self, broken: str = "") -> None:
        self.busy, self.most, self.started, self._broken = 0, 0, [], broken

    async def target(self, writer, position: int) -> int:
        return 100 + position

    async def run(self, backend, vmid: int, name: str, answers) -> Outcome:
        self.started.append(name)
        backend.exists()
        self.busy += 1
        self.most = max(self.most, self.busy)
        await asyncio.sleep(0.01)
        self.busy -= 1
        if name == self._broken:
            raise RuntimeError("stuk")
        return Outcome([])


def carried_out(action: SlowMaking, parallel: int, count: int = 5):
    names = [f"web-{number:02}" for number in range(1, count + 1)]
    proposal = SimpleNamespace(names=names, action=action, busy={}, results=[], state="running")
    writer = SimpleNamespace(limits=ActionLimits(parallel=parallel))
    backend = Backend(writer, access=None, made=None)
    store = SimpleNamespace(save=lambda proposal: None)
    asyncio.run(CarryOut(store).run(Job(proposal, Answers(), [], backend)))
    return proposal


def test_one_after_the_other_unless_an_administrator_allows_more():
    action = SlowMaking()
    done = carried_out(action, parallel=1)
    assert action.most == 1 and done.state == "done"


def test_makes_as_many_side_by_side_as_set():
    action = SlowMaking()
    done = carried_out(action, parallel=3)
    assert action.most == 3 and done.busy == {}
    assert [result.name for result in done.results] == done.names


def test_starts_nothing_new_after_a_failure_but_finishes_what_is_busy():
    action = SlowMaking(broken="web-01")
    done = carried_out(action, parallel=2)
    assert action.started == ["web-01", "web-02"]
    assert [result.ok for result in done.results] == [False, True] and done.state == "failed"
