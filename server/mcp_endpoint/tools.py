"""What Claude can ask the monitor. No tool changes anything; at most one makes a proposal."""

from typing import Callable, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from actions.proposal.service import ActionService
from assistant.clock import location_clocks, read_clock
from insights.trends import Trends
from mcp_endpoint import summaries
from mcp_endpoint.action_tools import add_action_tools
from mcp_endpoint.insight_tools import add_insight_tools
from mcp_endpoint.manage_tools import add_manage_tools
from mcp_endpoint.more_tools import add_more_tools
from sites.snapshot import SiteSnapshot

READ_ONLY = ToolAnnotations(read_only_hint=True)


def create_server(snapshot: SiteSnapshot, actions: ActionService | None = None,
                  trends: Trends | None = None) -> MCPServer:
    server = MCPServer("proxmox-monitor")

    def current_sites() -> list[dict]:
        return [site.model_dump(by_alias=True, mode="json") for site in snapshot.sites()]

    def answer(summarize: Callable[..., list[dict]], *filters: str | None) -> list[dict]:
        try:
            return summarize(current_sites(), *filters)
        except summaries.UnknownSite as error:
            raise ToolError(str(error)) from error

    @server.tool(name="locaties", annotations=READ_ONLY)
    def list_locations() -> list[dict]:
        """Alle locaties met hun servers, opslag, aantal VM's en containers en aantal problemen."""
        return answer(summaries.locations)

    @server.tool(name="problemen", annotations=READ_ONLY)
    def list_problems(locatie: str | None = None) -> list[dict]:
        """Wat er nu aandacht vraagt, met advies. Zonder locatie: overal."""
        return answer(summaries.problems, locatie)

    @server.tool(name="gasten", annotations=READ_ONLY)
    def list_guests(locatie: str | None = None, status: Literal["running", "stopped"] | None = None) -> list[dict]:
        """De VM's en containers met status, belasting (0-1), netwerk en tags. Te filteren op locatie
        en op status: running (aan) of stopped (uit)."""
        return answer(summaries.guests, locatie, status)

    @server.tool(name="hardware", annotations=READ_ONLY)
    def show_hardware(locatie: str | None = None) -> list[dict]:
        """Schijven, ZFS-pools, back-ups, servergegevens en mislukte taken per locatie. skippedBackup is bewust
        zonder back-up (tag no-backup); een mislukte taak met redoneAt is daarna alsnog gelukt."""
        return answer(summaries.hardware, locatie)

    @server.tool(name="klok", annotations=READ_ONLY)
    def show_clock() -> dict:
        """De datum, de weekdag en het uur van dit moment: in UTC en op elke locatie."""
        return {"utc": read_clock(0), "locaties": location_clocks(snapshot.sites())}

    if trends:
        add_insight_tools(server, trends, current_sites)
    if actions:
        add_action_tools(server, actions)
        add_manage_tools(server, actions)
        add_more_tools(server, actions)
    return server
