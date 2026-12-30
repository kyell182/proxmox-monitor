"""The part of the monitor's own settings that proposals can reach: alert rules and thresholds."""
from dataclasses import dataclass
from typing import Callable

from alerts.rule_store import RuleStore
from attention.thresholds import ThresholdStore
from sites.model import Site


@dataclass(frozen=True)
class MonitorSettings:
    """The settings of the monitor itself that an AI may propose to change."""

    rules: RuleStore
    thresholds: ThresholdStore
    sites: Callable[[], list[Site]]
