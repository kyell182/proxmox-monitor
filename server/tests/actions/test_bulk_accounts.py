import asyncio
import re

import httpx
import pytest

from actions.ai_tools import AiActions
from actions.proposal.accounts import linux_username, make_accounts
from actions.proposal.answers import Answers
from actions.rules.planning import Refusal
from tests.actions.test_actions import FakeProxmox, service_with
from tests.actions.test_vms import SETTINGS, Access, Images


def test_names_become_usernames_and_are_numbered_without_names():
    assert linux_username("Zoë Van den Berg") == "zoe-van-den-berg"
    assert [one.username for one in make_accounts(["a", "b"], [])] == ["gebruiker01", "gebruiker02"]
    assert [one.username for one in make_accounts(["a", "b"], ["Jan", "jan"])] == ["jan", "jan-2"]
    first, second = make_accounts(["a", "b"], [])
    assert len(first.password) == 12 and first.password != second.password


@pytest.mark.parametrize("names", [["Jan"], ["Jan", "root"], ["Jan", "!!!"]])
def test_refuses_names_that_do_not_fit(names):
    with pytest.raises(Refusal):
        make_accounts(["a", "b"], names)


def test_each_vm_gets_its_own_account_and_the_passwords_are_kept_nowhere(tmp_path):
    class Two(Images):
        def __call__(self, request):
            # The second VM gets another number; answer for it as for the first.
            url = re.sub(r"/qemu/\d+/(config|agent)", r"/qemu/200/\1", str(request.url))
            return super().__call__(httpx.Request(request.method, url, content=request.content))

    proxmox = Two()
    service = service_with(proxmox, tmp_path, settings=SETTINGS)
    service.access = Access()
    ai = AiActions(service, "test")
    proposal_id = asyncio.run(ai.propose_vms("debian-13", 2, "les"))["voorstel"]["id"]

    async def run():
        approved = service.approve(proposal_id, "beheer", Answers(per_machine=True, usernames=["Jan", "An"]))
        await service.finish()
        return approved

    approved = asyncio.run(run())

    created = [data for method, path, data in proxmox.changes if path == "/nodes/pve1/qemu"]
    assert [data["ciuser"] for data in created] == ["jan", "an"]
    assert [data["cipassword"] for data in created] == [one.password for one in approved.accounts]
    stored = (tmp_path / "test.db").read_bytes()
    assert not any(one.password.encode() in stored for one in approved.accounts)
    done = service.get(proposal_id)
    assert done.state == "done" and done.results[0].address == "10.0.0.7"
    told = str(asyncio.run(ai.state(proposal_id)))
    assert "jan" not in told and "10.0.0.7" not in told


def test_an_account_per_machine_is_only_for_new_machines(tmp_path):
    from tests.actions.test_manage import Machines

    service = service_with(Machines(), tmp_path)
    proposal_id = asyncio.run(AiActions(service, "test").propose_power(["web"], "afsluiten"))["voorstel"]["id"]

    with pytest.raises(Refusal, match="account per machine"):
        service.approve(proposal_id, "beheer", Answers(per_machine=True))
