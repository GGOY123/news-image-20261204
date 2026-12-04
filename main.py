#!/usr/bin/env python3
"""news-image-20261204 entrypoint.

The front page for Friday 4 December 2026 ships in this repository as
entry.png, rendered ahead of time by build_image.py. Grading runs this
file twice in a sandbox without network access; each run places the
same bytes at /output/entry.png, so the judge receives the identical
picture on both runs.
"""

import hashlib
import os
import struct
import sys

BYTE_LIMIT = 1048576
EDGE_LIMIT = 1024
PNG_MAGIC = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))


def gate_problems(blob: bytes) -> list[str]:
    """Describe every way blob breaks the image gate, in plain words."""
    found: list[str] = []
    if len(blob) > BYTE_LIMIT:
        found.append(f"entry.png weighs {len(blob)} bytes, over the {BYTE_LIMIT} cap")
    if blob[:8] != PNG_MAGIC or blob[12:16] != b"IHDR":
        found.append("entry.png lacks a readable PNG header")
        return found
    wide, tall = struct.unpack(">II", blob[16:24])
    if wide > EDGE_LIMIT or tall > EDGE_LIMIT:
        found.append(f"entry.png measures {wide}x{tall}, over the {EDGE_LIMIT} edge cap")
    return found


def deliver() -> int:
    """Copy the bundled picture to the grader's output folder."""
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    picture_path = os.path.join(repo_dir, "entry.png")
    with open(picture_path, "rb") as handle:
        payload = handle.read()
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(target_dir, exist_ok=True)
    with open(os.path.join(target_dir, "entry.png"), "wb") as handle:
        handle.write(payload)
    digest = hashlib.sha256(payload).hexdigest()
    print(f"entry.png delivered: {len(payload)} bytes, sha256 {digest}")
    for issue in gate_problems(payload):
        print(f"gate warning: {issue}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(deliver())
