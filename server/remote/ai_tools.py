"""What an AI may propose for a location with an agent: the same tools, asked of that agent."""

from actions.ai_catalogue import AI_TOOLS, BY_METHOD, READS
from actions.ai_tools import PROPOSALS_TOLD, STATES, WAITING
from actions.rules.planning import Refusal
from remote.proposals import RemoteProposals
from review.asking import Asking
from sites.model import Site

# The agent decides what it does of this.
TOOLS = frozenset(tool.name for tool in AI_TOOLS if tool.remote)


class RemoteAiActions:
    tool_names = TOOLS

    def __init__(self, proposals: RemoteProposals, site: Site, asked_by: str, asking: Asking | None = None) -> None:
        self._proposals = proposals
        self._site = site
        self._asked_by = asked_by
        self._asking = asking

    def for_question(self, asking: Asking) -> "RemoteAiActions":
        return RemoteAiActions(self._proposals, self._site, self._asked_by, asking)

    def __getattr__(self, method: str):
        """The tools the agent answers: looking is asked of it, a proposal is also kept here."""
        tool = BY_METHOD.get(method)
        if tool is None or not tool.remote:
            raise AttributeError(method)
        ask = self._call if tool.effect == READS else self._propose

        async def answer(**arguments) -> dict:
            return await ask(method, arguments)

        return answer

    async def state(self, voorstel_id: str) -> dict:
        hidden = {"results": {"__all__": {"output", "address", "console"}}}
        proposal = self._proposals.get(voorstel_id)
        if proposal.location != self._site.name:
            raise Refusal("Dit voorstel bestaat niet.")
        return proposal.model_dump(by_alias=True, exclude=hidden)

    def overview(self) -> str:
        own = [proposal for proposal in self._proposals.recent() if proposal.location == self._site.name]
        lines = [f"- {', '.join(proposal.names)} ({proposal.action.label}): {STATES[proposal.state]}"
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
