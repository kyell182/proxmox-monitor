import asyncio
import time

from actions.cluster.machines import guests_in
from attention.rules import find_attention
from attention.thresholds import Thresholds
from hardware.daily_backups import stale_backups
from hardware.model import Hardware
from hardware.server_facts import split_without_backup
from tests.attention.test_attention import guest, site

NOW = time.mktime((2027, 2, 1, 12, 0, 0, 0, 0, -1))


def found(*guests, **changes):
    return find_attention(site(guests=list(guests), **changes), Thresholds(), now=NOW)


def test_a_machine_in_maintenance_gives_no_problem():
    assert found(guest("lab", status="stopped", always_on=True, tags=["maintenance"])) == []


def test_a_problem_with_an_important_machine_is_an_error():
    items = found(guest("db", memory=0.99, tags=["important"]))
    assert [(item.reason, item.severity) for item in items] == [("memory_high", "error")]


def test_a_missing_backup_weighs_more_on_the_internet():
    items = found(guest("web", tags=["internet"]), hardware=Hardware(without_backup=["web"]))
    assert [item.severity for item in items] == ["error"]


def test_a_machine_past_its_date_may_go():
    items = found(guest("oefen", tags=["until-2027-01-31"]), guest("blijft", tags=["until-2027-02-01"]))
    assert [item.title for item in items] == ["oefen mag weg (tot 31-01-2027)"]


def test_a_date_that_does_not_exist_is_ignored():
    assert found(guest("oefen", tags=["until-2027-02-31"])) == []


def test_an_old_daily_backup_is_reported():
    machine = guest("db")
    items = found(machine, hardware=Hardware(stale_backups=[machine.id]))
    assert [item.reason for item in items] == ["backup_old"]


class Client:
    def __init__(self, tasks):
        self._tasks = tasks

    async def backup_tasks(self, node):
        if self._tasks is None:
            raise PermissionError
        return self._tasks

    async def task_log(self, node, upid):
        return [{"t": "INFO: Finished Backup of VM 101 (00:01:00)"}]


def stale(tasks):
    resources = [{"type": "lxc", "vmid": number, "id": f"lxc/{number}", "tags": "backup-daily"} for number in (101, 102)]
    return asyncio.run(stale_backups(Client(tasks), ["pve1"], resources, NOW))


def test_only_the_guest_without_a_recent_backup_is_stale():
    assert stale([{"upid": "a", "starttime": NOW - 3600}]) == ["lxc/102"]


def test_an_old_backup_task_does_not_count():
    assert stale([{"upid": "a", "starttime": NOW - 3 * 86_400}]) == ["lxc/101", "lxc/102"]


def test_nothing_is_claimed_when_the_tasks_cannot_be_read():
    assert stale(None) == []


def test_a_guest_the_monitor_must_not_follow_is_left_out_everywhere():
    resources = [{"type": "lxc", "vmid": 1, "id": "lxc/1", "name": "prive", "tags": "No-Monitor;backup-daily"},
                 {"type": "lxc", "vmid": 2, "id": "lxc/2", "name": "web", "tags": ""}]
    assert [entry["name"] for entry in guests_in(resources)] == ["web"]
    assert split_without_backup([{"vmid": 1, "name": "prive"}], resources) == ([], [])
    assert asyncio.run(stale_backups(Client([]), ["pve1"], resources, NOW)) == []
