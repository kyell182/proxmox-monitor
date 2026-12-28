import asyncio

from actions.form.order import Order
from actions.form.proposing import propose_order
from actions.proposal.answers import Answers
from tests.actions.test_actions import service_with
from tests.actions.test_vms import SETTINGS, Images, approve

ISO = "local:iso/debian-13-netinst.iso"
ORDER = Order(kind="iso", source="debian-13-netinst.iso", name="les", count=2, disk_gb=20)


class Isos(Images):
    def __call__(self, request):
        if request.url.params.get("content") == "iso":
            return self.answered([{"volid": ISO, "format": "iso"}])
        return super().__call__(request)


def test_empty_vms_get_the_iso_and_a_link_to_their_console(tmp_path):
    proxmox = Isos()
    service = service_with(proxmox, tmp_path, settings=SETTINGS)
    proposal = service.get(asyncio.run(propose_order(service, ORDER.model_copy(update={"count": 1}))))

    done = approve(service, proposal.id, Answers())

    made = next(data for method, path, data in proxmox.changes if path == "/nodes/pve1/qemu")
    assert made["ide2"] == f"{ISO},media=cdrom" and made["scsi0"].endswith(":20") and made["boot"] == "order=scsi0;ide2"
    assert done.state == "done" and "console=kvm" in done.results[0].console
    assert done.steps == ["VM aanmaken", "Starten"]


def test_no_password_is_asked_for_a_machine_a_person_installs(tmp_path):
    service = service_with(Isos(), tmp_path, settings=SETTINGS)
    proposal = service.get(asyncio.run(propose_order(service, ORDER)))

    assert proposal.names == ["les-01", "les-02"]
    assert not proposal.needs_password and not proposal.script
