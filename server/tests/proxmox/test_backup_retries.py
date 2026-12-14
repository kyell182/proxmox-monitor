import asyncio

from hardware.backup_retries import BackupRetries, covered_at
from hardware.server_facts import split_without_backup

JOB = {"id": "", "upid": "job", "starttime": 100}


def lines(*texts):
    return [{"t": text} for text in texts]


class Client:
    def __init__(self, tasks, logs):
        self._tasks, self._logs = tasks, logs

    async def backup_tasks(self, node):
        return self._tasks

    async def task_log(self, node, upid):
        return self._logs[upid]


def redone_at(logs, tasks, failed=JOB):
    return asyncio.run(BackupRetries(Client(tasks, logs)).redone_at("pve1", failed))


def test_a_guest_that_was_backed_up_later_is_redone():
    logs = {"job": lines("ERROR: Backup of VM 101 failed - tar", "INFO: Finished Backup of VM 103 (00:01:00)"),
            "later": lines("INFO: Finished Backup of VM 101 (00:01:32)")}
    assert redone_at(logs, [JOB, {"upid": "later", "starttime": 200}]) == 200


def test_one_guest_without_a_new_backup_keeps_the_job_failed():
    logs = {"job": lines("ERROR: Backup of VM 101 failed", "ERROR: Backup of VM 102 failed"),
            "later": lines("INFO: Finished Backup of VM 101 (00:01:32)")}
    assert redone_at(logs, [{"upid": "later", "starttime": 200}]) is None


def test_an_earlier_backup_does_not_count():
    logs = {"job": lines("ERROR: Backup of VM 101 failed"), "older": lines("INFO: Finished Backup of VM 101")}
    assert redone_at(logs, [{"upid": "older", "starttime": 50}]) is None


def test_a_failed_backup_of_one_guest_needs_no_log_of_its_own():
    logs = {"later": lines("INFO: Finished Backup of VM 101")}
    failed = {"id": "101", "upid": "single", "starttime": 100}
    assert redone_at(logs, [{"upid": "later", "starttime": 200}], failed) == 200


def test_the_time_is_that_of_the_last_guest_to_be_done():
    assert covered_at({"101", "102"}, [(200, {"101"}), (300, {"102"}), (400, {"101"})]) == 300


def test_guests_tagged_no_backup_are_listed_apart():
    resources = [{"vmid": 100, "tags": "ai-scripts;No-Backup"}, {"vmid": 101, "tags": " "}]
    missing = [{"vmid": 100, "name": "test"}, {"vmid": 101, "name": "web"}]
    assert split_without_backup(missing, resources) == (["web"], ["test"])
