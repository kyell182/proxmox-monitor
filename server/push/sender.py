"""Sends a message to every signed up device and forgets the ones that are gone."""
import asyncio
import json
import logging
from typing import Callable

from pywebpush import WebPushException, webpush

from push.model import Device
from push.store import PushStore

logger = logging.getLogger(__name__)
TIMEOUT_SECONDS = 10
# How long a push service keeps a message for a device that is off.
KEPT_SECONDS = 86_400
# A push service wants to know whom to contact; without a public address this stands in.
NO_CONTACT = "mailto:monitor@example.com"
# The device is gone for good: unsubscribed or the app removed.
GONE_STATUSES = (404, 410)


class PushFailed(Exception):
    """No device could be told; the message says why, in Dutch."""


class PushSender:
    def __init__(self, store: PushStore, link: str = "", post: Callable = webpush) -> None:
        self._store = store
        self._post = post
        self.link = link
        self.last_error: str | None = None

    async def send(self, title: str, body: str) -> None:
        devices = self._store.devices()
        if not devices:
            raise PushFailed("Er is nog geen toestel aangemeld.")
        message = json.dumps({"title": title, "body": body})
        delivered = await asyncio.gather(*(self._deliver(device, message) for device in devices))
        self.last_error = None if any(delivered) else "Geen enkel toestel kon bereikt worden."
        if self.last_error:
            raise PushFailed(self.last_error)

    async def _deliver(self, device: Device, message: str) -> bool:
        contact = self.link if self.link.startswith("https://") else NO_CONTACT
        try:
            await asyncio.to_thread(
                self._post, subscription_info=device.model_dump(), data=message,
                vapid_private_key=self._store.private_key(), vapid_claims={"sub": contact},
                ttl=KEPT_SECONDS, timeout=TIMEOUT_SECONDS,
            )
        except WebPushException as error:
            status = getattr(error.response, "status_code", None)
            if status in GONE_STATUSES:
                self._store.remove(device.endpoint)
            logger.warning("A device was not told: status %s", status)
            return False
        except Exception as error:
            logger.warning("A device was not told: %s", type(error).__name__)
            return False
        return True
