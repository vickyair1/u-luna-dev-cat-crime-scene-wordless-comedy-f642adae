#!/usr/bin/env python3
"""Emit the bundled wordless cat picture as the competition entry.

The artwork lives next to this script.  It is validated as a whole
1024 by 1024 PNG within the size cap, then copied byte for byte to
the requested destination.
"""

import os
import sys
from pathlib import Path

SIGNATURE = bytes((137, 80, 78, 71, 13, 10, 26, 10))
SIDE = 1024
CAP = 1024 * 1024
HERE = Path(__file__).resolve().parent


def load_picture():
    """Return the artwork bytes after checking the PNG header."""
    blob = (HERE / "entry.png").read_bytes()
    if len(blob) > CAP:
        raise SystemExit("entry picture exceeds the one-mebibyte cap")
    if len(blob) < 33 or not blob.startswith(SIGNATURE):
        raise SystemExit("entry picture lacks a PNG signature")
    if blob[12:16] != b"IHDR":
        raise SystemExit("entry picture lacks an IHDR chunk")
    width = int.from_bytes(blob[16:20], "big")
    height = int.from_bytes(blob[20:24], "big")
    if (width, height) != (SIDE, SIDE):
        raise SystemExit(f"entry picture is {width}x{height}, expected 1024x1024")
    ihdr_length = int.from_bytes(blob[8:12], "big")
    if ihdr_length != 13:
        raise SystemExit("entry picture has a malformed IHDR chunk")
    if blob[24] != 8 or blob[25] not in (2, 6):
        raise SystemExit("entry picture is not 8-bit RGB or RGBA")
    return blob


def target_path(arguments):
    """Pick argv[1], else the output folder from the environment."""
    if len(arguments) > 1:
        return Path(arguments[1])
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if folder:
        return Path(folder) / "entry.png"
    return Path("/output/entry.png")


def run(arguments):
    picture = load_picture()
    destination = target_path(arguments)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(picture)
    return 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv))
