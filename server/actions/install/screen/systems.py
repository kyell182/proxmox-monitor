"""What the AI is told per system: a small file each. Those in `installers/screen` of the person go first, then
the ones that come with the monitor; `algemeen` is for every ISO none of them fits."""

import logging
import tomllib
from dataclasses import dataclass
from functools import cache
from pathlib import Path

BUILT_IN = Path(__file__).parent / "systems"
# Beside `server`; in Docker it is mounted there.
OWN = Path(__file__).parents[4] / "installers" / "screen"
GENERAL = "algemeen"

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class System:
    label: str
    # Words that are all in the file name of the ISO; none means: every ISO.
    match: tuple[str, ...]
    instructions: str
    # Nothing to choose: this system only comes with a desktop.
    always_desktop: bool = False
    # The installer has a choice for an SSH server, so no script is needed for one.
    offers_ssh: bool = False

    def fits(self, iso: str) -> bool:
        name = iso.rsplit("/", 1)[-1].lower()
        return all(word in name for word in self.match)


def systems_in(folder: Path) -> list[System]:
    """A file whose name starts with `_` is skipped: an example, or one that is not ready."""
    found = []
    for one in sorted(folder.glob("*.toml")) if folder.is_dir() else []:
        if one.name.startswith("_"):
            continue
        try:
            data = tomllib.loads(one.read_text(encoding="utf-8"))
            words = tuple(str(word).lower() for word in data.get("match", []))
            found.append(System(str(data["label"]), words, str(data["instructions"]).strip(),
                                data.get("always_desktop") is True,
                                data.get("offers_ssh") is True))
        except (OSError, ValueError, KeyError) as error:  # One wrong file must not stop the others.
            log.warning("Schermopdracht '%s' wordt overgeslagen: %s", one.name, error)
    # The most precise first, so that the general one comes last.
    return sorted(found, key=lambda system: -len(system.match))


@cache
def systems() -> tuple[System, ...]:
    """Read once; a change in a folder asks for a restart."""
    return (*systems_in(OWN), *systems_in(BUILT_IN))


def system_of(iso: str) -> System:
    return next(system for system in systems() if system.fits(iso))
