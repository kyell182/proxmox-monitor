"""Proposing something for existing machines, offered over MCP."""

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from actions.ai_tools import AiActions
from actions.proposal.service import ActionService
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

    @server.tool(name="stel_tags_voor", annotations=PROPOSES)
    async def propose_tags(machines: list[str], toevoegen: list[str] | None = None,
                           weghalen: list[str] | None = None) -> dict:
        """Stelt voor om tags van bestaande machines toe te voegen of weg te halen (niet die met ai-). Doet
        niets: een beheerder keurt het eerst goed."""
        return await answer(actions.propose_tags(machines, toevoegen, weghalen))

    @server.tool(name="stel_vlan_voor", annotations=DELETES)
    async def propose_vlan(machines: list[str], vlan: int, netwerkkaart: str = "net0") -> dict:
        """Stelt voor om bestaande machines in een ander VLAN te zetten (vlan 0 = geen VLAN). Alleen de VLAN's
        uit beheerbare_machines mogen. Doet niets: een beheerder keurt het eerst goed."""
        return await answer(actions.propose_vlan(machines, vlan, netwerkkaart))

    @server.tool(name="stel_momentopname_voor", annotations=PROPOSES)
    async def propose_snapshot(machines: list[str], naam: str = "") -> dict:
        """Stelt voor om een momentopname (snapshot) van machines te maken, bijvoorbeeld voor een wijziging.
        Doet niets: een beheerder keurt het eerst goed."""
        return await answer(actions.propose_snapshot(machines, naam))

    @server.tool(name="stel_backup_voor", annotations=PROPOSES)
    async def propose_backup(machines: list[str]) -> dict:
        """Stelt voor om nu een back-up van machines te maken. Doet niets: een beheerder keurt het eerst goed."""
        return await answer(actions.propose_backup(machines))
