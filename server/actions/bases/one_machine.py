"""The shared part of every proposal about one existing machine."""
from actions.bases.plain import PlainAction
from actions.cluster.machines import Machine
from actions.cluster.proxmox_writer import ProxmoxWriter


class OneMachineAction(PlainAction):
    """Something about one existing machine."""

    machine: Machine

    async def target(self, writer: ProxmoxWriter, position: int) -> int:
        return self.machine.vmid
