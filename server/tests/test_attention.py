import pytest

from attention.rules import find_attention
from attention.thresholds import Thresholds
from hardware.model import BackupJob, Disk, Hardware, NodeInfo, Pool
from sites.model import ClusterNode, Guest, Site, Storage

GIB = 1024**3


def guest(name="proxy", **changes):
    values = dict(
        id=f"qemu/{name}", name=name, kind="vm", node="pve1", status="running", cpu=0.1, memory=0.5, disk=0,
        download_bits_per_second=0, upload_bits_per_second=0, always_on=False,
    )
    return Guest(**{**values, **changes})


def site(**changes):
    values = dict(id="home", name="Thuis", agent_online=True, seconds_since_report=0, nodes=[], storage=[], guests=[])
    return Site(**{**values, **changes})


def disk(**changes):
    values = dict(node="pve1", device="/dev/sdb", model="ST3000", serial="W1", size_bytes=1, kind="hdd", health="PASSED", temperature=31)
    return Disk(**{**values, **changes})


def reasons(items):
    return [item.reason for item in items]


def test_a_stopped_guest_is_only_a_problem_when_it_must_always_run():
    items = find_attention(site(guests=[guest(status="stopped", always_on=True), guest("lab", status="stopped")]), Thresholds())
    assert [(item.title, item.severity) for item in items] == [("proxy staat uit", "error")]


def test_full_memory_and_storage_follow_the_chosen_limits():
    full = site(guests=[guest(memory=0.92)], storage=[Storage(id="s", name="data", used_bytes=85 * GIB, total_bytes=100 * GIB)])
    assert reasons(find_attention(full, Thresholds())) == ["memory_high"]
    assert reasons(find_attention(full, Thresholds(memory_percent=95, storage_percent=80))) == ["storage_high"]


def test_a_silent_site_reports_only_its_silence():
    down = ClusterNode(name="pve1", is_online=False, uptime_seconds=0, cpu=0, memory=0)
    assert reasons(find_attention(site(agent_online=False, nodes=[down]), Thresholds())) == ["agent_offline"]


@pytest.mark.parametrize("changes, level", [
    ({"unreadable_sectors": 550}, "bad"), ({"health": "FAILED"}, "bad"), ({"temperature": 60}, "watch"),
    ({"life_left_percent": 5}, "watch"), ({"health": "UNKNOWN", "temperature": None}, "unknown"), ({}, "good"),
])
def test_a_disk_is_judged_stricter_than_it_judges_itself(changes, level):
    assert disk(**changes).verdict.level == level


def test_hardware_problems_come_with_errors_first():
    hardware = Hardware(
        disks=[disk(unreadable_sectors=2)],
        pools=[Pool(node="pve1", name="mpool", health="ONLINE", used_bytes=1, size_bytes=2, data_errors=143, has_redundancy=False)],
        backup_jobs=[BackupJob(id="j1", schedule="02:30", storage="nas", is_enabled=False)],
        without_backup=["updater"],
        nodes=[NodeInfo(node="pve1", cpu_model="x", cpu_threads=1, memory_bytes=1, swap_used=0, root_used=0,
                        load_average=0, version="9", kernel="6", certificate_expires_at=10 * 86_400)],
    )
    items = find_attention(site(hardware=hardware), Thresholds(), now=0)
    assert reasons(items) == ["disk_failing", "pool_errors", "backup_job_off", "guest_not_backed_up", "certificate_expiring"]
    assert items[-1].title == "Certificaat van pve1 verloopt over 10 dagen"
