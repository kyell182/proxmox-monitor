"""The tools of `ai_catalogue`, offered over MCP. Refusals reach the AI as a tool error it can act on."""

from functools import wraps
from operator import attrgetter

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from actions.ai_catalogue import AI_TOOLS, DESTROYS, PROPOSES, READS
from actions.ai_tools import AiActions
from actions.proposal.service import ActionService
from actions.rules.planning import Refusal

ANNOTATIONS = {READS: ToolAnnotations(read_only_hint=True),
               PROPOSES: ToolAnnotations(read_only_hint=False, destructive_hint=False),
               DESTROYS: ToolAnnotations(read_only_hint=False, destructive_hint=True)}


def _answering(call):
    """Keeps the signature, from which MCP reads the arguments."""

    @wraps(call)
    async def answer(*args, **kwargs):
        try:
            return await call(*args, **kwargs)
        except (Refusal, RuntimeError) as error:
            raise ToolError(str(error)) from error

    return answer


def add_action_tools(server: MCPServer, service: ActionService) -> None:
    actions = AiActions(service, "MCP")
    for tool in AI_TOOLS:
        register = server.tool(name=tool.name, description=tool.description, annotations=ANNOTATIONS[tool.effect])
        register(_answering(attrgetter(tool.method)(actions)))
