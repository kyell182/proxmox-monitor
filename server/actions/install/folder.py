"""One installer, described by a folder: `installer.toml` plus the files the installer fetches. How to write one is
in docs/installers.md."""

import re
import tomllib
from dataclasses import replace
from pathlib import Path

from actions.install.boot_keys import keys_for
from actions.install.family import Answered, Family, StaticNetwork
from actions.install.template import fill, values_for

SETTINGS = "installer.toml"
BLOCKS = ("network_static", "network_dhcp", "key")
# Stands for every value there is, to find mistakes when the folder is read instead of during an installation.
TRIAL = Answered("proef", "proef", "$6$zout$hash", "be", "Europe/Brussels", "ssh-ed25519 AAAA proef",
                 StaticNetwork("192.168.0.50/24", "192.168.0.1", "192.168.0.1"))
TRIAL_URL = "http://192.168.0.2:8099/0123456789abcdef/"


def _read(path: Path) -> str:
    # utf-8-sig and universal newlines: an editor on Windows may add a mark and carriage returns.
    return path.read_text(encoding="utf-8-sig")


def _words(settings: dict, name: str) -> list[str]:
    words = settings.get(name, [])
    if not isinstance(words, list) or not all(isinstance(word, str) for word in words):
        raise ValueError(f"`{name}` moet een lijst met teksten zijn.")
    return words


def _matcher(settings: dict):
    contains = [word.lower() for word in _words(settings, "contains")]
    one_of = [word.lower() for word in _words(settings, "one_of")]
    pattern = re.compile(settings["pattern"]) if settings.get("pattern") else None
    if not contains and not pattern:
        raise ValueError("Zonder `contains` of `pattern` zou elke ISO passen.")

    def matches(iso: str) -> bool:
        return (all(word in iso for word in contains) and (not one_of or any(word in iso for word in one_of))
                and (not pattern or bool(pattern.search(iso))))

    return matches


def _family(folder: Path) -> Family:
    settings = tomllib.loads(_read(folder / SETTINGS))
    blocks = {name: str(text) for name, text in settings.get("blocks", {}).items()}
    if unknown := set(blocks) - set(BLOCKS):
        raise ValueError(f"Onbekend blok: {', '.join(sorted(unknown))}. Mogelijk: {', '.join(BLOCKS)}.")
    files = {path.name: _read(path) for path in sorted(folder.iterdir()) if path.is_file() and path.name != SETTINGS}
    boot, answers = _words(settings, "boot"), str(settings.get("answers", ""))
    if not boot:
        raise ValueError("`boot` ontbreekt: wat in het opstartmenu getypt wordt.")
    if answers not in files:
        raise ValueError(f"`answers` noemt '{answers}', en dat bestand staat niet in de map.")

    def answer_files(answered: Answered) -> dict[str, str]:
        values = values_for(answered, blocks)
        return {name: fill(text, values) for name, text in files.items()}

    def boot_lines(source: str, answered: Answered) -> list[str]:
        return [fill(line, values_for(answered, blocks) | {"url": source}) for line in boot]

    return Family(str(settings["label"]), _matcher(settings), boot_lines, answer_files, answers,
                  first_start=str(settings.get("first_start", "")), warning=str(settings.get("warning", "")),
                  processor=str(settings.get("processor", "")))


def read_installer(folder: Path) -> Family:
    """Tried with and without a fixed address and a key, and whether its boot lines can be typed."""
    family = _family(folder)
    for answered in (TRIAL, replace(TRIAL, network=None, public_key="")):
        family.answer_files(answered)
        for line in family.boot_lines(TRIAL_URL, answered):
            keys_for(line)
    return family
