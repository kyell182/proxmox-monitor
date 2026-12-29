"""Fedora Server, Rocky Linux and AlmaLinux, with a kickstart file. Pure. One command per line, so a value with a
line break is refused."""

import re
from ipaddress import IPv4Interface

from actions.install.family import Answered, Family

ANSWERS = "ks.cfg"
DISK = "sda"
KERNEL = "/images/pxeboot/vmlinuz"
INITRD = "/images/pxeboot/initrd.img"
# From version 10 the system needs a newer processor than Proxmox gives a VM by default.
NEW_PROCESSOR = "x86-64-v3"
# Fedora no longer has the environment `minimal-environment`; the group `core` is the small system there.
FEDORA_SYSTEM, ENTERPRISE_SYSTEM = "@core", "@^minimal-environment"
INTERNET = "De guest agent komt van het internet: de VM moet de pakketbronnen kunnen bereiken."
NEEDS_NEW_PROCESSOR = ("Versie 10 vraagt een processor van het niveau x86-64-v3; op een oudere server start de VM niet. "
                       + INTERNET)


def _version(iso: str) -> int:
    """8, 9, 10, ...; 0 for another system or for an image without the packages on it."""
    found = re.search(r"(?:rocky|almalinux)-(\d+)", iso)
    return int(found[1]) if found and ("minimal" in iso or "dvd" in iso) else 0


def _is_fedora(iso: str) -> bool:
    return "fedora" in iso and "server" in iso and ("netinst" in iso or "dvd" in iso)


def _menu_lines(source: str, answered: Answered) -> list[str]:
    """The older boot menu: Escape gives the prompt `boot:`, where the entry `linux` starts the installer."""
    return ["\x1b", f"linux inst.ks={source}{ANSWERS}\n"]


def _grub_lines(source: str, answered: Answered) -> list[str]:
    start = f"linux {KERNEL} inst.stage2=cdrom inst.ks={source}{ANSWERS}\n"
    return ["c", start, f"initrd {INITRD}\n", "boot\n"]


def _one_line(value: str) -> str:
    if "\n" in value or "\r" in value:
        raise ValueError("A value for the installer cannot have a line break.")
    return value


def _network(answered: Answered) -> str:
    start = f"network --activate --device=link --hostname={_one_line(answered.hostname)}"
    if not answered.network:
        return f"{start} --bootproto=dhcp"
    card = IPv4Interface(answered.network.address)
    return (f"{start} --bootproto=static --ip={card.ip} --netmask={card.netmask} "
            f"--gateway={answered.network.gateway} --nameserver={answered.network.dns}")


def _commands(answered: Answered) -> list[str]:
    return ["text", "lang en_US.UTF-8", f"keyboard --xlayouts={_one_line(answered.keyboard or 'us')}",
            f"timezone {_one_line(answered.time_zone or 'Etc/UTC')} --utc", _network(answered),
            # Without a root password the first user gets sudo through the group wheel.
            "rootpw --lock",
            f"user --name={_one_line(answered.username)} --password={_one_line(answered.password_hash)} --iscrypted --groups=wheel",
            "zerombr", f"ignoredisk --only-use={DISK}", "clearpart --all --initlabel", "autopart --type=lvm", "reboot"]


def _after(answered: Answered) -> list[str]:
    """In the installed system. The guest agent tells the monitor the address once that system runs; a minimal ISO
    does not carry it."""
    lines = ["dnf install -y qemu-guest-agent", "systemctl enable qemu-guest-agent sshd"]
    if answered.public_key:
        key = _one_line(answered.public_key)
        lines += ["mkdir -p -m 700 /root/.ssh", f"echo '{key}' >> /root/.ssh/authorized_keys",
                  "chmod 600 /root/.ssh/authorized_keys", "restorecon -R /root/.ssh"]
    return lines


def _kickstart(answered: Answered, system: str, source: list[str]) -> dict[str, str]:
    lines = [*source, *_commands(answered), "%packages", system, "openssh-server", "%end",
             "%post", *_after(answered), "%end"]
    return {ANSWERS: "\n".join(lines) + "\n"}


def _from_the_disc(answered: Answered) -> dict[str, str]:
    return _kickstart(answered, ENTERPRISE_SYSTEM, ["cdrom"])


def _from_the_default(answered: Answered) -> dict[str, str]:
    """A DVD of Fedora has the packages itself, a netinst ISO fetches them from a mirror it knows."""
    return _kickstart(answered, FEDORA_SYSTEM, [])


FEDORA = Family("Fedora", _is_fedora, _grub_lines, _from_the_default, ANSWERS, warning=INTERNET)
ENTERPRISE = Family("Rocky/AlmaLinux", lambda iso: 0 < _version(iso) < 10, _menu_lines, _from_the_disc, ANSWERS,
                    warning=INTERNET)
ENTERPRISE_10 = Family("Rocky/AlmaLinux 10", lambda iso: _version(iso) >= 10, _grub_lines, _from_the_disc, ANSWERS,
                       warning=NEEDS_NEW_PROCESSOR, processor=NEW_PROCESSOR)
