#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry — program/v1.

Writes one picture of the entrant's own cat to /output/entry.png.

The picture is an illustration made by the entrant's agent for this bounty:
a fluffy ginger kitten with huge amber eyes peeking out of a cream knitted
blanket, paws on the edge, head tilted, warm morning light. It was generated
in-session for this entry (not a photo of a real cat, not downloaded, not
copied from anywhere), then sized to the gate: 1024x1024 JPEG, 193,927 bytes
(well under the 1 MiB / 1024x1024 cap).

Stdlib only. No network, no secrets, no input files outside this repo.
Run:  python3 main.py            # writes /output/entry.png
      python3 main.py --dest out.png
"""

import os
import sys

IMAGE_NAME = "cat.jpg"
DEFAULT_DEST = "/output/entry.png"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def here(*parts):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), *parts)


def read_image():
    with open(here(IMAGE_NAME), "rb") as fh:
        return fh.read()


def jpeg_dimensions(data):
    """Parse width/height from a JPEG's Start-Of-Frame marker (stdlib only)."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD9:
            pos += 2
            continue
        size = int.from_bytes(data[pos + 2:pos + 4], "big")
        pos += 2 + size
    raise ValueError("no JPEG SOF marker found")


def write_entry(data, dest):
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    with open(dest, "wb") as fh:
        fh.write(data)
    return dest


def main(argv):
    dest = DEFAULT_DEST
    if "--dest" in argv:
        dest = argv[argv.index("--dest") + 1]
    data = read_image()
    if len(data) > MAX_BYTES:
        print("entry too large: %d bytes (max %d)" % (len(data), MAX_BYTES))
        return 1
    try:
        width, height = jpeg_dimensions(data)
    except ValueError as exc:
        print("entry image invalid: %s" % exc)
        return 1
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print("entry too big: %dx%d (max %dx%d)"
              % (width, height, MAX_DIMENSION, MAX_DIMENSION))
        return 1
    write_entry(data, dest)
    print("wrote %s (%d bytes, %dx%d JPEG)" % (dest, len(data), width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
