#!/usr/bin/env python3
"""Профили яркости области: где кончается фон и начинается набор.

Сверять «на глаз» маленькую разницу в 40px бессмысленно, а наивный «первый
тёмный пиксель» ловит градиент фона. Здесь на каждой строке области считаем
отклонение от медианы строки и самую длинную непрерывную полосу: у глиф 800px
полоса ~90px, у фонового свечения — единицы. Так цифра не маскируется градиентом.

    python3 docs/presentations/bb2/tools/align.py docs/presentations/build/render/demo-02.png \
        --ref section_light --region 1050,440,1885,1000
    python3 docs/presentations/bb2/tools/align.py <кадр.png> --ref <эталон> [--step 20]
"""

from __future__ import annotations

import argparse
import pathlib
import sys
from statistics import median

from PIL import Image

# Эталонные кадры брендбука лежат во временной папке сверки.
REFS = pathlib.Path("/private/var/folders/jt/t7jthbl96md7vg3y22jxw9p80000gp/T/opencode/bb_slides")
CANVAS = 1920


def frame(path: pathlib.Path) -> Image.Image:
    """Ищет кадр как указан, рядом с эталонами и с .png, если расширения нет."""
    candidates = [path, path.with_suffix(".png"), REFS / f"{path.stem}.png"]
    for candidate in candidates:
        if candidate.exists():
            return Image.open(candidate).convert("RGB")
    raise SystemExit(f"нет файла {path} (искал ещё среди эталонов в {REFS})")


def rows(im: Image.Image, region: tuple[int, int, int, int], step: int, threshold: int):
    """По строке области: сколько пикселей отошли от медианы строки и самая длинная полоса таких."""
    left, top, right, bottom = region
    scale = im.width / CANVAS
    px = im.load()
    for y1920 in range(top, bottom, step):
        y = round(y1920 * scale)
        xs = range(round(left * scale), round(right * scale))
        base = median(sum(px[x, y]) / 3 for x in xs)
        flags = [abs(sum(px[x, y]) / 3 - base) > threshold for x in xs]
        longest = run = 0
        for flag in flags:
            run = run + 1 if flag else 0
            longest = max(longest, run)
        yield y1920, sum(flags), round(longest / scale)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shot", type=pathlib.Path, help="наш кадр 1920×1080")
    parser.add_argument("--ref", type=pathlib.Path, required=True, help="эталон Figma")
    parser.add_argument("--region", default="0,0,1920,1080", help="x0,y0,x1,y1 в координатах слайда")
    parser.add_argument("--step", type=int, default=20)
    parser.add_argument("--threshold", type=int, default=20, help="отклонение от медианы строки")
    parser.add_argument("--mass", type=int, default=40, help="длина полосы, которую считаем глифом")
    args = parser.parse_args(argv)

    region = tuple(int(v) for v in args.region.split(","))
    if len(region) != 4:
        raise SystemExit("--region ждёт x0,y0,x1,y1")

    images = {"наш": frame(args.shot), "эталон": frame(args.ref)}
    profiles = {name: list(rows(im, region, args.step, args.threshold)) for name, im in images.items()}

    for y in sorted({y for rows_list in profiles.values() for y, _, _ in rows_list}):
        cells = []
        for name, rows_list in profiles.items():
            found = next((row for row in rows_list if row[0] == y), None)
            cells.append(f"{name}: {found[1]:>4} px, полоса {found[2]:>4} px" if found else f"{name}: —")
        print(f"y {y:>4}  " + "   |   ".join(cells))

    # Итог одной строкой: где у каждого кадра начинается набор и где он кончается.
    for name, rows_list in profiles.items():
        lines = [y for y, _, longest in rows_list if longest >= args.mass]
        print(f"{name}: набор с y={min(lines, default='—')} по y={max(lines, default='—')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
