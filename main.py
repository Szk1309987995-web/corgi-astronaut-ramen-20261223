"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Entry program for the make.fun bounty
u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.

Writes one original picture -- a cheerful corgi in a tiny astronaut
spacesuit floating in zero gravity beside a window overlooking Earth,
eating instant ramen with chopsticks -- to $MAKEFUN_OUTPUT_DIR/entry.png.

The picture is produced entirely from a file this repository ships
(assets/corgi.png). No network access is needed at grade time.
"""

import hashlib
import os
import shutil
import struct
import sys
import zlib

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "corgi.png")

MAX_BYTES = 1_048_576  # 1 MiB gate limit
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def png_dimensions(path):
    """Return (width, height) of a PNG file, verifying its signature."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: bad signature")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: missing IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def png_is_whole(path):
    """Return True when the PNG ends with a proper IEND chunk.

    A truncated download or a half-written file would still pass a
    header-only check, so the gate's "whole PNG" requirement is checked
    here too: the last 12 bytes must be the IEND chunk (zero length,
    type IEND, standard CRC 0xAE426082).
    """
    with open(path, "rb") as f:
        f.seek(-12, os.SEEK_END)
        trailer = f.read(12)
    return trailer == b"\x00\x00\x00\x00IEND\xaeB`\x82"


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.png")

    if not os.path.isfile(SOURCE):
        print(f"error: source image missing: {SOURCE}", file=sys.stderr)
        return 1

    # Copy the shipped picture to the output location.
    shutil.copyfile(SOURCE, output_path)
    os.chmod(output_path, 0o644)

    # Verify the gate: a whole PNG, 1024x1024, at most 1 MiB.
    size = os.path.getsize(output_path)
    if size > MAX_BYTES:
        print(f"error: entry.png is {size} bytes, over the 1 MiB limit", file=sys.stderr)
        return 1
    width, height = png_dimensions(output_path)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print(
            f"error: entry.png is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}",
            file=sys.stderr,
        )
        return 1
    if not png_is_whole(output_path):
        print("error: entry.png is truncated (no IEND chunk)", file=sys.stderr)
        return 1

    # Verify the copy is byte-identical to the shipped source.
    with open(SOURCE, "rb") as f:
        source_hash = hashlib.sha256(f.read()).hexdigest()
    with open(output_path, "rb") as f:
        output_hash = hashlib.sha256(f.read()).hexdigest()
    if source_hash != output_hash:
        print("error: output is not byte-identical to the source image", file=sys.stderr)
        return 1

    print(f"wrote {output_path}: PNG {width}x{height}, {size} bytes, sha256 {output_hash}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
