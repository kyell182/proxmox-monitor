from typing import Annotated, Literal

from pydantic import Field

from actions.kinds.auto_install import AutoInstallAction
from actions.kinds.backup import BackupAction
from actions.kinds.change import ChangeAction
from actions.kinds.clone import CloneAction
from actions.kinds.container import ContainerAction
from actions.kinds.delete import DeleteAction
from actions.kinds.disk import DiskAction
from actions.kinds.existing_script import ExistingScriptAction
from actions.kinds.iso_vm import IsoVmAction
from actions.kinds.power import PowerAction
from actions.kinds.rollback import RollbackAction
from actions.kinds.snapshot import SnapshotAction
from actions.kinds.tags import TagsAction
from actions.kinds.vlan import VlanAction
from actions.kinds.vm import VmAction
from actions.monitor.alert_rule import RuleAction
from actions.monitor.thresholds import ThresholdAction
from review.model import Review
from shared.api_model import ApiModel

# Blocked: the second AI did not let it through. Rejected: a person said no.
State = Literal["waiting", "running", "done", "failed", "rejected", "expired", "blocked"]
Action = Annotated[
    CloneAction | ContainerAction | VmAction | IsoVmAction | AutoInstallAction | PowerAction | ChangeAction | DeleteAction | TagsAction | SnapshotAction | BackupAction
    | DiskAction | RollbackAction | ExistingScriptAction | VlanAction | RuleAction | ThresholdAction,
    Field(discriminator="kind"),
]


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
