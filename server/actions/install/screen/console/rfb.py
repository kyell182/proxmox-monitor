"""The little of the VNC protocol that is needed for one picture of a screen and a click."""

import struct
from dataclasses import dataclass

from cryptography.hazmat.decrepit.ciphers.algorithms import TripleDES
from cryptography.hazmat.primitives.ciphers import Cipher, modes

VNC_LOGIN = 2
POINTER, LEFT_BUTTON = 5, 1
RAW, RESIZED = 0, -223
BYTES_PER_PIXEL = 4


@dataclass(frozen=True)
class Picture:
    width: int
    height: int
    # Blue, green, red and an unused byte per pixel.
    pixels: bytes


class Stream:
    """Reads an exact number of bytes from a socket that hands out messages."""

    def __init__(self, socket) -> None:
        self._socket = socket
        self._buffer = bytearray()

    async def read(self, count: int) -> bytes:
        while len(self._buffer) < count:
            self._buffer += await self._socket.recv()
        taken = bytes(self._buffer[:count])
        del self._buffer[:count]
        return taken

    async def send(self, data: bytes) -> None:
        await self._socket.send(data)


def _answer(password: str, challenge: bytes) -> bytes:
    # VNC turns around the bits of every byte of the password; DES with three equal keys is single DES.
    key = bytes(int(f"{byte:08b}"[::-1], 2) for byte in password.encode()[:8].ljust(8, b"\0"))
    return Cipher(TripleDES(key * 3), modes.ECB()).encryptor().update(challenge)


async def open_screen(stream: Stream, password: str) -> tuple[int, int]:
    """Logs in and asks for plain pixels; gives the size of the screen."""
    await stream.read(12)
    await stream.send(b"RFB 003.008\n")
    types = await stream.read((await stream.read(1))[0])
    if VNC_LOGIN not in types:
        raise RuntimeError("De console van Proxmox biedt geen VNC-aanmelding aan.")
    await stream.send(bytes([VNC_LOGIN]))
    await stream.send(_answer(password, await stream.read(16)))
    if struct.unpack(">I", await stream.read(4))[0] != 0:
        raise RuntimeError("De console van Proxmox weigerde de aanmelding.")
    await stream.send(bytes([1]))
    width, height = struct.unpack(">HH", await stream.read(4))
    await stream.read(16)
    await stream.read(struct.unpack(">I", await stream.read(4))[0])
    # 32 bits per pixel, blue first; raw pixels, and tell when the size changes.
    await stream.send(struct.pack(">B3xBBBBHHHBBB3x", 0, 32, 24, 0, 1, 255, 255, 255, 16, 8, 0))
    await stream.send(struct.pack(">BxHii", 2, 2, RAW, RESIZED))
    return width, height


async def read_picture(stream: Stream, width: int, height: int) -> Picture:
    while True:
        await stream.send(struct.pack(">BBHHHH", 3, 0, 0, 0, width, height))
        kind = (await stream.read(1))[0]
        if kind == 3:  # Something on the clipboard: not for us.
            await stream.read(struct.unpack(">3xI", await stream.read(7))[0])
        if kind != 0:
            continue
        pixels = bytearray(width * height * BYTES_PER_PIXEL)
        painted, new_size = await _paint(stream, pixels, width)
        if new_size:
            width, height = new_size
        elif painted >= width * height:
            return Picture(width, height, bytes(pixels))


async def _paint(stream: Stream, pixels: bytearray, width: int) -> tuple[int, tuple[int, int] | None]:
    painted, new_size = 0, None
    for _ in range(struct.unpack(">xH", await stream.read(3))[0]):
        x, y, wide, high, encoding = struct.unpack(">HHHHi", await stream.read(12))
        if encoding == RESIZED:
            new_size = (wide, high)
            continue
        if encoding != RAW:
            raise RuntimeError(f"De console van Proxmox stuurde iets onverwachts ({encoding}).")
        data = await stream.read(wide * high * BYTES_PER_PIXEL)
        _copy(pixels, data, ((y * width + x) * BYTES_PER_PIXEL, width * BYTES_PER_PIXEL, wide * BYTES_PER_PIXEL))
        painted += wide * high
    return painted, new_size


def _copy(pixels: bytearray, data: bytes, place: tuple[int, int, int]) -> None:
    """Puts a rectangle on the screen: where it starts, how long a line of the screen is and one of its own."""
    start, screen_line, own_line = place
    for row in range(len(data) // own_line if own_line else 0):
        at = start + row * screen_line
        pixels[at:at + own_line] = data[row * own_line:(row + 1) * own_line]


def click_messages(x: int, y: int) -> list[bytes]:
    """Move there, press the left button, let go."""
    return [struct.pack(">BBHH", POINTER, buttons, x, y) for buttons in (0, LEFT_BUTTON, 0)]
