"""A new or other alert rule. The AI never chooses who gets mail: the addresses are taken from the
rules that already exist, so none of them ever passes through the AI."""

import hashlib
from typing import Literal

from pydantic import Field

from actions.answers import Answers
from actions.backend import Backend
from actions.monitor.reason_words import REASON_WORDS
from actions.monitor.settings import MonitorSettings
from actions.outcome import Outcome
from actions.planning import Refusal
from actions.proxmox_writer import ProxmoxWriter
from alerts.model import MAX_DELAY_MINUTES, AlertRule, AlertRuleInput
from attention.model import Reason
from shared.api_model import ApiModel

NO_ADDRESS = "Er is nog nergens een e-mailadres ingevuld: doe dat zelf onder Instellingen, bij deze regel."


class RuleWish(ApiModel):
    name: str = Field(min_length=1, max_length=60)
    reasons: list[Reason] = Field(min_length=1, max_length=20)
    locations: list[str] = Field(default=[], max_length=100)
    tags: list[str] = Field(default=[], max_length=20)
    delay_minutes: int = Field(default=5, ge=0, le=MAX_DELAY_MINUTES)
    send_resolved: bool = True
    mail: bool = True
    webhook: bool = False
    enabled: bool = True


class RuleAction(ApiModel):
    kind: Literal["rule"] = "rule"
    # The rule that changes, as it was; None for a new one.
    before: str | None
    rule_id: str | None
    wanted: AlertRuleInput
    mail: bool

    @property
    def needs_password(self) -> bool:
        return False

    @property
    def allows_username(self) -> bool:
        return False

    async def target(self, writer: ProxmoxWriter, name: str) -> None:
        return None

    async def run(self, backend: Backend, vmid: None, name: str, answers: Answers) -> Outcome:
        rules = backend.reach.monitor.rules
        current = next((rule for rule in rules.all() if rule.id == self.rule_id), None)
        if self.rule_id and (current is None or _fingerprint(current) != self.before):
            raise Refusal("De regel is intussen veranderd. Doe het voorstel opnieuw.")
        recipients = _recipients(rules.all(), current) if self.mail else []
        wanted = self.wanted.model_copy(update={"recipients": recipients})
        rules.change(self.rule_id, wanted) if current else rules.add(wanted)
        return Outcome([] if recipients or not self.mail else [NO_ADDRESS])


def _fingerprint(rule: AlertRule) -> str:
    """Tells whether the rule changed, without keeping its addresses in the proposal."""
    return hashlib.sha256(rule.model_dump_json().encode()).hexdigest()


def _recipients(rules: list[AlertRule], current: AlertRule | None) -> list[str]:
    """Those of the rule itself, or else everyone who gets another rule."""
    if current and current.recipients:
        return current.recipients
    return list(dict.fromkeys(address for rule in rules for address in rule.recipients))[:20]


def _site_ids(monitor: MonitorSettings, wanted: list[str]) -> list[str]:
    known = {key.lower(): site.id for site in monitor.sites() for key in (site.id, site.name)}
    if missing := [name for name in wanted if name.lower() not in known]:
        raise Refusal(f"Onbekende locatie: {', '.join(missing)}.")
    return [known[name.lower()] for name in wanted]


def _rows(wish: RuleWish, current: AlertRule | None, addresses: int) -> list[tuple[str, str]]:
    mail = f"ja, naar {addresses} al ingestelde adres(sen)" if wish.mail and addresses else "nee"
    return [
        ("Actie", f"meldregel '{wish.name}' {'wijzigen' if current else 'toevoegen'}"),
        ("Meldt", ", ".join(REASON_WORDS[reason] for reason in wish.reasons)),
        ("Locaties", ", ".join(wish.locations) or "allemaal"),
        ("Alleen met tag", ", ".join(wish.tags) or "alles"),
        ("Na", f"{wish.delay_minutes} minuten"),
        ("Per mail", mail),
        ("Naar de webhook", "ja" if wish.webhook else "nee"),
        ("Aan", "ja" if wish.enabled else "nee"),
    ]


async def plan_rule_change(wish: RuleWish, monitor: MonitorSettings) -> dict:
    rules = monitor.rules.all()
    current = next((rule for rule in rules if rule.name.lower() == wish.name.lower()), None)
    wanted = AlertRuleInput(
        name=wish.name, reasons=wish.reasons, site_ids=_site_ids(monitor, wish.locations), tags=wish.tags,
        delay_minutes=wish.delay_minutes, send_resolved=wish.send_resolved, use_webhook=wish.webhook, is_enabled=wish.enabled,
    )
    action = RuleAction(before=_fingerprint(current) if current else None, rule_id=current.id if current else None,
                        wanted=wanted, mail=wish.mail)
    addresses = len(_recipients(rules, current))
    warnings = [NO_ADDRESS] if wish.mail and not addresses else []
    return {"action": action, "names": [wish.name], "changes": _rows(wish, current, addresses), "warnings": warnings}
