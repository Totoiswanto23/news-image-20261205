#!/usr/bin/env python3
"""Entry program for the news-image-20261205 bounty.

Built on Saturday 5 December 2026, after the competition opened, as a
single-file Python 3.13 program using only the standard library.

The program takes the front-page image ``entry.png`` that sits next to
this script, validates it (format, size, dimensions), and copies it to
the output directory so the make.fun checker can pick it up.

The image itself is a 1024x1024 front page summarising the world news of
Saturday 5 December 2026: the lead story is former Trump adviser John
Bolton being sentenced to six months in prison, alongside the Kyiv
attack (25 killed), the Nvidia share slump, the Sarov blast, and the
World Chess Championship Game 9 draw, with an ALSO TODAY strip and a
footer. It was drawn with Python (PIL) from verified news reports, using
flat icons only -- no fake photos.

Usage:
    MAKEFUN_OUTPUT_DIR=out python3 main.py

The output directory defaults to /output when the environment variable
is not set.
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576  # 1 MiB, the bounty size cap for the entry image
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8"


def fail(message):
    """Print an error to stderr and exit with a nonzero status."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def png_dimensions(data):
    """Return (width, height) read from the PNG IHDR chunk."""
    if len(data) < 33:
        fail("PNG file is too short to contain an IHDR chunk")
    if data[12:16] != b"IHDR":
        fail("PNG file has no IHDR chunk where one was expected")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def jpeg_dimensions(data):
    """Return (width, height) read from a JPEG SOF0/1/2 marker."""
    pos = 2
    while pos + 9 <= len(data):
        if data[pos] != 0xFF:
            fail("JPEG file has a malformed marker stream")
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        if pos + 4 > len(data):
            fail("JPEG file ends inside a marker length")
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if length < 2 or pos + 2 + length > len(data):
            fail("JPEG file has a bad segment length")
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + length
    fail("JPEG file contains no SOF0/SOF1/SOF2 frame header")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    if not os.path.isfile(source):
        fail(f"entry image not found: {source}")

    with open(source, "rb") as handle:
        data = handle.read()

    if data[:8] == PNG_MAGIC:
        kind = "PNG"
        width, height = png_dimensions(data)
    elif data[:2] == JPEG_MAGIC:
        kind = "JPEG"
        width, height = jpeg_dimensions(data)
    else:
        fail("entry.png is neither PNG nor JPEG (bad magic bytes)")

    if len(data) > MAX_BYTES:
        fail(
            f"entry.png is {len(data)} bytes, over the "
            f"{MAX_BYTES} byte limit"
        )
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        fail(
            f"entry.png is {width}x{height}, over the "
            f"{MAX_WIDTH}x{MAX_HEIGHT} limit"
        )

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")

    shutil.copyfile(source, dest)

    with open(dest, "rb") as handle:
        copied = handle.read()
    digest = hashlib.sha256(data).hexdigest()
    if hashlib.sha256(copied).hexdigest() != digest:
        fail("copied entry.png does not match the original (sha256 mismatch)")

    print(
        f"entry.png: {len(data)} bytes, {width}x{height} {kind}, "
        f"sha256 {digest[:16]}..., copied to {dest}"
    )


if __name__ == "__main__":
    main()
