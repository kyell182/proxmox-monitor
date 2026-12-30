"""The shared part of proposals about more than one existing machine, carried out one by one."""
from actions.bases.plain import PlainAction
from actions.cluster.machines import Machine
from actions.cluster.proxmox_writer import ProxmoxWriter


def _machine_in(entry) -> Machine:
    return entry if isinstance(entry, Machine) else entry.machine


class SeveralMachinesAction(PlainAction):
    """Something about several existing machines. A subclass declares `machines`: machines, or entries holding one."""

    def entry(self, vmid: int):
        return next(entry for entry in self.machines if _machine_in(entry).vmid == vmid)

    async def target(self, writer: ProxmoxWriter, position: int) -> int:
        """By place and not by name: two machines can be called the same."""
        return _machine_in(self.machines[position]).vmid
