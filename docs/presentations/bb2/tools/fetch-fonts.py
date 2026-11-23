"""Загрузка шрифтов ББ-кита (Unbounded + Montserrat) и локальный ``fonts.css``.

Кит отдаётся одним HTML-файлом, поэтому шрифты должны лежать рядом и на билде
кодироваться в base64. Берём с Google Fonts только нужные начертания и только
кириллицу с латиницей: вёрстка презентаций не использует вьетнамские и
расширенные латинские подмножества.

Обе гарнитуры распространяются под SIL Open Font License.

Запуск:  python3 docs/presentations/bb2/tools/fetch-fonts.py
"""

from __future__ import annotations

import pathlib
import re
import urllib.request

BASE = pathlib.Path(__file__).resolve().parent.parent
FONTS = BASE / "fonts"

URL = (
    "https://fonts.googleapis.com/css2"
    "?family=Unbounded:wght@500;600;700&family=Montserrat:wght@500;600;700&display=swap"
)
# Chrome-подобный UA, иначе API отдаёт устаревшие ttf.
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)

# Подмножества, которые нужны для русских и английских слайдов.
KEEP_SUBSETS = {"cyrillic", "cyrillic-ext", "latin"}

BLOCK_RE = re.compile(r"/\* ([a-z-]+) \*/\s*(@font-face \{.*?\})", re.S)


def main() -> None:
    FONTS.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(URL, headers={"User-Agent": UA})
    css = urllib.request.urlopen(request, timeout=60).read().decode("utf-8")

    out: list[str] = []
    seen: dict[str, str] = {}
    total = 0
    for subset, block in BLOCK_RE.findall(css):
        if subset not in KEEP_SUBSETS:
            continue
        family = re.search(r"font-family: '([^']+)'", block).group(1)
        weight = re.search(r"font-weight: (\d+)", block).group(1)
        url = re.search(r"url\((https://[^)]+\.woff2)\)", block).group(1)
        name = f"{family.replace(' ', '')}-{weight}-{subset}.woff2"
        if name not in seen:
            data = urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60
            ).read()
            (FONTS / name).write_bytes(data)
            seen[name] = name
            total += len(data)
        out.append(
            block.replace(url, name)
            .replace("font-display: swap;", "")
            .strip()
        )
        print(f"  {family} {weight} {subset}: {(FONTS / name).stat().st_size // 1024} КБ")

    (FONTS / "fonts.css").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"\n{len(seen)} файлов, {total // 1024} КБ -> fonts/fonts.css")


if __name__ == "__main__":
    main()
