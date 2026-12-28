"""What the model may look up, without addresses and serial numbers, and what it may propose."""

import json
from operator import attrgetter

import httpx

from actions.ai_tools import AiActions
from actions.rules.planning import Refusal
from assistant import clock
from assistant.action_definitions import ACTION_DEFINITIONS
from insights import tools as insight_tools
from insights.trends import InsightRefused, Trends
from mcp_endpoint import summaries
from review.asking import Asking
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
    _tool("gasten", "De VM's en containers met status, wat ze kregen (cores, geheugen, schijf), belasting (0-1), netwerk en tags.", {**LOCATION, **STATUS}),
    _tool("hardware", "Schijven, ZFS-pools, back-ups, servergegevens en mislukte taken. skippedBackup is bewust zonder back-up (tag no-backup) en is geen probleem; een mislukte taak met redoneAt is daarna alsnog gelukt.", LOCATION),
]
_HANDLERS = {
    "locaties": (summaries.locations, ()),
    "problemen": (summaries.problems, ("locatie",)),
    "gasten": (summaries.guests, ("locatie", "status")),
    "hardware": (summaries.hardware, ("locatie",)),
}


# Which method of the actions answers each proposing tool.
ACTION_METHODS = {
    "sjablonen": "templates",
    "stel_kopieen_voor": "propose_copies",
    "stel_containers_voor": "propose_containers",
    "stel_vms_voor": "propose_vms",
    "voorstel_status": "state",
    "beheerbare_machines": "machines",
    "stel_aan_uit_voor": "propose_power",
    "stel_wijziging_voor": "propose_change",
    "stel_verwijderen_voor": "propose_delete",
    "stel_tags_voor": "propose_tags",
    "stel_vlan_voor": "propose_vlan",
    "stel_momentopname_voor": "propose_snapshot",
    "stel_backup_voor": "propose_backup",
    "momentopnames": "snapshots",
    "stel_schijf_voor": "propose_disk",
    "stel_terugzetten_voor": "propose_rollback",
    "stel_script_voor": "propose_script",
    "meldregels": "monitor.overview",
    "stel_meldregel_voor": "monitor.propose_rule",
    "stel_grenzen_voor": "monitor.propose_thresholds",
}


def _handlers(actions) -> dict:
    """Everything these actions can do; a location with an agent offers only part of it."""
    offered = getattr(actions, "tool_names", None) or ACTION_METHODS
    return {tool: attrgetter(method)(actions) for tool, method in ACTION_METHODS.items() if tool in offered}


def _without_hidden(value):
    if isinstance(value, dict):
        return {key: _without_hidden(item) for key, item in value.items() if key not in HIDDEN_FIELDS}
    if isinstance(value, list):
        return [_without_hidden(item) for item in value]
    return value


class Toolbox:
    def __init__(self, snapshot: SiteSnapshot, actions: AiActions | None = None, site_id: str | None = None,
                 may_propose: bool = True, note: str = "", trends: Trends | None = None, utc_offset: int = 0) -> None:
        self._utc_offset = utc_offset
        self._trends = trends
        self._snapshot = snapshot
        self._ai_actions = actions
        # With a location chosen on the page the model cannot look or propose elsewhere.
        self._site_id = site_id
        self._may_propose = may_propose and actions is not None
        self._note = note
        self._actions = _handlers(actions) if self._may_propose else {}
        reading = DEFINITIONS + [clock.DEFINITION] + (insight_tools.DEFINITIONS if trends else [])
        self.definitions = reading + [tool for tool in ACTION_DEFINITIONS if tool["function"]["name"] in self._actions]

    def narrowed(self, site_id: str | None, may_propose: bool, note: str, actions=None, utc_offset: int = 0) -> "Toolbox":
        """The same tools for one question, about one location; `actions` when that location has its own."""
        return Toolbox(self._snapshot, actions or self._ai_actions, site_id, may_propose, note, self._trends, utc_offset)

    def asked(self, questions: list[str]) -> "Toolbox":
        """The same tools, knowing what the person asked, which the reviewer holds proposals against."""
        if not self._ai_actions:
            return self
        actions = self._ai_actions.for_question(Asking.about(questions))
        return Toolbox(self._snapshot, actions, self._site_id, self._may_propose, self._note, self._trends, self._utc_offset)

    @property
    def proposes(self) -> bool:
        return self._ai_actions is not None

    def context(self) -> str:
        """What the model should know before every question."""
        overview = self._ai_actions.overview() if self._may_propose else ""
        return self._note + overview

    async def run(self, name: str, arguments: str) -> str:
        """The answer as text. A mistake of the model is answered too, so that it can try again."""
        if name in self._actions:
            return await self._act(name, arguments)
        if name == clock.NAME:
            return self._tell_time()
        if self._trends and name in insight_tools.NAMES:
            return await self._look_back(name, arguments)
        if name not in _HANDLERS:
            return f"Onbekend gereedschap: {name}"
        summarize, parameters = _HANDLERS[name]
        try:
            given, sites = self._asked(arguments)
            answer = summarize(sites, *(given.get(parameter) for parameter in parameters))
        except (ValueError, AttributeError) as error:
            return f"Ongeldige argumenten: {error}"
        except summaries.UnknownSite as error:
            return str(error)
        return json.dumps(_without_hidden(answer), ensure_ascii=False)

    def _tell_time(self) -> str:
        sites = [site for site in self._snapshot.sites() if self._site_id in (None, site.id)]
        told = {"gebruiker": clock.read_clock(self._utc_offset), "locaties": clock.location_clocks(sites)}
        return json.dumps(told, ensure_ascii=False)

    def _asked(self, arguments: str) -> tuple[dict, list[dict]]:
        """What the model asked for and the sites it may look at."""
        given = json.loads(arguments or "{}")
        if self._site_id:
            given.pop("locatie", None)
        sites = [site.model_dump(by_alias=True, mode="json") for site in self._snapshot.sites()
                 if self._site_id in (None, site.id)]
        return given, sites

    async def _look_back(self, name: str, arguments: str) -> str:
        try:
            given, sites = self._asked(arguments)
            answer = await insight_tools.run_insight(self._trends, name, sites, given)
        except (ValueError, TypeError, AttributeError) as error:
            return f"Ongeldige argumenten: {error}"
        except (InsightRefused, summaries.UnknownSite, httpx.HTTPError) as error:
            return str(error)
        return json.dumps(answer, ensure_ascii=False)

    async def _act(self, name: str, arguments: str) -> str:
        try:
            answer = await self._actions[name](**json.loads(arguments or "{}"))
        except (ValueError, TypeError) as error:
            return f"Ongeldige argumenten: {error}"
        except (Refusal, RuntimeError, httpx.HTTPError) as error:
            return str(error)
        return json.dumps(answer, ensure_ascii=False)
