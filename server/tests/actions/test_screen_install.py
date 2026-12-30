import asyncio
from dataclasses import replace
from types import SimpleNamespace

import httpx
import pytest

from actions.install.answer_server import AnswerServer
from actions.install.screen.answer import parse_step
from actions.install.screen.console.keys import keys_for
from actions.install.screen.console.rfb import Picture
from actions.install.screen.pilot import Ending, Pilot
from actions.install.screen.prompt import instructions_for
from actions.install.screen.script_run import offer_script
from actions.install.screen.systems import system_of
from actions.install.screen.vision_check import require_vision
from actions.proposal.answers import Answers
from actions.kinds.creating.screen_install import ScreenInstallWish, _script, plan_screen_install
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

    async def install(self, writer, node, vmid, vision, instructions, secrets, reported=None):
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


def test_the_ai_is_asked_for_an_ssh_server_and_the_script_only_when_wanted():
    assert "SSH server" not in instructions_for("", "web", True)
    assert "SSH server" in instructions_for("", "web", True, ssh=True)
    assert "SCRIPTLINE" not in instructions_for("", "web", True)
    assert "SCRIPTLINE" in instructions_for("", "web", True, script=True)


def test_a_machine_reports_how_the_script_ended():
    async def scenario():
        server = AnswerServer(0, "127.0.0.1")
        run = await offer_script("http://monitor:8001", server, "true\n")
        path = run.command.split()[2].removeprefix("http://monitor:8001")
        async with httpx.AsyncClient(base_url=f"http://127.0.0.1:{server.port}") as client:
            runner = (await client.get(path)).text
            script = (await client.get(path.replace("/run", "/script"))).text
            before = run.has_ended()
            await client.get(path.replace("/run", "/failed"))
        run.close()
        await server.close()
        return runner, script, before, run.has_ended(), run.has_failed()

    runner, script, before, ended, failed = asyncio.run(scenario())

    assert "bash -e" in runner and script == "true\n"
    assert (before, ended, failed) == (False, True, True)


def test_the_terminal_of_a_desktop_may_be_opened():
    assert parse_step('{"keys": ["ctrl-alt-t"]}').keys == ("ctrl-alt-t",)


@pytest.mark.parametrize("iso, scripted", [("ubuntu-desktop", True), ("debian", False)])
def test_an_ssh_server_is_scripted_only_where_the_installer_has_no_choice(tmp_path, iso, scripted):
    settings = replace(PROXMOX, screen_model="ziener", scripts=True, install_url="http://monitor:8001")
    service = service_with(WithIso(), tmp_path, settings=settings)
    wish = ScreenInstallWish(iso="ubuntu-desktop", name="web", ssh=True)

    script = _script(wish, system_of(f"local:iso/{iso}.iso"), service.writer, f"local:iso/{iso}.iso")

    assert ("openssh-server" in script) is scripted


def test_a_script_is_refused_where_scripts_are_off(tmp_path):
    service = service_with(WithIso(), tmp_path, settings=replace(PROXMOX, screen_model="ziener"))
    wish = ScreenInstallWish(iso="ubuntu-desktop", name="web", script="apt-get update")

    with pytest.raises(Refusal, match="INSTALL_URL"):
        asyncio.run(plan_screen_install(wish, service.writer))


def test_a_wish_goes_before_what_is_said_about_the_system():
    words = instructions_for("Choose language English.", "web", True, hints="Nederlands als taal")

    assert "also where the instructions for the system say otherwise" in words and words.endswith("Nederlands als taal")


def test_an_ai_that_keeps_doing_the_same_is_stopped():
    console = Console()
    pilot = Pilot(console, Seer(*['{"screen": "Taal", "click": [100, 100]}'] * 20), "doe", {}, pause=_no_pause)

    ending = asyncio.run(pilot.run(lambda: _running()))

    assert not ending.done and "steeds hetzelfde" in ending.reason
    assert [one[0] for one in console.done].count("click") == 7


def test_an_ai_that_calls_it_ready_too_early_is_told_to_type_the_line_first():
    seer = Seer('{"done": true}', '{"text": "SCRIPTLINE", "keys": ["ret"]}', "yes", '{"done": true}', '{"done": true}')
    ends = iter([False, False, False, False, True])
    pilot = Pilot(Console(), seer, "doe", {"SCRIPTLINE": "run"}, pause=_no_pause)

    ending = asyncio.run(pilot.run(_running, lambda: next(ends)))

    assert ending.done
    assert "still have to log in" in seer.asked[1]
    assert "has not finished" in seer.asked[-1]


def test_the_ai_knows_the_user_name_but_never_the_password():
    seer = Seer('{"click": [500, 200], "text": "USERNAME"}', '{"done": true}')

    run_pilot(seer, Console())

    assert "types this for USERNAME: jan" in seer.asked[1]
    assert "check that it is the right field" in seer.asked[1]
    assert "Ab1!xyzw" not in seer.asked[1]


def test_the_line_is_not_typed_when_no_terminal_is_in_front():
    console = Console()
    seer = Seer('{"text": "SCRIPTLINE", "keys": ["ret"]}', "no", '{"stuck": true}')

    run_pilot(seer, console)

    assert console.done == []
    assert "no terminal is in front" in seer.asked[-1]
