"""Entrypoint for news-image-20261206.

Copies the pre-rendered entry.png (same directory) to the output directory
make.fun provides via MAKEFUN_OUTPUT_DIR. Stdlib only: the image grader
runs on a plain Python image without Pillow, so this file must not import
PIL or any third-party module.
"""
import os
import shutil
import struct
import sys


def png_size(path):
    with open(path, "rb") as fh:
        header = fh.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print("entry.png not found next to main.py", file=sys.stderr)
        return 1
    width, height = png_size(src)
    if width > 1024 or height > 1024:
        print(f"entry.png too large: {width}x{height}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"copied entry.png ({width}x{height}) to {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
