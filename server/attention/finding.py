"""What a rule found, before it is put into Dutch."""
from dataclasses import dataclass

from attention.model import Reason, Severity


@dataclass(frozen=True)
class Finding:
    """A problem found by a rule, before it is put into words."""

    reason: Reason
    severity: Severity
    subject_id: str = ""
    subject_name: str = ""
    # What the sentence needs besides the name, such as a percentage.
    detail: str = ""
    tags: tuple[str, ...] = ()
