"""Keeps asking the monitor for commands, and tells how the approved ones go."""

import asyncio
import logging
from typing import Awaitable, Callable, Protocol

from actions.proposal.model import Proposal
from actions.proposal.service import ActionService
from agent.actions.allowed import BASIC
from agent.actions.executor import CommandExecutor

logger = logging.getLogger(__name__)

RETRY_SECONDS = 10.0
FOLLOW_SECONDS = 2.0


class Monitor(Protocol):
    async def next_command(self) -> dict | None: ...

    async def send_reply(self, command_id: str, reply: dict) -> None: ...

    async def send_proposal(self, proposal: Proposal) -> None: ...


class CommandLoop:
    def __init__(self, monitor: Monitor, service: ActionService,
                 sleep: Callable[[float], Awaitable[None]] = asyncio.sleep, methods: frozenset[str] = BASIC) -> None:
        self._monitor = monitor
        self._service = service
        self._executor = CommandExecutor(service, methods)
        self._sleep = sleep
        self._followed: set[asyncio.Task] = set()

    async def run_once(self) -> None:
        sent = await self._monitor.next_command()
        if not sent:
            return
        command = sent["command"]
        reply = await self._executor.carry_out(command)
        await self._monitor.send_reply(sent["id"], reply)
        if command["type"] == "approve" and "result" in reply:
            task = asyncio.create_task(self._follow(command["id"]))
            self._followed.add(task)
            task.add_done_callback(self._followed.discard)

    async def finish(self) -> None:
        await asyncio.gather(*self._followed)

    async def retell(self) -> None:
        """After a restart the monitor still waits for what was running then."""
        for proposal in self._service.recent():
            if proposal.state not in ("done", "failed"):
                continue
            try:
                await self._monitor.send_proposal(proposal)
            except Exception:
                logger.exception("The monitor did not hear how an earlier proposal ended")

    async def run_forever(self) -> None:
        await self.retell()
        while True:
            try:
                await self.run_once()
            except Exception:
                logger.exception("Fetching commands failed; trying again in %.0f seconds", RETRY_SECONDS)
                await self._sleep(RETRY_SECONDS)

    async def _follow(self, proposal_id: str) -> None:
        """Sends every change until it is done and the monitor has heard so."""
        told = None
        while True:
            proposal = self._service.get(proposal_id)
            try:
                if proposal != told:
                    await self._monitor.send_proposal(proposal)
                    told = proposal.model_copy(deep=True)
                if proposal.state != "running":
                    return
            except Exception:
                logger.exception("The monitor did not hear how a proposal goes; trying again")
            await self._sleep(FOLLOW_SECONDS)
