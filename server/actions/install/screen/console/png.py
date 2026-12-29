"""A screen as a PNG, which is what an AI with vision takes. Pure."""

import struct
import zlib

from actions.install.screen.console.rfb import BYTES_PER_PIXEL, Picture


def _chunk(name: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))


def as_png(picture: Picture) -> bytes:
    rows = bytearray()
    line = picture.width * BYTES_PER_PIXEL
    for number in range(picture.height):
        row = picture.pixels[number * line:(number + 1) * line]
        colours = bytearray(picture.width * 3)
        colours[0::3], colours[1::3], colours[2::3] = row[2::4], row[1::4], row[0::4]
        rows += b"\0" + colours
    header = struct.pack(">IIBBBBB", picture.width, picture.height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", header) + _chunk(b"IDAT", zlib.compress(bytes(rows))) + _chunk(b"IEND", b"")
