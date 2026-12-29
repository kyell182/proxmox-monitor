"""The installers the monitor can let run by themselves: those in the folder `installers` of the person, and
then the ones that come with the monitor. The first that fits an ISO is used, so an own one goes first."""

import logging
import re
from functools import cache
from pathlib import Path

from actions.install.family import Family
from actions.install.folder import SETTINGS, read_installer

BUILT_IN = Path(__file__).parent / "builtin"
# Beside `server`; in Docker it is mounted there.
OWN = Path(__file__).parents[3] / "installers"

log = logging.getLogger(__name__)


def installers_in(folder: Path) -> list[Family]:
    """A folder whose name starts with `_` or `.` is skipped: an example, or one that is not ready."""
    if not folder.is_dir():
        return []
    found = []
    for one in sorted(folder.iterdir()):
        if one.name.startswith(("_", ".")) or not (one / SETTINGS).is_file():
            continue
        try:
            found.append(read_installer(one))
        except (OSError, ValueError, KeyError, re.error) as error:  # One wrong folder must not stop the others.
            log.warning("Installer '%s' wordt overgeslagen: %s", one.name, error)
    return found


@cache
def families() -> tuple[Family, ...]:
    """Read once; a change in a folder asks for a restart."""
    return (*installers_in(OWN), *installers_in(BUILT_IN))


def family_of(iso: str) -> Family | None:
    """By the file name of the ISO, with or without the storage before it."""
    name = iso.rsplit("/", 1)[-1].lower()
    return next((family for family in families() if family.matches(name)), None)
