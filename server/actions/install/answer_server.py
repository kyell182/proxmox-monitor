"""Hands a new VM the answers for its installer, over plain http on a port of its own. It serves nothing
else: each set of files sits under a secret address and is gone when the installation is over."""

import asyncio
import secrets
from dataclasses import dataclass, field

READ_SECONDS = 10
MOST_HEADER_LINES = 50


@dataclass
class Offer:
    token: str
    files: dict[str, str]
    # Once this file was read, the installer has its answers.
    wanted: str
    fetched: asyncio.Event = field(default_factory=asyncio.Event)
    # Files by which a machine reports how something ended, and the first one it asked for.
    endings: tuple[str, ...] = ()
    ending: str = ""


class AnswerServer:
    def __init__(self, port: int, host: str = "0.0.0.0") -> None:
        self._port = port
        self._host = host
        self._offers: dict[str, Offer] = {}
        self._server: asyncio.Server | None = None
        self._starting = asyncio.Lock()

    async def offer(self, files: dict[str, str], wanted: str, endings: tuple[str, ...] = ()) -> Offer:
        async with self._starting:
            if self._server is None:
                self._server = await asyncio.start_server(self._answer, self._host, self._port)
        # Only lowercase letters and digits: the address is typed into the boot menu key by key.
        offer = Offer(secrets.token_hex(12), files, wanted, endings=endings)
        self._offers[offer.token] = offer
        return offer

    def forget(self, offer: Offer) -> None:
        self._offers.pop(offer.token, None)

    @property
    def port(self) -> int:
        return self._server.sockets[0].getsockname()[1] if self._server else self._port

    async def close(self) -> None:
        if self._server:
            self._server.close()
            await self._server.wait_closed()
            self._server = None

    async def _answer(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            path = await asyncio.wait_for(self._requested(reader), READ_SECONDS)
            writer.write(self._response(path))
            await writer.drain()
        except (TimeoutError, ConnectionError, ValueError):
            pass  # A broken request gets nothing back.
        finally:
            writer.close()

    @staticmethod
    async def _requested(reader: asyncio.StreamReader) -> str:
        words = (await reader.readline()).decode("latin-1").split()
        for _ in range(MOST_HEADER_LINES):
            if not (await reader.readline()).strip():
                break
        return words[1] if len(words) == 3 and words[0] == "GET" else ""

    def _response(self, path: str) -> bytes:
        token, _, name = path.lstrip("/").partition("/")
        offer = self._offers.get(token)
        body = offer.files.get(name) if offer else None
        if body is None:
            return b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"
        if name == offer.wanted:
            offer.fetched.set()
        if name in offer.endings:
            offer.ending = offer.ending or name
        data = body.encode()
        head = f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(data)}\r\nConnection: close\r\n\r\n"
        return head.encode() + data
