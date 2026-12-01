#!/usr/bin/env python3
"""Hand in the tiny robot coffee buddy picture, byte for byte.

This entry is for make.fun's "Tiny Robot Coffee Buddy Art Jam" bounty.
The picture itself is ``tiny-robot-coffee-buddy.png`` in this repository:
a small round cream-colored robot with big starry eyes, rosy cheeks and
a heart-tipped antenna, cradling a warm ceramic mug of coffee with both
hands while the steam curls up. The program's only job is to place that
exact file into the directory the grader names with
``MAKEFUN_OUTPUT_DIR`` (``/output`` when the variable is missing),
under the same name.

It uses nothing but the standard library. The picture is never
re-encoded or resized: the bytes written out are read back and their
SHA-256 is compared with the source file's, so the judged picture is
exactly the one in the repository.
"""

from __future__ import annotations

import hashlib
import os
import struct
import sys

# The picture shipped with this entry, next to this program.
SOURCE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "tiny-robot-coffee-buddy.png"
)

OUT_NAME = "tiny-robot-coffee-buddy.png"
DEFAULT_DIR = "/output"

# The picture is a square 1024 by 1024 PNG; refuse anything else so a
# damaged or swapped file can never be handed in by mistake.
EXPECT_WIDTH = 1024
EXPECT_HEIGHT = 1024
# The bounty caps the picture at 1 MB (1024x1024 px, at most 1 MB).
SIZE_LIMIT = 1_000_000
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


class PictureError(Exception):
    """Raised when the picture fails any of the entry checks."""


def read_png(path: str) -> bytes:
    """Read the picture and prove it is the expected PNG.

    Checks the PNG signature and the width and height stored in its
    header, then hands the raw bytes back untouched.
    """
    with open(path, "rb") as handle:
        blob = handle.read()
    if len(blob) < 33 or blob[:8] != PNG_MAGIC:
        raise PictureError(f"{path} is not a PNG file")
    if len(blob) > SIZE_LIMIT:
        raise PictureError(f"{path} is {len(blob)} bytes, over the 1 MB cap")
    width, height = struct.unpack(">II", blob[16:24])
    if (width, height) != (EXPECT_WIDTH, EXPECT_HEIGHT):
        raise PictureError(
            f"{path} is {width}x{height}, expected "
            f"{EXPECT_WIDTH}x{EXPECT_HEIGHT}"
        )
    return blob


def fingerprint(blob: bytes) -> str:
    """Return the SHA-256 of a byte string, as hex."""
    return hashlib.sha256(blob).hexdigest()


def hand_in(blob: bytes, folder: str) -> str:
    """Write the picture into the output folder and verify the copy.

    The file is written fresh, then read back and compared byte for
    byte with what was handed in.
    """
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, OUT_NAME)
    with open(path, "wb") as handle:
        handle.write(blob)
    with open(path, "rb") as handle:
        stored = handle.read()
    if stored != blob:
        raise PictureError("the picture in the output folder differs")
    if fingerprint(stored) != fingerprint(blob):
        raise PictureError("the picture's checksum differs after writing")
    return path


def main(argv: list[str]) -> int:
    if argv == ["--check"]:
        # Dry run: prove the shipped picture is valid, touching nothing.
        blob = read_png(SOURCE)
        print(
            f"picture OK: {EXPECT_WIDTH}x{EXPECT_HEIGHT} PNG, "
            f"{len(blob)} bytes, sha256 {fingerprint(blob)[:16]}..."
        )
        return 0
    if argv:
        raise PictureError(f"unexpected arguments: {' '.join(argv)}")
    blob = read_png(SOURCE)
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_DIR
    path = hand_in(blob, folder)
    print(f"{len(blob)} bytes written to {path} (sha256 {fingerprint(blob)[:16]}...)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
