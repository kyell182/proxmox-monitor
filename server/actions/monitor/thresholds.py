"""From which fill level on memory and storage are reported."""

from typing import ClassVar, Literal

from pydantic import Field

from actions.bases.plain import PlainAction
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.monitor.settings import MonitorSettings
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.outcome import Outcome
from actions.rules.planning import Refusal
from attention.thresholds import Thresholds
from shared.api_model import ApiModel


class ThresholdWish(ApiModel):
    memory_percent: int | None = Field(default=None, ge=50, le=100)
    storage_percent: int | None = Field(default=None, ge=50, le=100)


class ThresholdAction(PlainAction):
    label: ClassVar[str] = "grenzen"
    kind: Literal["thresholds"] = "thresholds"
    old: Thresholds
    new: Thresholds

    async def target(self, writer: ProxmoxWriter, position: int) -> None:
        return None

    async def run(self, backend: Backend, vmid: None, name: str, answers: Answers) -> Outcome:
        store = backend.reach.monitor.thresholds
        if store.get() != self.old:
            raise Refusal("De grenzen zijn intussen veranderd. Doe het voorstel opnieuw.")
        store.save(self.new)
        return Outcome()


async def plan_thresholds(wish: ThresholdWish, monitor: MonitorSettings) -> dict:
    old = monitor.thresholds.get()
    new = old.model_copy(update=wish.model_dump(exclude_none=True))
    if new == old:
        raise Refusal("Deze grenzen staan al zo.")
    changes = [("Actie", "grenzen voor meldingen aanpassen"), ("Geheugen vol vanaf", f"{old.memory_percent}% → {new.memory_percent}%"),
               ("Opslag vol vanaf", f"{old.storage_percent}% → {new.storage_percent}%")]
    return {"action": ThresholdAction(old=old, new=new), "names": ["grenzen"], "changes": changes}
