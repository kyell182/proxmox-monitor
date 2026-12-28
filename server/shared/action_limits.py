"""How much one proposal of an AI may ask for."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ActionLimits:
    """The defaults suit a small server; an administrator raises them for bigger hardware."""

    machines: int = 20
    memory_gb: int = 8
    cores: int = 4
    disk_gb: int = 64
    # How many new machines are made side by side. One suits a server with hard disks.
    parallel: int = 1


# Nothing can be set above this, so that a typing mistake cannot ask for a thousand machines.
HIGHEST = ActionLimits(machines=200, memory_gb=1024, cores=128, disk_gb=4096, parallel=20)
