"""Proposing something for existing machines, offered over MCP."""

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from actions.ai_tools import AiActions
from actions.service import ActionService
from mcp_endpoint.action_tools import PROPOSES, READ_ONLY, answer


DELETES = ToolAnnotations(read_only_hint=False, destructive_hint=True)


def add_manage_tools(server: MCPServer, service: ActionService) -> None:
    actions = AiActions(service, "MCP")

    @server.tool(name="beheerbare_machines", annotations=READ_ONLY)
    async def list_manageable() -> dict:
        """De bestaande machines die de AI mag voorstellen te beheren."""
        return await answer(actions.machines())

    @server.tool(name="stel_aan_uit_voor", annotations=PROPOSES)
    async def propose_power(machines: list[str], actie: str) -> dict:
        """Stelt voor om machines te starten, af te sluiten, te herstarten of hard uit te zetten (actie:
        starten, afsluiten, herstarten, hard_uitzetten). Doet niets: een beheerder keurt het eerst goed."""
        return await answer(actions.propose_power(machines, actie))

    @server.tool(name="stel_wijziging_voor", annotations=PROPOSES)
    async def propose_change(machine: str, geheugen_mb: int | None = None, processors: int | None = None) -> dict:
        """Stelt voor om geheugen of processors van een bestaande machine te veranderen. Verandert niets:
        een beheerder keurt het eerst goed."""
        return await answer(actions.propose_change(machine, geheugen_mb, processors))

    @server.tool(name="stel_verwijderen_voor", annotations=DELETES)
    async def propose_delete(machines: list[str]) -> dict:
        """Stelt voor om containers te verwijderen. Kan alleen bij containers die de monitor zelf maakte en
        die uit staan. Doet niets: een beheerder keurt het eerst goed."""
        return await answer(actions.propose_delete(machines))
