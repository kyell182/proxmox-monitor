"""What every VM made from scratch has, whatever is put on its disk."""

from actions.bases.new_machine import NewMachineAction
from actions.cluster.made_machines import mac_in
from actions.proposal.backend import Backend
from actions.rules.tags import tag_settings

DISK = "scsi0"


class NewVmAction(NewMachineAction):
    def vm_settings(self, vmid: int, name: str, pool: str) -> dict:
        return {"vmid": vmid, "name": name, "pool": pool, "ostype": "l26", "cpu": "x86-64-v2-AES",
                "cores": self.cores, "memory": self.memory_mb, "net0": self.network_card("virtio"),
                "scsihw": "virtio-scsi-pci", **tag_settings(self.tags, self.vlan)}

    async def create_vm(self, backend: Backend, vmid: int, name: str, settings: dict) -> list[str]:
        warnings = await backend.writer.create_vm(self.node, settings)
        # Right away, so that a machine of which the rest fails can be cleared too.
        backend.made.add(vmid, name, mac_in(await backend.writer.config(self.node, "qemu", vmid)))
        backend.exists()
        return warnings
