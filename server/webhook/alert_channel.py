"""Lets the alert rules tell the webhook about problems."""

import logging

from alerts.model import AlertRule
from alerts.news import News
from alerts.planner import Plan
from alerts.retry_pause import RetryPause
from webhook.events import problems_event
from webhook.sender import WebhookFailed, WebhookSender
from webhook.store import WebhookStore

RETRY_SECONDS = 60
logger = logging.getLogger(__name__)


class WebhookChannel:
    def __init__(self, store: WebhookStore, sender: WebhookSender) -> None:
        self._store = store
        self._sender = sender
        self._pause = RetryPause(RETRY_SECONDS)

    def wants(self, rule: AlertRule) -> bool:
        return rule.use_webhook and self._store.view() is not None

    def memory_key(self, rule: AlertRule) -> str:
        return f"{rule.id}:webhook"

    async def deliver(self, rule: AlertRule, plan: Plan, now: float) -> bool:
        if self._pause.is_waiting(now):
            return False
        try:
            await self._sender.send(problems_event(rule.name, News(plan.new, plan.solved, now, self._sender.link)))
        except WebhookFailed as error:
            logger.warning("The webhook for rule %s was not told: %s", rule.id, error)
            self._pause.start(now)
            return False
        return True
