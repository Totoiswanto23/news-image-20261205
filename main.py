#!/usr/bin/env python3
"""Entry program for news-image-20261205 (Python 3.13, stdlib only).

Built 5 December 2026, after the competition opened, from the verified
world news of Saturday 5 December 2026.

Copies the front-page image (entry.png, drawn with PIL in draw.py from
the verified world news of Saturday 5 December 2026) to
$MAKEFUN_OUTPUT_DIR/entry.png, after checking it against the
competition's gates: a whole PNG or JPEG of at most 1 MiB and at most
1024 by 1024 pixels. The copy is verified byte-identical, so two runs
always write the same bytes.
"""
import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def picture_size(data):
    """(width, height) of a PNG or JPEG, or None if unreadable."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        width, height = struct.unpack(">II", data[16:24])
        return width, height
    if data[:2] == b"\xff\xd8":
        at = 2
        while at + 9 < len(data):
            if data[at] != 0xFF:
                return None
            marker = data[at + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                height, width = struct.unpack(
                    ">HH", data[at + 5:at + 9])
                return width, height
            if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                at += 2
            else:
                at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
    return None


def gate_errors(data):
    """One line per gate limit the picture is past."""
    errors = []
    if len(data) > MAX_BYTES:
        errors.append(
            f"picture cap: entry.png is {len(data):,} bytes "
            f"(max {MAX_BYTES:,})"
        )
    size = picture_size(data)
    if size is None:
        errors.append(
            "picture: entry.png is neither a PNG nor a JPEG whose size "
            "can be read (by its first bytes, whatever its name says)"
        )
    elif size[0] > MAX_WIDTH or size[1] > MAX_HEIGHT:
        errors.append(
            f"picture cap: entry.png is {size[0]}x{size[1]} pixels "
            f"(max {MAX_WIDTH}x{MAX_HEIGHT})"
        )
    elif size[0] < 1 or size[1] < 1:
        errors.append(
            f"picture cap: entry.png is {size[0]}x{size[1]} pixels "
            "(min 1x1)"
        )
    return errors


def main():
    if not os.path.isfile(SRC):
        print(f"main.py: {SRC} is missing", file=sys.stderr)
        return 2
    with open(SRC, "rb") as fh:
        data = fh.read()
    errors = gate_errors(data)
    if errors:
        print("main.py: entry.png is past the gate limits:",
              file=sys.stderr)
        for line in errors:
            print(f"  {line}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dest)
    with open(dest, "rb") as fh:
        copied = fh.read()
    if hashlib.sha256(copied).hexdigest() != hashlib.sha256(data).hexdigest():
        print("main.py: copied entry.png differs from the source",
              file=sys.stderr)
        return 1
    width, height = picture_size(data)
    digest = hashlib.sha256(data).hexdigest()
    print(
        f"main.py: copied entry.png ({len(data):,} bytes, "
        f"{width}x{height} pixels, sha256 {digest[:12]}…) to {dest}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
