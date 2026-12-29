"""What the monitor has to know of one kind of installer to let it run by itself. Each family of ISO's has
its own; a new one is a new file plus a line in families.py."""

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class StaticNetwork:
    # With the size of the network, such as 192.168.0.50/24.
    address: str
    gateway: str
    dns: str


@dataclass(frozen=True)
class Answered:
    hostname: str
    username: str
    password_hash: str
    keyboard: str
    time_zone: str
    # Lets the monitor in as root afterwards, to run a script. Empty: no script.
    public_key: str = ""
    # The installation itself asks DHCP; this is for the installed system. None: that asks DHCP too.
    network: StaticNetwork | None = None


@dataclass(frozen=True)
class Family:
    label: str
    # Whether an ISO with this file name has this installer.
    matches: Callable[[str], bool]
    # What is typed in the boot menu; gets the address of the answers and the answers themselves.
    boot_lines: Callable[[str, Answered], list[str]]
    answer_files: Callable[[Answered], dict[str, str]]
    # The file the installer cannot do without; once it was read, it has its answers.
    answers_file: str
    # Put before a script that runs after the installation.
    first_start: str = ""
    # Shown on the card.
    warning: str = ""
    # The processor type of the VM; empty: the usual one.
    processor: str = ""


def root_key_commands(public_key: str) -> list[str]:
    """Puts the key of the monitor in the installed system, mounted on /target."""
    folder = "/target/root/.ssh"
    return [f"mkdir -p -m 700 {folder}", f"echo '{public_key}' >> {folder}/authorized_keys",
            f"chmod 600 {folder}/authorized_keys"]
