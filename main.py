#!/usr/bin/env python3
"""Entrypoint: write the Monday 7 December 2026 news page to entry.png.

Stdlib only, so it runs in the make.fun sandbox without Pillow. The page
itself is drawn by render.py (run locally, where Pillow is available) and
shipped in this repo as entry.png; this program copies those exact bytes
to the output directory, which makes every run byte-identical.

Output directory: $MAKEFUN_OUTPUT_DIR if set, otherwise /output.
"""
import os
import shutil
import sys
from pathlib import Path


def output_dir() -> Path:
    """Where the sandbox expects the single output image."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(configured) if configured else Path("/output")


def source_image() -> Path:
    """The rendered page shipped beside this file in the repo."""
    return Path(__file__).resolve().parent / "entry.png"


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def main() -> int:
    src = source_image()
    if not src.is_file():
        print(f"missing rendered page: {src}", file=sys.stderr)
        return 1
    with src.open("rb") as fh:
        if fh.read(len(PNG_SIGNATURE)) != PNG_SIGNATURE:
            print(f"rendered page is not a PNG: {src}", file=sys.stderr)
            return 1
    dest_dir = output_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    # Copy bytes verbatim: no re-encoding, so two runs are identical.
    shutil.copyfile(src, dest)
    print(f"wrote {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
