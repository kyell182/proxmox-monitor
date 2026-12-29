import pytest

from actions.bases.new_machine_plan import check_choices
from actions.kinds.creating.iso_vm import IsoVmAction
from actions.rules.planning import Refusal
from shared.action_limits import ActionLimits


def iso_vm(**changes) -> IsoVmAction:
    return IsoVmAction(node="pve1", iso="local:iso/debian.iso", storage="local-lvm", bridge="vmbr0", memory_mb=2048,
                       cores=2, disk_gb=20, **changes)


def test_the_minimum_goes_to_proxmox_and_onto_the_card():
    action = iso_vm(minimum_memory_mb=1024)

    assert action.vm_settings(100, "web", "ai")["balloon"] == 1024
    assert action.size_rows()[0] == ("Geheugen per machine", "2048 MB, minimaal 1024 MB (ballooning)")


def test_without_a_minimum_the_vm_keeps_its_memory():
    assert "balloon" not in iso_vm().vm_settings(100, "web", "ai")


def test_a_minimum_above_the_memory_is_refused():
    class Writer:
        vlans: list = []
        limits = ActionLimits()

    class Wish:
        memory_mb, cores, disk_gb, vlan, minimum_memory_mb = 1024, 1, 10, None, 2048

    with pytest.raises(Refusal, match="meer dan het geheugen"):
        check_choices(Writer(), Wish())
