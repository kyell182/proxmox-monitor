"""Tags, snapshots and backups of existing machines."""

from dataclasses import replace

import httpx
import pytest

from actions.rules.planning import Refusal
from tests.actions.test_actions import PROXMOX
from tests.actions.test_manage import Machines, carry_out, propose

RIGHTS = {"VM.Config.Options": 1, "VM.Snapshot": 1, "VM.Backup": 1}


class Upkeep(Machines):
    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/access/permissions"):
            asked = request.url.params["path"]
            return httpx.Response(200, json={"data": {asked: {} if asked == "/vms/105" else RIGHTS}})
        return super().__call__(request)


def test_changes_tags_only_after_approval(tmp_path):
    proxmox = Upkeep()
    service, proposal = propose(proxmox, tmp_path, "propose_tags", ["web"], ["Klas-3a", "no-backup"])
    assert proxmox.changes == []
    assert ("web", "geen tags → klas-3a, no-backup") in proposal.changes
    assert carry_out(service, proposal).state == "done"
    assert proxmox.changes == [("PUT", "/nodes/pve1/lxc/101/config", {"tags": "klas-3a;no-backup"})]


def test_taking_the_last_tag_away_asks_for_the_name(tmp_path):
    proxmox = Upkeep()
    service, proposal = propose(proxmox, tmp_path, "propose_tags", ["proxy"], [], ["always-on"])
    assert proposal.confirm_name == "proxy"
    with pytest.raises(Refusal):
        carry_out(service, proposal)
    assert carry_out(service, proposal, "proxy").state == "done"
    assert proxmox.changes == [("PUT", "/nodes/pve1/lxc/103/config", {"delete": "tags"})]


@pytest.mark.parametrize("machines, add, remove", [
    (["web"], ["ai-zelfbedacht"], []), (["web"], [], ["ai-protected"]), (["geheim"], ["x"], []),
    (["web"], ["twee woorden"], []), (["web"], [], []), (["vreemd"], ["x"], []),
])
def test_refuses_tags_it_may_not_touch(tmp_path, machines, add, remove):
    with pytest.raises(Refusal):
        propose(Upkeep(), tmp_path, "propose_tags", machines, add, remove)


def test_makes_the_snapshot_that_was_shown(tmp_path):
    proxmox = Upkeep()
    service, proposal = propose(proxmox, tmp_path, "propose_snapshot", ["web"], "voor-update")
    assert carry_out(service, proposal).state == "done"
    [(method, path, data)] = proxmox.changes
    assert (method, path, data["snapname"]) == ("POST", "/nodes/pve1/lxc/101/snapshot", "voor-update")


def test_a_backup_never_prunes_older_ones(tmp_path):
    proxmox = Upkeep()
    settings = replace(PROXMOX, backup_storage="nas")
    service, proposal = propose(proxmox, tmp_path, "propose_backup", ["web"], settings=settings)
    assert carry_out(service, proposal).state == "done"
    [(_, path, data)] = proxmox.changes
    assert path == "/nodes/pve1/vzdump"
    assert (data["vmid"], data["storage"], data["remove"]) == ("101", "nas", "0")


def test_without_a_backup_storage_none_can_be_proposed(tmp_path):
    with pytest.raises(Refusal):
        propose(Upkeep(), tmp_path, "propose_backup", ["web"])
