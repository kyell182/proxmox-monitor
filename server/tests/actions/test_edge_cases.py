import asyncio
from dataclasses import replace

import pytest

from actions.ai_tools import AiActions
from actions.proposal.answers import Answers
from actions.rules.planning import Refusal
from alerts.model import AlertRuleInput
from shared.action_limits import ActionLimits
from tests.actions.test_actions import PROXMOX, RESOURCES, FakeProxmox, proposed, service_with
from tests.actions.test_limits import containers
from tests.actions.test_manage import Machines, carry_out, guest, propose
from tests.actions.test_more_actions import make


def test_allows_no_vlan_for_a_new_container_when_none_was_chosen(tmp_path):
    with pytest.raises(Refusal, match="niet toegelaten"):
        containers(service_with(FakeProxmox(), tmp_path), 1, vlan=99)


def test_handles_two_machines_with_the_same_name_each_once(tmp_path):
    proxmox = Machines()
    proxmox.resources = [guest(101, "web"), guest(102, "web")]
    service, proposal = propose(proxmox, tmp_path, "propose_power", ["101", "102"], "herstarten")
    assert carry_out(service, proposal).state == "done"
    assert [path for _, path, _ in proxmox.changes] == ["/nodes/pve1/lxc/101/status/reboot", "/nodes/pve1/lxc/102/status/reboot"]


def test_counts_a_machine_once_when_asked_by_name_and_by_number(tmp_path):
    _, proposal = propose(Machines(), tmp_path, "propose_power", ["web", "101"], "herstarten")
    assert proposal.names == ["web"]


@pytest.mark.parametrize("tag", ["AI-Protected", "iets,Ai-Protected"])
def test_protects_a_machine_however_its_tag_is_written(tmp_path, tag):
    proxmox = Machines()
    proxmox.resources = [guest(101, "web", tags=tag)]
    with pytest.raises(Refusal, match="beschermd"):
        propose(proxmox, tmp_path, "propose_power", ["web"], "herstarten")


def test_holds_a_copy_to_the_borders_with_the_size_of_its_template(tmp_path):
    big = [{**RESOURCES[0], "maxmem": 32 * 1024**3}, *RESOURCES[1:]]
    service = service_with(FakeProxmox(resources=big), tmp_path, settings=replace(PROXMOX, limits=ActionLimits()))
    with pytest.raises(Refusal, match="Te veel geheugen"):
        asyncio.run(proposed(service, "propose_copies"))


def test_leaves_nothing_running_after_a_restart(tmp_path):
    service = service_with(FakeProxmox(), tmp_path)
    proposal_id = asyncio.run(proposed(service, aantal=2))
    # As the monitor leaves it when it stops halfway.
    service._claim(proposal_id, "running")
    restarted = service_with(FakeProxmox(), tmp_path).get(proposal_id)
    assert restarted.state == "failed" and "herstart" in restarted.results[0].message and len(restarted.results) == 1


def test_gives_new_machines_of_two_proposals_their_own_number(tmp_path):
    class Numbering(FakeProxmox):
        def __call__(self, request):
            if request.url.path.endswith("/cluster/nextid"):
                made = sum(path.endswith("/lxc") for _, path, _ in self.changes)
                self.asked.append(200 + made)
            return super().__call__(request)

    async def run():
        service = service_with(proxmox, tmp_path)
        ids = [await proposed(service, naam=name) for name in ("een", "twee")]
        for proposal_id in ids:
            service.approve(proposal_id, "beheer", Answers(password="heel-geheim"))
        await service.finish()

    proxmox = Numbering()
    proxmox.asked = []
    asyncio.run(run())
    assert len(set(proxmox.asked)) == 2


def test_keeps_the_push_messages_of_a_rule_the_ai_changes(tmp_path):
    service = make(tmp_path)
    rules = service.reach.monitor.rules
    rules.add(AlertRuleInput(name="Push", reasons=["node_offline"], use_push=True, recipients=["iemand@example.org"]))
    answer = asyncio.run(AiActions(service, "test").monitor.propose_rule("Push", ["node_offline", "storage_high"]))
    proposal = service.get(answer["voorstel"]["id"])
    assert ("Als pushmelding", "ja") in proposal.changes
    assert carry_out(service, proposal).state == "done"
    assert next(rule for rule in rules.all() if rule.name == "Push").use_push
