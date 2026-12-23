#!/usr/bin/env python3
"""Write the Cat Crime Scene entry picture to the output path.

The picture ships beside this file as ``entry.png`` (1024x1024, wordless).
Destination priority: ``argv[1]``, then ``$MAKEFUN_OUTPUT_DIR/entry.png``,
then ``/output/entry.png``. The PNG header is checked before copying so a
corrupt asset fails loudly instead of producing an invalid entry.
"""

import os
import struct
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
WANT = (1024, 1024)
ASSET = Path(__file__).resolve().parent / "entry.png"
MAX_BYTES = 1_048_576


def destination(argv):
    if len(argv) > 1:
        return Path(argv[1])
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(folder) / "entry.png" if folder else Path("/output/entry.png")


def check(data):
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    if len(data) < 24 or data[:8] != PNG_MAGIC or data[12:16] != b"IHDR":
        raise SystemExit("entry.png is not a whole PNG")
    size = struct.unpack(">II", data[16:24])
    if size != WANT:
        raise SystemExit(f"entry.png is {size[0]}x{size[1]}, want 1024x1024")


def main(argv):
    data = ASSET.read_bytes()
    check(data)
    out = destination(argv)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
