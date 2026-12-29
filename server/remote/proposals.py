"""The proposals of locations with an agent. A person decides here; the agent carries out what it planned
itself, so the monitor cannot change what happens after it was shown."""

import secrets
import time
from typing import Callable

from pydantic import ValidationError

from actions.proposal.answers import Answers
from actions.proposal.model import AccountView, Approved, Proposal, Result
from actions.proposal.service import MAX_WAITING, ActionService, expired
from actions.proposal.store import ProposalStore
from actions.rules.planning import Refusal
from remote.command_queue import CommandQueue
from remote.links import RemoteLinks
from review.gate import Blocked
from review.asking import Asking
from review.gate import ReviewGate
from shared.database import Database
from sites.model import Site

TABLE = "ai_remote_proposals"
UNREADABLE = "De agent stuurde een voorstel dat de monitor niet begrijpt. Werk de agent en de monitor bij."
FINISHED = ("running", "done", "failed")


class RemoteProposals:
    def __init__(self, queue: CommandQueue, database: Database, now: Callable[[], float] = time.time,
                 announce: Callable[[Proposal], None] | None = None, review: ReviewGate | None = None) -> None:
        self.queue = queue
        self._review = review
        self._store = ProposalStore(database, TABLE)
        self._links = RemoteLinks(database)
        self._now = now
        self._announce = announce

    def recent(self) -> list[Proposal]:
        return [expired(proposal, self._now()) for proposal in self._store.recent()]

    def get(self, proposal_id: str) -> Proposal:
        proposal = self._store.get(proposal_id)
        if proposal is None:
            raise Refusal("Dit voorstel bestaat niet.")
        return expired(proposal, self._now())

    def has(self, proposal_id: str) -> bool:
        return self._links.target(proposal_id) is not None

    async def ask(self, site_id: str, command: dict) -> dict:
        reply = await self.queue.send(site_id, command)
        if "refusal" in reply:
            raise Refusal(str(reply["refusal"]))
        return reply.get("result", {})

    async def keep(self, site: Site, planned: dict, asked_by: str, asking: Asking | None = None) -> Proposal:
        """Stores what an agent planned. Who asked, where and when is the monitor's word, not the agent's."""
        if sum(proposal.state == "waiting" for proposal in self.recent()) >= MAX_WAITING:
            raise Refusal("Er wachten al te veel voorstellen. Keur ze eerst goed of af.")
        try:
            sent = Proposal.model_validate(planned)
        except ValidationError as error:
            raise Refusal(UNREADABLE) from error
        proposal = sent.model_copy(update={"id": secrets.token_urlsafe(9), "asked_by": asked_by, "location": site.name,
                                           "created_at": int(self._now()), "state": "waiting", "approved_by": None,
                                           "results": [], "review": None})
        if self._review:
            proposal = await self._review.judged(proposal, asking)
        self._store.add(proposal)
        self._links.add(proposal.id, site.id, sent.id)
        if proposal.state == "blocked":
            await self._withdraw(site.id, sent.id)
            raise Blocked(self._review.blocked_message(proposal.review), proposal.review)
        if self._announce:
            self._announce(proposal)
        return proposal

    async def approve(self, proposal_id: str, approved_by: str, answers: Answers) -> Approved:
        if self._review:
            self._review.require_passed(self.get(proposal_id))
        answers = ActionService.checked(self.get(proposal_id), answers)
        proposal = self._claim(proposal_id, "running").model_copy(
            update={"state": "running", "approved_by": approved_by, "started_at": int(self._now())})
        self._store.save(proposal)
        site_id, remote_id = self._links.target(proposal_id)
        # The agent makes the machines, so it needs what was typed. Held in memory until fetched, never stored.
        command = {"type": "approve", "id": remote_id, "approvedBy": approved_by, "confirmName": answers.confirm_name,
                   "answers": answers.model_dump(by_alias=True)}
        accounts = []
        try:
            reply = await self.ask(site_id, command)
            accounts = [AccountView.model_validate(account) for account in reply.get("accounts", [])]
        except Refusal as refusal:
            results = [Result(name=name, ok=False, message=str(refusal)) for name in proposal.names]
            proposal = proposal.model_copy(update={"state": "failed", "results": results})
            self._store.save(proposal)
        return Approved(**proposal.model_dump(), accounts=accounts)

    async def reject(self, proposal_id: str) -> None:
        self._claim(proposal_id, "rejected")
        await self._withdraw(*self._links.target(proposal_id))

    async def _withdraw(self, site_id: str, remote_id: str) -> None:
        try:
            await self.ask(site_id, {"type": "reject", "id": remote_id})
        except Refusal:
            pass  # Refusing here is enough: without an approval from here the agent never carries it out.

    def update(self, site_id: str, remote: Proposal) -> None:
        """How carrying out goes. Only that is taken over, never the text a person approved."""
        proposal_id = self._links.find(site_id, remote.id)
        proposal = self._store.get(proposal_id) if proposal_id else None
        if proposal is None or proposal.state != "running" or remote.state not in FINISHED:
            return
        self._store.save(proposal.model_copy(update={"state": remote.state, "results": remote.results, "busy": remote.busy}))

    def _claim(self, proposal_id: str, state: str) -> Proposal:
        proposal = self.get(proposal_id)
        if proposal.state != "waiting" or not self._store.claim(proposal_id, state):
            raise Refusal("Dit voorstel wacht niet meer op een beslissing.")
        return proposal
