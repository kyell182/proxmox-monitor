"""Serves the tools at /mcp, behind the read key."""

from typing import Callable, ContextManager

from fastapi import FastAPI
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import JSONResponse
from starlette.routing import Route
from starlette.types import ASGIApp, Receive, Scope, Send

from actions.proposal.service import ActionService
from auth.dependencies import is_read_key
from insights.trends import Trends
from mcp_endpoint.tools import create_server
from sites.snapshot import SiteSnapshot

MCP_PATH = "/mcp"


class ReadKeyGuard:
    def __init__(self, inner: ASGIApp, read_key: str) -> None:
        self._inner = inner
        self._read_key = read_key

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        authorization = dict(scope["headers"]).get(b"authorization", b"").decode("latin-1")
        if not is_read_key(authorization, self._read_key):
            await JSONResponse({"detail": "Leessleutel ontbreekt of klopt niet"}, status_code=401)(scope, receive, send)
            return
        await self._inner(scope, receive, send)


def add_mcp(app: FastAPI, snapshot: SiteSnapshot, read_key: str,
            actions: ActionService | None = None, trends: Trends | None = None) -> Callable[[], ContextManager]:
    """Adds the endpoint and returns what has to run for as long as the app does."""
    server = create_server(snapshot, actions, trends)
    # The guard against DNS rebinding only knows fixed host names. The key already stops a
    # web page from using this address, and the name of the monitor differs per installation.
    security = TransportSecuritySettings(enable_dns_rebinding_protection=False)
    mcp_app = server.streamable_http_app(stateless_http=True, json_response=True, transport_security=security)
    app.router.routes.append(Route(MCP_PATH, endpoint=ReadKeyGuard(mcp_app.routes[0].endpoint, read_key)))
    return server.session_manager.run
