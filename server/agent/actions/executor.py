"""Carries out the commands of the monitor with the actions token of this location. Everything is planned
and checked here, so the pool, the rights and the protection tag hold whatever the monitor asks."""

import httpx

from actions.ai_tools import AiActions
from actions.proposal.answers import Answers
from actions.proposal.service import ActionService
from actions.rules.planning import Refusal

# What this agent does at a distance, whatever the monitor sends.
METHODS = frozenset({"machines", "snapshots", "propose_power", "propose_change", "propose_snapshot", "propose_backup",
                     "propose_rollback", "propose_vlan"})


class CommandExecutor:
    def __init__(self, service: ActionService) -> None:
        self._service = service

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
        if command["type"] != "call" or command["method"] not in METHODS:
            raise Refusal("Dit doet de agent op deze locatie niet.")
        method = getattr(AiActions(self._service, command["askedBy"]), command["method"])
        return await method(**command["arguments"])
