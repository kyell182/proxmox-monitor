"""Which guests miss a backup. They are listed per combination of tags, so a rule for one tag
does not mail the names of other guests."""

from attention.finding import Finding
from attention.tags import NO_BACKUP, has_tag, is_muted
from sites.model import Guest, Site


# So many machines without a back-up are named in one line.
NAMED = 5


def _is_excused(guests: list[Guest]) -> bool:
    """Proxmox only gives names here; a name is excused when every guest with it is."""
    return bool(guests) and all(is_muted(guest) or has_tag(guest, NO_BACKUP) for guest in guests)


def _names_per_tags(site: Site, without_backup: list[str]) -> dict[tuple[str, ...], list[str]]:
    by_name: dict[str, list[Guest]] = {}
    for guest in site.guests:
        by_name.setdefault(guest.name, []).append(guest)
    groups: dict[tuple[str, ...], list[str]] = {}
    for name in without_backup:
        guests = by_name.get(name, [])
        if not _is_excused(guests):
            tags = tuple(sorted({tag.lower() for guest in guests for tag in guest.tags}))
            groups.setdefault(tags, []).append(name)
    return groups


def _named(names: list[str]) -> str:
    """A long list is cut off: the Hardware tab has all of them."""
    if len(names) <= NAMED:
        return ", ".join(names)
    return f"{', '.join(names[:NAMED - 1])} en {len(names) - NAMED + 1} andere"


def backup_findings(site: Site) -> list[Finding]:
    if site.hardware is None:
        return []
    return [
        Finding("guest_not_backed_up", "warning", f"without-backup:{','.join(tags)}", _named(names), tags=tags)
        for tags, names in _names_per_tags(site, site.hardware.without_backup).items()
    ]
