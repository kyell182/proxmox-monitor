import asyncio
from dataclasses import replace
from types import SimpleNamespace

import httpx
import pytest

from actions.form.order import Order
from actions.proposal.answers import Answers
from actions.rules.planning import Refusal
from agent.actions.allowed import allowed_methods
from agent.actions.loop import CommandLoop
from agent.monitor_client import MonitorClient
from remote.form import OWN, FormDesk
from tests.actions.test_actions import service_with
from tests.actions.test_auto_install import SETTINGS as INSTALLING
from tests.actions.test_auto_install import Installable, Recording
from tests.actions.test_vms import SETTINGS, Images
from tests.agent.test_remote import SCHOOL, Location, monitor

VMS = Order(kind="vm", source="debian-13", name="les", count=2)


class School(Location):
    """An agent that was allowed to make machines, and the form of the monitor."""

    def __init__(self, tmp_path, switched_on: set[str], proxmox=None, settings=None) -> None:
        self.app = monitor(tmp_path)
        self.proxmox = proxmox or Images()
        client = MonitorClient("http://localhost", self.app.state.token_store.create("school"),
                               transport=httpx.ASGITransport(app=self.app))
        self.service = service_with(self.proxmox, tmp_path / "agent", settings=settings or replace(SETTINGS, vm_snippet=""))
        self.loop = CommandLoop(client, self.service, sleep=lambda _: asyncio.sleep(0.01),
                                methods=allowed_methods(switched_on))
        self.remote = self.app.state.remote_proposals
        self.form = FormDesk(None, self.remote, SimpleNamespace(sites=lambda: [SCHOOL]))


def test_the_form_of_the_monitor_makes_machines_through_the_agent(tmp_path):
    async def run():
        async with School(tmp_path, {"ACTIONS_CREATE"}) as school:
            places = await school.form.locations()
            options = await school.form.options("school")
            proposed = school.remote.get(await school.form.propose("school", VMS))
            assert school.proxmox.changes == []
            approved = await school.app.state.desk.approve(proposed.id, "beheer", Answers(per_machine=True))
            await school.loop.finish()
            return places, options, proposed, approved, school.remote.get(proposed.id), school.proxmox.changes

    places, options, proposed, approved, done, changes = asyncio.run(run())

    assert [place.id for place in places] == ["school"] and options.vms
    assert proposed.names == ["les-01", "les-02"] and proposed.location == "School"
    assert [account.machine for account in approved.accounts] == proposed.names
    assert all(account.password for account in approved.accounts)
    assert done.state == "done", done.results
    assert sum(method == "POST" and path == "/nodes/pve1/qemu" for method, path, _ in changes) == 2
    # The passwords are not kept on the monitor.
    assert approved.accounts[0].password not in done.model_dump_json()


def test_the_form_is_refused_while_the_location_did_not_turn_it_on(tmp_path):
    async def run():
        async with School(tmp_path, set()) as school:
            with pytest.raises(Refusal, match="ACTIONS_CREATE=on"):
                await school.form.options("school")
            with pytest.raises(Refusal, match="ACTIONS_CREATE=on"):
                await school.form.propose("school", VMS)
            with pytest.raises(Refusal):
                await school.form.propose(OWN, VMS)

    asyncio.run(run())


def test_an_automatic_installation_with_an_exercise_runs_through_the_agent(tmp_path):
    order = Order(kind="iso", source="ubuntu", name="les", auto=True, script="chmod 777 /srv", exercise=True)
    settings = replace(INSTALLING, scripts=True, exercises=True)
    offered, scripts = [], Recording()

    async def run():
        async with School(tmp_path, {"ACTIONS_CREATE"}, Installable(), settings) as school:
            async def hand_over(writer, node, vmid, answered, family):
                offered.append(answered)

            async def hashing(password):
                return "$6$hash"

            school.service.installs.hand_over, school.service.installs.hash = hand_over, hashing
            school.service.access = scripts
            proposed = school.remote.get(await school.form.propose("school", order))
            answers = Answers(username="jan", password="heel-geheim", confirm_name="les-01")
            await school.app.state.desk.approve(proposed.id, "beheer", answers)
            await school.loop.finish()
            return proposed, school.remote.get(proposed.id)

    proposed, done = asyncio.run(run())

    assert any(label == "Oefening" for label, _ in proposed.changes)
    assert done.state == "done", done.results
    assert offered[0].username == "jan" and "chmod 777 /srv" in scripts.ran[0]
