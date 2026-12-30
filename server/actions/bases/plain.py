"""The shared part of proposals for which the person who approves types no account."""
from typing import ClassVar

from shared.api_model import ApiModel


class PlainAction(ApiModel):
    # What a person calls this kind of proposal is set by each kind as `label`.
    makes_machines: ClassVar[bool] = False
    """A proposal for which nobody has to type a password or a username."""

    @property
    def needs_password(self) -> bool:
        return False

    @property
    def allows_username(self) -> bool:
        return False
