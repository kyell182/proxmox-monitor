"""Commands for agents. An agent only connects outward, so it fetches them itself and answers later."""

import asyncio
import secrets
import time
from typing import Callable

from actions.rules.planning import Refusal

# How long a request of an agent stays open while there is nothing to do.
POLL_SECONDS = 20.0
REPLY_SECONDS = 25.0
# An agent asks again at once, so one this long away is not there.
LISTENING_SECONDS = 45.0

NOT_LISTENING = "De agent van deze locatie luistert niet naar opdrachten."
NOT_FETCHED = "De agent haalde de opdracht niet op; er is niets gebeurd."
NO_REPLY = "De agent haalde de opdracht op maar antwoordde niet. Kijk in Proxmox wat er gebeurd is."


class CommandQueue:
    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._pending: dict[str, list[tuple[str, dict]]] = {}
        self._arrived: dict[str, asyncio.Event] = {}
        self._replies: dict[str, tuple[str, asyncio.Future]] = {}
        self._heard_at: dict[str, float] = {}

    def is_listening(self, site_id: str) -> bool:
        heard = self._heard_at.get(site_id)
        return heard is not None and self._clock() - heard <= LISTENING_SECONDS

    def has_listeners(self) -> bool:
        return any(self.is_listening(site_id) for site_id in self._heard_at)

    def forget(self, site_id: str) -> None:
        self._heard_at.pop(site_id, None)
        self._pending.pop(site_id, None)

    async def send(self, site_id: str, command: dict, timeout: float = REPLY_SECONDS) -> dict:
        """What the agent answered to the command. Refused when it does not answer in time."""
        if not self.is_listening(site_id):
            raise Refusal(NOT_LISTENING)
        entry = (secrets.token_urlsafe(12), command)
        reply = asyncio.get_running_loop().create_future()
        self._replies[entry[0]] = (site_id, reply)
        self._pending.setdefault(site_id, []).append(entry)
        self._event(site_id).set()
        try:
            return await asyncio.wait_for(reply, timeout)
        except TimeoutError as error:
            raise Refusal(self._withdraw(site_id, entry)) from error
        finally:
            self._replies.pop(entry[0], None)

    async def next(self, site_id: str, wait: float = POLL_SECONDS) -> tuple[str, dict] | None:
        self._heard_at[site_id] = self._clock()
        if not self._pending.get(site_id):
            event = self._event(site_id)
            event.clear()
            try:
                await asyncio.wait_for(event.wait(), wait)
            except TimeoutError:
                pass
        self._heard_at[site_id] = self._clock()
        pending = self._pending.get(site_id)
        return pending.pop(0) if pending else None

    def answer(self, site_id: str, command_id: str, reply: dict) -> None:
        """Only the location that got the command can answer it."""
        asked_site, future = self._replies.get(command_id, (None, None))
        if asked_site == site_id and not future.done():
            future.set_result(reply)

    def _withdraw(self, site_id: str, entry: tuple[str, dict]) -> str:
        """Takes back a command that was not fetched, so that it is never carried out late."""
        pending = self._pending.get(site_id, [])
        if entry not in pending:
            return NO_REPLY
        pending.remove(entry)
        return NOT_FETCHED

    def _event(self, site_id: str) -> asyncio.Event:
        return self._arrived.setdefault(site_id, asyncio.Event())
