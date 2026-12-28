"""The commands that install the typed packages, for the system the machine is made from. Pure."""

import re

from actions.form.order import PACKAGE_PATTERN
from actions.rules.planning import Refusal

# A new VM is still busy with its first start, so apt waits for the lock.
APT = ("export DEBIAN_FRONTEND=noninteractive\napt-get -o DPkg::Lock::Timeout=300 update\n"
       "apt-get -o DPkg::Lock::Timeout=300 install -y {}")
DNF = "dnf install -y {}"
COMMANDS = {"debian": APT, "ubuntu": APT, "devuan": APT, "alpine": "apk add {}", "fedora": DNF, "rocky": DNF,
            "alma": DNF, "centos": DNF, "arch": "pacman -Sy --noconfirm {}"}


def install_script(source: str, packages: list[str]) -> str:
    if not packages:
        return ""
    wrong = [name for name in packages if not re.fullmatch(PACKAGE_PATTERN, name)]
    if wrong:
        raise Refusal(f"Geen geldige pakketnaam: {', '.join(wrong)}.")
    command = next((command for system, command in COMMANDS.items() if system in source.lower()), None)
    if command is None:
        raise Refusal("Bij dit systeem weet de monitor niet hoe pakketten geïnstalleerd worden. Gebruik een eigen script.")
    return command.format(" ".join(packages))
