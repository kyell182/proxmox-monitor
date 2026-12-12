import asyncio
import logging
import time
from dataclasses import replace
from typing import Callable

from alerts.compose import alert_mail
from alerts.mailer import Mailer
from alerts.model import AlertRule
from alerts.news import News
from alerts.planner import Plan, plan_rule
from alerts.rule_store import RuleStore
from alerts.smtp import MailFailed
from alerts.tracked_store import TrackedStore
from sites.model import Site
from sites.snapshot import SiteSnapshot

CHECK_SECONDS = 30
# A mail server that keeps being knocked on with a wrong password may lock the mailbox.
RETRY_SECONDS = 300
logger = logging.getLogger(__name__)


class AlertWatcher:
    """Looks at the sites now and then and mails what the rules ask for."""

    def __init__(self, rules: RuleStore, tracked: TrackedStore, mailer: Mailer, clock: Callable[[], float] = time.time) -> None:
        self._rules = rules
        self._tracked = tracked
        self._mailer = mailer
        self._clock = clock
        self._retry_at = 0.0

    async def run(self, snapshot: SiteSnapshot) -> None:
        while True:
            await asyncio.sleep(CHECK_SECONDS)
            try:
                await self.check(snapshot.sites())
            except Exception:
                logger.exception("Checking the alert rules failed")

    async def check(self, sites: list[Site]) -> None:
        for rule in self._rules.all():
            # Without a receiver there is nothing to follow yet.
            if rule.is_enabled and rule.recipients:
                await self._follow(rule, sites)

    async def _follow(self, rule: AlertRule, sites: list[Site]) -> None:
        plan = plan_rule(rule, self._tracked.get(rule.id), sites, self._clock())
        if (plan.new or plan.solved) and await self._mail(rule, plan):
            for entry in plan.new:
                plan.memory.entries[entry.key] = replace(entry, is_mailed=True)
            for entry in plan.solved:
                plan.memory.entries.pop(entry.key, None)
        # After a failed mail the state stays as it was planned, so it is tried again.
        self._tracked.save(rule.id, plan.memory)

    async def _mail(self, rule: AlertRule, plan: Plan) -> bool:
        if self._clock() < self._retry_at:
            return False
        try:
            sender = self._mailer.server().sender
            news = News(plan.new, plan.solved, self._clock(), self._mailer.link)
            await self._mailer.send(alert_mail(sender, rule.recipients, news))
        except MailFailed as error:
            self._mailer.last_error = str(error)
            logger.warning("The e-mail for rule %s was not sent: %s", rule.id, error)
            self._retry_at = self._clock() + RETRY_SECONDS
            return False
        return True
