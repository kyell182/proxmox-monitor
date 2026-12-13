"""Everything that needs a look. The page, the screens and the e-mails all use this."""

import time

from attention.backup_rules import backup_findings
from attention.finding import Finding
from attention.hardware_rules import hardware_findings
from attention.model import AttentionItem, Reason, Severity
from attention.tag_rules import tag_findings, weighed
from attention.tags import is_muted
from attention.texts import words_for
from attention.thresholds import Thresholds
from sites.model import Guest, Site, Storage


def _about(guest: Guest, reason: Reason, severity: Severity, detail: str = "") -> Finding:
    tags = tuple(tag.lower() for tag in guest.tags)
    return Finding(reason, severity, guest.id, guest.name, detail, tags)


def _guest_findings(guest: Guest, thresholds: Thresholds) -> list[Finding]:
    if is_muted(guest):
        return []
    if guest.status == "stopped":
        return [_about(guest, "always_on_stopped", "error")] if guest.always_on else []
    # A guest's own disk is not checked: Proxmox reports 0 for VMs without guest agent. Storage is checked instead.
    if guest.memory * 100 < thresholds.memory_percent:
        return []
    return [_about(guest, "memory_high", "warning", f"{round(guest.memory * 100)}%")]


def _storage_findings(storage: Storage, thresholds: Thresholds) -> list[Finding]:
    fraction = storage.used_bytes / storage.total_bytes if storage.total_bytes else 0
    if fraction * 100 < thresholds.storage_percent:
        return []
    return [Finding("storage_high", "warning", storage.id, storage.name, f"{round(fraction * 100)}%")]


def _findings(site: Site, thresholds: Thresholds, now: float) -> list[Finding]:
    # Figures of a silent site are old, so only the silence itself is worth reporting.
    if not site.agent_online:
        return [Finding("agent_offline", "error")]
    return [
        *(Finding("node_offline", "error", node.name, node.name) for node in site.nodes if not node.is_online),
        *(finding for storage in site.storage for finding in _storage_findings(storage, thresholds)),
        *(finding for guest in site.guests for finding in _guest_findings(guest, thresholds)),
        *(hardware_findings(site.hardware, now) if site.hardware else []),
        *backup_findings(site),
        *tag_findings(site, now),
    ]


def _item(site: Site, finding: Finding) -> AttentionItem:
    title, advice = words_for(finding)
    return AttentionItem(
        site_id=site.id, site_name=site.name, subject_id=finding.subject_id,
        reason=finding.reason, severity=finding.severity, title=title, advice=advice, tags=list(finding.tags),
    )


def find_attention(site: Site, thresholds: Thresholds, now: float | None = None) -> list[AttentionItem]:
    """The problems of one site, errors first."""
    moment = time.time() if now is None else now
    items = [_item(site, weighed(finding)) for finding in _findings(site, thresholds, moment)]
    return sorted(items, key=lambda item: item.severity != "error")


def find_stopped(site: Site) -> list[AttentionItem]:
    """Every guest that is off and may be so; only rules that ask for it use this."""
    if not site.agent_online:
        return []
    off = (guest for guest in site.guests if guest.status == "stopped" and not guest.always_on and not is_muted(guest))
    return [_item(site, _about(guest, "guest_stopped", "warning")) for guest in off]


def with_attention(site: Site, thresholds: Thresholds) -> Site:
    return site.model_copy(update={"attention": find_attention(site, thresholds)})
