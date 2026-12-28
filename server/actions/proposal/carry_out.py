"""Carries out an approved proposal, one machine or a few side by side, and keeps track of how far each is."""

import asyncio
from dataclasses import dataclass, replace

from actions.proposal.accounts import Account, personal_result
from actions.proposal.answers import Answers
from actions.proposal.backend import Backend
from actions.proposal.model import Proposal, Result
from actions.proposal.store import ProposalStore

MAKES_MACHINES = ("clone", "container", "vm", "iso", "autoinstall")


@dataclass(frozen=True)
class Job:
    """An approved proposal with what the person typed."""

    proposal: Proposal
    answers: Answers
    accounts: list[Account]
    backend: Backend


class CarryOut:
    def __init__(self, store: ProposalStore) -> None:
        self._store = store
        # Proxmox hands out the next free number only when the last machine exists.
        self._new_numbers = asyncio.Lock()

    async def run(self, job: Job) -> None:
        proposal = job.proposal
        makes = proposal.action.kind in MAKES_MACHINES
        slots = asyncio.Semaphore(job.backend.writer.limits.parallel if makes else 1)
        await asyncio.gather(*(self._in_turn(job, position, slots) for position in range(len(proposal.names))))
        proposal.state = "done" if all(result.ok for result in proposal.results) else "failed"
        self._store.save(proposal)

    async def _in_turn(self, job: Job, position: int, slots: asyncio.Semaphore) -> None:
        async with slots:
            # After a failure nothing new is started; what is already busy finishes.
            if any(not result.ok for result in job.proposal.results):
                return
            await self._one(job, position)

    async def _one(self, job: Job, position: int) -> None:
        proposal = job.proposal
        name = proposal.names[position]
        holds = proposal.action.kind in MAKES_MACHINES
        if holds:
            await self._new_numbers.acquire()

        def exists() -> None:
            nonlocal holds
            if holds:
                holds = False
                self._new_numbers.release()

        try:
            self._tell(proposal, name, "")
            result = await self._result(job, position, exists)
        finally:
            exists()
        proposal.busy.pop(name, None)
        proposal.results.append(result)
        proposal.results.sort(key=lambda done: proposal.names.index(done.name))
        self._store.save(proposal)

    async def _result(self, job: Job, position: int, exists) -> Result:
        proposal = job.proposal
        account = job.accounts[position] if job.accounts else None
        answers = account.answers(job.answers) if account else job.answers
        name, vmid = proposal.names[position], None
        try:
            vmid = await proposal.action.target(job.backend.writer, position)
            backend = replace(job.backend, tell=lambda step: self._tell(proposal, name, step), exists=exists)
            outcome = await proposal.action.run(backend, vmid, name, answers)
            result = Result(name=name, vmid=vmid, ok=True, message=" ".join(outcome.warnings), output=outcome.output,
                            console=outcome.console, address=outcome.address)
        except Exception as error:  # Whatever goes wrong must end up on the screen, not vanish with the task.
            result = Result(name=name, vmid=vmid, ok=False, message=str(error), output=getattr(error, "output", ""))
        if account:
            result = await personal_result(result, account, proposal.action, job.backend.writer)
        return result

    def _tell(self, proposal: Proposal, name: str, step: str) -> None:
        proposal.busy[name] = step
        self._store.save(proposal)
