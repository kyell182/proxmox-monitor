"""Decides what a rule has to mail now. Pure: it sends and stores nothing."""

from dataclasses import dataclass, replace

from alerts.model import AlertRule
from alerts.tracked import Tracked
from attention.model import AttentionItem
from sites.model import Site

# A problem that flickers must stay away this long before it counts as solved.
SOLVED_AFTER_SECONDS = 300
HARDWARE_REASONS = (
    "disk_failing", "disk_watch", "pool_degraded", "pool_errors",
    "backup_job_off", "guest_not_backed_up", "certificate_expiring",
)


@dataclass
class Plan:
    # What to remember if nothing gets sent.
    state: dict[str, Tracked]
    new: list[Tracked]
    solved: list[Tracked]


def _wanted(rule: AlertRule, site_id: str, reason: str) -> bool:
    return reason in rule.reasons and (not rule.site_ids or site_id in rule.site_ids)


def _cannot_tell(entry: Tracked, sites: dict[str, Site]) -> bool:
    """Not seeing a problem proves nothing when the site, or its hardware, was not read."""
    site = sites.get(entry.site_id)
    if site is None or (not site.agent_online and entry.reason != "agent_offline"):
        return True
    return site.hardware is None and entry.reason in HARDWARE_REASONS


def _seen(item: AttentionItem, known: dict[str, Tracked], now: float) -> Tracked:
    fresh = Tracked(item.site_id, item.site_name, item.reason, item.subject_id, item.title, item.advice, now, severity=item.severity)
    before = known.get(fresh.key)
    return replace(fresh, first_seen=before.first_seen, is_mailed=before.is_mailed) if before else fresh


def _present(rule: AlertRule, known: dict[str, Tracked], sites: list[Site], now: float) -> dict[str, Tracked]:
    items = (item for site in sites for item in site.attention if _wanted(rule, item.site_id, item.reason))
    return {entry.key: entry for entry in (_seen(item, known, now) for item in items)}


def _missing(entry: Tracked, sites: dict[str, Site], now: float) -> Tracked | None:
    """What to keep of a problem that is not there now. None forgets it."""
    if _cannot_tell(entry, sites):
        return replace(entry, gone_since=None)
    # A problem nobody heard of starts counting anew when it returns.
    if not entry.is_mailed:
        return None
    return entry if entry.gone_since is not None else replace(entry, gone_since=now)


def _is_solved(entry: Tracked, now: float) -> bool:
    return entry.gone_since is not None and now - entry.gone_since >= SOLVED_AFTER_SECONDS


def plan_rule(rule: AlertRule, known: dict[str, Tracked], sites: list[Site], now: float) -> Plan:
    by_id = {site.id: site for site in sites}
    state = _present(rule, known, sites, now)
    new = [entry for entry in state.values() if not entry.is_mailed and now - entry.first_seen >= rule.delay_minutes * 60]
    solved = []
    for key, entry in known.items():
        if key in state or not _wanted(rule, entry.site_id, entry.reason):
            continue
        kept = _missing(entry, by_id, now)
        if kept is None:
            continue
        if not _is_solved(kept, now):
            state[key] = kept
        elif rule.send_resolved:
            state[key] = kept
            solved.append(kept)
    return Plan(state, new, solved)
