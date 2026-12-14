from actions.bases.plain import PlainAction
from actions.machines import Machine
from actions.proxmox_writer import ProxmoxWriter


class OneMachineAction(PlainAction):
    """Something about one existing machine."""

    machine: Machine

    async def target(self, writer: ProxmoxWriter, name: str) -> int:
        return self.machine.vmid
