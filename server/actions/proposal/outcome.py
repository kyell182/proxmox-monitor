"""What one machine of a proposal reports back."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Outcome:
    """What carrying out a proposal for one machine gave."""

    warnings: list[str] = field(default_factory=list)
    output: str = ""
    # Where a person goes on by hand, such as an installer.
    console: str = ""
    address: str = ""
