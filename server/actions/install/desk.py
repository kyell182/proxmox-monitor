"""One automatic installation: offer the answers, type the boot lines and wait until the installer has them."""

import asyncio
from typing import Awaitable, Callable

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.install.answer_server import AnswerServer
from actions.install.boot_keys import BETWEEN_KEYS, BETWEEN_LINES, MENU_SECONDS, boot_lines, keys_for
from actions.install.password_hash import hash_password
from actions.install.user_data import Answered, answer_files

# The installer asks for its answers within a few minutes, also on slow disks.
FETCH_SECONDS = 420
NOT_FETCHED = ("De installer haalde haar antwoorden niet op. Kijk in de console, en controleer of de VM INSTALL_URL "
               "({url}) kan bereiken.")


class InstallDesk:
    def __init__(self, url: str, server: AnswerServer, hashing: Callable[[str], Awaitable[str]] = hash_password,
                 pause: Callable[[float], Awaitable[None]] = asyncio.sleep, fetch_seconds: float = FETCH_SECONDS) -> None:
        self.url = url.rstrip("/")
        self._server = server
        self._hashing = hashing
        self._pause = pause
        self._fetch_seconds = fetch_seconds

    async def hash(self, password: str) -> str:
        return await self._hashing(password)

    async def hand_over(self, writer: ProxmoxWriter, node: str, vmid: int, answered: Answered) -> None:
        """For a VM that was just started from the ISO."""
        offer = await self._server.offer(answer_files(answered))
        try:
            await self._pause(MENU_SECONDS)
            await self._type(writer, node, vmid, f"{self.url}/{offer.token}/")
            await asyncio.wait_for(offer.fetched.wait(), self._fetch_seconds)
            # The other two files are read right after; leave them a moment.
            await self._pause(BETWEEN_LINES)
        except TimeoutError as error:
            raise RuntimeError(NOT_FETCHED.format(url=self.url)) from error
        finally:
            self._server.forget(offer)

    async def close(self) -> None:
        await self._server.close()

    async def _type(self, writer: ProxmoxWriter, node: str, vmid: int, source: str) -> None:
        for line in boot_lines(source):
            for key in keys_for(line):
                await writer.send_key(node, vmid, key)
                await self._pause(BETWEEN_KEYS)
            await self._pause(BETWEEN_LINES)
