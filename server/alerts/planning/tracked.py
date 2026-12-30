"""One problem as a rule follows it, from first seen until it is gone."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Tracked:
    """A problem that a rule is following."""

    site_id: str
    site_name: str
    reason: str
    subject_id: str
    title: str
    advice: str
    first_seen: float
    is_mailed: bool = False
    # Since when it is no longer there; None while it is.
    gone_since: float | None = None
    severity: str = "warning"
    tags: list[str] = field(default_factory=list)
    # Known without ever having been mailed, so its end is not mailed either.
    is_silent: bool = False

    @property
    def key(self) -> str:
        return f"{self.site_id}|{self.reason}|{self.subject_id}"
