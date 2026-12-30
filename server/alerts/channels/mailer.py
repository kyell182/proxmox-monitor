"""Sends e-mail for the alert rules and for the test button."""
import asyncio
from email.message import EmailMessage
from typing import Callable

from alerts.channels.mail_store import MailStore
from alerts.channels.smtp import MailFailed, send_mail
from alerts.mails.compose import test_mail
from alerts.model import MailServer
from shared.secret_cipher import UnreadableSecretError

NOT_SET_UP = "Vul eerst de mailserver in"
UNREADABLE = "Het bewaarde wachtwoord is niet leesbaar met de huidige sleutel; vul het opnieuw in"


class Mailer:
    """Sends through the stored mail server and remembers why it did not work."""

    def __init__(
        self, store: MailStore, send: Callable[[MailServer, EmailMessage], None] = send_mail, link: str = ""
    ) -> None:
        # The address of the monitor, for the button in an e-mail.
        self.link = link
        self._store = store
        self._send = send
        self.last_error: str | None = None

    def server(self) -> MailServer:
        try:
            server = self._store.server()
        except UnreadableSecretError as error:
            raise MailFailed(UNREADABLE) from error
        if server is None:
            raise MailFailed(NOT_SET_UP)
        return server

    async def send(self, message: EmailMessage) -> None:
        try:
            await asyncio.to_thread(self._send, self.server(), message)
        except MailFailed as error:
            self.last_error = str(error)
            raise
        self.last_error = None

    async def send_test(self, recipient: str) -> None:
        await self.send(test_mail(self.server().sender, recipient, self.link))
