"""The loop that checks the rules against the latest state of the sites."""
import asyncio
import logging
import time
from dataclasses import replace
from typing import Callable

from alerts.channels.channel import AlertChannel
from alerts.model import AlertRule
from alerts.planning.planner import plan_rule
from alerts.planning.tracked_store import TrackedStore
from alerts.rule_store import RuleStore
from sites.model import Site
from sites.snapshot import SiteSnapshot

CHECK_SECONDS = 30
logger = logging.getLogger(__name__)


class AlertWatcher:
    """Looks at the sites now and then and tells what the rules ask for."""

    def __init__(
        self, rules: RuleStore, tracked: TrackedStore, channels: list[AlertChannel], clock: Callable[[], float] = time.time
    ) -> None:
        self._rules = rules
        self._tracked = tracked
        self._channels = channels
        self._clock = clock

    async def run(self, snapshot: SiteSnapshot) -> None:
        while True:
            await asyncio.sleep(CHECK_SECONDS)
            try:
                await self.check(snapshot.sites())
            except Exception:
                logger.exception("Checking the alert rules failed")

    async def check(self, sites: list[Site]) -> None:
        for rule in self._rules.all():
            if not rule.is_enabled:
                continue
            # Without anyone to tell there is nothing to follow yet.
            for channel in self._channels:
                if channel.wants(rule):
                    await self._follow(rule, channel, sites)

    async def _follow(self, rule: AlertRule, channel: AlertChannel, sites: list[Site]) -> None:
        key, now = channel.memory_key(rule), self._clock()
        plan = plan_rule(rule, self._tracked.get(key), sites, now)
        if (plan.new or plan.solved) and await channel.deliver(rule, plan, now):
            for entry in plan.new:
                plan.memory.entries[entry.key] = replace(entry, is_mailed=True)
            for entry in plan.solved:
                plan.memory.entries.pop(entry.key, None)
        # After a failed delivery the state stays as it was planned, so it is tried again.
        self._tracked.save(key, plan.memory)
