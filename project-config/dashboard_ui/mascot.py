"""PNG mascot rendering with a text fallback."""

import os
import struct
import zlib
from functools import lru_cache


PNG_PATH = os.path.join(
    os.path.dirname(__file__),
    "assets",
    "mascot.png",
)

IMAGE_WIDTH = 18
IMAGE_HEIGHT = 12

RESET = "\033[0m"


def _paeth(a, b, c):
    """Calculate the Paeth predictor for PNG filtering."""
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)

    if pa <= pb and pa <= pc:
        return a

    if pb <= pc:
        return b

    return c


def _decode_png(path):
    """Decode an 8-bit RGB or RGBA PNG image."""
    with open(path, "rb") as file:
        content = file.read()

    if content[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Invalid PNG signature")

    pos = 8
    width = height = bit_depth = color_type = None
    compressed = bytearray()

    while pos < len(content):
        length = struct.unpack(">I", content[pos:pos + 4])[0]
        chunk_type = content[pos + 4:pos + 8]
        chunk_data = content[pos + 8:pos + 8 + length]
        pos += 12 + length

        if chunk_type == b"IHDR":
            (
                width,
                height,
                bit_depth,
                color_type,
                compression,
                filtering,
                interlace,
            ) = struct.unpack(">IIBBBBB", chunk_data)

            if compression != 0 or filtering != 0 or interlace != 0:
                raise ValueError("Unsupported PNG encoding")

        elif chunk_type == b"IDAT":
            compressed.extend(chunk_data)

        elif chunk_type == b"IEND":
            break

    if bit_depth != 8 or color_type not in (2, 6):
        raise ValueError("Only 8-bit RGB/RGBA PNG is supported")

    channels = 4 if color_type == 6 else 3
    stride = width * channels

    raw = zlib.decompress(compressed)
    expected_size = height * (stride + 1)

    if len(raw) != expected_size:
        raise ValueError("Invalid PNG image data")

    rows = []
    offset = 0
    previous = bytearray(stride)

    for _ in range(height):
        filter_type = raw[offset]
        offset += 1

        scanline = bytearray(raw[offset:offset + stride])
        offset += stride

        for i in range(stride):
            left = scanline[i - channels] if i >= channels else 0
            above = previous[i]
            upper_left = (
                previous[i - channels] if i >= channels else 0
            )

            if filter_type == 1:
                scanline[i] = (scanline[i] + left) & 255

            elif filter_type == 2:
                scanline[i] = (scanline[i] + above) & 255

            elif filter_type == 3:
                scanline[i] = (
                    scanline[i] + (left + above) // 2
                ) & 255

            elif filter_type == 4:
                scanline[i] = (
                    scanline[i]
                    + _paeth(left, above, upper_left)
                ) & 255

            elif filter_type != 0:
                raise ValueError("Unsupported PNG filter")

        rows.append(scanline)
        previous = scanline

    pixels = []

    for row in rows:
        pixel_row = []

        for x in range(width):
            i = x * channels
            r, g, b = row[i:i + 3]
            a = row[i + 3] if channels == 4 else 255
            pixel_row.append((r, g, b, a))

        pixels.append(pixel_row)

    return width, height, pixels


@lru_cache(maxsize=1)
def _render_png():
    """Render the mascot as ANSI true-color terminal output."""
    width, height, pixels = _decode_png(PNG_PATH)

    lines = []

    for y in range(0, IMAGE_HEIGHT, 2):
        line = []

        for x in range(IMAGE_WIDTH):
            sx = min(width - 1, x * width // IMAGE_WIDTH)
            top_y = min(height - 1, y * height // IMAGE_HEIGHT)
            bottom_y = min(
                height - 1,
                (y + 1) * height // IMAGE_HEIGHT,
            )

            top = pixels[top_y][sx]
            bottom = pixels[bottom_y][sx]

            top_visible = top[3] >= 128
            bottom_visible = bottom[3] >= 128

            if top_visible and bottom_visible:
                line.append(
                    f"\033[38;2;{top[0]};{top[1]};{top[2]}m"
                    f"\033[48;2;{bottom[0]};{bottom[1]};{bottom[2]}m"
                )

            elif top_visible:
                line.append(
                    f"\033[38;2;{top[0]};{top[1]};{top[2]}m"
                )

            elif bottom_visible:
                line.append(
                    f"\033[48;2;{bottom[0]};{bottom[1]};{bottom[2]}m"
                )

            else:
                line.append(" ")

        lines.append("".join(line) + RESET)

    return lines


def mascot(ascii_mode=False):
    """Render the PNG mascot or fall back to text."""
    mode = os.environ.get("DASHBOARD_MASCOT", "image").lower()

    if mode in ("text", "ascii") or ascii_mode:
        return _text_mascot(ascii_mode)

    try:
        return _render_png()

    except (OSError, ValueError, struct.error, zlib.error):
        return _text_mascot(ascii_mode)


def _text_mascot(ascii_mode=False):
    """Return the text-based mascot fallback."""
    if ascii_mode:
        return [" /#\\", "(o.o)", " /#\\"]

    return [" ", " ", " "]