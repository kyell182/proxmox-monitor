"""The reading tools about the past and about traffic, as the model of the assistant is told about them."""

from insights.flows import traffic
from insights.trends import PERIODS, RANKED, Trends

LOCATION = {"locatie": {"type": "string", "description": "Naam van een locatie; weglaten als er één is."}}
PERIOD = {"periode": {"type": "string", "enum": list(PERIODS), "description": "Standaard dag."}}


def _tool(name: str, description: str, properties: dict) -> dict:
    parameters = {"type": "object", "properties": properties, "additionalProperties": False}
    return {"type": "function", "function": {"name": name, "description": description, "parameters": parameters}}


DEFINITIONS = [
    _tool("verloop", "Gemiddelde en hoogste belasting, geheugen, opslag en verkeer over een periode, met een schatting "
          "wanneer de opslag vol is. Met namen: per machine of server.",
          {**LOCATION, **PERIOD, "namen": {"type": "array", "items": {"type": "string"}}}),
    _tool("ranglijst", "Welke machines in een periode het meest gebruikten, de drukste eerst.",
          {**LOCATION, **PERIOD, "op": {"type": "string", "enum": list(RANKED)}}),
    _tool("verkeer_tussen_machines", "Welke machines nu met elkaar praten en hoeveel.", LOCATION),
]
NAMES = tuple(definition["function"]["name"] for definition in DEFINITIONS)


async def run_insight(trends: Trends, name: str, sites: list[dict], given: dict):
    location, period = given.get("locatie"), given.get("periode") or "dag"
    if name == "verloop":
        return await trends.course(sites, location, period, given.get("namen"))
    if name == "ranglijst":
        return await trends.ranking(sites, location, period, given.get("op") or "processor")
    return traffic(sites, location)
