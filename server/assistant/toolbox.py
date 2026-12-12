"""What the model may look up: the same four questions as MCP, without addresses and serial numbers."""

import json

from mcp_endpoint import summaries
from sites.snapshot import SiteSnapshot

HIDDEN_FIELDS = frozenset({"ip", "address", "serial"})
LOCATION = {"locatie": {"type": "string", "description": "Naam van een locatie; weglaten voor alle."}}
STATUS = {"status": {"type": "string", "enum": ["running", "stopped"], "description": "running (aan) of stopped (uit)."}}


def _tool(name: str, description: str, properties: dict) -> dict:
    parameters = {"type": "object", "properties": properties, "additionalProperties": False}
    return {"type": "function", "function": {"name": name, "description": description, "parameters": parameters}}


DEFINITIONS = [
    _tool("locaties", "Alle locaties met servers, opslag, aantal VM's en containers en aantal problemen.", {}),
    _tool("problemen", "Wat er nu aandacht vraagt, met advies.", LOCATION),
    _tool("gasten", "De VM's en containers met status, belasting (0-1), netwerk en tags.", {**LOCATION, **STATUS}),
    _tool("hardware", "Schijven, ZFS-pools, back-ups, servergegevens en mislukte taken.", LOCATION),
]
_HANDLERS = {
    "locaties": (summaries.locations, ()),
    "problemen": (summaries.problems, ("locatie",)),
    "gasten": (summaries.guests, ("locatie", "status")),
    "hardware": (summaries.hardware, ("locatie",)),
}


def _without_hidden(value):
    if isinstance(value, dict):
        return {key: _without_hidden(item) for key, item in value.items() if key not in HIDDEN_FIELDS}
    if isinstance(value, list):
        return [_without_hidden(item) for item in value]
    return value


class Toolbox:
    def __init__(self, snapshot: SiteSnapshot) -> None:
        self._snapshot = snapshot

    def run(self, name: str, arguments: str) -> str:
        """The answer as text. A mistake of the model is answered too, so that it can try again."""
        if name not in _HANDLERS:
            return f"Onbekend gereedschap: {name}"
        summarize, parameters = _HANDLERS[name]
        try:
            given = json.loads(arguments or "{}")
            sites = [site.model_dump(by_alias=True, mode="json") for site in self._snapshot.sites()]
            answer = summarize(sites, *(given.get(parameter) for parameter in parameters))
        except (ValueError, AttributeError) as error:
            return f"Ongeldige argumenten: {error}"
        except summaries.UnknownSite as error:
            return str(error)
        return json.dumps(_without_hidden(answer), ensure_ascii=False)
