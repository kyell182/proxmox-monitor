import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / "host" / "flow_collector.py"

if not SCRIPT.is_file():
    pytest.skip("the host script is not part of this image", allow_module_level=True)

spec = importlib.util.spec_from_file_location("flow_collector", SCRIPT)
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)

GUESTS = {"aa:00:00:00:00:01": "lxc/101", "aa:00:00:00:00:03": "lxc/103"}
ONE, THREE, ROUTER = "aa:00:00:00:00:01", "aa:00:00:00:00:03", "bb:00:00:00:00:09"


def test_guest_cards_are_read_without_the_snapshots(tmp_path):
    (tmp_path / "101.conf").write_text("net0: name=eth0,hwaddr=AA:00:00:00:00:01,bridge=vmbr0\n\n[old]\nnet0: hwaddr=AA:00:00:00:00:99\n")
    (tmp_path / "200.conf").write_text("net0: virtio=AA:00:00:00:00:02,bridge=vmbr0\n")
    found = collector.guest_macs({"lxc": str(tmp_path / "101.conf"), "qemu": str(tmp_path / "200.conf")})
    assert found == {"aa:00:00:00:00:01": "lxc/101", "aa:00:00:00:00:02": "qemu/200"}


def test_counters_are_read_from_the_nft_listing():
    listing = {"nftables": [{"metainfo": {}}, {"set": {"elem": [{"elem": {"val": {"concat": [ONE.upper(), THREE]}, "counter": {"bytes": 500}}}]}}]}
    assert collector.parse_counters(listing) == {(ONE, THREE): 500}


def test_only_new_traffic_between_two_guests_is_reported():
    previous = {(ONE, THREE): 1000}
    current = {(ONE, THREE): 3500, (ONE, ROUTER): 9000, (THREE, ONE): 0, (ROUTER, ONE): 50}
    flows = collector.flows_between_guests(previous, current, GUESTS, 10)
    assert flows == [{"source": "lxc/101", "target": "lxc/103", "bitsPerSecond": 2000.0}]


def test_a_counter_that_started_again_counts_from_zero():
    flows = collector.flows_between_guests({(ONE, THREE): 900}, {(ONE, THREE): 100}, GUESTS, 10)
    assert flows[0]["bitsPerSecond"] == 80.0


def test_the_token_is_not_sent_over_plain_http():
    with pytest.raises(SystemExit):
        collector.check_url("http://monitor.example.org")
    assert collector.check_url("http://localhost:8000/") == "http://localhost:8000"
