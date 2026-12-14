from dataclasses import dataclass, field


@dataclass(frozen=True)
class Outcome:
    """What carrying out a proposal for one machine gave."""

    warnings: list[str] = field(default_factory=list)
    output: str = ""
