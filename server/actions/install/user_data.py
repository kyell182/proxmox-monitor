"""The answers for the installer of Ubuntu Server (autoinstall). Pure. Written as JSON, which is also YAML,
so that no name can break out of its place."""

import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Answered:
    hostname: str
    username: str
    password_hash: str
    keyboard: str
    time_zone: str
    # Lets the monitor in as root afterwards, to run a script. Empty: no script.
    public_key: str = ""


def _root_key(public_key: str) -> list[str]:
    folder = "/target/root/.ssh"
    return [f"mkdir -p -m 700 {folder}", f"echo '{public_key}' >> {folder}/authorized_keys",
            f"chmod 600 {folder}/authorized_keys"]


def answer_files(answered: Answered) -> dict[str, str]:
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
    if answered.public_key:
        autoinstall["late-commands"] = _root_key(answered.public_key)
    return {"user-data": "#cloud-config\n" + json.dumps({"autoinstall": autoinstall}, indent=2) + "\n",
            "meta-data": f"instance-id: {answered.hostname}\n", "vendor-data": ""}
