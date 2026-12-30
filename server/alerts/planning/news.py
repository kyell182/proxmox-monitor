"""The contents of one message, sorted for whoever writes it out."""
from dataclasses import dataclass, field

from alerts.planning.tracked import Tracked


@dataclass(frozen=True)
class News:
    """What one e-mail tells: new problems and solved ones."""

    new: list[Tracked]
    solved: list[Tracked]
    now: float
    # Address of the monitor itself; empty when it is not known.
    link: str = ""

    errors: list[Tracked] = field(init=False)
    warnings: list[Tracked] = field(init=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "errors", [entry for entry in self.new if entry.severity == "error"])
        object.__setattr__(self, "warnings", [entry for entry in self.new if entry.severity != "error"])

    def by_location(self) -> list[tuple[str, list[Tracked], list[Tracked]]]:
        """Per location its new problems, the serious ones first, and what was solved there."""
        names = dict.fromkeys(entry.site_name for entry in [*self.errors, *self.warnings, *self.solved])
        return [
            (
                name,
                [entry for entry in [*self.errors, *self.warnings] if entry.site_name == name],
                [entry for entry in self.solved if entry.site_name == name],
            )
            for name in names
        ]
