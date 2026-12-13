from typing import Annotated, Literal

from pydantic import Field

from actions.kinds.backup import BackupAction
from actions.kinds.change import ChangeAction
from actions.kinds.clone import CloneAction
from actions.kinds.container import ContainerAction
from actions.kinds.delete import DeleteAction
from actions.kinds.power import PowerAction
from actions.kinds.snapshot import SnapshotAction
from actions.kinds.tags import TagsAction
from shared.api_model import ApiModel

State = Literal["waiting", "running", "done", "failed", "rejected", "expired"]
Action = Annotated[
    CloneAction | ContainerAction | PowerAction | ChangeAction | DeleteAction | TagsAction | SnapshotAction | BackupAction,
    Field(discriminator="kind"),
]


class Result(ApiModel):
    name: str
    vmid: int | None = None
    ok: bool
    message: str = ""
    # What a script printed. It can hold secrets, so no AI gets to see it.
    output: str = ""


class Proposal(ApiModel):
    id: str
    action: Action
    names: list[str]
    # What a person reads before approving: label and value.
    changes: list[tuple[str, str]]
    warnings: list[str] = []
    needs_password: bool = False
    allows_username: bool = False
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
    results: list[Result] = []
