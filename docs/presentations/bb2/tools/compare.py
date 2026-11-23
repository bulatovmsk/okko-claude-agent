#!/usr/bin/env python3
"""Листы сверки рендера с эталонами Figma: слева наш кадр, справа эталон.

Эталоны сняты со страницы «Шаблон презентации» в масштабе страницы (1400×788),
наши кадры — headless Chrome в 1920×1080. Оба приводим к одной ширине: иначе
разница в масштабе маскирует расхождения по координатам.

    python3 docs/presentations/bb2/tools/compare.py
    python3 docs/presentations/bb2/tools/compare.py --pairs 6=chart_light
"""

from __future__ import annotations

import argparse
import pathlib
import sys

from PIL import Image, ImageDraw

RENDER = pathlib.Path(__file__).resolve().parents[2] / "build" / "render"
REFS = pathlib.Path("/private/var/folders/jt/t7jthbl96md7vg3y22jxw9p80000gp/T/opencode/bb_slides")

# Кадр деки → эталон. Тема указана в имени эталона: сверяем то, что собрали.
PAIRS = [
    ("demo-02", "section_light"),
    ("demo-03", "content_center_light"),
    ("demo-04", "content_left_white"),
    ("demo-06", "chart_light"),
    ("demo-08", "table_light"),
    ("demo-09", "conclusions_dark"),
    ("demo-10", "manifest_dark"),
    ("demo-11", "welcome_dark"),
    ("demo-12", "greeting2_dark"),
    ("demo-13", "photo_bg_light"),
    ("demo-15", "empty_dark"),
    ("demo-16", "final_contacts_light"),
]

CELL = 620  # ширина одного кадра в листе
PAD = 8


def strip(pair: tuple[str, str]) -> Image.Image | None:
    left, right = pair
    ours = RENDER / f"{left}.png"
    ref = REFS / f"{right}.png"
    missing = [str(p) for p in (ours, ref) if not p.exists()]
    if missing:
        print(f"  пропуск {left} = {right}: нет {', '.join(missing)}")
        return None
    height = int(CELL / 1920 * 1080)
    canvas = Image.new("RGB", (2 * CELL + 3 * PAD, height + 2 * PAD), (11, 11, 13))
    draw = ImageDraw.Draw(canvas)
    for offset, path in enumerate((ours, ref), start=1):
        frame = Image.open(path).convert("RGB").resize((CELL, height), Image.LANCZOS)
        canvas.paste(frame, (PAD + (offset - 1) * (CELL + PAD), PAD))
    # Метка под парой: без неё через два экрана не вспомнить, что где.
    draw.text((PAD, height + PAD + 2), f"{left}  ←  {right}", fill=(190, 190, 200))
    return canvas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", nargs="*", help="пары в виде 6=chart_light")
    parser.add_argument("--rows", type=int, default=3, help="пар в одном листе")
    args = parser.parse_args(argv)

    if args.pairs:
        pairs = []
        for spec in args.pairs:
            number, ref = spec.split("=", 1)
            pairs.append((f"demo-{int(number):02d}", ref))
    else:
        pairs = PAIRS

    sheets = [pairs[i : i + args.rows] for i in range(0, len(pairs), args.rows)]
    for index, rows in enumerate(sheets, start=1):
        strips = [s for s in (strip(row) for row in rows) if s]
        if not strips:
            continue
        stack = Image.new(
            "RGB",
            (strips[0].width, sum(s.height + PAD for s in strips) + PAD),
            (11, 11, 13),
        )
        y = PAD
        for strip_image in strips:
            stack.paste(strip_image, (PAD, y))
            y += strip_image.height + PAD
        out = RENDER / f"compare-{index}.png"
        stack.save(out)
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
