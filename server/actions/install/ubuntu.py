"""Ubuntu Server (autoinstall). Pure. The answers are written as JSON, which is also YAML, so that no name
can break out of its place."""

import json

from actions.install.family import Answered, Family, StaticNetwork, root_key_commands


def _matches(iso: str) -> bool:
    return "ubuntu" in iso and "live-server" in iso


def _boot_lines(source: str, answered: Answered) -> list[str]:
    """First `c` for the command line of GRUB, then start the installer with where its answers are."""
    return ["c", f'linux /casper/vmlinuz autoinstall "ds=nocloud;s={source}" ---\n', "initrd /casper/initrd\n", "boot\n"]


def _network(network: StaticNetwork) -> dict:
    card = {"match": {"name": "en*"}, "addresses": [network.address],
            "routes": [{"to": "default", "via": network.gateway}], "nameservers": {"addresses": [network.dns]}}
    return {"version": 2, "ethernets": {"card": card}}


def _answer_files(answered: Answered) -> dict[str, str]:
    autoinstall = {
        "version": 1,
        "locale": "en_US.UTF-8",
        "keyboard": {"layout": answered.keyboard or "us"},
        "timezone": answered.time_zone or "Etc/UTC",
        "identity": {"hostname": answered.hostname, "username": answered.username, "password": answered.password_hash},
        "ssh": {"install-server": True, "allow-pw": True},
        # The whole disk; by default Ubuntu leaves half of it unused.
        "storage": {"layout": {"name": "lvm", "sizing-policy": "all"}},
        # Tells the monitor the address once the installed system runs.
        "packages": ["qemu-guest-agent"],
        "shutdown": "reboot",
    }
    if network := answered.network:
        autoinstall["network"] = _network(network)
    if answered.public_key:
        autoinstall["late-commands"] = root_key_commands(answered.public_key)
    return {"user-data": "#cloud-config\n" + json.dumps({"autoinstall": autoinstall}, indent=2) + "\n",
            "meta-data": f"instance-id: {answered.hostname}\n", "vendor-data": ""}


# The first start may still be busy; a package manager would fail then.
UBUNTU = Family("Ubuntu", _matches, _boot_lines, _answer_files, "user-data",
                first_start="cloud-init status --wait >/dev/null || true\n")
