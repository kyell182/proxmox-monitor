"""Choosing a file on a storage of Proxmox, such as an ISO, a template or an image. Pure."""


def short_name(volume: str) -> str:
    """`local:iso/debian.iso` to `debian.iso`."""
    return volume.rsplit("/", 1)[-1]


def known_names(found: dict[str, str]) -> str:
    return ", ".join(sorted(map(short_name, found))) or "geen"


def newest_match(found: dict[str, str], wanted: str) -> tuple[str, str] | None:
    """The newest volume whose name holds what is wanted, with the node that has it. `found`: volume -> node."""
    matches = sorted(volume for volume in found if wanted.strip().lower() in short_name(volume).lower())
    return (matches[-1], found[matches[-1]]) if matches else None
