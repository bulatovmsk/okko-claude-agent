"""Санитайзер SVG-экспорта Figma для ББ-кита.

``download_assets`` отдаёт не только узел: в файл попадают прямоугольник всей
страницы, подложка ``#BBBBBB``, ``clipPath``, ``filter`` с тенью и ``defs`` с
градиентами страницы. Здесь оставляем пути самого узла и перекрашиваем их в
``currentColor`` — тогда один логотип работает и на светлой, и на тёмной теме.

Отбор по геометрии нужен: в экспорте «лапки-марки» лежат два служебных пути
размером 24 000 условных единиц на весь холст. Поэтому bounding box считаем
обходом команд пути, а не наивным перебором чисел: у ``h``/``v``-сегментов чисел
на одну меньше, пары съезжают, и фильтр терял буквы («kk» пропадали из okko).

Геометрия в TARGETS — размеры узла из макета. У лапки титула экспорт обрезан
пересечением со слайдом (950×1040), а пути живут в своём боксе 1029×1333,
поэтому viewBox задаём вручную.

Запуск:  python3 docs/presentations/bb2/tools/clean-svg.py
"""

import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# Файлы из Figma (<имя>.raw.svg) → (куда писать, ширина, высота viewBox узла).
TARGETS = {
    "logo-lapka.raw.svg": ("logo-lapka.svg", 44, 57),
    "logo-paw-mark.raw.svg": ("logo-paw-mark.svg", 293, 388),
    "logo-okko.raw.svg": ("logo-okko.svg", 714, 264),
    "cover-paw.raw.svg": ("cover-paw.svg", 1029.173, 1333.259),
}

PATH_RE = re.compile(r'<path[^>]*\bd="([^"]+)"')
TOKEN_RE = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])|(-?\d*\.?\d+(?:e[-+]?\d+)?)", re.IGNORECASE)
# Сколько чисел в аргументе у команды и какие из них точки.
ARGUMENTS = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7, "z": 0}


def path_box(d: str) -> tuple[float, float, float, float]:
    """Ограничивающий прямоугольник пути: обходим команды, контрольные точки кривых тоже годятся.

    Нужен именно обход: у «kk» в логотипе Okko есть ``h``/``v``-сегменты, у них
    на группу число координат меньше, и перебором пар границы не собрать.
    """
    tokens = TOKEN_RE.findall(d)
    xs: list[float] = []
    ys: list[float] = []
    index = 0
    x = y = start_x = start_y = 0.0

    while index < len(tokens):
        letter, _ = tokens[index]
        if not letter:
            break
        command = letter.lower()
        index += 1
        if command == "z":
            x, y = start_x, start_y
            continue
        size = ARGUMENTS[command]
        shift_x, shift_y = (x, y) if letter.islower() else (0.0, 0.0)
        # Повторяющиеся группы без буквы — та же команда (implicit repeat).
        while index < len(tokens) and not tokens[index][0] and index + size <= len(tokens):
            group = [float(tokens[index + step][1]) for step in range(size)]
            index += size
            if command == "h":
                x = group[0] + shift_x
            elif command == "v":
                y = group[0] + shift_y
            elif command == "a":
                x, y = group[-2] + shift_x, group[-1] + shift_y
            else:  # m l t s q c: точки парами, последняя пара — конец сегмента
                for step in range(0, size, 2):
                    xs.append(group[step] + shift_x)
                    ys.append(group[step + 1] + shift_y)
                x, y = group[-2] + shift_x, group[-1] + shift_y
                if command == "m":
                    start_x, start_y = x, y
            xs.append(x)
            ys.append(y)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else (0.0, 0.0, 0.0, 0.0)


def inside(box, width: float, height: float, slack: float = 8.0) -> bool:
    """Путь принадлежит узлу, если целиком лежит в его viewBox.

    «Пересекает viewBox» для отбора не годится: служебные формы страницы
    перекрывают узел целиком и проходили бы такой фильтр.
    """
    left, top, right, bottom = box
    return left >= -slack and top >= -slack and right <= width + slack and bottom <= height + slack


def clean(source: Path, target: Path, width: float, height: float) -> None:
    svg = source.read_text(encoding="utf-8", errors="replace")
    paths = []
    for d in PATH_RE.findall(svg):
        box = path_box(d)
        if inside(box, width, height):
            paths.append(d)
        else:
            print(f"  {source.name}: путь вне viewBox {box} — служебный, отброшен")
    if not paths:
        raise SystemExit(f"{source.name}: в экспорте не осталось ни одного пути узла")
    body = "\n".join(f'  <path d="{d}" fill="currentColor"/>' for d in paths)
    target.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}" height="{height:g}" '
        f'viewBox="0 0 {width:g} {height:g}" role="img" aria-label="Okko">\n'
        f"{body}\n</svg>\n",
        encoding="utf-8",
    )
    print(f"{source.name} -> {target.name}: {len(paths)} путей, {target.stat().st_size} Б")


def main() -> None:
    for raw, (name, width, height) in TARGETS.items():
        source = ASSETS / raw
        if source.exists():
            clean(source, ASSETS / name, width, height)


if __name__ == "__main__":
    main()
