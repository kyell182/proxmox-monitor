"""The form for every location it can make machines at: the Proxmox of the monitor itself and agents."""

from actions.form.options import Options, read_options
from actions.form.order import Order
from actions.form.proposing import ASKED_BY, asking_for, propose_order
from actions.proposal.service import ActionService
from actions.rules.planning import Refusal
from remote.proposals import RemoteProposals
from shared.api_model import ApiModel
from sites.model import Site
from sites.snapshot import SiteSnapshot

# The location the monitor makes machines at itself.
OWN = ""
UNKNOWN = "Op deze locatie kan nu niets gemaakt worden."


class Place(ApiModel):
    id: str
    name: str


class FormDesk:
    def __init__(self, local: ActionService | None, remote: RemoteProposals | None, snapshot: SiteSnapshot) -> None:
        self._local = local
        self._remote = remote
        self._snapshot = snapshot

    async def locations(self) -> list[Place]:
        own = await self._local.site.find() if self._local and self._local.site else None
        found = [Place(id=OWN, name=own.name if own else "Deze monitor")] if self._local else []
        return found + [Place(id=site.id, name=site.name) for site in self._agents() if not own or site.id != own.id]

    async def options(self, location: str) -> Options:
        if location == OWN and self._local:
            return await read_options(self._local.writer)
        return Options.model_validate(await self._remote_at(location).ask(location, {"type": "options"}))

    async def propose(self, location: str, order: Order) -> str:
        """The id of the proposal that now waits."""
        if location == OWN and self._local:
            return await propose_order(self._local, order)
        remote = self._remote_at(location)
        command = {"type": "order", "order": order.model_dump(by_alias=True)}
        planned = (await remote.ask(location, command)).get("voorstel")
        if not planned:
            raise Refusal("De agent stuurde geen voorstel terug.")
        site = next(site for site in self._agents() if site.id == location)
        return (await remote.keep(site, planned, ASKED_BY, asking_for(order))).id

    def _agents(self) -> list[Site]:
        if not self._remote:
            return []
        return [site for site in self._snapshot.sites() if self._remote.queue.is_listening(site.id)]

    def _remote_at(self, location: str) -> RemoteProposals:
        if not any(site.id == location for site in self._agents()):
            raise Refusal(UNKNOWN)
        return self._remote
