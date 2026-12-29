"""Every kind of proposal, in one place. A new kind is a file of its own plus a line here: the stored
proposals, the form and the HTTP API for programs all read this list."""

from dataclasses import dataclass
from typing import Callable

from actions.kinds.creating.auto_install import AutoInstallAction, AutoInstallWish, plan_auto_install
from actions.kinds.upkeep.backup import BackupAction, BackupWish, plan_backup
from actions.kinds.adjusting.change import ChangeAction, ChangeWish, plan_change
from actions.kinds.creating.clone import CloneAction, CloneWish, plan_clone
from actions.kinds.creating.container import ContainerAction, ContainerWish, plan_container
from actions.kinds.adjusting.delete import DeleteAction
from actions.kinds.upkeep.disk import DiskAction, DiskWish, plan_disk
from actions.kinds.upkeep.existing_script import ExistingScriptAction
from actions.kinds.creating.iso_vm import IsoVmAction, IsoVmWish, plan_iso_vm
from actions.kinds.adjusting.power import PowerAction, PowerWish, plan_power
from actions.kinds.creating.screen_install import ScreenInstallAction, ScreenInstallWish, plan_screen_install
from actions.kinds.upkeep.rollback import RollbackAction, RollbackWish, plan_rollback
from actions.kinds.upkeep.snapshot import SnapshotAction, SnapshotWish, plan_snapshot
from actions.kinds.adjusting.tags import TagsAction, TagsWish, plan_tags
from actions.kinds.adjusting.vlan import VlanAction, VlanWish, plan_vlan
from actions.kinds.creating.vm import VmAction, VmWish, plan_vm
from actions.monitor.alert_rule import RuleAction
from actions.monitor.thresholds import ThresholdAction


@dataclass(frozen=True)
class Kind:
    action: type
    # What is asked and how that becomes a proposal. None: it needs more than Proxmox, see `ai_tools`.
    wish: type | None = None
    plan: Callable | None = None
    # `/api/propose/<path>`; empty when a program cannot propose it this way.
    path: str = ""
    # The field of the wish that takes what is chosen on the form.
    source_field: str = ""

    @property
    def name(self) -> str:
        return self.action.model_fields["kind"].default


KINDS = (
    Kind(CloneAction, CloneWish, plan_clone, "copies", "template"),
    Kind(ContainerAction, ContainerWish, plan_container, "containers", "os_template"),
    Kind(VmAction, VmWish, plan_vm, "vms", "image"),
    Kind(IsoVmAction, IsoVmWish, plan_iso_vm, source_field="iso"),
    Kind(AutoInstallAction, AutoInstallWish, plan_auto_install, source_field="iso"),
    Kind(ScreenInstallAction, ScreenInstallWish, plan_screen_install, source_field="iso"),
    Kind(PowerAction, PowerWish, plan_power, "power"),
    Kind(ChangeAction, ChangeWish, plan_change, "change"),
    Kind(DeleteAction),
    Kind(TagsAction, TagsWish, plan_tags, "tags"),
    Kind(SnapshotAction, SnapshotWish, plan_snapshot, "snapshot"),
    Kind(BackupAction, BackupWish, plan_backup, "backup"),
    Kind(DiskAction, DiskWish, plan_disk, "disk"),
    Kind(RollbackAction, RollbackWish, plan_rollback, "rollback"),
    Kind(ExistingScriptAction),
    Kind(VlanAction, VlanWish, plan_vlan, "vlan"),
    Kind(RuleAction),
    Kind(ThresholdAction),
)
BY_NAME = {kind.name: kind for kind in KINDS}
ACTIONS = tuple(kind.action for kind in KINDS)
LABELS = {kind.name: kind.action.label for kind in KINDS}
