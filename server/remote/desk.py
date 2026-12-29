"""Every proposal a person can decide about: of the Proxmox the monitor changes itself and of agents."""

from actions.proposal.answers import Answers
from actions.proposal.model import Approved, Proposal
from actions.proposal.service import ActionService
from actions.proposal.store import newest
from actions.rules.planning import Refusal
from remote.proposals import RemoteProposals

UNKNOWN = "Dit voorstel bestaat niet."


class ProposalDesk:
    def __init__(self, local: ActionService | None, remote: RemoteProposals | None) -> None:
        self._local = local
        self._remote = remote

    def is_offered(self) -> bool:
        """Without anything that can carry out, and nothing to look back on, there is no tab for it."""
        return bool(self._local) or self._remote.queue.has_listeners() or bool(self._remote.recent())

    def recent(self) -> list[Proposal]:
        found = [proposal for book in (self._local, self._remote) if book for proposal in book.recent()]
        return newest(sorted(found, key=lambda proposal: proposal.created_at, reverse=True))

    async def approve(self, proposal_id: str, approved_by: str, answers: Answers) -> Approved:
        if self._remote and self._remote.has(proposal_id):
            return await self._remote.approve(proposal_id, approved_by, answers)
        return self._own().approve(proposal_id, approved_by, answers)

    async def reject(self, proposal_id: str) -> None:
        if self._remote and self._remote.has(proposal_id):
            await self._remote.reject(proposal_id)
        else:
            self._own().reject(proposal_id)

    def _own(self) -> ActionService:
        if not self._local:
            raise Refusal(UNKNOWN)
        return self._local
