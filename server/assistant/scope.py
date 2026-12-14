"""The conversation for the location the person is looking at. What can be proposed there is decided
here, not by the model."""

from actions.cluster.location import ActionSite
from assistant.chat_client import ChatClient
from assistant.conversation import Conversation
from assistant.model import Location
from assistant.toolbox import Toolbox
from remote.ai_tools import RemoteAiActions
from remote.proposals import RemoteProposals
from sites.model import Site
from sites.snapshot import SiteSnapshot

ONE = " De gebruiker kijkt nu naar de locatie '{name}'; al je gereedschap gaat alleen daarover. Eerdere antwoorden kunnen over een andere locatie gaan."
ALL = " De gebruiker kijkt naar alle locaties."
ELSEWHERE = " Hier kun je niets voorstellen of uitvoeren; dat kan alleen bij de locatie '{name}'. Zeg dat als erom gevraagd wordt."
CHOOSE = " Voor een voorstel kiest de gebruiker eerst boven dit venster de locatie '{name}'; zeg dat als om een wijziging gevraagd wordt."
AT_A_DISTANCE = (" Deze locatie heeft een agent. Voorstellen kan hier alleen voor aan en uit, geheugen en processors, "
                 "momentopnames (maken en terugzetten) en back-up; de rest doet de gebruiker zelf in Proxmox.")
UNKNOWN = " Voorstellen kan nu niet: de monitor weet niet bij welke locatie de opdrachten horen (instelling ACTIONS_SITE_ID). Zeg dat als erom gevraagd wordt."


class UnknownLocation(Exception):
    pass


class LocationScope:
    def __init__(self, toolbox: Toolbox, snapshot: SiteSnapshot, site: ActionSite | None,
                 remote: RemoteProposals | None = None) -> None:
        self._remote = remote
        self._toolbox = toolbox
        self._snapshot = snapshot
        self._site = site

    async def locations(self) -> list[Location]:
        target = await self._target()
        return [Location(id=site.id, name=site.name,
                         can_propose=bool(target and site.id == target.id) or self._has_listening_agent(site.id))
                for site in self._snapshot.sites()]

    async def conversation(self, client: ChatClient, wanted: str | None, utc_offset: int = 0) -> Conversation:
        sites = self._snapshot.sites()
        chosen = next((site for site in sites if site.id == wanted), None)
        if wanted and not chosen:
            raise UnknownLocation(wanted)
        # With one location there is nothing to choose.
        chosen = chosen or (sites[0] if len(sites) == 1 else None)
        target = await self._target()
        is_own = bool(chosen and target and chosen.id == target.id)
        agent = None
        if chosen and not is_own and self._has_listening_agent(chosen.id):
            agent = RemoteAiActions(self._remote, chosen, "assistent")
        note = ONE.format(name=chosen.name) if chosen else ALL
        if agent:
            note += AT_A_DISTANCE
        elif self._site and not is_own:
            note += self._why_not(chosen, target)
        toolbox = self._toolbox.narrowed(chosen.id if chosen else None, is_own or agent is not None, note, agent, utc_offset)
        return Conversation(client, toolbox)

    def _has_listening_agent(self, site_id: str) -> bool:
        return bool(self._remote) and self._remote.queue.is_listening(site_id)

    async def _target(self) -> Site | None:
        return await self._site.find() if self._site else None

    @staticmethod
    def _why_not(chosen: Site | None, target: Site | None) -> str:
        if not target:
            return UNKNOWN
        return (ELSEWHERE if chosen else CHOOSE).format(name=target.name)
