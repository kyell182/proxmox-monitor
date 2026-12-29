import asyncio
from dataclasses import replace
from types import SimpleNamespace

import httpx
import pytest

from actions.install.screen.answer import parse_step
from actions.install.screen.console.keys import keys_for
from actions.install.screen.console.rfb import Picture
from actions.install.screen.pilot import Ending, Pilot
from actions.install.screen.systems import system_of
from actions.install.screen.vision_check import require_vision
from actions.proposal.answers import Answers
from actions.kinds.creating.screen_install import ScreenInstallWish, plan_screen_install
from actions.rules.planning import Refusal
from tests.actions.test_actions import PROXMOX, FakeProxmox, service_with


class Console:
    """A screen that never changes; remembers what was done to it."""

    def __init__(self) -> None:
        self.done: list = []

    async def picture(self) -> Picture:
        return Picture(8, 8, bytes(256))

    async def click(self, x: int, y: int) -> None:
        self.done.append(("click", x, y))

    async def press(self, keys: list[str]) -> None:
        self.done.append(("press", keys))


class Seer:
    model = "test"

    def __init__(self, *answers: str) -> None:
        self.answers = list(answers)
        self.asked: list[str] = []

    async def ask(self, words: str, picture: bytes) -> str:
        self.asked.append(words)
        return self.answers.pop(0)


async def _no_pause(seconds: float) -> None:
    return None


async def _running() -> bool:
    return True


def run_pilot(seer: Seer, console: Console, is_running=_running):
    secrets = {"USERNAME": "jan", "PASSWORD": "Ab1!xyzw"}
    return asyncio.run(Pilot(console, seer, "install", secrets, pause=_no_pause).run(is_running))


def test_the_password_is_typed_by_the_monitor_and_never_told_to_the_ai():
    console = Console()
    seer = Seer('{"click": [500, 200], "text": "PASSWORD"}', '{"done": true}')

    ending = run_pilot(seer, console)

    assert ending.done
    assert console.done == [("click", 500, 200), ("press", ["ctrl-a", "shift-a", "b", "1", "shift-1", "x", "y", "z", "w"])]
    assert not any("Ab1!xyzw" in words for words in seer.asked)


def test_it_stops_when_the_ai_is_stuck_or_the_vm_is_switched_off():
    stuck = run_pilot(Seer('{"stuck": true, "why": "onbekend scherm"}'), Console())

    async def off() -> bool:
        return False

    assert not stuck.done and "onbekend scherm" in stuck.reason
    assert not run_pilot(Seer(), Console(), off).done


def test_an_unreadable_answer_is_tried_again_a_few_times():
    assert run_pilot(Seer("wat?", '{"done": true}'), Console()).done
    assert "5 keer" in run_pilot(Seer(*["wat?"] * 5), Console()).reason


def test_only_the_listed_keys_are_taken_from_an_ai():
    with pytest.raises(ValueError):
        parse_step('{"keys": ["ctrl-alt-delete"]}')


def test_what_cannot_be_typed_is_refused():
    assert keys_for("A_b") == ["shift-a", "shift-minus", "b"]
    with pytest.raises(ValueError):
        keys_for("café")


def test_the_most_precise_instructions_win_and_there_is_always_one():
    assert system_of("local:iso/ubuntu-26.04-desktop-amd64.iso").label == "Ubuntu Desktop"
    assert system_of("local:iso/iets-onbekends.iso").match == ()


@pytest.mark.parametrize("answer, sees", [('{"click": [750, 300]}', True), ('{"click": [100, 100]}', False),
                                          ("Ik zie niets", False)])
def test_a_model_has_to_point_at_the_square(answer, sees):
    check = require_vision(Seer(answer))
    if sees:
        asyncio.run(check)
        return
    with pytest.raises(Refusal, match="vision"):
        asyncio.run(check)


def test_without_a_model_nothing_can_be_proposed():
    class Writer:
        screen_model = ""

    with pytest.raises(Refusal, match="ACTIONS_SCREEN_MODEL"):
        asyncio.run(plan_screen_install(ScreenInstallWish(iso="abc.iso", name="web"), Writer()))


class WithIso(FakeProxmox):
    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/storage/local/content"):
            return httpx.Response(200, json={"data": [{"volid": "local:iso/ubuntu-desktop.iso", "format": "iso"}]})
        return super().__call__(request)


class Desk:
    def __init__(self, ending: Ending) -> None:
        self.ending = ending
        self.got: tuple = ()

    async def vision(self):
        return SimpleNamespace(close=lambda: _no_pause(0))

    async def install(self, writer, node, vmid, vision, instructions, secrets):
        self.got = (instructions, secrets)
        return self.ending


@pytest.mark.parametrize("ending, ok", [(Ending(True), True), (Ending(False, "Vastgelopen."), False)])
def test_an_approved_proposal_makes_the_vm_and_lets_the_ai_work(tmp_path, ending, ok):
    proxmox, desk = WithIso(), Desk(ending)
    service = service_with(proxmox, tmp_path, settings=replace(PROXMOX, screen_model="ziener"))
    service.screens = desk

    async def run() -> str:
        wish = ScreenInstallWish(iso="ubuntu-desktop", name="web", hints="kies Nederlands niet")
        planned = await plan_screen_install(wish, service.writer)
        proposal = await service.add(planned, "formulier")
        service.approve(proposal.id, "kyell", Answers(username="jan", password="Geheim-123"))
        await service.finish()
        return proposal.id

    result = service.get(asyncio.run(run())).results[0]

    assert result.ok is ok and (ok or "Vastgelopen." in result.message)
    assert desk.got[1] == {"USERNAME": "jan", "PASSWORD": "Geheim-123"}
    assert "kies Nederlands niet" in desk.got[0] and "Geheim-123" not in desk.got[0]
    assert any(path == "/nodes/pve1/qemu" and data["ide2"].startswith("local:iso/ubuntu") for _, path, data in proxmox.changes)
