"""Entrypoint for the News-28 v2 entry: validate entry.png and copy it to the output directory."""
import os
import shutil
import struct

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # 1 MiB
EXPECTED_SIZE = (1024, 1024)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        raise FileNotFoundError(f"entry.png not found: {src}")
    with open(src, "rb") as f:
        data = f.read()
    if len(data) == 0:
        raise ValueError("entry.png is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    if data[:8] != PNG_MAGIC:
        raise ValueError("entry.png is not a PNG (bad magic bytes)")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"entry.png copied to {dst} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
