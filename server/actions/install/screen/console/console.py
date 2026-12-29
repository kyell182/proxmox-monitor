"""One VM as a person sees it in the console: a picture, a click and keys. Everything that reaches Proxmox goes
through the writer, with the token that may only touch the pool of the AI."""

import asyncio
from contextlib import asynccontextmanager

import websockets

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.install.screen.console.rfb import Picture, Stream, click_messages, open_screen, read_picture

# The points of a click are given on a scale of 0 to this, whatever the size of the screen.
SCALE = 1000
LOGIN_SECONDS = 15
PICTURE_SECONDS = 30
BETWEEN_KEYS = 0.15
BETWEEN_CLICKS = 0.2


class Console:
    def __init__(self, writer: ProxmoxWriter, node: str, vmid: int) -> None:
        self._writer = writer
        self._node = node
        self._vmid = vmid

    @asynccontextmanager
    async def _screen(self):
        """A connection of its own every time: a ticket of Proxmox is only valid for a moment."""
        door = await self._writer.screen_door(self._node, self._vmid)
        async with websockets.connect(door.url, ssl=door.ssl, additional_headers=door.headers,
                                      subprotocols=["binary"], max_size=None) as socket:
            stream = Stream(socket)
            width, height = await asyncio.wait_for(open_screen(stream, door.password), LOGIN_SECONDS)
            yield stream, width, height

    async def picture(self) -> Picture:
        async with self._screen() as (stream, width, height):
            return await asyncio.wait_for(read_picture(stream, width, height), PICTURE_SECONDS)

    async def click(self, x: int, y: int) -> None:
        async with self._screen() as (stream, width, height):
            spot = (min(max(x * width // SCALE, 0), width - 1), min(max(y * height // SCALE, 0), height - 1))
            for message in click_messages(*spot):
                await stream.send(message)
                await asyncio.sleep(BETWEEN_CLICKS)

    async def press(self, keys: list[str]) -> None:
        for key in keys:
            await self._writer.send_key(self._node, self._vmid, key)
            await asyncio.sleep(BETWEEN_KEYS)
