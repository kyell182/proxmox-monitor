"""Decides what a rule has to mail now. Pure: it sends and stores nothing."""

from dataclasses import dataclass, replace

from alerts.model import AlertRule
from alerts.planning.memory import RuleMemory
from alerts.planning.tracked import Tracked
from attention.model import AttentionItem
from attention.rules import find_stopped
from attention.tags import IMPORTANT
from sites.model import Site

# A problem that flickers must stay away this long before it counts as solved.
SOLVED_AFTER_SECONDS = 300
HARDWARE_REASONS = (
    "disk_failing", "disk_watch", "pool_degraded", "pool_errors",
    "backup_job_off", "guest_not_backed_up", "certificate_expiring", "backup_old",
)
STOPPED = "guest_stopped"


@dataclass
class Plan:
    # What to remember if nothing gets sent.
    memory: RuleMemory
    new: list[Tracked]
    solved: list[Tracked]


def _wanted(rule: AlertRule, about: AttentionItem | Tracked) -> bool:
    if about.reason not in rule.reasons or (rule.site_ids and about.site_id not in rule.site_ids):
        return False
    return not rule.tags or bool(set(rule.tags) & set(about.tags))


def _cannot_tell(entry: Tracked, sites: dict[str, Site]) -> bool:
    """Not seeing a problem proves nothing when the site, or its hardware, was not read."""
    site = sites.get(entry.site_id)
    if site is None or (not site.agent_online and entry.reason != "agent_offline"):
        return True
    return site.hardware is None and entry.reason in HARDWARE_REASONS


def _seen(item: AttentionItem, memory: RuleMemory, now: float) -> Tracked:
    fresh = Tracked(
        item.site_id, item.site_name, item.reason, item.subject_id, item.title, item.advice, now,
        severity=item.severity, tags=item.tags,
    )
    before = memory.entries.get(fresh.key)
    if before:
        return replace(fresh, first_seen=before.first_seen, is_mailed=before.is_mailed, is_silent=before.is_silent)
    was_off_already = item.reason == STOPPED and item.site_id not in memory.watched
    return replace(fresh, is_mailed=True, is_silent=True) if was_off_already else fresh


def _present(rule: AlertRule, memory: RuleMemory, sites: list[Site], now: float) -> dict[str, Tracked]:
    items = [item for site in sites for item in site.attention]
    if STOPPED in rule.reasons:
        items += [item for site in sites for item in find_stopped(site)]
    return {entry.key: entry for entry in (_seen(item, memory, now) for item in items if _wanted(rule, item))}


def _missing(entry: Tracked, sites: dict[str, Site], now: float) -> Tracked | None:
    """What to keep of a problem that is not there now. None forgets it."""
    if _cannot_tell(entry, sites):
        return replace(entry, gone_since=None)
    # A problem nobody heard of starts counting anew when it returns.
    if not entry.is_mailed or entry.is_silent:
        return None
    return entry if entry.gone_since is not None else replace(entry, gone_since=now)


def _is_solved(entry: Tracked, now: float) -> bool:
    return entry.gone_since is not None and now - entry.gone_since >= SOLVED_AFTER_SECONDS


def _watched(rule: AlertRule, memory: RuleMemory, sites: list[Site]) -> set[str]:
    if STOPPED not in rule.reasons:
        return set()
    return memory.watched | {site.id for site in sites if site.agent_online}


def _is_due(entry: Tracked, rule: AlertRule, now: float) -> bool:
    # A problem with an important machine does not wait.
    wait = 0 if IMPORTANT in entry.tags else rule.delay_minutes * 60
    return not entry.is_mailed and now - entry.first_seen >= wait


def plan_rule(rule: AlertRule, memory: RuleMemory, sites: list[Site], now: float) -> Plan:
    by_id = {site.id: site for site in sites}
    state = _present(rule, memory, sites, now)
    new = [entry for entry in state.values() if _is_due(entry, rule, now)]
    solved = []
    for key, entry in memory.entries.items():
        if key in state or not _wanted(rule, entry):
            continue
        kept = _missing(entry, by_id, now)
        if kept is None:
            continue
        if not _is_solved(kept, now):
            state[key] = kept
        elif rule.send_resolved:
            state[key] = kept
            solved.append(kept)
    return Plan(RuleMemory(state, _watched(rule, memory, sites)), new, solved)
