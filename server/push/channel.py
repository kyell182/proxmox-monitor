"""Lets the alert rules tell the subscribed devices about problems."""

import logging

from alerts.channels.retry_pause import RetryPause
from alerts.model import AlertRule
from alerts.planning.news import News
from alerts.planning.planner import Plan
from push.message import push_message
from push.sender import PushFailed, PushSender
from push.store import PushStore

RETRY_SECONDS = 60
logger = logging.getLogger(__name__)


class PushChannel:
    def __init__(self, store: PushStore, sender: PushSender) -> None:
        self._store = store
        self._sender = sender
        self._pause = RetryPause(RETRY_SECONDS)

    def wants(self, rule: AlertRule) -> bool:
        return rule.use_push and self._store.is_enabled() and bool(self._store.devices())

    def memory_key(self, rule: AlertRule) -> str:
        return f"{rule.id}:push"

    async def deliver(self, rule: AlertRule, plan: Plan, now: float) -> bool:
        if self._pause.is_waiting(now):
            return False
        try:
            await self._sender.send(*push_message(News(plan.new, plan.solved, now)))
        except PushFailed as error:
            logger.warning("No device was told for rule %s: %s", rule.id, error)
            self._pause.start(now)
            return False
        return True
