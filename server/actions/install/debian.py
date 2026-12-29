"""Debian from its netinst ISO, with a preseed file. Pure. One answer per line, so a value with a line break
is refused."""

from actions.install.family import Answered, Family, StaticNetwork, root_key_commands

ANSWERS = "preseed.cfg"
DISK = "/dev/sda"
MIRROR = "deb.debian.org"
WARNING = "Debian haalt de pakketten van het internet: de VM moet deb.debian.org kunnen bereiken."


def _matches(iso: str) -> bool:
    return "debian" in iso and "netinst" in iso


def _boot_lines(source: str, answered: Answered) -> list[str]:
    """Escape leaves the menu for the prompt `boot:`. `auto` holds the questions until the answers are read; the
    name is asked before that, so it goes on this line."""
    name = answered.hostname
    return ["\x1b", f"auto url={source}{ANSWERS} netcfg/hostname={name} hostname={name} domain=localdomain\n"]


def _one_line(value: str) -> str:
    if "\n" in value or "\r" in value:
        raise ValueError("A value for the installer cannot have a line break.")
    return value


def _account(answered: Answered) -> list[tuple[str, str, str]]:
    name = _one_line(answered.username)
    # Without a root password the first user gets sudo.
    return [("passwd/root-login", "boolean", "false"), ("passwd/user-fullname", "string", name),
            ("passwd/username", "string", name),
            ("passwd/user-password-crypted", "password", _one_line(answered.password_hash))]


def _whole_disk() -> list[tuple[str, str, str]]:
    yes = ["partman-lvm/device_remove_lvm", "partman-md/device_remove_md", "partman-lvm/confirm",
           "partman-lvm/confirm_nooverwrite", "partman-partitioning/confirm_write_new_label", "partman/confirm",
           "partman/confirm_nooverwrite"]
    return [("partman-auto/disk", "string", DISK), ("partman-auto/method", "string", "lvm"),
            ("partman-auto-lvm/guided_size", "string", "max"), ("partman-auto/choose_recipe", "select", "atomic"),
            ("partman/choose_partition", "select", "finish"), ("grub-installer/only_debian", "boolean", "true"),
            ("grub-installer/bootdev", "string", DISK), *[(question, "boolean", "true") for question in yes]]


def _system(answered: Answered) -> list[tuple[str, str, str]]:
    return [("debian-installer/locale", "string", "en_US.UTF-8"),
            ("keyboard-configuration/xkb-keymap", "select", _one_line(answered.keyboard or "us")),
            ("netcfg/choose_interface", "select", "auto"), ("mirror/country", "string", "manual"),
            ("mirror/http/hostname", "string", MIRROR), ("mirror/http/directory", "string", "/debian"),
            ("mirror/http/proxy", "string", ""), ("clock-setup/utc", "boolean", "true"),
            ("time/zone", "string", _one_line(answered.time_zone or "Etc/UTC")),
            ("apt-setup/cdrom/set-first", "boolean", "false"),
            # The guest agent tells the monitor the address once the installed system runs.
            ("pkgsel/include", "string", "qemu-guest-agent"), ("pkgsel/upgrade", "select", "safe-upgrade"),
            ("finish-install/reboot_in_progress", "note", "")]


def _network_commands(network: StaticNetwork) -> list[str]:
    """The preseed file is read after the network was set up, so the fixed address is written afterwards. The
    installer copies its own settings over those of the new system at the end, so both get it."""
    settings = ("source /etc/network/interfaces.d/*\\n\\nauto lo\\niface lo inet loopback\\n\\nauto %s\\n"
                f"iface %s inet static\\n    address {network.address}\\n    gateway {network.gateway}\\n")
    return ["card=$(ip route show default | sed -n 's/.* dev \\([^ ]*\\).*/\\1/p' | head -n 1)",
            f"printf '{settings}' \"$card\" \"$card\" > /etc/network/interfaces",
            "cp /etc/network/interfaces /target/etc/network/interfaces",
            f"echo 'nameserver {network.dns}' > /etc/resolv.conf", "cp /etc/resolv.conf /target/etc/resolv.conf"]


def _answer_files(answered: Answered) -> dict[str, str]:
    questions = [*_system(answered), *_account(answered), *_whole_disk()]
    lines = [f"d-i {question} {kind} {value}" for question, kind, value in questions]
    lines += ["tasksel tasksel/first multiselect standard, ssh-server",
              "popularity-contest popularity-contest/participate boolean false"]
    commands = root_key_commands(_one_line(answered.public_key)) if answered.public_key else []
    commands += _network_commands(answered.network) if answered.network else []
    if commands:
        commands = "; ".join(commands)
        lines.append(f"d-i preseed/late_command string {commands}")
    return {ANSWERS: "\n".join(lines) + "\n"}


DEBIAN = Family("Debian", _matches, _boot_lines, _answer_files, ANSWERS, warning=WARNING)
