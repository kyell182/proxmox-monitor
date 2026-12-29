"""The installers the monitor can let run by themselves."""

from actions.install.debian import DEBIAN
from actions.install.family import Family
from actions.install.redhat import ENTERPRISE, ENTERPRISE_10, FEDORA
from actions.install.ubuntu import UBUNTU

FAMILIES = (UBUNTU, DEBIAN, FEDORA, ENTERPRISE, ENTERPRISE_10)


def family_of(iso: str) -> Family | None:
    """By the file name of the ISO, with or without the storage before it."""
    name = iso.rsplit("/", 1)[-1].lower()
    return next((family for family in FAMILIES if family.matches(name)), None)
