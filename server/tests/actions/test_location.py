import asyncio

import pytest

from actions.ai_tools import AiActions
from actions.cluster.location import ActionSite
from assistant.scope import LocationScope, UnknownLocation
from assistant.toolbox import Toolbox
from tests.actions.test_actions import FakeProxmox, service_with


class Named:
    def __init__(self, **fields) -> None:
        self.__dict__.update(fields)


def site(site_id: str, *servers: str) -> Named:
    return Named(id=site_id, name=site_id.title(), nodes=[Named(name=server) for server in servers])


class Snapshot:
    def __init__(self, *sites) -> None:
        self._sites = list(sites)

    def sites(self):
        return self._sites


class Proxmox:
    async def resources(self):
        return [{"type": "node", "node": "pve"}]


def found(*sites, configured=None):
    result = asyncio.run(ActionSite(Snapshot(*sites), Proxmox(), configured).find())
    return result.id if result else None


def test_finds_the_location_by_its_servers_and_refuses_to_guess():
    assert found(site("home", "pve"), site("school", "node-a")) == "home"
    assert found(site("home", "pve"), site("school", "pve")) is None
    assert found(site("home", "pve"), site("school", "pve"), configured="school") == "school"


def offered(tmp_path, wanted):
    snapshot = Snapshot(site("home", "pve"), site("school", "node-a"))
    toolbox = Toolbox(snapshot, AiActions(service_with(FakeProxmox(), tmp_path), "assistent"))
    scope = LocationScope(toolbox, snapshot, ActionSite(snapshot, Proxmox()))
    conversation = asyncio.run(scope.conversation(None, wanted))
    tools = conversation._toolbox
    return [tool["function"]["name"] for tool in tools.definitions], tools.context()


@pytest.mark.parametrize("wanted, may_propose, said", [
    ("home", True, "'Home'"), ("school", False, "alleen bij de locatie 'Home'"), (None, False, "kiest de gebruiker eerst"),
])
def test_only_offers_proposing_where_it_can_be_carried_out(tmp_path, wanted, may_propose, said):
    names, context = offered(tmp_path, wanted)
    assert ("stel_containers_voor" in names) == may_propose
    assert said in context


def test_refuses_a_location_that_does_not_exist(tmp_path):
    with pytest.raises(UnknownLocation):
        offered(tmp_path, "elders")
