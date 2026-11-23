#!/usr/bin/env python3
"""Собирает кадры деки в один контрольный лист — смотреть ревью удобнее одним файлом.

    python3 docs/presentations/bb2/tools/contact.py docs/presentations/build/render/demo-*.png
"""

from __future__ import annotations

import argparse
import pathlib
import sys

from PIL import Image

CELL = 480  # ширина кадра в листе, 1920 / 4


def sheet(paths: list[pathlib.Path], columns: int, pad: int = 8) -> Image.Image:
    height = int(CELL / 1920 * 1080)
    rows = -(-len(paths) // columns)
    canvas = Image.new("RGB", (columns * (CELL + pad) + pad, rows * (height + pad) + pad), (11, 11, 13))
    for index, path in enumerate(paths):
        frame = Image.open(path).convert("RGB").resize((CELL, height), Image.LANCZOS)
        x = pad + (index % columns) * (CELL + pad)
        y = pad + (index // columns) * (height + pad)
        canvas.paste(frame, (x, y))
    return canvas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", nargs="+", type=pathlib.Path)
    parser.add_argument("-o", "--out", type=pathlib.Path, default=None)
    parser.add_argument("--columns", type=int, default=4)
    args = parser.parse_args(argv)

    out = args.out or args.frames[0].parent / "overview.png"
    by_number = lambda p: int("".join(c for c in p.stem if c.isdigit()) or 0)
    sheet(sorted(args.frames, key=by_number), args.columns).save(out)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
