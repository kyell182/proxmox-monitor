import asyncio
from dataclasses import replace

import pytest

from actions.ai_tools import AiActions
from actions.limit_setting.setting import LimitSetting
from actions.proposal.answers import Answers
from actions.rules.planning import Refusal
from shared.action_limits import ActionLimits
from shared.database import Database
from shared.settings import load_actions
from tests.actions.test_actions import PROXMOX, RESOURCES, FakeProxmox, service_with

BIG = replace(PROXMOX, limits=ActionLimits(machines=100, memory_gb=64, cores=16, disk_gb=500))
GIB = 1024**3


def containers(service, count: int, **values):
    return asyncio.run(AiActions(service, "test").propose_containers("debian-13", count, "les", **values))


def server_with(memory_used_gb: float, *others: dict) -> FakeProxmox:
    node = {"type": "node", "node": "pve1", "mem": int(memory_used_gb * GIB), "maxmem": 16 * GIB}
    return FakeProxmox(resources=[*(item for item in RESOURCES if item["type"] != "node"), node, *others])


def test_a_small_server_keeps_the_usual_borders(tmp_path):
    with pytest.raises(Refusal, match="Hoogstens 20 machines"):
        containers(service_with(FakeProxmox(), tmp_path), 21, geheugen_mb=128)
    with pytest.raises(Refusal, match="hoogstens 8192 MB"):
        containers(service_with(FakeProxmox(), tmp_path), 1, geheugen_mb=9000)


def test_an_administrator_can_allow_more(tmp_path):
    service = service_with(FakeProxmox(), tmp_path, settings=BIG)
    assert len(containers(service, 40, geheugen_mb=256)["voorstel"]["names"]) == 40
    assert containers(service, 1, geheugen_mb=12_000, processors=12)


def test_refuses_what_does_not_fit_in_memory(tmp_path):
    with pytest.raises(Refusal, match="Past niet op pve1"):
        containers(service_with(server_with(12), tmp_path), 3, geheugen_mb=1024)


def test_machines_that_stay_off_need_no_memory(tmp_path):
    assert containers(service_with(server_with(15), tmp_path), 3, starten=False)


def test_refuses_what_does_not_fit_on_the_storage(tmp_path):
    full = {"type": "storage", "node": "pve1", "storage": "local-zfs", "disk": 80 * GIB, "maxdisk": 100 * GIB}
    with pytest.raises(Refusal, match="Past niet op local-zfs"):
        containers(service_with(server_with(0, full), tmp_path), 2, schijf_gb=8)


def test_warns_when_more_memory_is_promised_than_there_is(tmp_path):
    busy = {"type": "qemu", "vmid": 500, "name": "groot", "node": "pve1", "status": "running", "maxmem": 15 * GIB}
    proposal = containers(service_with(server_with(2, busy), tmp_path), 2, geheugen_mb=1024)["voorstel"]
    assert any("meer dan de server heeft" in text for text in proposal["warnings"])


def test_stops_when_the_server_filled_up_after_the_proposal(tmp_path):
    proxmox = server_with(0)
    service = service_with(proxmox, tmp_path)
    proposal_id = containers(service, 2)["voorstel"]["id"]
    proxmox.resources[-1]["mem"] = 16 * GIB

    async def run():
        service.approve(proposal_id, "kyell", Answers(password="een-lang-wachtwoord"))
        await service.finish()

    asyncio.run(run())
    assert proxmox.changes == [] and "Past niet" in service.get(proposal_id).results[0].message


def test_the_settings_of_the_page_count_unless_the_file_says_something(tmp_path):
    service = service_with(FakeProxmox(), tmp_path)
    LimitSetting(Database(tmp_path / "limits.db"), service.writer, False).change(ActionLimits(machines=2))
    with pytest.raises(Refusal, match="Hoogstens 2 machines"):
        containers(service, 3)
    fixed = LimitSetting(Database(tmp_path / "limits.db"), service.writer, True)
    with pytest.raises(Refusal, match="server/.env"):
        fixed.change(ActionLimits())


def test_reads_the_borders_from_the_environment():
    env = {"ACTIONS_TOKEN_ID": "a@pve!b", "ACTIONS_TOKEN_SECRET": "s", "PROXMOX_URL": "https://pve:8006"}
    assert load_actions(env).limits is None
    assert load_actions({**env, "ACTIONS_MAX_MACHINES": "50"}).limits == ActionLimits(machines=50)
    with pytest.raises(ValueError, match="ACTIONS_MAX_CORES"):
        load_actions({**env, "ACTIONS_MAX_CORES": "1000"})
