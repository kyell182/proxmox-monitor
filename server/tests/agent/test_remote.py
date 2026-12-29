import asyncio

import httpx
import pytest

from actions.proposal.answers import Answers
from actions.rules.planning import Refusal
from agent.actions.executor import CommandExecutor
from agent.actions.loop import CommandLoop
from agent.monitor_client import MonitorClient
from agent.settings import load_agent_settings
from assistant.toolbox import Toolbox
from main import create_app
from remote.ai_tools import TOOLS, RemoteAiActions
from remote.command_queue import NOT_FETCHED, NOT_LISTENING, CommandQueue
from shared.settings import Settings
from sites.demo_source import DemoSource
from tests.actions.test_actions import OIDC, service_with
from tests.actions.test_manage import Machines
from tests.actions.test_vlan import CARD, Network
from tests.attention.test_attention import site

SCHOOL = site(id="school", name="School")


def monitor(tmp_path):
    settings = Settings("demo", 60, None, OIDC, data_dir=str(tmp_path), key_file=str(tmp_path / "key"))
    return create_app(settings, DemoSource())


class Location:
    """A monitor, and the agent of a school connected to it with a fake Proxmox."""

    def __init__(self, tmp_path, proxmox=None) -> None:
        self.app = monitor(tmp_path)
        self.proxmox = proxmox or Machines()
        client = MonitorClient("http://localhost", self.app.state.token_store.create("school"),
                               transport=httpx.ASGITransport(app=self.app))
        self.service = service_with(self.proxmox, tmp_path / "agent")
        self.loop = CommandLoop(client, self.service, sleep=lambda _: asyncio.sleep(0.01))
        self.remote = self.app.state.remote_proposals
        self.ai = RemoteAiActions(self.remote, SCHOOL, "test")

    async def __aenter__(self):
        self.worker = asyncio.create_task(self.loop.run_forever())
        while not self.remote.queue.is_listening("school"):
            await asyncio.sleep(0.01)
        return self

    async def __aexit__(self, *error):
        self.worker.cancel()


def test_what_a_person_approves_is_carried_out_by_the_agent(tmp_path):
    async def run():
        async with Location(tmp_path) as school:
            proposed = (await school.ai.propose_power(machines=["web"], actie="afsluiten"))["voorstel"]
            assert proposed["location"] == "School" and school.proxmox.changes == []
            await school.app.state.desk.approve(proposed["id"], "beheer", Answers())
            await school.loop.finish()
            return school.proxmox.changes, school.remote.get(proposed["id"])

    changes, done = asyncio.run(run())
    assert changes == [("POST", "/nodes/pve1/lxc/101/status/shutdown", {})]
    assert done.state == "done" and done.approved_by == "beheer" and done.results[0].ok


def test_a_rejected_proposal_is_never_carried_out(tmp_path):
    async def run():
        async with Location(tmp_path) as school:
            proposed = (await school.ai.propose_power(machines=["db"], actie="starten"))["voorstel"]
            await school.app.state.desk.reject(proposed["id"])
            with pytest.raises(Refusal):
                await school.app.state.desk.approve(proposed["id"], "beheer", Answers())
            return school.proxmox.changes

    assert asyncio.run(run()) == []


def test_the_agent_keeps_its_own_rules(tmp_path):
    async def run():
        async with Location(tmp_path) as school:
            with pytest.raises(Refusal, match="ai-protected"):
                await school.ai.propose_power(machines=["geheim"], actie="afsluiten")
            executor = CommandExecutor(school.service)
            create = {"type": "call", "method": "propose_containers", "arguments": {}, "askedBy": "x"}
            return await executor.carry_out(create), school.proxmox.changes

    reply, changes = asyncio.run(run())
    assert "refusal" in reply and changes == []


def test_the_agent_moves_a_machine_only_to_a_vlan_allowed_at_its_location(tmp_path):
    async def run():
        async with Location(tmp_path) as school:
            with pytest.raises(Refusal, match="ACTIONS_VLANS"):
                await school.ai.propose_vlan(machines=["web"], vlan=20)
            return school.proxmox.changes

    assert asyncio.run(run()) == []


def test_an_approved_vlan_is_set_by_the_agent(tmp_path):
    async def run():
        async with Location(tmp_path, Network()) as school:
            school.service.writer.vlans = frozenset({20})
            proposed = (await school.ai.propose_vlan(machines=["web"], vlan=20))["voorstel"]
            assert school.proxmox.changes == []
            await school.app.state.desk.approve(proposed["id"], "beheer", Answers(confirm_name="web"))
            await school.loop.finish()
            return school.proxmox.changes, school.remote.get(proposed["id"])

    changes, done = asyncio.run(run())
    assert changes == [("PUT", "/nodes/pve1/lxc/101/config", {"net0": CARD.replace("tag=10", "tag=20")}),
                       ("PUT", "/nodes/pve1/lxc/101/config", {"tags": "vlan20"})]
    assert done.state == "done"


def test_nothing_happens_without_an_agent_that_listens(tmp_path):
    async def run():
        queue = CommandQueue()
        with pytest.raises(Refusal, match=NOT_LISTENING):
            await queue.send("school", {})
        await queue.next("school", wait=0)
        with pytest.raises(Refusal, match=NOT_FETCHED):
            await queue.send("school", {}, timeout=0.01)
        # Taken back, so it cannot be carried out later.
        assert await queue.next("school", wait=0) is None

    asyncio.run(run())


def test_only_an_agent_with_a_token_gets_commands(tmp_path):
    async def run():
        transport = httpx.ASGITransport(app=monitor(tmp_path))
        with pytest.raises(httpx.HTTPStatusError, match="401"):
            await MonitorClient("http://localhost", "verzonnen", transport=transport).next_command()

    asyncio.run(run())


def test_offers_only_what_works_at_a_distance(tmp_path):
    app = monitor(tmp_path)
    ai = RemoteAiActions(app.state.remote_proposals, SCHOOL, "test")
    toolbox = Toolbox(None, ai)
    offered = {tool["function"]["name"] for tool in toolbox.definitions} - {"locaties", "problemen", "gasten", "hardware", "klok"}
    assert offered == TOOLS


def test_an_agent_only_changes_something_with_a_token_for_it():
    env = {"MONITOR_URL": "https://m", "AGENT_TOKEN": "t", "PROXMOX_URL": "https://pve:8006",
           "PROXMOX_TOKEN_ID": "a@pve!b", "PROXMOX_TOKEN_SECRET": "s", "ACTIONS_SCRIPTS": "on"}
    assert load_agent_settings(env).actions is None
    with_token = load_agent_settings({**env, "ACTIONS_TOKEN_ID": "ai@pve!a", "ACTIONS_TOKEN_SECRET": "s"})
    assert with_token.actions.pool == "ai" and with_token.switched_on == {"ACTIONS_SCRIPTS"}
    plain = load_agent_settings({**env, "ACTIONS_SCRIPTS": "off"})
    assert plain.switched_on == frozenset() and plain.data_dir == ""


def test_an_ai_reads_no_proposal_of_another_location(tmp_path):
    async def run():
        async with Location(tmp_path) as school:
            proposed = (await school.ai.propose_power(machines=["web"], actie="afsluiten"))["voorstel"]
            elsewhere = RemoteAiActions(school.remote, site(id="thuis", name="Thuis"), "test")
            with pytest.raises(Refusal, match="bestaat niet"):
                await elsewhere.state(proposed["id"])
            return await school.ai.state(proposed["id"])

    assert asyncio.run(run())["location"] == "School"
