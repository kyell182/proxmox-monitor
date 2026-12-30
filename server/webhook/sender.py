"""Posts messages to the webhook."""
import httpx

from shared.secret_cipher import UnreadableSecretError
from webhook.store import WebhookStore

SECRET_HEADER = "X-Monitor-Secret"
TIMEOUT_SECONDS = 10
NOT_SET_UP = "Vul eerst het adres van de webhook in"
UNREADABLE = "Het bewaarde geheim is niet leesbaar met de huidige sleutel; vul het opnieuw in"
UNREACHABLE = "Het adres is niet bereikbaar"


class WebhookFailed(Exception):
    """The message was not delivered; the text says why, in Dutch."""


class WebhookSender:
    """Posts JSON to the stored address and remembers why it did not work."""

    def __init__(self, store: WebhookStore, transport: httpx.AsyncBaseTransport | None = None, link: str = "") -> None:
        # The address of the monitor, to put in the messages.
        self.link = link
        self.last_error: str | None = None
        self._store = store
        self._transport = transport

    async def send(self, message: dict) -> None:
        try:
            await self._post(message)
        except WebhookFailed as error:
            self.last_error = str(error)
            raise
        self.last_error = None

    async def _post(self, message: dict) -> None:
        view = self._store.view()
        if view is None:
            raise WebhookFailed(NOT_SET_UP)
        try:
            headers = {SECRET_HEADER: self._store.secret()}
        except UnreadableSecretError as error:
            raise WebhookFailed(UNREADABLE) from error
        # A redirect is not followed: the secret must not end up at another address.
        try:
            async with httpx.AsyncClient(transport=self._transport, timeout=TIMEOUT_SECONDS) as client:
                response = await client.post(view.url, json=message, headers=headers)
        except (httpx.HTTPError, httpx.InvalidURL) as error:
            raise WebhookFailed(UNREACHABLE) from error
        if not response.is_success:
            raise WebhookFailed(f"Het adres antwoordde met status {response.status_code}")
