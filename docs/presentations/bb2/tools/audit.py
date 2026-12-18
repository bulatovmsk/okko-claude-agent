#!/usr/bin/env python3
"""Технический аудит собранной деки: ритм композиций и метрики кадров.

Отправная точка проверки — НЕ «сборка без предупреждений», а вопрос «что человек
увидит на экране». Ответ дают два слоя:

  1. Ритм. Читает `data-layout` и `data-theme` из собранного HTML: что идёт
     подряд, где монотонность тем, сколько слайдов-сеток, есть ли разделители
     и слайды с изображением. Pillow и кадры для этого не нужны.
  2. Кадры. Если рядом лежат PNG из shoot.py, добавляет пиксельные метрики:
     покрытие чернилами, куда по высоте лёг контент, не лезет ли он в слоты
     колонтитула, и контраст чернил с фоном.

    python3 docs/presentations/bb2/tools/audit.py docs/presentations/build/отчёт.html
    python3 docs/presentations/bb2/tools/audit.py <deка.html> --no-frames
    python3 docs/presentations/bb2/tools/audit.py <deка.html> --strict  # exit 1, есть правки

Пороги — про читаемость с экрана на расстоянии, а не про WCAG-сертификат:
контраст 4.5:1 для набора, покрытие 2.2 % — ниже слайд-композиция выглядит
недобраным макетом.

Лэйауты проверяются по-разному, потому что воздух у них разный по смыслу:
BRAND (титул, разделитель, финал, фото, `empty`) — пустота и есть композиция,
кадры не меряем вовсе; SCHEME (`flow`, `diagram`) держится на расстояниях между
узлами, покрытие к ним не применяют; TEXT (наборные слайды) полосу не заполняет
по замыслу; DATA (сетки, кадры, дерево) — вот они обязаны быть собраны.
"""

from __future__ import annotations

import argparse
import glob as globmod
import pathlib
import re
import sys

# — Классы лэйаутов —
# COVER: обложечные слои брендбука и «пустые» страницы — не судим.
# SCHEME: схемы и процессы — воздух является частью композиции.
# DATA: композиции с данными — держат планку по заполнению.
# VISUAL: слайды с реальным изображением — нужны для проверки ритма.
COVER = {"title", "section", "contacts", "final", "empty", "photo",
         "greeting", "greeting-photo"}
SCHEME = {"flow", "diagram"}
TEXT = {"head-center", "head-left", "conclusions", "manifest", "chart", "chart-1-1"}
DATA = {"cards", "table", "pillars", "metrics", "split", "showcase",
        "gallery", "tree"}
# Дыру ищем только там, где фон — сплошной цвет темы: под кадром отличие
# пикселя от фона перестаёт означать «здесь нет содержимого», тёмная фотография
# начинается с почти фонового неба.
FLAT = DATA - {"split", "showcase", "gallery"}
GRID = {"cards", "table", "pillars", "metrics"}
CHART = {"chart", "chart-1-1"}  # краска «поля под данные» — не чернила, контраст по ним не меряем
VISUAL = {"split", "showcase", "gallery", "photo", "greeting", "greeting-photo"}

SLIDE_RE = re.compile(r'class="slide" data-layout="([^"]+)" data-theme="([^"]+)"')

# — Пиксельные метрики —
# Контентная область макета: 111 → 1808 по X, 140 → 1030 по Y (см. tokens.css).
CONTENT = (111, 140, 1809, 1001)
BANDS = (240, 950)      # полоса, в которой живёт содержимое контентного слайда
SLICES = 8              # на столько полос делим содержимое, ища пустоту
HOLE_SHARE = 3          # % чернил в полосе: ниже полоса считается пустой
HOLE_MIN = 3            # сколько пустых срезов подряд — уже дыра: два среза (178px)
                        # это обычный зазор между рядами карточек или шагами `flow` в композиции
STEP = 4                # прореживание: 480×270 отсчётов вместо 2 млн
INK_DELTA = 24          # чем отличается пиксель чернил от пикселя фона
FILL_MIN = 2.2          # % покрытия: ниже композиция выглядит пустой
CONTRAST_INK_MIN = 4.5  # контраст основного набора к фону
BG_SPREAD_MAX = 12      # разброс фона (из 255), выше которого он уже не сплошной
ZONE_INK_MAX = 20       # пикселей в запретной зоне, после чего считаем что контент вылез

# Запретные зоны: куда содержимое по макету не доходит. Низ — за линией
# колонтитула (1029) и ниже номера (1024±9); верх — щель между колонтитулом
# (до ~97) и началом контента (140); лево — между лапкой и контентным краем.
ZONES = {
    "низ": (111, 1042, 1809, 1072),
    "верх": (111, 100, 1809, 132),
    "лево": (95, 140, 107, 1000),
}

# Контраст синего акцента с фоном каждой темы — измерен, а не на глаз: он нужен
# одной строкой в сводке, потому что на тёмном фоне #483AFF даёт ~2,9:1 и годится
# только как графика и крупные числа, а на светлом — 5,4:1 и годится для текста.
ACCENT_RGB = (0x48, 0x3A, 0xFF)
ACCENT_CONTRAST = {"dark": 2.9, "blue": 2.5, "light": 5.4, "white": 6.3}


# Линейная яркость sRGB → относительная, и контраст по WCAG.
def _lin(channel: int) -> float:
    c = channel / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = rgb
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast(first: float, second: float) -> float:
    hi, lo = max(first, second), min(first, second)
    return (hi + 0.05) / (lo + 0.05)


def read_deck(path: pathlib.Path) -> list[tuple[str, str]]:
    """Пары (лэйаут, тема) в порядке слайдов — из собранного HTML."""
    return SLIDE_RE.findall(path.read_text(encoding="utf-8"))


def rhythm(slides: list[tuple[str, str]]) -> list[str]:
    """Флаги ритма: монотонность композиций, тем, отсутствие воздухa."""
    flags: list[str] = []
    content = [(layout, theme) for layout, theme in slides if layout not in COVER]
    total = len(content)
    if total == 0:
        return flags

    run_layout, run = "", 0
    for index, (layout, _) in enumerate(slides):
        run = run + 1 if layout == run_layout else 1
        run_layout = layout
        if run == 3:
            flags.append(
                f"слайды {index - 1}–{index}: три «{layout}» подряд — чередуйте композицию"
            )

    grids = sum(1 for layout, _ in content if layout in GRID)
    if total >= 5 and grids / total > 0.6:
        flags.append(f"{grids} слайдов из {total} — сетки (cards/table/pillars/metrics), "
                     "данные идут стеной")

    themes = [theme for _, theme in content]
    dominant = max(set(themes), key=themes.count)
    if total >= 5 and themes.count(dominant) / total > 0.85:
        flags.append(
            f"{themes.count(dominant)} из {total} контентных слайдов в теме «{dominant}» — "
            "светлая тема уместна под скриншоты и для смены блока"
        )

    if total >= 6 and "section" not in [layout for layout, _ in slides]:
        flags.append("нет ни одного `section`: длинные деки читаются хуже без разделителей блоков")

    visuals = sum(1 for layout, _ in slides if layout in VISUAL)
    if total >= 5 and visuals == 0:
        flags.append("ни одного слайда с реальным изображением: кейсы и результаты лучше показать кадром")

    last = slides[-1][0]
    if last not in {"final", "contacts"}:
        flags.append(f"последний слайд — «{last}»: финал деки обычно `contacts` + `final`")
    return flags


def analyse_frames(path: pathlib.Path) -> dict | None:
    """Метрики кадра: покрытие, центр тяжести чернил, вылезание, контраст.

    Возвращает None, если Pillow не установлен — тогда аудит остаётся
    ритмовым, как без кадров.
    """
    try:
        from PIL import Image
    except ImportError:
        return None

    with Image.open(path).convert("RGB") as frame:
        return _analyse(frame)


def _analyse(frame) -> dict:
    x0, y0, x1, y1 = CONTENT
    width, frame_height = frame.size
    x1, y1 = min(x1, width), min(y1, frame_height)

    # Одна выборка на весь разбор: координаты помним, чтобы не ходить по кадру дважды.
    samples: list[tuple[int, int, tuple[int, int, int]]] = []
    for y in range(y0, y1, STEP):
        for x in range(x0, x1, STEP):
            samples.append((x, y, frame.getpixel((x, y))))

    lums = [int(luminance(rgb) * 255) for _, _, rgb in samples]
    ordered = sorted(lums)
    background = ordered[len(ordered) // 2]
    ink = [(index, value) for index, value in enumerate(lums)
           if abs(value - background) > INK_DELTA]
    coverage = 100 * len(ink) / max(1, len(lums))

    # Однороден ли фон: у темы он сплошной, но поле под графикой, планшет таблицы
    # и градиент обложки дают разброс. На неоднородном фоне «чернила против фона»
    # теряет смысл: серое поле мнит себя пустотой, а контраст считается от среднего.
    base = sorted(value for value in lums if abs(value - background) <= INK_DELTA)
    bg_spread = (base[int(len(base) * 0.9)] - base[int(len(base) * 0.1)]) if base else 0
    solid_bg = bg_spread <= BG_SPREAD_MAX

    # Чернила по горизонтальным срезам полосы: так видно, где содержимое
    # кончается и где начинается пустота. Считаем плотность среза, а не долю от
    # общих чернил: иначе на плотном слайде пустая полоса выглядела бы заполненной.
    height = BANDS[1] - BANDS[0]
    slice_height = height / SLICES
    cells = max(1, int(slice_height / STEP) * len(range(x0, x1, STEP)))
    counts = [0] * SLICES
    for index, _ in ink:
        y = samples[index][1]
        if BANDS[0] <= y < BANDS[1]:
            counts[min(SLICES - 1, int((y - BANDS[0]) / slice_height))] += 1
    density = [100 * count / cells for count in counts]

    hole = longest_hole(density)
    tail = empty_tail(density)

    zones = {}
    for name, (zx0, zy0, zx1, zy1) in ZONES.items():
        hits = 0
        for y in range(max(0, zy0), min(frame_height, zy1), STEP):
            for x in range(max(0, zx0), min(width, zx1), STEP):
                if abs(int(luminance(frame.getpixel((x, y))) * 255) - background) > INK_DELTA:
                    hits += 1
        if hits > ZONE_INK_MAX:
            zones[name] = hits

    # Контраст: тот край гистограммы, что дальше от фона, — это основной набор.
    brightest, darkest = ordered[int(len(ordered) * 0.99)], ordered[int(len(ordered) * 0.01)]
    bg_lum = background / 255
    ink_contrast = max(contrast(bg_lum, brightest / 255), contrast(bg_lum, darkest / 255))

    accent_hits = sum(1 for _, _, rgb in samples
                      if all(abs(a - b) < 34 for a, b in zip(rgb, ACCENT_RGB)))

    return {
        "coverage": coverage,
        "density": density,
        "hole": hole,
        "tail": tail,
        "zones": zones,
        "ink_contrast": ink_contrast,
        "solid_bg": solid_bg,
        "accent_share": 100 * accent_hits / max(1, len(samples)),
    }


def slice_span(index: int) -> tuple[int, int]:
    """Координаты среза полосы: чтобы в отчёте называть место, а не «полосу 3»."""
    height = (BANDS[1] - BANDS[0]) / SLICES
    return (round(BANDS[0] + index * height), round(BANDS[0] + (index + 1) * height))


def longest_hole(density: list[float]) -> tuple[int, int] | None:
    """Самая длинная пустая полоса внутри содержимого, если вокруг неё есть чернила.

    Пустой срез сам по себе — не дефект: сверху и снизу слайда воздух нормален.
    Дырой он становится, когда контент есть и над ним, и под ним.
    """
    empty = [value < HOLE_SHARE for value in density]
    best = None
    start = None
    for index, is_empty in enumerate(empty + [False]):
        if is_empty and start is None:
            start = index
        elif not is_empty and start is not None:
            closed = index - start >= HOLE_MIN
            if closed and any(density[:start]) and any(density[index:]):
                top, _ = slice_span(start)
                _, bottom = slice_span(index - 1)
                best = (top, bottom)
            start = None
    return best


def empty_tail(density: list[float]) -> int:
    """Сколько пикселей полосы снизу свободно — признак недобраного низа слайда."""
    used = [index for index, value in enumerate(density) if value >= HOLE_SHARE]
    if not used:
        return 0
    return round((BANDS[1] - slice_span(max(used))[1]))


def frame_flags(layout: str, metrics: dict) -> list[str]:
    """Что в этом кадре надо править, а не «на что посмотреть»."""
    flags: list[str] = []
    if layout in COVER:
        return flags  # обложка, фото и `empty`: пустота там — замысел, а не дефект
    for name, hits in metrics["zones"].items():
        flags.append(f"контент лезет в зону «{name}» ({hits} точек) — блок вышел за слот, "
                     "проверьте переполнение")
    if not metrics["solid_bg"]:
        return flags  # фон неоднороден: поле под данные, планшет, градиент — метрики молчат
    if layout in DATA and metrics["coverage"] < FILL_MIN:
        flags.append(f"покрытие {metrics['coverage']:.1f}% — композиция выглядит пустой, "
                     "поднимите кегль, добавьте мысль или возьмите кадр")
    if metrics["hole"] and layout in FLAT:
        top, bottom = metrics["hole"]
        flags.append(f"дыра {top}–{bottom}px между частями содержимого — растяньте блок "
                     "или соберите его в одну композицию")
    if metrics["ink_contrast"] < CONTRAST_INK_MIN and layout not in CHART:
        flags.append(f"контраст набора {metrics['ink_contrast']:.1f}:1 — ниже "
                     f"{CONTRAST_INK_MIN}:1, читаемость с экрана под вопросом")
    return flags


def frame_notes(layout: str, metrics: dict) -> list[str]:
    """Не правки, а наблюдения: низ слайда пуст — ещё не ошибка, но уже повод."""
    if not metrics["solid_bg"] or layout in COVER | SCHEME | TEXT or metrics["tail"] < 160:
        return []
    return [f"низ полосы пустует {metrics['tail']}px — слайд можно добрать содержимым "
            "или поднять кегль"]


def accent_notes(slides: list[tuple[str, str]]) -> list[str]:
    """Одна строка про акцент на тему: предупреждать об одном и том же на каждом
    слайде бессмысленно, это свойство палитры, а не конкретного слайда."""
    notes = []
    for theme in sorted({theme for _, theme in slides}):
        ratio = ACCENT_CONTRAST.get(theme)
        if ratio and ratio < 4.5:
            notes.append(f"тема «{theme}»: синий акцент {ratio}:1 — оставляйте его для цифр, "
                         "рамок и стрелок, смысловой текст набирайте мятным `__…__` "
                         "или светлой темой")
    return notes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("deck", type=pathlib.Path, help="собранный .html деки")
    parser.add_argument("--frames", default=None, help="маска кадров (по умолчанию render/<имя>-*.png)")
    parser.add_argument("--no-frames", action="store_true", help="только ритм, без пикселей")
    parser.add_argument("--strict", action="store_true", help="exit 1, если есть что править")
    args = parser.parse_args(argv)

    slides = read_deck(args.deck)
    if not slides:
        raise SystemExit(f"В файле нет слайдов: {args.deck}")

    print(f"=== Ритм: {args.deck.name} — {len(slides)} слайдов ===")
    print("композиции :", " · ".join(layout for layout, _ in slides))
    print("темы       :", " · ".join(theme for _, theme in slides))
    problems = list(rhythm(slides))
    for flag in problems:
        print(f"  ! {flag}")

    for note in accent_notes(slides):
        print(f"  ~ {note}")

    if args.no_frames:
        return 1 if (args.strict and problems) else 0

    pattern = args.frames or str(args.deck.parent / "render" / f"{args.deck.stem}-*.png")
    paths = sorted(pathlib.Path(path) for path in globmod.glob(pattern))
    if not paths:
        print("\n=== Кадры ===\n  кадров нет — снимите: tools/shoot.py "
              f"{args.deck} (или передайте --frames)")
        return 1 if (args.strict and problems) else 0

    by_number = {index: (layout, theme) for index, (layout, theme) in enumerate(slides, start=1)}
    print(f"\n=== Кадры: {len(paths)} файлов ===")
    print("  #  композиция             покрытие  дыра       низ    контраст  акцент")
    for path in paths:
        # Номер слайда — только хвост имени: в имени деки тоже бывают цифры
        # (`design-standup-24-11-07.png` — это седьмой слайд, а не 241107-й).
        match = re.search(r"(\d+)$", path.stem)
        number = int(match.group(1)) if match else 0
        layout, theme = by_number.get(number, ("?", ""))
        metrics = analyse_frames(path)
        if metrics is None:
            print("  Pillow не установлен — пиксельные метрики пропущены")
            break
        accent = ("—" if not metrics["accent_share"]
                  else f"{ACCENT_CONTRAST.get(theme, 0):.1f}:1")
        hole = "  —  " if not metrics["hole"] else \
            f"{metrics['hole'][0]}–{metrics['hole'][1]}"
        skip = " (не судим)" if layout in COVER else (
            " (фон не сплошной)" if not metrics["solid_bg"] else "")
        print(f"{number:>3}  {layout + ' ' + theme:<24} {metrics['coverage']:6.1f}%  "
              f"{hole:>9}  {metrics['tail']:5}px  {metrics['ink_contrast']:6.1f}:1  "
              f"{accent}{skip}")
        for flag in frame_flags(layout, metrics):
            print(f"      ! {number:02d}: {flag}")
            problems.append(f"{number:02d}: {flag}")
        for note in frame_notes(layout, metrics):
            print(f"      ~ {number:02d}: {note}")

    if problems:
        print(f"\nИтого замечаний: {len(problems)} — см. строки «!» выше")
    else:
        print("\nЗамечаний нет")
    return 1 if (args.strict and problems) else 0


if __name__ == "__main__":
    sys.exit(main())
