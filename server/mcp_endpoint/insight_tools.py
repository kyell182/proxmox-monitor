"""The past and the traffic between machines, offered over MCP."""

from typing import Awaitable, Callable, Literal

import httpx
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from insights.flows import traffic
from insights.trends import InsightRefused, Trends
from mcp_endpoint import summaries

READ_ONLY = ToolAnnotations(read_only_hint=True)
Period = Literal["uur", "dag", "week", "maand", "jaar"]


async def _answer(call: Awaitable):
    try:
        return await call
    except (InsightRefused, summaries.UnknownSite, httpx.HTTPError) as error:
        raise ToolError(str(error)) from error


def add_insight_tools(server: MCPServer, trends: Trends, sites: Callable[[], list[dict]]) -> None:
    @server.tool(name="verloop", annotations=READ_ONLY)
    async def course(locatie: str | None = None, periode: Period = "dag", namen: list[str] | None = None) -> dict:
        """Gemiddelde en hoogste belasting, geheugen, opslag en verkeer over een periode, met een schatting
        wanneer de opslag vol is. Met namen: per machine of server."""
        return await _answer(trends.course(sites(), locatie, periode, namen))

    @server.tool(name="ranglijst", annotations=READ_ONLY)
    async def ranking(locatie: str | None = None, periode: Period = "dag",
                      op: Literal["processor", "geheugen", "verkeer"] = "processor") -> dict:
        """Welke machines in een periode het meest gebruikten, de drukste eerst."""
        return await _answer(trends.ranking(sites(), locatie, periode, op))

    @server.tool(name="verkeer_tussen_machines", annotations=READ_ONLY)
    def flows(locatie: str | None = None) -> list[dict]:
        """Welke machines nu met elkaar praten en hoeveel."""
        try:
            return traffic(sites(), locatie)
        except summaries.UnknownSite as error:
            raise ToolError(str(error)) from error
