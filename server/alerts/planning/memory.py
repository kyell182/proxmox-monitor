"""What a rule remembers between two checks."""
from dataclasses import dataclass, field

from alerts.planning.tracked import Tracked


@dataclass
class RuleMemory:
    """What one rule already knows."""

    entries: dict[str, Tracked] = field(default_factory=dict)
    # Sites of which it has seen which guests were off; only a guest that goes off later is news.
    watched: set[str] = field(default_factory=set)
