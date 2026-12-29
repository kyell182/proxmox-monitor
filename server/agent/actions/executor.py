"""Carries out the commands of the monitor with the actions token of this location. Everything is planned
and checked here, so the pool, the rights and the protection tag hold whatever the monitor asks."""

import httpx

from actions.ai_tools import AiActions
from actions.form.options import read_options
from actions.form.order import Order
from actions.form.proposing import propose_order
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

    def _approve(self, command: dict) -> dict:
        """With what the person typed on the monitor. Passwords the agent makes go back once."""
        typed = command.get("answers") or {"confirmName": command.get("confirmName", "")}
        approved = self._service.approve(command["id"], command["approvedBy"], Answers.model_validate(typed))
        return {"accounts": [account.model_dump(by_alias=True) for account in approved.accounts]}

    async def _run(self, command: dict) -> dict:
        if command["type"] == "approve":
            return self._approve(command)
        if command["type"] == "reject":
            self._service.reject(command["id"])
            return {}
        # The form has its own two commands; they are switched on like a method.
        wanted = command.get("method", "") if command["type"] == "call" else command["type"]
        if wanted not in self._methods:
            raise Refusal(turned_off(wanted))
        if wanted == "options":
            return (await read_options(self._service.writer)).model_dump(by_alias=True)
        if wanted == "order":
            proposal_id = await propose_order(self._service, Order.model_validate(command["order"]))
            return {"voorstel": self._service.get(proposal_id).model_dump(by_alias=True)}
        method = getattr(AiActions(self._service, command["askedBy"]), command["method"])
        return await method(**command["arguments"])
