"""Carries out the commands of the monitor with the actions token of this location. Everything is planned
and checked here, so the pool, the rights and the protection tag hold whatever the monitor asks."""

import httpx

from actions.ai_tools import AiActions
from actions.proposal.answers import Answers
from actions.proposal.service import ActionService
from actions.rules.planning import Refusal
from agent.actions.allowed import BASIC, turned_off


class CommandExecutor:
    def __init__(self, service: ActionService, methods: frozenset[str] = BASIC) -> None:
        self._service = service
        # What this agent does at a distance, whatever the monitor sends.
        self._methods = methods

    async def carry_out(self, command: dict) -> dict:
        """The reply for the monitor: `result`, or `refusal` with the reason in words."""
        try:
            return {"result": await self._run(command)}
        except (Refusal, RuntimeError, ValueError, TypeError, KeyError, httpx.HTTPError) as error:
            return {"refusal": str(error)}

    async def _run(self, command: dict) -> dict:
        if command["type"] == "approve":
            answers = Answers(confirm_name=command.get("confirmName", ""))
            self._service.approve(command["id"], command["approvedBy"], answers)
            return {}
        if command["type"] == "reject":
            self._service.reject(command["id"])
            return {}
        if command["type"] != "call":
            raise Refusal(turned_off(""))
        if command["method"] not in self._methods:
            raise Refusal(turned_off(command["method"]))
        method = getattr(AiActions(self._service, command["askedBy"]), command["method"])
        return await method(**command["arguments"])
