"""The proposing tools, offered over MCP. Refusals reach the AI as a tool error it can act on."""

from typing import Any, Awaitable

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from actions.ai_tools import AiActions
from actions.proposal.service import ActionService
from actions.rules.planning import Refusal

READ_ONLY = ToolAnnotations(read_only_hint=True)
PROPOSES = ToolAnnotations(read_only_hint=False, destructive_hint=False)


async def answer(call: Awaitable[Any]) -> Any:
    try:
        return await call
    except (Refusal, RuntimeError) as error:
        raise ToolError(str(error)) from error


def add_action_tools(server: MCPServer, service: ActionService) -> None:
    actions = AiActions(service, "MCP")

    @server.tool(name="sjablonen", annotations=READ_ONLY)
    async def list_templates() -> dict:
        """Waarvan machines gemaakt kunnen worden: klaargemaakte sjablonen en besturingssystemen."""
        return await answer(actions.templates())

    @server.tool(name="stel_kopieen_voor", annotations=PROPOSES)
    async def propose_copies(sjabloon: str, aantal: int, naam: str, geheugen_mb: int | None = None,
                             processors: int | None = None, starten: bool = True, vast_ip: str = "",
                             gateway: str = "", dns: str = "") -> dict:
        """Stelt voor om een klaargemaakt sjabloon te kopiëren (namen: naam-01, naam-02, ...). Maakt niets
        aan: een beheerder keurt het voorstel eerst goed in de webpagina. vast_ip (zoals 192.168.0.50/24, buiten het
        DHCP-bereik) en gateway alleen als de gebruiker ze noemt."""
        return await answer(actions.propose_copies(sjabloon, aantal, naam, geheugen_mb, processors, starten,
                                                   vast_ip, gateway, dns))

    @server.tool(name="stel_vms_voor", annotations=PROPOSES)
    async def propose_vms(beeld: str, aantal: int, naam: str, geheugen_mb: int = 2048, processors: int = 2,
                          schijf_gb: int = 10, vlan: int | None = None, starten: bool = True, script: str = "",
                          uitleg: str = "", vast_ip: str = "", gateway: str = "", dns: str = "") -> dict:
        """Stelt voor om nieuwe Linux-VM's te maken uit een beeld (vmBeelden bij sjablonen). Gebruiker en
        wachtwoord typt de beheerder bij het goedkeuren. vast_ip (zoals 192.168.0.50/24, buiten het DHCP-bereik) en
        gateway alleen als de gebruiker ze noemt. Maakt niets aan."""
        return await answer(actions.propose_vms(beeld, aantal, naam, geheugen_mb, processors, schijf_gb, vlan,
                                                starten, script, uitleg, vast_ip, gateway, dns))

    @server.tool(name="stel_containers_voor", annotations=PROPOSES)
    async def propose_containers(besturingssysteem: str, aantal: int, naam: str, geheugen_mb: int = 1024,
                                 processors: int = 1, schijf_gb: int = 8, vlan: int | None = None, starten: bool = True,
                                 script: str = "", uitleg: str = "", vast_ip: str = "", gateway: str = "",
                                 dns: str = "") -> dict:
        """Stelt voor om nieuwe containers te maken met deze instellingen, vanaf een besturingssysteem zoals
        'debian-13'. Maakt niets aan: een beheerder keurt het voorstel eerst goed en kiest het wachtwoord.
        script: bash-script dat na het aanmaken als root in elke container draait (niet interactief; op Debian
        eerst apt-get update). uitleg: in gewone taal wat het doet. vast_ip (zoals 192.168.0.50/24, buiten het
        DHCP-bereik) en gateway alleen als de gebruiker ze noemt."""
        return await answer(actions.propose_containers(besturingssysteem, aantal, naam, geheugen_mb,
                                                        processors, schijf_gb, vlan, starten, script, uitleg,
                                                        vast_ip, gateway, dns))

    @server.tool(name="voorstel_status", annotations=READ_ONLY)
    async def proposal_state(voorstel_id: str) -> dict:
        """Of een voorstel nog wacht, goedgekeurd is en wat er gemaakt is."""
        return await answer(actions.state(voorstel_id))
