#!/usr/bin/env python3
"""Thin entrypoint for the News-28 v3 front page.

Validates the pre-rendered entry.png (PNG magic, 1024x1024) and copies it
to the output directory (MAKEFUN_OUTPUT_DIR, or /output by default).
The image itself is produced by build_page.py; this file only checks it
and hands it to the grader.
"""
import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    with open(SRC, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG file")
    if len(data) < 33:
        raise SystemExit("entry.png is too small to be a valid PNG")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        raise SystemExit(
            "entry.png must be 1024x1024, got %dx%d" % (width, height))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(SRC, os.path.join(out_dir, "entry.png"))
    print("entry.png (%dx%d, %d bytes) -> %s/entry.png"
          % (width, height, len(data), out_dir))


if __name__ == "__main__":
    main()
