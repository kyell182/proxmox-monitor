"""What an AI may call, over MCP and from the assistant alike. There is deliberately nothing here
that approves or carries out a proposal."""

from pydantic import ValidationError

from actions import limits
from actions.kinds.clone import CloneWish, plan_clone, templates_in
from actions.kinds.container import ContainerWish, plan_container
from actions.planning import Refusal
from actions.service import ActionService

WAITING = "Er is nog niets veranderd. Een beheerder moet dit binnen 10 minuten goedkeuren in de webpagina, onder Voorstellen."
INVALID = (f"Ongeldige waarde: aantal 1-{limits.MAX_MACHINES}, naam in kleine letters, cijfers en streepjes, geheugen "
           f"{limits.MIN_MEMORY_MB}-{limits.MAX_MEMORY_MB} MB, processors 1-{limits.MAX_CORES}, "
           f"schijf {limits.MIN_DISK_GB}-{limits.MAX_DISK_GB} GB.")


class AiActions:
    def __init__(self, service: ActionService, asked_by: str) -> None:
        self._service = service
        self._asked_by = asked_by

    async def templates(self) -> dict:
        writer = self._service.writer
        resources = await writer.resources()
        return {
            "klaarSjablonen": [template.model_dump(by_alias=True) for template in templates_in(resources, writer.pool)],
            "besturingssystemen": sorted(volume.rsplit("/", 1)[-1] for volume in await writer.os_templates(resources)),
        }

    async def propose_copies(self, sjabloon: str, aantal: int, naam: str, geheugen_mb: int | None = None,
                             processors: int | None = None, starten: bool = True) -> dict:
        wish = {"template": sjabloon, "count": aantal, "name": naam, "memory_mb": geheugen_mb, "cores": processors, "start": starten}
        return await self._propose(CloneWish, plan_clone, wish)

    async def propose_containers(self, besturingssysteem: str, aantal: int, naam: str, geheugen_mb: int = 1024,
                                 processors: int = 1, schijf_gb: int = 8, vlan: int | None = None, starten: bool = True) -> dict:
        wish = {"os_template": besturingssysteem, "count": aantal, "name": naam, "memory_mb": geheugen_mb,
                "cores": processors, "disk_gb": schijf_gb, "vlan": vlan, "start": starten}
        return await self._propose(ContainerWish, plan_container, wish)

    async def state(self, voorstel_id: str) -> dict:
        return self._service.get(voorstel_id).model_dump(by_alias=True)

    async def _propose(self, wish_type, plan, values: dict) -> dict:
        try:
            wish = wish_type(**values)
        except ValidationError as error:
            raise Refusal(INVALID) from error
        proposal = self._service.add(await plan(wish, self._service.writer), self._asked_by)
        return {"voorstel": proposal.model_dump(by_alias=True), "letOp": WAITING}
