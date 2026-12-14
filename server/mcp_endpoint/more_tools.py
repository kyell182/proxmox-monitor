"""Disks, snapshots, scripts and the monitor's own rules, offered over MCP."""

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from actions.ai_tools import AiActions
from actions.proposal.service import ActionService
from mcp_endpoint.action_tools import PROPOSES, READ_ONLY, answer

DESTROYS = ToolAnnotations(read_only_hint=False, destructive_hint=True)


def add_more_tools(server: MCPServer, service: ActionService) -> None:
    actions = AiActions(service, "MCP")

    @server.tool(name="momentopnames", annotations=READ_ONLY)
    async def list_snapshots(machine: str) -> dict:
        """De momentopnames (snapshots) van een machine."""
        return await answer(actions.snapshots(machine))

    @server.tool(name="stel_schijf_voor", annotations=PROPOSES)
    async def propose_disk(machine: str, grootte_gb: int) -> dict:
        """Stelt voor om de schijf van een machine groter te maken (grootte_gb is de nieuwe totale grootte).
        Doet niets: een beheerder keurt het eerst goed."""
        return await answer(actions.propose_disk(machine, grootte_gb))

    @server.tool(name="stel_terugzetten_voor", annotations=DESTROYS)
    async def propose_rollback(machine: str, momentopname: str) -> dict:
        """Stelt voor om een machine terug te zetten naar een momentopname. Doet niets: een beheerder keurt het
        eerst goed."""
        return await answer(actions.propose_rollback(machine, momentopname))

    @server.tool(name="stel_script_voor", annotations=DESTROYS)
    async def propose_script(machine: str, script: str, uitleg: str = "") -> dict:
        """Stelt voor om een bash-script te draaien in een bestaande container met de tag ai-scripts. Doet niets:
        een beheerder leest het script en keurt het eerst goed."""
        return await answer(actions.propose_script(machine, script, uitleg))

    @server.tool(name="meldregels", annotations=READ_ONLY)
    async def list_rules() -> dict:
        """De meldregels en grenzen van de monitor."""
        return await answer(actions.monitor.overview())

    @server.tool(name="stel_meldregel_voor", annotations=PROPOSES)
    async def propose_rule(naam: str, soorten: list[str], locaties: list[str] | None = None,
                           tags: list[str] | None = None, na_minuten: int = 5, ook_opgelost: bool = True,
                           mail: bool = True, webhook: bool = False, aan: bool = True) -> dict:
        """Stelt een meldregel voor (bestaat de naam al, dan wijzigt die). soorten zijn onder meer
        always_on_stopped, guest_stopped, disk_failing, storage_high, memory_high, node_offline. E-mailadressen
        komen uit de bestaande regels. Doet niets: een beheerder keurt het eerst goed."""
        return await answer(actions.monitor.propose_rule(
            naam, soorten, locaties, tags, na_minuten, ook_opgelost, mail, webhook, aan))

    @server.tool(name="stel_grenzen_voor", annotations=PROPOSES)
    async def propose_thresholds(geheugen_procent: int | None = None, opslag_procent: int | None = None) -> dict:
        """Stelt voor vanaf welk percentage (50-100) geheugen of opslag als vol gemeld wordt. Doet niets."""
        return await answer(actions.monitor.propose_thresholds(geheugen_procent, opslag_procent))
