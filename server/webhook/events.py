"""What is posted to the webhook. Pure: every message has an `event` and a ready-made Dutch `text`."""

from datetime import datetime, timezone

from actions.kinds.registry import LABELS
from actions.proposal.model import Proposal
from actions.proposal.service import VALID_SECONDS
from alerts.mails.wording import lasted, lasting
from alerts.planning.news import News
from alerts.planning.tracked import Tracked


def _moment(seconds: float) -> str:
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat(timespec="seconds")


def _problem(entry: Tracked) -> dict:
    return {
        "location": entry.site_name, "locationId": entry.site_id, "severity": entry.severity, "reason": entry.reason,
        "subject": entry.subject_id, "title": entry.title, "advice": entry.advice, "tags": entry.tags,
        "since": _moment(entry.first_seen),
    }


def _lines(news: News) -> str:
    lines = []
    for location, new, solved in news.by_location():
        lines += [f"{location}: {entry.title} ({lasting(entry, news.now)})" for entry in new]
        lines += [f"{location}: opgelost: {entry.title} ({lasted(entry, news.now)})" for entry in solved]
    return "\n".join(lines)


def problems_event(rule_name: str, news: News) -> dict:
    return {
        "event": "problems", "text": _lines(news), "rule": rule_name, "monitor": news.link,
        "new": [_problem(entry) for entry in [*news.errors, *news.warnings]],
        "solved": [_problem(entry) for entry in news.solved],
    }


def proposal_event(proposal: Proposal, link: str) -> dict:
    """Without the script, which can hold secrets. A person reads it on the page before deciding."""
    where = f" op {proposal.location}" if proposal.location else ""
    what = f"{LABELS[proposal.action.kind]}: {', '.join(proposal.names)}"
    text = (f"{proposal.asked_by} stelt iets voor{where} ({what}). "
            f"Keur het binnen {VALID_SECONDS // 60} minuten goed of af in de monitor. {link}")
    return {
        "event": "proposal_waiting", "text": text.strip(), "monitor": link,
        "proposal": {
            "id": proposal.id, "location": proposal.location, "askedBy": proposal.asked_by, "kind": proposal.action.kind,
            "names": proposal.names, "changes": [{"label": label, "value": value} for label, value in proposal.changes],
            "warnings": proposal.warnings, "hasScript": bool(proposal.script),
            "validUntil": _moment(proposal.created_at + VALID_SECONDS),
        },
    }


def test_event(link: str) -> dict:
    return {"event": "test", "text": "Proefbericht van Proxmox Monitor: de webhook werkt.", "monitor": link}
