import asyncio

import pytest

from actions.form.keyboard import keyboard_script
from actions.form.order import Order
from actions.form.proposing import _described, propose_order
from actions.rules.planning import Refusal
from tests.actions.test_actions import service_with
from tests.actions.test_vms import SETTINGS, Images


def test_the_layout_is_set_after_the_packages_and_before_the_own_script(tmp_path):
    service = service_with(Images(), tmp_path, settings=SETTINGS)
    order = Order(kind="vm", source="debian", name="les", keyboard="be", packages=["xfce4"], script="systemctl start lightdm")
    script = service.get(_propose(service, order)).script

    assert script.index("install -y xfce4") < script.index('XKBLAYOUT="be"') < script.index("systemctl start lightdm")
    assert script.count("apt-get -o DPkg::Lock::Timeout=300 update") == 1


def test_without_a_choice_nothing_is_added_and_unknown_systems_are_refused():
    assert keyboard_script("debian-13.qcow2", "", updated=False) == ""
    with pytest.raises(Refusal):
        keyboard_script("alpine-3.20.qcow2", "be", updated=False)


def _propose(service, order):
    return asyncio.run(propose_order(service, order))


def test_the_reviewer_is_told_what_an_automatic_install_always_brings():
    order = Order(kind="iso", source="ubuntu", name="les", auto=True, keyboard="be")

    assert "OpenSSH-server" in _described(order)


def test_the_reviewer_is_told_everything_that_was_filled_in():
    order = Order(kind="vm", source="debian", name="les", memory_mb=2048, cores=2, disk_gb=10, keyboard="be")

    told = _described(order)

    for part in ("geheugen 2048 MB", "processors 2", "schijf 10 GB", "geen VLAN", "starten", "toetsenbord be"):
        assert part in told
