"""What a person fills in on the card when approving, kept apart from what was proposed."""
from pydantic import Field

from shared.api_model import ApiModel


class Answers(ApiModel):
    """What the person who approves types themself. No AI sees it and none of it is kept."""

    password: str = ""
    # Empty means only root.
    username: str = ""
    # Only next to a username; empty means root gets no password.
    root_password: str = ""
    # The machine name typed to confirm something risky.
    confirm_name: str = ""
    # An account for every machine, with passwords the monitor makes.
    per_machine: bool = False
    # Their names; empty numbers them.
    usernames: list[str] = Field(default=[], max_length=200)
