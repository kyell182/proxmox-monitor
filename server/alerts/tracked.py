from dataclasses import dataclass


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

    @property
    def key(self) -> str:
        return f"{self.site_id}|{self.reason}|{self.subject_id}"
