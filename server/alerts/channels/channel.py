"""What the watcher needs from any way of telling, so that a new one needs no change there."""
from typing import Protocol

from alerts.model import AlertRule
from alerts.planning.planner import Plan


class AlertChannel(Protocol):
    """One way of telling about problems. Each remembers for itself what it already told."""

    def wants(self, rule: AlertRule) -> bool: ...

    def memory_key(self, rule: AlertRule) -> str: ...

    async def deliver(self, rule: AlertRule, plan: Plan, now: float) -> bool: ...
