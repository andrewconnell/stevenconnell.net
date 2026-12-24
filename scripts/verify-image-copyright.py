#!/usr/bin/env python3
"""Fail if a published image has no copyright notice.

Usage: verify-image-copyright.py <public-dir> <notice> [name-to-skip ...]
A name to skip is the start of a file name listed in `imagesNotMine`.
"""
import pathlib
import sys

root, notice, *skip = sys.argv[1:]
images = [
    p
    for p in pathlib.Path(root).rglob("*")
    if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
    and not p.name.startswith(tuple(skip) or ("\0",))
]
missing = [p for p in images if notice.encode() not in p.read_bytes()]
for p in missing:
    print(f"no copyright notice: {p}")
print(f"{len(images) - len(missing)} of {len(images)} images carry {notice!r}")
sys.exit(1 if missing or not images else 0)
