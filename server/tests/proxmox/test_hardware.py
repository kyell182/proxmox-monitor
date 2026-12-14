import asyncio

from hardware.reader import HardwareReader
from hardware.smart import parse_disk
from hardware.zfs import parse_pool

DISK = {"devpath": "/dev/sdb", "model": "ST3000", "serial": "W1", "size": 3000, "type": "hdd", "health": "PASSED", "wearout": "N/A"}


def attribute(number, raw):
    return {"id": f"{number:>3}", "raw": raw}


def test_smart_table_is_read_from_the_raw_values():
    smart = {"health": "PASSED", "attributes": [attribute(5, "0"), attribute(9, "24142"), attribute(187, "550"),
                                               attribute(194, "31 (128 0 0 0 0)"), attribute(197, "0"), attribute(198, "0")]}
    disk = parse_disk("pve1", DISK, smart)
    assert (disk.temperature, disk.power_on_hours, disk.unreadable_sectors, disk.reallocated_sectors) == (31, 24142, 550, 0)
    assert disk.life_left_percent is None


def test_nvme_text_is_read_too():
    text = "Temperature:  35 Celsius\nPower On Hours:  1,234\nMedia and Data Integrity Errors:  2\n"
    disk = parse_disk("pve1", {**DISK, "type": "nvme", "wearout": 97}, {"text": text})
    assert (disk.temperature, disk.power_on_hours, disk.unreadable_sectors, disk.life_left_percent) == (35, 1234, 2, 97)


def test_a_disk_without_smart_has_no_readings():
    disk = parse_disk("pve1", {**DISK, "health": "UNKNOWN"}, {})
    assert disk.temperature is None and disk.health == "UNKNOWN"


def pool(children, errors="No known data errors"):
    detail = {"errors": errors, "children": [{"name": "tank", "children": children}]}
    return parse_pool("pve1", {"name": "tank", "health": "ONLINE", "alloc": 1, "size": 2}, detail)


def test_disks_next_to_each_other_have_no_redundancy():
    assert not pool([{"name": "/dev/sda"}, {"name": "/dev/sdb"}]).has_redundancy


def test_a_mirror_has_redundancy_and_a_cache_disk_does_not_count():
    assert pool([{"name": "mirror-0"}, {"name": "cache"}]).has_redundancy


def test_data_errors_are_counted():
    assert pool([{"name": "mirror-0"}], "143 data errors, use '-v' for a list").data_errors == 143


class Client:
    """Answers the backup questions and one disk; everything else is refused."""

    async def backup_jobs(self):
        return [{"id": "nightly", "schedule": "02:30", "storage": "nas", "enabled": 0}]

    async def guests_without_backup(self):
        return [{"vmid": 102, "name": "updater"}]

    async def disks(self, node):
        return [DISK]

    def __getattr__(self, name):
        async def refused(*_):
            raise PermissionError(name)

        return refused


def test_one_refused_question_does_not_hide_the_rest():
    resources = [{"type": "node", "node": "pve1", "status": "online"}]
    hardware = asyncio.run(HardwareReader(Client()).read(resources))
    assert [disk.device for disk in hardware.disks] == ["/dev/sdb"]
    assert not hardware.backup_jobs[0].is_enabled
    assert hardware.without_backup == ["updater"]
    assert hardware.nodes[0].cpu_model == "onbekend"


def test_the_first_call_does_not_wait_and_a_later_one_has_the_answer():
    reader = HardwareReader(Client())

    async def run():
        first = reader.latest([])
        await asyncio.sleep(0.05)
        return first, reader.latest([])

    first, later = asyncio.run(run())
    assert first is None and later is not None
