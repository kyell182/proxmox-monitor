"""Problems that only exist because of a tag, and how a tag weighs other problems."""

from dataclasses import replace
from datetime import date

from attention.finding import Finding
from attention.tags import IMPORTANT, INTERNET, expiry_date, is_muted
from sites.model import Guest, Site


def _expired(guest: Guest, today: date) -> list[Finding]:
    until = expiry_date(guest.tags)
    if until is None or today <= until:
        return []
    return [_about(guest, "guest_expired", until.strftime("%d-%m-%Y"))]


def _stale(guest: Guest, site: Site) -> list[Finding]:
    if site.hardware is None or guest.id not in site.hardware.stale_backups:
        return []
    return [_about(guest, "backup_old")]


def _about(guest: Guest, reason: str, detail: str = "") -> Finding:
    return Finding(reason, "warning", guest.id, guest.name, detail, tuple(tag.lower() for tag in guest.tags))


def tag_findings(site: Site, now: float) -> list[Finding]:
    today = date.fromtimestamp(now)
    guests = [guest for guest in site.guests if not is_muted(guest)]
    return [finding for guest in guests for finding in (*_expired(guest, today), *_stale(guest, site))]


def weighed(finding: Finding) -> Finding:
    """An important machine makes every problem an error; one on the internet does so for a missing back-up."""
    is_serious = IMPORTANT in finding.tags or (finding.reason == "guest_not_backed_up" and INTERNET in finding.tags)
    return replace(finding, severity="error") if is_serious else finding
