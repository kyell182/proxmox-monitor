"""What an approved proposal can touch besides Proxmox itself."""

from dataclasses import dataclass

from actions.guest.known_hosts import KnownHosts
from actions.guest.script_key import ScriptKey
from actions.monitor.settings import MonitorSettings


@dataclass(frozen=True)
class Reach:
    # For scripts in containers that already exist.
    script_key: ScriptKey | None = None
    known_hosts: KnownHosts | None = None
    # The alert rules and limits of the monitor.
    monitor: MonitorSettings | None = None
