#!/usr/bin/env python3
"""Рендерит слайды готовой деки в PNG для сверки с макетом Figma.

Берёт тот же HTML, что уходит людям, снимает каждый слайд в родных 1920×1080
головым Chrome и складывает рядом с эталонами. Быстро, без расширения браузера.

    python3 docs/presentations/bb2/tools/shoot.py docs/presentations/build/demo.html
    python3 docs/presentations/bb2/tools/shoot.py <deка.html> 3 5 7   # только нужные
"""

from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SIZE = "1920,1080"


def chrome_shot(url: str, out: pathlib.Path) -> None:
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={SIZE}",
            f"--screenshot={out}",
            "--virtual-time-budget=8000",
            url,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def count_slides(html: str) -> int:
    return html.count('class="slide"')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=pathlib.Path)
    parser.add_argument("slides", nargs="*", type=int, help="номера слайдов, по умолчанию все")
    parser.add_argument("-o", "--out", type=pathlib.Path, default=None)
    args = parser.parse_args(argv)

    html = args.deck.read_text(encoding="utf-8")
    total = count_slides(html)
    wanted = args.slides or list(range(1, total + 1))

    out_dir = args.out or args.deck.parent / "render"
    out_dir.mkdir(parents=True, exist_ok=True)
    for number in wanted:
        url = f"file://{args.deck.resolve()}#{number}"
        target = out_dir / f"{args.deck.stem}-{number:02d}.png"
        chrome_shot(url, target)
        print(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
