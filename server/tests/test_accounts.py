import asyncio

import httpx
import pytest

from actions.ai_tools import AiActions
from actions.answers import Answers
from actions.planning import Refusal
from tests.test_actions import FakeProxmox, service_with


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


class FakeAccounts:
    def __init__(self, error: Exception | None = None) -> None:
        self.created: list[tuple[str, str, str]] = []
        self._error = error

    def new_key(self) -> FakeKey:
        return FakeKey()

    async def create(self, address: str, key: FakeKey, username: str, password: str) -> None:
        if self._error:
            raise self._error
        self.created.append((address, username, password))


def carry_out(tmp_path, answers: Answers, accounts: FakeAccounts, proxmox: Container, start: bool = True):
    async def run():
        service = service_with(proxmox, tmp_path)
        service.accounts = accounts
        wish = {"besturingssysteem": "debian-13", "aantal": 1, "naam": "web", "starten": start}
        proposal_id = (await AiActions(service, "test").propose_containers(**wish))["voorstel"]["id"]
        service.approve(proposal_id, "beheer", answers)
        await service.finish()
        return service.get(proposal_id)

    return asyncio.run(run())


def test_makes_the_user_and_gives_root_no_password(tmp_path):
    proxmox, accounts = Container(), FakeAccounts()
    done = carry_out(tmp_path, Answers(username="jan", password="heel-geheim"), accounts, proxmox)
    created = proxmox.changes[0][2]
    assert done.state == "done" and "pct enter" in done.results[0].message
    assert accounts.created == [("192.0.2.10", "jan", "heel-geheim")]
    assert "password" not in created and created["ssh-public-keys"] == "ssh-ed25519 AAAA monitor"
    assert "heel-geheim" not in done.model_dump_json()


def test_root_gets_its_own_password_when_one_is_typed(tmp_path):
    proxmox, accounts = Container(), FakeAccounts()
    carry_out(tmp_path, Answers(username="jan", password="heel-geheim", root_password="nog-geheimer"), accounts, proxmox)
    assert proxmox.changes[0][2]["password"] == "nog-geheimer" and accounts.created[0][2] == "heel-geheim"


@pytest.mark.parametrize("username", ["", "root", "  "])
def test_without_a_username_it_is_root(tmp_path, username):
    proxmox, accounts = Container(), FakeAccounts()
    carry_out(tmp_path, Answers(username=username, password="heel-geheim"), accounts, proxmox)
    assert proxmox.changes[0][2]["password"] == "heel-geheim" and accounts.created == []


@pytest.mark.parametrize("username, password, start", [
    ("Jan", "heel-geheim", True), ("jan; reboot", "heel-geheim", True), ("jan", "heel\nroot:geheim", True),
    ("jan", "heel-geheim", False),
])
def test_refuses_before_anything_happens(tmp_path, username, password, start):
    proxmox = Container()
    with pytest.raises(Refusal):
        carry_out(tmp_path, Answers(username=username, password=password), FakeAccounts(), proxmox, start)
    assert proxmox.changes == []


@pytest.mark.parametrize("root_password", ["kort", "geheim\nroot:anders"])
def test_checks_the_password_of_root_too(tmp_path, root_password):
    proxmox = Container()
    with pytest.raises(Refusal):
        carry_out(tmp_path, Answers(username="jan", password="heel-geheim", root_password=root_password), FakeAccounts(), proxmox)
    assert proxmox.changes == []


def test_says_that_the_container_exists_when_the_user_failed(tmp_path):
    done = carry_out(tmp_path, Answers(username="jan", password="heel-geheim"), FakeAccounts(OSError("geen verbinding")), Container())
    assert done.state == "failed" and "is aangemaakt, maar de gebruiker niet" in done.results[0].message
