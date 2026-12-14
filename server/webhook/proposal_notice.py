"""Tells the webhook that a proposal waits. It can only tell: deciding stays with the button."""

import asyncio
import logging

from actions.proposal.model import Proposal
from webhook.events import proposal_event
from webhook.sender import WebhookFailed, WebhookSender
from webhook.store import WebhookStore

logger = logging.getLogger(__name__)


class ProposalNotice:
    def __init__(self, store: WebhookStore, sender: WebhookSender) -> None:
        self._store = store
        self._sender = sender
        self._sending: set[asyncio.Task] = set()

    def __call__(self, proposal: Proposal) -> None:
        """Does not wait for the answer: proposing must not hang on a slow webhook."""
        view = self._store.view()
        if view is None or not view.tells_proposals:
            return
        task = asyncio.create_task(self._send(proposal))
        self._sending.add(task)
        task.add_done_callback(self._sending.discard)

    async def finish(self) -> None:
        await asyncio.gather(*self._sending)

    async def _send(self, proposal: Proposal) -> None:
        try:
            await self._sender.send(proposal_event(proposal, self._sender.link))
        except WebhookFailed as error:
            logger.warning("The webhook was not told about proposal %s: %s", proposal.id, error)
