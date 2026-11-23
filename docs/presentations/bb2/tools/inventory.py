"""Инвентарь слайдов страницы «Шаблон презентации» из дампа ``get_metadata``.

Слайды в дампе лежат плоским списком, а секции — это тонкие подписи-плашки
(``height="10"``). Поэтому слайд относится к секции по координатам: секция
задаёт горизонтальный пояс по x и нижнюю границу по y.

Запуск:
    python3 docs/presentations/bb2/tools/inventory.py <путь к дампу XML>
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict

# Пояса секций по x (копия 3118:*). Координаты взяты из подписей секций.
BANDS = [
    ("cover", 0, 1920),
    ("light", 3120, 11550),
    ("white", 12750, 21180),
    ("dark", 22380, 30810),
    ("navy", 32010, 40440),
]

# Подпись секции стоит сверху, поэтому граница «мастер / типовые» по y.
MASTER_MAX_Y = 18540

FRAME_RE = re.compile(
    r'^  <frame id="(?P<id>[\d:]+)" name="(?P<name>[^"]*)" '
    r'x="(?P<x>-?[\d.]+)" y="(?P<y>-?[\d.]+)" width="1920" height="1080">'
)


def band_of(x: float) -> str | None:
    for name, left, right in BANDS:
        if left - 200 <= x <= right:
            return name
    return None


def main() -> None:
    path = sys.argv[1]
    counts: dict[tuple[str, str, str], int] = defaultdict(int)
    ids: dict[tuple[str, str, str], list[str]] = defaultdict(list)

    with open(path, encoding="utf-8") as handle:
        for line in handle:
            match = FRAME_RE.match(line)
            if not match:
                continue
            node_id = match["id"]
            # Дубль 4620:* — те же слайды, берём только оригинальную копию.
            if node_id.startswith("4620:"):
                continue
            x, y = float(match["x"]), float(match["y"])
            band = band_of(x)
            if band is None or y < 14700:
                continue
            variant = "master" if y < MASTER_MAX_Y else "blank"
            key = (band, variant, match["name"])
            counts[key] += 1
            ids[key].append(node_id)

    current = None
    for key in sorted(counts, key=lambda k: (k[0], k[1], k[2])):
        band, variant, name = key
        if (band, variant) != current:
            current = (band, variant)
            print(f"\n## {band} / {variant}")
        print(f"  {counts[key]}x  {name:<40} {', '.join(ids[key][:2])}")


if __name__ == "__main__":
    main()
