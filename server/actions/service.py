"""Proposing is open to an AI; approving is only called from the button of an administrator."""

import asyncio
import secrets
import time
from typing import Callable

from actions.limits import MIN_PASSWORD_LENGTH
from actions.model import Proposal, Result
from actions.planning import Refusal
from actions.proxmox_writer import ProxmoxWriter
from actions.store import ProposalStore

VALID_SECONDS = 600
MAX_WAITING = 20


class ActionService:
    def __init__(self, writer: ProxmoxWriter, store: ProposalStore, now: Callable[[], float] = time.time) -> None:
        self.writer = writer
        self._store = store
        self._now = now
        self._running: set[asyncio.Task] = set()

    def add(self, planned: dict, asked_by: str) -> Proposal:
        """Keeps what was planned until a person decides. Changes nothing in Proxmox."""
        if sum(proposal.state == "waiting" for proposal in self.recent()) >= MAX_WAITING:
            raise Refusal("Er wachten al te veel voorstellen. Keur ze eerst goed of af.")
        proposal = Proposal(id=secrets.token_urlsafe(9), asked_by=asked_by, created_at=int(self._now()),
                            needs_password=planned["action"].needs_password, **planned)
        self._store.add(proposal)
        return proposal

    def recent(self) -> list[Proposal]:
        return [self._expired(proposal) for proposal in self._store.recent()]

    def get(self, proposal_id: str) -> Proposal:
        proposal = self._store.get(proposal_id)
        if proposal is None:
            raise Refusal("Dit voorstel bestaat niet.")
        return self._expired(proposal)

    def reject(self, proposal_id: str) -> None:
        self._claim(proposal_id, "rejected")

    def approve(self, proposal_id: str, username: str, password: str = "") -> Proposal:
        """Starts making exactly what was proposed. Works once, and only while it is fresh.
        The password comes from the person who approves: no AI sees it and it is not kept."""
        if self.get(proposal_id).needs_password and len(password) < MIN_PASSWORD_LENGTH:
            raise Refusal(f"Kies een wachtwoord van minstens {MIN_PASSWORD_LENGTH} tekens.")
        proposal = self._claim(proposal_id, "running").model_copy(update={"state": "running", "approved_by": username})
        self._store.save(proposal)
        task = asyncio.create_task(self._make(proposal, password))
        self._running.add(task)
        task.add_done_callback(self._running.discard)
        return proposal

    async def finish(self) -> None:
        await asyncio.gather(*self._running)

    async def close(self) -> None:
        for task in self._running:
            task.cancel()
        await self.writer.close()

    def _claim(self, proposal_id: str, state: str) -> Proposal:
        proposal = self.get(proposal_id)
        if proposal.state != "waiting" or not self._store.claim(proposal_id, state):
            raise Refusal("Dit voorstel wacht niet meer op een beslissing.")
        return proposal

    def _expired(self, proposal: Proposal) -> Proposal:
        if proposal.state != "waiting" or self._now() - proposal.created_at <= VALID_SECONDS:
            return proposal
        return proposal.model_copy(update={"state": "expired"})

    async def _make(self, proposal: Proposal, password: str) -> None:
        # One after the other: Proxmox hands out the next free number only when the last one exists.
        for name in proposal.names:
            proposal.results.append(await self._make_one(proposal, name, password))
            self._store.save(proposal)
            if not proposal.results[-1].ok:
                break
        proposal.state = "done" if all(result.ok for result in proposal.results) else "failed"
        self._store.save(proposal)

    async def _make_one(self, proposal: Proposal, name: str, password: str) -> Result:
        vmid = None
        try:
            vmid = await self.writer.next_id()
            warnings = await proposal.action.make(self.writer, vmid, name, password)
        except Exception as error:  # Whatever goes wrong must end up on the screen, not vanish with the task.
            return Result(name=name, vmid=vmid, ok=False, message=str(error))
        return Result(name=name, vmid=vmid, ok=True, message=" ".join(warnings))
