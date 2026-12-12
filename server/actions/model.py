from typing import Annotated, Literal

from pydantic import Field

from actions.kinds.clone import CloneAction
from actions.kinds.container import ContainerAction
from shared.api_model import ApiModel

State = Literal["waiting", "running", "done", "failed", "rejected", "expired"]
Action = Annotated[CloneAction | ContainerAction, Field(discriminator="kind")]


class Result(ApiModel):
    name: str
    vmid: int | None = None
    ok: bool
    message: str = ""


class Proposal(ApiModel):
    id: str
    action: Action
    names: list[str]
    # What a person reads before approving: label and value.
    changes: list[tuple[str, str]]
    warnings: list[str] = []
    needs_password: bool = False
    # Which AI asked, for the log.
    asked_by: str
    created_at: int
    state: State = "waiting"
    approved_by: str | None = None
    results: list[Result] = []
