"""The commands that set the keyboard of a new VM. Part of the script, after the packages: a desktop that is
installed later would otherwise bring its own US layout. Pure."""

from actions.rules.planning import Refusal

APT_SYSTEMS = ("debian", "ubuntu", "devuan")
SYSTEMD_SYSTEMS = ("fedora", "rocky", "alma", "centos", "arch")
UPDATE = "apt-get -o DPkg::Lock::Timeout=300 update"
APT = """export DEBIAN_FRONTEND=noninteractive
echo 'keyboard-configuration keyboard-configuration/layoutcode string {layout}' | debconf-set-selections
apt-get -o DPkg::Lock::Timeout=300 install -y keyboard-configuration console-setup
sed -i 's/^XKBLAYOUT=.*/XKBLAYOUT="{layout}"/; s/^XKBVARIANT=.*/XKBVARIANT=""/' /etc/default/keyboard
setupcon -k --force || true"""


def keyboard_script(source: str, layout: str, updated: bool) -> str:
    """`updated`: the package lists were already read earlier in the script."""
    if not layout:
        return ""
    system = source.lower()
    if any(name in system for name in APT_SYSTEMS):
        commands = APT.format(layout=layout)
        return commands if updated else f"{UPDATE}\n{commands}"
    if any(name in system for name in SYSTEMD_SYSTEMS):
        return f"localectl set-x11-keymap {layout}"
    raise Refusal("Bij dit systeem kan de monitor het toetsenbord niet instellen. Kies 'zoals het beeld'.")
