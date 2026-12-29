"""What an AI may propose for a location with an agent: the same tools, asked of that agent."""

from actions.ai_tools import KINDS, PROPOSALS_TOLD, STATES, WAITING
from actions.rules.planning import Refusal
from remote.proposals import RemoteProposals
from review.asking import Asking
from sites.model import Site

# The agent decides what it does of this. Alert rules and limits live in the monitor itself.
TOOLS = frozenset({"beheerbare_machines", "voorstel_status", "momentopnames", "stel_aan_uit_voor", "stel_wijziging_voor",
                   "stel_momentopname_voor", "stel_backup_voor", "stel_terugzetten_voor",
                   "stel_vlan_voor", "stel_schijf_voor", "stel_tags_voor", "stel_verwijderen_voor", "stel_script_voor",
                   "sjablonen", "stel_kopieen_voor", "stel_containers_voor", "stel_vms_voor"})


class RemoteAiActions:
    tool_names = TOOLS

    def __init__(self, proposals: RemoteProposals, site: Site, asked_by: str, asking: Asking | None = None) -> None:
        self._proposals = proposals
        self._site = site
        self._asked_by = asked_by
        self._asking = asking

    def for_question(self, asking: Asking) -> "RemoteAiActions":
        return RemoteAiActions(self._proposals, self._site, self._asked_by, asking)

    async def machines(self) -> dict:
        return await self._call("machines", {})

    async def snapshots(self, **arguments) -> dict:
        return await self._call("snapshots", arguments)

    async def propose_power(self, **arguments) -> dict:
        return await self._propose("propose_power", arguments)

    async def propose_change(self, **arguments) -> dict:
        return await self._propose("propose_change", arguments)

    async def propose_vlan(self, **arguments) -> dict:
        return await self._propose("propose_vlan", arguments)

    async def propose_snapshot(self, **arguments) -> dict:
        return await self._propose("propose_snapshot", arguments)

    async def propose_backup(self, **arguments) -> dict:
        return await self._propose("propose_backup", arguments)

    async def propose_rollback(self, **arguments) -> dict:
        return await self._propose("propose_rollback", arguments)

    async def templates(self) -> dict:
        return await self._call("templates", {})

    async def propose_copies(self, **arguments) -> dict:
        return await self._propose("propose_copies", arguments)

    async def propose_containers(self, **arguments) -> dict:
        return await self._propose("propose_containers", arguments)

    async def propose_vms(self, **arguments) -> dict:
        return await self._propose("propose_vms", arguments)

    async def propose_disk(self, **arguments) -> dict:
        return await self._propose("propose_disk", arguments)

    async def propose_tags(self, **arguments) -> dict:
        return await self._propose("propose_tags", arguments)

    async def propose_delete(self, **arguments) -> dict:
        return await self._propose("propose_delete", arguments)

    async def propose_script(self, **arguments) -> dict:
        return await self._propose("propose_script", arguments)

    async def state(self, voorstel_id: str) -> dict:
        hidden = {"results": {"__all__": {"output", "address", "console"}}}
        proposal = self._proposals.get(voorstel_id)
        if proposal.location != self._site.name:
            raise Refusal("Dit voorstel bestaat niet.")
        return proposal.model_dump(by_alias=True, exclude=hidden)

    def overview(self) -> str:
        own = [proposal for proposal in self._proposals.recent() if proposal.location == self._site.name]
        lines = [f"- {', '.join(proposal.names)} ({KINDS[proposal.action.kind]}): {STATES[proposal.state]}"
                 for proposal in own[:PROPOSALS_TOLD]]
        return "\nDe stand van de voorstellen op dit moment, nieuwste eerst:\n" + "\n".join(lines) if lines else ""

    async def _call(self, method: str, arguments: dict) -> dict:
        command = {"type": "call", "method": method, "arguments": arguments, "askedBy": self._asked_by}
        return await self._proposals.ask(self._site.id, command)

    async def _propose(self, method: str, arguments: dict) -> dict:
        planned = (await self._call(method, arguments)).get("voorstel")
        if not planned:
            raise Refusal("De agent stuurde geen voorstel terug.")
        proposal = await self._proposals.keep(self._site, planned, self._asked_by, self._asking)
        return {"voorstel": proposal.model_dump(by_alias=True), "letOp": WAITING}
