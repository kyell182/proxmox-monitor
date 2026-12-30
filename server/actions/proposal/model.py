"""A proposal as it is stored and shown: what will happen, its state and the result per machine."""
from typing import Annotated, Literal, Union

from pydantic import Field

from actions.kinds.registry import ACTIONS
from review.model import Review
from shared.api_model import ApiModel

# Blocked: the second AI did not let it through. Rejected: a person said no.
State = Literal["waiting", "running", "done", "failed", "rejected", "expired", "blocked"]
Action = Annotated[Union[ACTIONS], Field(discriminator="kind")]


class Result(ApiModel):
    name: str
    vmid: int | None = None
    ok: bool
    message: str = ""
    # What a script printed. It can hold secrets, so no AI gets to see it.
    output: str = ""
    # Where to log in; only looked up for accounts per machine.
    address: str = ""
    # A link to the screen of the machine, when a person has to go on there.
    console: str = ""


class Proposal(ApiModel):
    id: str
    action: Action
    names: list[str]
    # What a person reads before approving: label and value.
    changes: list[tuple[str, str]]
    warnings: list[str] = []
    needs_password: bool = False
    allows_username: bool = False
    # A cloud image has no root to log in with, so there a username is needed.
    requires_username: bool = False
    # Shown in full before approving.
    script: str = ""
    # For something risky: the machine name the person has to type.
    confirm_name: str | None = None
    # Which AI asked, for the log.
    asked_by: str
    # Where it will happen; empty when the monitor could not tell.
    location: str = ""
    created_at: int
    state: State = "waiting"
    approved_by: str | None = None
    # When it was approved and the work began.
    started_at: int = 0
    # What the second AI thought of it; none while reviewing is off.
    review: Review | None = None
    results: list[Result] = []
    # The machines being worked on right now, each with what is being done.
    busy: dict[str, str] = {}
    # All steps one machine goes through, to show how far it is.
    steps: list[str] = []


class AccountView(ApiModel):
    machine: str
    username: str
    password: str


class Approved(Proposal):
    """The answer to approving. The passwords are in it once and nowhere else: not stored, not listed."""

    accounts: list[AccountView] = []
