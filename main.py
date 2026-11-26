#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261126.

The image is bundled in this repository as entry.png: one 1024x1024 page
summing up Thursday 26 November 2026, drawn by build_image.py from that
day's reported news (tariffs on 14 partners, the Kuwait drone attack,
the Cairo tanker fire, and a million approved satellites). This program
draws nothing and uses no network; it validates the bundled PNG and
copies it to /output/entry.png, so both grading runs write the same bytes.
"""
from pathlib import Path
import hashlib
import shutil
import struct
import sys

SOURCE = Path(__file__).resolve().parent / "entry.png"
DEST_DIR = Path("/output")
DEST = DEST_DIR / "entry.png"

MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_dimensions(path):
    """Check the PNG signature and IHDR chunk, return (width, height)."""
    data = path.read_bytes()[:33]
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("entry.png is not a PNG file")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_iend_trailer(path):
    """Check the PNG ends with a valid IEND trailer chunk."""
    with open(path, "rb") as f:
        f.seek(-12, 2)
        trailer = f.read(12)
    length, chunk_type, crc = struct.unpack(">I4sI", trailer)
    if length != 0 or chunk_type != b"IEND" or crc != 0xAE426082:
        raise ValueError("entry.png does not end with a valid IEND trailer")


def main():
    size = SOURCE.stat().st_size
    if size > MAX_BYTES:
        raise ValueError("entry.png is %d bytes, over the 1 MiB limit" % size)
    width, height = read_dimensions(SOURCE)
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(
            "entry.png is %dx%d, expected 1024x1024" % (width, height))
    check_iend_trailer(SOURCE)
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, DEST)
    copied = DEST.stat().st_size
    if copied != size:
        raise ValueError(
            "wrote %d bytes to %s, expected %d" % (copied, DEST, size))
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != \
            hashlib.sha256(DEST.read_bytes()).hexdigest():
        raise ValueError("output bytes differ from entry.png")
    print("wrote %s (%d bytes, %dx%d)" % (DEST, size, width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main())
