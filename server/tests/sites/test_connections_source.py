import asyncio

import httpx

from connections.model import ConnectionInput
from connections.repository import ConnectionRepository
from connections.service import ConnectionService
from connections.source import ConnectionsSource
from proxmox.client import ProxmoxClient
from shared.database import Database
from shared.secret_cipher import SecretCipher

NODE = {"type": "node", "node": "pve1", "status": "online"}


def a_service(tmp_path):
    repository = ConnectionRepository(Database(tmp_path / "monitor.db"))
    return repository, ConnectionService(repository, SecretCipher("k" * 40), lambda: set())


def wanted(**changes):
    return ConnectionInput(name="Home", urls=["https://a:8006", "https://b:8006"], token_id="m@pve!t", token_secret="s", **changes)


def answering(down: set[str]):
    def handle(request: httpx.Request) -> httpx.Response:
        if request.url.host in down:
            raise httpx.ConnectError("down")
        data = [NODE] if request.url.path.endswith("/cluster/resources") else []
        return httpx.Response(200, json={"data": data})

    return lambda settings: ProxmoxClient(settings, transport=httpx.MockTransport(handle))


def test_another_node_is_used_when_the_first_is_down(tmp_path):
    repository, service = a_service(tmp_path)
    service.create(wanted())
    source = ConnectionsSource(repository, service, answering({"a"}))
    site = asyncio.run(source.fetch())[0]
    assert (site.id, site.agent_online, site.nodes[0].name) == ("home", True, "pve1")


def test_an_unreachable_connection_is_listed_as_silent(tmp_path):
    repository, service = a_service(tmp_path)
    service.create(wanted())
    site = asyncio.run(ConnectionsSource(repository, service, answering({"a", "b"})).fetch())[0]
    assert (site.name, site.agent_online, site.nodes) == ("Home", False, [])


def test_changes_are_picked_up_without_a_restart(tmp_path):
    repository, service = a_service(tmp_path)
    source = ConnectionsSource(repository, service, answering(set()))

    async def run() -> list[list[str]]:
        seen = [[site.name for site in await source.fetch()]]
        service.create(wanted())
        seen.append([site.name for site in await source.fetch()])
        service.update("home", wanted().model_copy(update={"name": "Thuis"}))
        seen.append([site.name for site in await source.fetch()])
        service.delete("home")
        seen.append([site.name for site in await source.fetch()])
        return seen

    assert asyncio.run(run()) == [[], ["Home"], ["Thuis"], []]
