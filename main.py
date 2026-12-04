#!/usr/bin/env python3
"""Entry for make.fun bounty news-image-20261204.

Copies the bundled entry.png (the 4 December 2026 front page) to
/output/entry.png. No network, no clock, no randomness: two runs write
identical bytes. MAKEFUN_OUTPUT_DIR stands in for /output outside the
grader's container.
"""
import os
import shutil
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def check_picture(path: Path) -> list[str]:
    """Gate-limit problems with the picture at path, one line each."""
    problems: list[str] = []
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        problems.append(f"picture cap: entry.png is {len(data)} bytes (max {MAX_BYTES})")
    if not data.startswith(PNG_SIGNATURE) or data[12:16] != b"IHDR":
        problems.append("picture: entry.png is not a PNG whose size can be read")
        return problems
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width > MAX_DIM or height > MAX_DIM:
        problems.append(f"picture cap: entry.png is {width}x{height} pixels (max {MAX_DIM}x{MAX_DIM})")
    return problems


def main() -> int:
    # The image ships beside this file; the copy is byte for byte, so the
    # judge sees exactly the front page build_image.py rendered.
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, out_dir / "entry.png")
    for problem in check_picture(source):
        print(problem, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
