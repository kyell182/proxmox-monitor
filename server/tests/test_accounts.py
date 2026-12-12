import asyncio

import httpx
import pytest

from actions.ai_tools import AiActions
from actions.answers import Answers
from actions.guest.access import GuestError
from actions.guest.work import GuestWork
from actions.planning import Refusal
from tests.test_actions import PROXMOX, FakeProxmox, service_with


class Container(FakeProxmox):
    """Also tells which address a new container got."""

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/interfaces"):
            cards = [{"name": "lo", "inet": "127.0.0.1/8"}, {"name": "eth0", "inet": "192.0.2.10/24"}]
            return httpx.Response(200, json={"data": cards})
        return super().__call__(request)


class FakeKey:
    def export_public_key(self) -> bytes:
        return b"ssh-ed25519 AAAA monitor\n"


class FakeAccess:
    def __init__(self, error: Exception | None = None, output: str = "") -> None:
        self.done: list[tuple[str, GuestWork]] = []
        self._error = error
        self._output = output

    def new_key(self) -> FakeKey:
        return FakeKey()

    async def set_up(self, address: str, key: FakeKey, work: GuestWork) -> str:
        if self._error:
            raise self._error
        self.done.append((address, work))
        return self._output


def carry_out(tmp_path, answers: Answers, access: FakeAccess, proxmox: Container, **wish):
    return run_proposal(tmp_path, answers, access, proxmox, wish)[1]


def run_proposal(tmp_path, answers: Answers, access: FakeAccess, proxmox: Container, wish: dict, settings=PROXMOX):
    async def run():
        service = service_with(proxmox, tmp_path, settings=settings)
        service.access = access
        actions = AiActions(service, "test")
        asked = {"besturingssysteem": "debian-13", "aantal": 1, "naam": "web", **wish}
        proposal_id = (await actions.propose_containers(**asked))["voorstel"]["id"]
        service.approve(proposal_id, "beheer", answers)
        await service.finish()
        return await actions.state(proposal_id), service.get(proposal_id)

    return asyncio.run(run())


def test_makes_the_user_and_gives_root_no_password(tmp_path):
    proxmox, access = Container(), FakeAccess()
    done = carry_out(tmp_path, Answers(username="jan", password="heel-geheim"), access, proxmox)
    created = proxmox.changes[0][2]
    assert done.state == "done" and "pct enter" in done.results[0].message
    assert access.done == [("192.0.2.10", GuestWork("jan", "heel-geheim"))]
    assert "password" not in created and created["ssh-public-keys"] == "ssh-ed25519 AAAA monitor"
    assert "heel-geheim" not in done.model_dump_json()


def test_root_gets_its_own_password_when_one_is_typed(tmp_path):
    proxmox, access = Container(), FakeAccess()
    carry_out(tmp_path, Answers(username="jan", password="heel-geheim", root_password="nog-geheimer"), access, proxmox)
    assert proxmox.changes[0][2]["password"] == "nog-geheimer" and access.done[0][1].password == "heel-geheim"


@pytest.mark.parametrize("username", ["", "root", "  "])
def test_without_a_username_it_is_root(tmp_path, username):
    proxmox, access = Container(), FakeAccess()
    carry_out(tmp_path, Answers(username=username, password="heel-geheim"), access, proxmox)
    assert proxmox.changes[0][2]["password"] == "heel-geheim" and access.done == []


@pytest.mark.parametrize("username, password, start", [
    ("Jan", "heel-geheim", True), ("jan; reboot", "heel-geheim", True), ("jan", "heel\nroot:geheim", True),
    ("jan", "heel-geheim", False),
])
def test_refuses_before_anything_happens(tmp_path, username, password, start):
    proxmox = Container()
    with pytest.raises(Refusal):
        carry_out(tmp_path, Answers(username=username, password=password), FakeAccess(), proxmox, starten=start)
    assert proxmox.changes == []


@pytest.mark.parametrize("root_password", ["kort", "geheim\nroot:anders"])
def test_checks_the_password_of_root_too(tmp_path, root_password):
    proxmox = Container()
    with pytest.raises(Refusal):
        carry_out(tmp_path, Answers(username="jan", password="heel-geheim", root_password=root_password), FakeAccess(), proxmox)
    assert proxmox.changes == []


def test_says_that_the_container_exists_when_the_user_failed(tmp_path):
    done = carry_out(tmp_path, Answers(username="jan", password="heel-geheim"), FakeAccess(OSError("geen verbinding")), Container())
    assert done.state == "failed" and "is aangemaakt, maar het inrichten lukte niet" in done.results[0].message
