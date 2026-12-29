"""What an AI may call, over MCP and from the assistant alike. There is deliberately nothing here
that approves or carries out a proposal."""

from pydantic import ValidationError

from actions.cluster.machine_numbers import numbered
from actions.cluster.machines import find_machine, manageable
from actions.install.expected import with_measured_duration
from actions.kinds.upkeep.backup import BackupWish, plan_backup
from actions.kinds.adjusting.change import ChangeWish, plan_change
from actions.kinds.creating.clone import CloneWish, plan_clone, templates_in
from actions.kinds.creating.container import ContainerWish, plan_container
from actions.kinds.adjusting.delete import DeleteWish, plan_delete
from actions.kinds.upkeep.disk import DiskWish, plan_disk
from actions.kinds.upkeep.existing_script import ExistingScriptWish, plan_existing_script
from actions.kinds.adjusting.power import PowerWish, plan_power
from actions.kinds.upkeep.rollback import RollbackWish, moment, plan_rollback, snapshots_of
from actions.kinds.upkeep.snapshot import SnapshotWish, plan_snapshot
from actions.kinds.adjusting.tags import TagsWish, current_tags, plan_tags
from actions.kinds.adjusting.vlan import VlanWish, plan_vlan
from actions.kinds.creating.vm import VmWish, plan_vm
from actions.monitor.ai_monitor import AiMonitor
from actions.proposal.service import ActionService
from actions.rules.tags import tagged
from actions.rules import limits
from actions.rules.planning import BYTES_PER_MB, Refusal
from review.asking import Asking

WAITING = "Er is nog niets veranderd. Een beheerder moet dit binnen 10 minuten goedkeuren in de webpagina, op de kaart onder Assistent."
INVALID = (f"Ongeldige waarde: aantal 1-{limits.MAX_MACHINES}, naam in kleine letters, cijfers en streepjes, geheugen "
           f"{limits.MIN_MEMORY_MB}-{limits.MAX_MEMORY_MB} MB, processors 1-{limits.MAX_CORES}, "
           f"schijf {limits.MIN_DISK_GB}-{limits.MAX_DISK_GB} GB, actie starten, afsluiten, herstarten of hard_uitzetten.")


STATES = {"waiting": "wacht op goedkeuring, nog niets gebeurd", "running": "goedgekeurd, bezig",
          "done": "goedgekeurd en uitgevoerd", "failed": "goedgekeurd maar mislukt", "rejected": "afgewezen",
          "expired": "verlopen, niet uitgevoerd", "blocked": "afgekeurd door de controle, niet klaargezet"}
PROPOSALS_TOLD = 8


def _fixed(vast_ip: str, gateway: str, dns: str) -> dict | None:
    """None: DHCP. Anything filled in is checked when the proposal is planned."""
    if not (vast_ip or gateway or dns):
        return None
    return {"ip": vast_ip, "gateway": gateway, "dns": dns}


class AiActions:
    def __init__(self, service: ActionService, asked_by: str, asking: Asking | None = None) -> None:
        self._service = service
        self._asked_by = asked_by
        self._asking = asking
        self.monitor = AiMonitor(service, asked_by, asking)

    def for_question(self, asking: Asking) -> "AiActions":
        return AiActions(self._service, self._asked_by, asking)

    def _limits_told(self) -> dict:
        allowed = self._service.writer.limits
        return {"machinesPerVoorstel": allowed.machines, "geheugenMbPerMachine": allowed.memory_gb * 1024,
                "processorsPerMachine": allowed.cores, "schijfGbPerMachine": allowed.disk_gb}

    async def templates(self) -> dict:
        writer = self._service.writer
        resources = await writer.resources()
        return {
            "grenzen": self._limits_told(),
            "klaarSjablonen": [template.model_dump(by_alias=True) for template in templates_in(resources, writer.pool)],
            "besturingssystemen": sorted(volume.rsplit("/", 1)[-1] for volume in await writer.os_templates(resources)),
            "vmBeelden": sorted(volume.rsplit("/", 1)[-1] for volume in await writer.images(resources)),
        }

    async def propose_copies(self, sjabloon: str, aantal: int, naam: str, geheugen_mb: int | None = None,
                             processors: int | None = None, starten: bool = True,
                             vast_ip: str = "", gateway: str = "", dns: str = "", eerste_nummer: int | None = None,
                             tags: list[str] | None = None) -> dict:
        wish = {"template": sjabloon, "count": aantal, "name": naam, "memory_mb": geheugen_mb, "cores": processors, "start": starten,
                "fixed_address": _fixed(vast_ip, gateway, dns),
                "first_id": eerste_nummer, "tags": tags or []}
        return await self._propose(CloneWish, plan_clone, wish)

    async def propose_containers(self, besturingssysteem: str, aantal: int, naam: str, geheugen_mb: int = 1024,
                                 processors: int = 1, schijf_gb: int = 8, vlan: int | None = None, starten: bool = True,
                                 script: str = "", uitleg: str = "", vast_ip: str = "", gateway: str = "",
                                 dns: str = "", eerste_nummer: int | None = None,
                             tags: list[str] | None = None) -> dict:
        wish = {"os_template": besturingssysteem, "count": aantal, "name": naam, "memory_mb": geheugen_mb,
                "cores": processors, "disk_gb": schijf_gb, "vlan": vlan, "start": starten,
                "script": script, "explanation": uitleg, "fixed_address": _fixed(vast_ip, gateway, dns),
                "first_id": eerste_nummer, "tags": tags or []}
        return await self._propose(ContainerWish, plan_container, wish)

    async def propose_vms(self, beeld: str, aantal: int, naam: str, geheugen_mb: int = 2048, processors: int = 2,
                          schijf_gb: int = 10, vlan: int | None = None, starten: bool = True, script: str = "",
                          uitleg: str = "", vast_ip: str = "", gateway: str = "", dns: str = "", eerste_nummer: int | None = None,
                             tags: list[str] | None = None) -> dict:
        wish = {"image": beeld, "count": aantal, "name": naam, "memory_mb": geheugen_mb, "cores": processors,
                "disk_gb": schijf_gb, "vlan": vlan, "start": starten, "script": script, "explanation": uitleg,
                "fixed_address": _fixed(vast_ip, gateway, dns),
                "first_id": eerste_nummer, "tags": tags or []}
        return await self._propose(VmWish, plan_vm, wish)

    def overview(self) -> str:
        """What became of the recent proposals, so that an AI does not rely on what was said earlier."""
        lines = [f"- {', '.join(proposal.names)} ({proposal.action.label}): {STATES[proposal.state]}"
                 for proposal in self._service.recent()[:PROPOSALS_TOLD]]
        return "\nDe stand van de voorstellen op dit moment, nieuwste eerst:\n" + "\n".join(lines) if lines else ""

    async def machines(self) -> dict:
        writer = self._service.writer
        found = await manageable(writer, await writer.resources())
        return {"beheerbaar": [{"naam": item.get("name"), "nummer": item["vmid"], "status": item.get("status"),
                                "geheugenMb": item.get("maxmem", 0) // BYTES_PER_MB, "processors": item.get("maxcpu"),
                                "tags": current_tags(item), "mag": abilities}
                               for item, abilities in found],
                "toegelatenVlans": sorted(writer.vlans)}

    async def propose_power(self, machines: list[str], actie: str) -> dict:
        return await self._propose(PowerWish, plan_power, {"machines": machines, "command": actie})

    async def propose_change(self, machine: str, geheugen_mb: int | None = None, processors: int | None = None) -> dict:
        wish = {"machine": machine, "memory_mb": geheugen_mb, "cores": processors}
        return await self._propose(ChangeWish, plan_change, wish)

    async def propose_delete(self, machines: list[str]) -> dict:
        def plan(wish: DeleteWish, writer):
            return plan_delete(wish, writer, self._service.made)

        return await self._propose(DeleteWish, plan, {"machines": machines})

    async def propose_tags(self, machines: list[str], toevoegen: list[str] | None = None,
                           weghalen: list[str] | None = None) -> dict:
        wish = {"machines": machines, "add": toevoegen or [], "remove": weghalen or []}
        return await self._propose(TagsWish, plan_tags, wish)

    async def propose_vlan(self, machines: list[str], vlan: int, netwerkkaart: str = "net0") -> dict:
        return await self._propose(VlanWish, plan_vlan, {"machines": machines, "vlan": vlan, "card": netwerkkaart})

    async def propose_snapshot(self, machines: list[str], naam: str = "") -> dict:
        return await self._propose(SnapshotWish, plan_snapshot, {"machines": machines, "name": naam})

    async def propose_backup(self, machines: list[str]) -> dict:
        return await self._propose(BackupWish, plan_backup, {"machines": machines})

    async def snapshots(self, machine: str) -> dict:
        writer = self._service.writer
        found, _ = await find_machine(writer, await writer.resources(), machine, ("VM.Snapshot",))
        return {"momentopnames": [{"naam": name, "gemaakt": moment(item.get("snaptime", 0)),
                                   "omschrijving": item.get("description", "").strip()}
                                  for name, item in (await snapshots_of(writer, found)).items()]}

    async def propose_disk(self, machine: str, grootte_gb: int) -> dict:
        return await self._propose(DiskWish, plan_disk, {"machine": machine, "size_gb": grootte_gb})

    async def propose_rollback(self, machine: str, momentopname: str) -> dict:
        return await self._propose(RollbackWish, plan_rollback, {"machine": machine, "snapshot": momentopname})

    async def propose_script(self, machine: str, script: str, uitleg: str = "") -> dict:
        wish = {"machine": machine, "script": script, "explanation": uitleg}
        return await self._propose(ExistingScriptWish, self.plan_script, wish)

    async def plan_script(self, wish: ExistingScriptWish, writer) -> dict:
        return await plan_existing_script(wish, writer, self._service.reach.script_key)

    async def state(self, voorstel_id: str) -> dict:
        # Without what scripts printed: that is for the person who approved.
        hidden = {"results": {"__all__": {"output", "address", "console"}}}
        return self._service.get(voorstel_id).model_dump(by_alias=True, exclude=hidden)

    async def _propose(self, wish_type, plan, values: dict) -> dict:
        try:
            wish = wish_type(**values)
        except ValidationError as error:
            raise Refusal(INVALID) from error
        return await self.propose(wish, plan)

    async def propose(self, wish, plan) -> dict:
        """Plans a checked wish and keeps it until a person decides."""
        writer = self._service.writer
        planned = await numbered(await plan(wish, writer), getattr(wish, "first_id", None), writer)
        # Only a wish for new machines has tags of its own.
        planned = tagged(planned, getattr(wish, "tags", [])) if hasattr(wish, "first_id") else planned
        planned = with_measured_duration(planned, self._service.times, writer.limits.parallel)
        site = await self._service.site.find() if self._service.site else None
        proposal = await self._service.add(planned, self._asked_by, site.name if site else "", self._asking)
        return {"voorstel": proposal.model_dump(by_alias=True), "letOp": WAITING}
