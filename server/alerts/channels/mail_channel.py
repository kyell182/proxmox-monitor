"""Tells about problems by e-mail."""
import logging

from alerts.channels.mailer import Mailer
from alerts.channels.retry_pause import RetryPause
from alerts.channels.smtp import MailFailed
from alerts.mails.compose import alert_mail
from alerts.model import AlertRule
from alerts.planning.news import News
from alerts.planning.planner import Plan

# A mail server that keeps being knocked on with a wrong password may lock the mailbox.
RETRY_SECONDS = 300
logger = logging.getLogger(__name__)


class MailChannel:
    def __init__(self, mailer: Mailer) -> None:
        self._mailer = mailer
        self._pause = RetryPause(RETRY_SECONDS)

    def wants(self, rule: AlertRule) -> bool:
        return bool(rule.recipients)

    def memory_key(self, rule: AlertRule) -> str:
        return rule.id

    async def deliver(self, rule: AlertRule, plan: Plan, now: float) -> bool:
        if self._pause.is_waiting(now):
            return False
        try:
            sender = self._mailer.server().sender
            news = News(plan.new, plan.solved, now, self._mailer.link)
            await self._mailer.send(alert_mail(sender, rule.recipients, news))
        except MailFailed as error:
            self._mailer.last_error = str(error)
            logger.warning("The e-mail for rule %s was not sent: %s", rule.id, error)
            self._pause.start(now)
            return False
        return True
