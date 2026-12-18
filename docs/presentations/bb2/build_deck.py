#!/usr/bin/env python3
"""Сборка презентации ББ 2.0 в один HTML-файл.

Вход — короткое текстовое описание деки, выход — один .html со встроенными
стилями, шрифтами и фонами: его можно открыть двойным щелчком, показать
шарингом экрана на созвоне и отправить LETTER без интернета.

    python3 docs/presentations/bb2/build_deck.py docs/presentations/bb2/example/demo.deck.md
    python3 docs/presentations/bb2/build_deck.py <описание> -o docs/presentations/build/<имя>.html

Формат описания разобран в README.
"""

from __future__ import annotations

import argparse
import base64
import html
import math
import pathlib
import re
import sys

BASE = pathlib.Path(__file__).resolve().parent
KIT = BASE / "kit"
ASSETS = BASE / "assets"
FONTS = BASE / "fonts"

# Порядок важен: токены должны успеть определить значения до базы и лэйаутов.
STYLESHEETS = ["tokens.css", "base.css", "components.css", "layouts.css"]

MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml", ".webp": "image/webp"}

# Темы, у которых есть свои слайды-обложки в брендбуке.
COVER_LAYOUTS = {"title": "cover-bg", "section": "section-bg", "contacts": "section-bg"}


class Slide:
    """Один слайд: лэйаут, атрибуты и разобранные блоки описания."""

    def __init__(self, layout: str, attrs: dict[str, str]) -> None:
        self.layout = layout
        self.attrs = attrs
        self.head: list[str] = []
        self.leads: list[str] = []
        self.items: list[str] = []
        self.depths: list[int] = []  # уровни вложенности `-`, нужны для `tree`
        self.captions: list[str] = []
        self.paragraphs: list[list[str]] = []

    @property
    def theme(self) -> str:
        return self.attrs.get("theme", "")

    @property
    def text(self) -> str:
        return "<br>".join("<br>".join(p) for p in self.paragraphs)

    def first(self, blocks: list[str]) -> str:
        return blocks[0] if blocks else ""


# — Что лэйаут умеет показывать —
#
# Если автор дал блок, который лэйаут не выводит, текст пропадает молча — за этим
# следит check_unused(). Значение = сколько таких блоков лэйаут берёт; ALL — все.
ALL = 99
TAKES: dict[str, dict[str, int]] = {
    "title": {"text": ALL, "leads": 1},
    "section": {"text": ALL, "leads": 1},
    "contacts": {"text": ALL, "leads": 1, "items": ALL},
    "final": {},
    "head-left": {"head": ALL, "text": ALL},
    "head-center": {"head": ALL, "text": ALL},
    "manifest": {"text": ALL, "leads": ALL},
    "conclusions": {"head": ALL, "text": ALL},
    "cards": {"head": ALL, "items": ALL, "captions": ALL},
    "table": {"head": ALL, "items": ALL, "captions": ALL},
    "chart": {"head": ALL, "text": ALL, "items": ALL, "captions": ALL},
    "chart-1-1": {"head": ALL, "text": ALL, "items": ALL, "captions": ALL},
    "greeting": {"head": ALL, "text": ALL, "leads": 1},
    "greeting-photo": {"head": ALL, "text": ALL, "leads": 1},
    "photo": {"head": ALL},
    "empty": {},
    "flow": {"head": ALL, "items": ALL, "leads": 1, "captions": ALL},
    "pillars": {"head": ALL, "items": ALL, "captions": ALL},
    "metrics": {"head": ALL, "items": ALL, "captions": ALL},
    "split": {"head": ALL, "items": ALL, "leads": 2, "captions": ALL},
    "showcase": {"head": ALL, "text": ALL, "items": ALL, "leads": 1, "captions": ALL},
    "gallery": {"head": ALL, "items": ALL, "captions": ALL},
    "tree": {"head": ALL, "items": ALL, "leads": 1, "captions": ALL},
    "diagram": {"head": ALL, "items": ALL, "leads": 1, "captions": ALL},
}

BLOCK_NAMES = {
    "head": "заголовок `##`",
    "leads": "строку `>`",
    "items": "список `-`",
    "captions": "подпись `!`",
    "text": "обычный текст",
}


# — Разбор описания —


def parse(source: str) -> tuple[dict[str, str], list[Slide]]:
    """Разбирает описание деки.

    `@ключ значение` — настройки деки, `# лэйаут ключ=значение` — слайд,
    `##` — заголовок слайда, `>` — вспомогательный текст, `-` — элемент списка,
    `!` — подпись, пустая строка разделяет абзацы.
    """
    meta: dict[str, str] = {}
    slides: list[Slide] = []
    slide: Slide | None = None
    paragraph: list[str] = []

    def close_paragraph() -> None:
        if slide is not None and paragraph:
            slide.paragraphs.append(list(paragraph))
            paragraph.clear()

    for raw in source.splitlines():
        # Отступ важен только списку `-`: в нём он означает уровень вложенности
        # (`tree`). Остальное набирается по левому краю, поэтому строку полинка
        # тащит два пробела за уровень, а tab разворачивается в два.
        indent = len(raw.replace("\t", "  ").rstrip()) - len(raw.replace("\t", "  ").lstrip())
        line = raw.strip()
        # «.» — декоративный разделитель между заголовком и текстом, не контент.
        if not line or line == ".":
            close_paragraph()
            continue
        if line.startswith("#"):
            if line.startswith("##"):
                if slide is None:
                    raise SystemExit(f"Заголовок слайда без самого слайда: {line}")
                close_paragraph()
                slide.head.append(inline(line[2:].strip()))
                continue
            close_paragraph()
            body = line[1:].strip()
            if not body:
                raise SystemExit("Пустой заголовок слайда")
            attrs, name = parse_attrs(body)
            if not name or name.startswith("@"):
                raise SystemExit(f"Слайд должен быть описан как `# лэйаут`: {line}")
            slide = Slide(name, attrs)
            slides.append(slide)
            continue
        if slide is None:
            if line.startswith("@"):
                meta[name_or_key(line[1:].strip())] = value_of(line[1:].strip())
            else:
                raise SystemExit(f"Текст до первого слайда: {line}")
            continue
        if line.startswith(">"):
            close_paragraph()
            slide.leads.append(inline(line[1:].strip()))
        elif line.startswith("-"):
            close_paragraph()
            slide.items.append(line[1:].strip())
            slide.depths.append(depth_of(indent))
            if indent % 2:
                warn(f'список слайда «{slide.layout}»: отступ {indent}px — уровень вложенности '
                     "считается от двух пробелов, выровняйте отступы")
        elif line.startswith("!"):
            close_paragraph()
            slide.captions.append(inline(line[1:].strip()))
        else:
            paragraph.append(inline(line))
    close_paragraph()
    return meta, slides


QUOTED_ATTR = re.compile(r'([\w-]+)="([^"]*)"')
BARE_ATTR = re.compile(r"([\w-]+)=(\S+)")


def parse_attrs(body: str) -> tuple[dict[str, str], str]:
    """Достаёт `ключ="значение"` и `ключ=значение`, оставляя имя лэйаута."""
    attrs = dict(QUOTED_ATTR.findall(body))
    rest = QUOTED_ATTR.sub(" ", body)
    attrs.update(BARE_ATTR.findall(rest))
    words = [word for word in rest.split() if "=" not in word]
    return attrs, words[0] if words else ""


def name_or_key(text: str) -> str:
    return text.split(maxsplit=1)[0].lstrip("@")


def value_of(text: str) -> str:
    parts = text.split(maxsplit=1)
    return parts[1].strip() if len(parts) > 1 else ""


def depth_of(indent: int) -> int:
    """Уровень вложенности `-`: два пробела на уровень, максимум четыре."""
    return 0 if indent < 2 else min(4, 1 + (indent - 2) // 2)


TAG = re.compile(r"<[^>]+>")

# Висячие предлоги и союзы нельзя оставлять в конце строки: сборка подшивает их
# к следующему слову неразрывным пробелом. Список — служебные слова в одну-три
# буквы, после которых идёт текст; «ли», «бы», «же» здесь не нужны: они
# приклеиваются к предыдущему слову, а не к следующему.
HANGING = re.compile(
    r"(?<![А-Яа-яЁёA-Za-z0-9])"
    r"(а|и|в|о|с|к|у|я|на|но|не|по|из|от|до|за|об|ко|со|для|при|без|или)"
    r"( +)(?=[А-Яа-яЁё0-9A-Za-z«(])",
    re.IGNORECASE,
)

# Замечания сборки: переполнения и прочее, о чём стоит знать автору описания.
WARNINGS: list[str] = []


def warn(message: str) -> None:
    WARNINGS.append(message)


def strip_tags(text: str) -> str:
    return TAG.sub("", text)


def inline(text: str) -> str:
    """Экранирует текст и превращает `**…**` в синий акцент, `__…__` — в мятный.

    Перед маркерами подшивает висячие предлоги и союзы к следующему слову
    неразрывным пробелом — сами маркеры и появившиеся теги не задевает.
    """
    escaped = html.escape(text, quote=False)
    escaped = HANGING.sub("\\1\u00A0", escaped)
    escaped = re.sub(r"\*\*(.+?)\*\*", r'<span class="bb-accent">\1</span>', escaped)
    return re.sub(r"__(.+?)__", r'<span class="bb-mint">\1</span>', escaped)


def split_row(item: str) -> list[str]:
    return [inline(cell.strip()) for cell in item.split("|")]


def check_unused(slide: Slide) -> None:
    """Автор дал блок, который лэйаут не выводит: текст пропадает молча — скажем прямо.

    Молчаливая потеря подписи или абзаца стоит дороже лишнего предупреждения:
    именно так в готовой деке исчезали пояснения, которые автор считал показанными.
    """
    given = {
        "head": len(slide.head),
        "leads": len(slide.leads),
        "items": len(slide.items),
        "captions": len(slide.captions),
        "text": 1 if slide.text else 0,
    }
    takes = TAKES.get(slide.layout, {})
    for block, count in given.items():
        if not count:
            continue
        allowed = takes.get(block, 0)
        if allowed == 0:
            warn(f"лэйаут «{slide.layout}» не показывает {BLOCK_NAMES[block]} — текст потеряется, "
                 "уберите его или возьмите другой лэйаут")
        elif allowed < ALL and count > allowed:
            warn(f"лэйаут «{slide.layout}» берёт {allowed} {BLOCK_NAMES[block]}, "
                 f"лишние {count - allowed} потеряются")


# — Рендер лэйаутов —


def render(slide: Slide, number: int, meta: dict[str, str]) -> str:
    theme = slide.theme or default_theme(slide)
    chrome = chrome_kind(slide)
    check_unused(slide)
    body = LAYOUTS[slide.layout](slide, meta)
    return (
        f'    <section class="slide" data-layout="{html.escape(slide.layout)}" '
        f'data-theme="{html.escape(theme)}" data-chrome="{chrome}"'
        + (" data-subtitle" if slide.leads else "")
        + f' data-number="{number}" aria-label="{html.escape(slide.layout)}">\n'
        + chrome_markup(meta, number)
        + f'      <div class="slide__body">\n{body}      </div>\n'
        + "    </section>\n"
    )


def default_theme(slide: Slide) -> str:
    return "blue" if slide.layout in COVER_LAYOUTS else "dark"


def chrome_kind(slide: Slide) -> str:
    if slide.layout == "title":
        return "cover"
    if slide.layout == "final":
        return "none"
    return "full"


def chrome_markup(meta: dict[str, str], number: int) -> str:
    topic = html.escape(meta.get("topic", "Тема презентации"), quote=False)
    year = html.escape(meta.get("year", ""), quote=False)
    return (
        '      <div class="chrome" aria-hidden="true">\n'
        f'        <span class="chrome__lapka">{asset("logo-lapka.svg")}</span>\n'
        '        <span class="chrome__rule"></span>\n'
        f'        <span class="chrome__topic">{topic}</span>\n'
        f'        <span class="chrome__year">{year}</span>\n'
        '        <span class="chrome__line"></span>\n'
        f'        <span class="chrome__number">{number:03d}</span>\n'
        "      </div>\n"
    )


def layout_title(slide: Slide, meta: dict[str, str]) -> str:
    year = html.escape(meta.get("year", ""), quote=False)
    return (
        f'        <div class="cover__watermark">{asset("cover-paw.svg")}</div>\n'
        '        <div class="cover__rule"></div>\n'
        '        <div class="cover__stamp"><span>'
        f'<span class="cover__mark">{asset("logo-okko.svg")}</span>'
        f'<span class="cover__year">{year}</span>'
        "</span></div>\n"
        f'        <h1 class="bb-cover cover__title">{slide.text}</h1>\n'
        + (
            f'        <p class="bb-cover-sub cover__subtitle">{slide.first(slide.leads)}</p>\n'
            if slide.leads
            else ""
        )
    )


def layout_section(slide: Slide, meta: dict[str, str]) -> str:
    number = html.escape(slide.attrs.get("num", ""), quote=False)
    return (
        f'        <h2 class="bb-section section__title">{slide.text}</h2>\n'
        + (
            f'        <p class="bb-cover-sub section__subtitle">{slide.first(slide.leads)}</p>\n'
            if slide.leads
            else ""
        )
        + (f'        <p class="bb-section-num section__num">{number}</p>\n' if number else "")
    )


def layout_contacts(slide: Slide, meta: dict[str, str]) -> str:
    cards = "".join(
        '          <div class="bb-contact">\n'
        f'            <p class="bb-contact__name">{cells[0]}</p>\n'
        f'            <p class="bb-contact__handle">{cells[1] if len(cells) > 1 else ""}</p>\n'
        f'            <p class="bb-contact__role">{cells[2] if len(cells) > 2 else ""}</p>\n'
        "          </div>\n"
        for cells in map(split_row, slide.items)
    )
    return (
        f'        <p class="contacts__lead">{slide.text}</p>\n'
        + (
            f'        <p class="contacts__question">{slide.first(slide.leads)}</p>\n'
            if slide.leads
            else ""
        )
        + f'        <div class="contacts__grid" style="--contacts:{columns(len(slide.items))}">\n{cards}        </div>\n'
    )


def layout_final(slide: Slide, meta: dict[str, str]) -> str:
    return f'        <div class="final__logo">{asset("logo-okko.svg")}</div>\n'


def layout_head(slide: Slide, meta: dict[str, str]) -> str:
    return (
        '        <div class="bb-stack">\n'
        f'          <h2 class="bb-head">{slide.first(slide.head)}</h2>\n'
        + "".join(f'          <p class="bb-body">{p}</p>\n' for p in split_paragraphs(slide))
        + "        </div>\n"
    )


def layout_manifest(slide: Slide, meta: dict[str, str]) -> str:
    return (
        '        <div class="manifest__block">\n'
        + "".join(f'          <p class="bb-manifest-lead manifest__lead">{lead}</p>\n' for lead in slide.leads)
        + f'          <h2 class="bb-manifest manifest__head">{slide.text}</h2>\n'
        + "        </div>\n"
    )


def layout_conclusions(slide: Slide, meta: dict[str, str]) -> str:
    return (
        f'        <h2 class="bb-head conclusions__head">{slide.first(slide.head)}</h2>\n'
        f'        <p class="bb-body conclusions__body">{slide.text}</p>\n'
    )


# Высота карточки в брендбуке фиксирована (320), номер занимает нижний угол:
# его верх — 241px от верха карточки. Ниже этой черты текст уже лезет под номер.
# Генератор предупреждает, а не молча режет: автор решает, что сократить.
CARD_TITLE_CHARS = 18  # символов в строке: Unbounded SemiBold 36 в 450px
CARD_BODY_CHARS = 24  # символов в строке: Montserrat Medium 30 в 450px
CARD_TEXT_FLOOR = 201  # 241 минус верхний padding: выше этой черты текст встанет на номер
LINE_TITLE = 50  # 36px под 1.4
LINE_BODY = 40  # 30px под 1.34
GAP = 48


def wrap_lines(text: str, width: int) -> int:
    """Сколько строк выйдет при переносе по словам. Словом короче ширины строки не экономится.

    Делим только по обычному пробелу: «в\u00A0случае» из inline() — одно слово,
    иначе проверка вместимости не заметила бы, что пара неразрывна."""
    lines = used = 0
    for word in (word for word in text.split(" ") if word):
        needed = len(word) if not used else len(word) + 1
        if used + needed > width:
            lines += bool(used)
            used = len(word)
        else:
            used += needed
    return lines + bool(used)


# Калибровка снята с рендера, а не с метрик шрифта: она отвечает на вопрос
# «предупредить ли автора», а не «нарисовать ли текст красиво».
EM_TEXT = 0.62  # Montserrat Medium в тексте
EM_CAPS = 0.95  # Unbounded капсом по кириллице — очень широкий


def line_capacity(width: int, font: int, em: float = EM_TEXT) -> int:
    """Сколько символов встанет в строку шириной width кеглем font."""
    return max(4, int(width / (em * font)))


def card_overflows(title: str, body: str) -> bool:
    """Дотрагивается ли текст карточки 530×320 до номера в её углу."""
    title_lines = wrap_lines(title, CARD_TITLE_CHARS)
    body_lines = wrap_lines(body, CARD_BODY_CHARS)
    return title_lines * LINE_TITLE + GAP + body_lines * LINE_BODY > CARD_TEXT_FLOOR


CAPTION_FONT = 24   # var(--bb-size-caption)
CAPTION_STACK = 40  # шаг подписи: строка 32px + 8px воздуха
CAPTION_TOP = 967   # штатный слот подписи, см. layouts.css
# До чего доходит содержимое: у этих лэйаутов область почти упёрта в подпись
CAPTION_FLOOR = {"table": 933, "chart": 940, "chart-1-1": 940, "cards": 950}


def content_floor(slide: Slide) -> int:
    """Низ содержимого слайда — куда доезжает блок под подписью."""
    if slide.layout == "flow" and slide.leads:
        return 948  # полоса фундамента
    return CAPTION_FLOOR.get(slide.layout, 0)


def captions_markup(slide: Slide, floor: int = 0) -> str:
    """Подписи под блоком, столбиком по 40px. Блок прижат вверх к слоту 967px:
    последняя подпись стоит в нём, остальные — над ней. Вниз нельзя: вторая
    строка падает на линию колонтитула."""
    captions = slide.captions
    if len(captions) > 1:
        room = line_capacity(1697, CAPTION_FONT)
        if any(wrap_lines(strip_tags(caption), room) > 1 for caption in captions):
            warn("Подписи: их несколько, и многострочная наедет на соседнюю — сократите")
        top = CAPTION_TOP - (len(captions) - 1) * CAPTION_STACK
        floor = floor or content_floor(slide)
        if floor > top - 8:
            warn(f"Подписи: их {len(captions)}, верхняя встанет на {top}px, а содержимое "
                 f"доходит до {floor}px — оставьте одну подпись или сократите блок")
    return "".join(
        f'        <p class="bb-caption table__caption" '
        f'style="--caption:{(order + 1 - len(captions)) * CAPTION_STACK}px">'
        f"{caption}</p>\n"
        for order, caption in enumerate(captions)
    )


# Карточка брендбука 530×320, в области 1697 встают три колонки и два ряда:
# больше шести карточек сетка не держит — ряд вылезает за колонтитул.
CARD_ROWS = 2


def layout_cards(slide: Slide, meta: dict[str, str]) -> str:
    cards = []
    cols = columns(len(slide.items))
    wanted = slide.attrs.get("cols", "")
    if wanted.isdigit():
        cols = max(1, min(cols, int(wanted)))
    rows = -(-len(slide.items) // cols)
    if rows > CARD_ROWS:
        warn(f"карточек {len(slide.items)}: в {cols} колонки это рядов {rows}, а слот держит "
             f"{CARD_ROWS} — разбейте слайд или возьмите `table`/`pillars`")
    for cells in map(split_row, slide.items):
        number, title, body = (cells + ["", "", ""])[:3]
        if card_overflows(strip_tags(title), strip_tags(body)):
            warn(f'карточка «{strip_tags(title)[:28]}»: текста больше, чем вмещает карточка 530×320')
        cards.append(
            '          <article class="bb-card">\n'
            f'            <h3 class="bb-card__title">{title}</h3>\n'
            f'            <p class="bb-card__body">{body}</p>\n'
            + (f'            <p class="bb-card__num">{number}</p>\n' if number else "")
            + "          </article>\n"
        )
    # Две колонки вместо трёх иначе прижались бы к левому краю, а правая
    # половина слайда осталась бы пустой. Один ряд по той же причине центрируется
    # по вертикали: нижняя треть слайда при 2–3 карточках выглядела недобраной.
    center = " cards__grid--center" if cols < 3 else ""
    center += " cards__grid--rows1" if rows == 1 else ""
    return (
        f'        <h2 class="bb-head">{slide.first(slide.head)}</h2>\n'
        f'        <div class="bb-cards cards__grid{center}" style="--cards:{cols}">\n'
        + "".join(cards)
        + "        </div>\n"
        + captions_markup(slide)
    )


# В поле таблицы 707px помещается ~10 строк по 65px; генератор предупреждает,
# когда данных больше — автор решает, сокращать или менять лэйаут на график.
TABLE_ROWS = 10


def layout_table(slide: Slide, meta: dict[str, str]) -> str:
    rows = list(map(split_row, slide.items))
    head, body = (rows[0], rows[1:]) if rows else ([], [])
    if len(body) > TABLE_ROWS:
        warn(f'таблица «{strip_tags(slide.first(slide.head))[:28]}»: строк {len(body)}, в поле помещается ~{TABLE_ROWS}')
    return (
        f'        <h2 class="bb-head">{slide.first(slide.head)}</h2>\n'
        '        <div class="bb-surface table__surface"></div>\n'
        '        <div class="table__body"><table class="bb-table bb-table--numeric">\n'
        + (
            "          <thead><tr>"
            + "".join(f"<th>{cell}</th>" for cell in head)
            + "</tr></thead>\n"
            if head
            else ""
        )
        + "          <tbody>\n"
        + "".join(
            "            <tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>\n"
            for row in body
        )
        + "          </tbody>\n        </table></div>\n"
        + captions_markup(slide)
    )


def layout_chart(slide: Slide, meta: dict[str, str]) -> str:
    """Две колонки (chart) или одна правая (chart-1-1).

    Строки `-` — это подписи колорбара; при двух колонках они раскладываются
    по колонкам по очереди, поэтому у второго графика подпись не обязательна.
    """
    slots = ["2"] if slide.layout == "chart-1-1" else ["1", "2"]
    parts = [
        '        <div class="chart__head">\n'
        f'          <h2 class="bb-head bb-head--chart">{slide.first(slide.head)}</h2>\n'
        + "".join(f'          <p class="bb-body">{p}</p>\n' for p in split_paragraphs(slide))
        + "        </div>\n"
    ]
    for index, slot in enumerate(slots):
        callouts = slide.items[index :: len(slots)] if len(slots) > 1 else slide.items
        parts.append(
            f'        <div class="bb-callouts chart__callouts chart__callouts--{slot}">'
            + "".join(f'<p class="bb-callout">{callout}</p>' for callout in callouts)
            + "</div>\n"
            f'        <div class="bb-surface chart__surface chart__surface--{slot}"></div>\n'
        )
    parts.append(captions_markup(slide))
    return "".join(parts)


def require_image(slide: Slide, what: str) -> None:
    """Фото в деке всегда чьё-то; без `src` остаётся серый плейсхолдер макета."""
    if not slide.attrs.get("src"):
        warn(f"{what}: нет src=\"…\" — на слайде будет плейсхолдер вместо картинки")


def layout_greeting(slide: Slide, meta: dict[str, str]) -> str:
    require_image(slide, "Приветствие (1)")
    return (
        f'        <figure class="bb-avatar greeting__avatar">{avatar_photo(slide)}</figure>\n'
        '        <div class="greeting__text">\n'
        f'          <p class="greeting__name">{slide.first(slide.head)}</p>\n'
        f'          <p class="greeting__role">{slide.first(slide.leads)}</p>\n'
        f'          <p class="bb-body">{slide.text}</p>\n'
        "        </div>\n"
    )


def layout_greeting_photo(slide: Slide, meta: dict[str, str]) -> str:
    require_image(slide, "Приветствие (2)")
    return (
        f'        <p class="greeting2__text">{slide.text}</p>\n'
        f'        <figure class="bb-avatar greeting2__avatar">{avatar_photo(slide)}'
        '<figcaption class="bb-avatar__caption">'
        f'<p class="bb-avatar__name">{slide.first(slide.head)}</p>'
        f'<p class="bb-avatar__role">{slide.first(slide.leads)}</p>'
        "</figcaption></figure>\n"
    )


def photo_brightness(image: str) -> float | None:
    """Средняя яркость кадра у колонтитула: сверху (тема) и снизу (номер).

    Нужна для проверки темы, поэтому Pillow — не зависимость генератора, а
    опция: без него проверка просто молча пропускается.
    """
    try:
        from PIL import Image, ImageStat
    except ImportError:
        return None
    with Image.open(resolve(image)).convert("L") as frame:
        width, height = frame.size
        top = frame.crop((0, 0, width, max(1, int(height * 0.11))))
        bottom = frame.crop((0, int(height * 0.89), width, height))
        return (ImageStat.Stat(top).mean[0] + ImageStat.Stat(bottom).mean[0]) / 2


def check_photo_theme(slide: Slide, image: str) -> None:
    """В брендбуке колонтитул берут контрастным кадру: тема это и выбирает."""
    if not image:
        return
    brightness = photo_brightness(image)
    if brightness is None:
        return
    light_theme = slide.theme in ("light", "white", "")
    if light_theme and brightness < 96:
        warn(f"ФотоФон: кадр тёмный (яркость {brightness:.0f}), а тема {slide.theme or 'дефолт'} — "
             "колонтитул чёрный и потеряется, возьмите theme=dark")
    if not light_theme and brightness > 192:
        warn(f"ФотоФон: кадр светлый (яркость {brightness:.0f}), а тема {slide.theme} — "
             "колонтитул белый и потеряется, возьмите theme=light")


def layout_photo(slide: Slide, meta: dict[str, str]) -> str:
    require_image(slide, "Слайд с фото на весь экран")
    image = slide.attrs.get("src", "")
    check_photo_theme(slide, image)
    style = f' style="background-image:url({data_uri(image)})"' if image else ""
    empty = "" if image else " bb-photo--empty"
    head = slide.first(slide.head)
    if head:
        warn("ФотоФон: в слое брендбука заголовка нет — титул входит в кадр; "
             "проверьте, что текст читается на кадре")
    return (
        f'        <div class="bb-photo{empty}"{style}></div>\n'
        + (f'        <h2 class="bb-head photo__head">{head}</h2>\n' if head else "")
    )


def layout_empty(slide: Slide, meta: dict[str, str]) -> str:
    return ""


# — Процесс: цепочка шагов со стрелками —
#
# Шаги идут чипами (тёмная подложка и рамка по теме — правила карточки ББ),
# между ними стрелка. Вертикально чип 520, подпись в остатке строки; горизонтально
# колонки делят область поровну, поэтому вместимость считается от числа шагов.
# Вместимость считается через line_capacity: капс Unbounded шире текста.
FLOW_CHIP_V = 520        # ширина чипа в вертикальной цепочке, см. layouts.css
FLOW_STEP_PAD = 48       # 2 × 24 внутренних отступа чипа
FLOW_STEP_PAD_H = 44     # то же в горизонтальной цепочке: 2 × 22
FLOW_ARROW_ZONE = 88     # 22 + 44 + 22: место стрелки между колонками
FLOW_CHIP_FONT = 24      # var(--bb-size-caption)
FLOW_CHIP_FONT_H = 20    # чип горизонтальной цепочки, как заголовок графика
FLOW_NOTE_FONT = 22      # var(--bb-size-callout)
FLOW_ROWS = 6            # шагов в цепочке без полосы-фундамента
FLOW_ROWS_WITH_BASE = 5  # с фундаментом место под цепочку меньше


def layout_flow(slide: Slide, meta: dict[str, str]) -> str:
    horizontal = slide.attrs.get("dir", "v").startswith("h")
    steps = [(cells + ["", ""])[:2] for cells in map(split_row, slide.items)]
    base = slide.first(slide.leads)
    if not steps:
        warn("Процесс: пустой — добавьте шаги `- Шаг | Пояснение`")
    limit = FLOW_ROWS_WITH_BASE if base else FLOW_ROWS
    if len(steps) > limit:
        warn(f"Процесс: шагов {len(steps)}, цепочка держит {limit}"
             + (" с полосой фундамента" if base else "") + " — сократите шаги")

    if horizontal:
        column = max(120, int((1697 - (len(steps) - 1) * FLOW_ARROW_ZONE) / max(1, len(steps))))
        chip_inner, chip_font, pad = column, FLOW_CHIP_FONT_H, FLOW_STEP_PAD_H
    else:
        chip_inner, chip_font, pad = FLOW_CHIP_V, FLOW_CHIP_FONT, FLOW_STEP_PAD
    name_chars = line_capacity(chip_inner - pad, chip_font, EM_CAPS)
    note_chars = line_capacity(
        (1697 - FLOW_CHIP_V - 48) if not horizontal else chip_inner - pad, FLOW_NOTE_FONT
    )
    name_lines = 2 if horizontal else 1  # горизонтальный чип держит две строки (96px)
    note_lines = 4 if horizontal else 2

    blocks = []
    for number, (name, note) in enumerate(steps, start=1):
        plain = strip_tags(name)
        widest = max((word for word in plain.split()), key=len, default="")
        if len(widest) > name_chars:
            warn(f"Процесс: слово «{widest[:20]}» не влезает в чип — сократите имя шага")
        elif wrap_lines(plain, name_chars) > name_lines:
            warn(f"Процесс: имя шага «{plain[:24]}» длиннее {name_lines} строк чипа — сократите")
        if wrap_lines(strip_tags(note), note_chars) > note_lines:
            warn(f"Процесс: подпись шага «{plain[:20]}» длиннее {note_lines} строк колонки")
        blocks.append(
            '          <div class="bb-flow__step">\n'
            '            <p class="bb-flow__chip">'
            f'<span class="bb-flow__num">{number:02d}</span>{name}</p>\n'
            + (f'            <p class="bb-flow__note">{note}</p>\n' if note else "")
            + "          </div>\n"
        )
    arrow = '          <span class="bb-flow__arrow" aria-hidden="true"></span>\n'
    parts = [
        f'        <h2 class="bb-head flow__head">{slide.first(slide.head)}</h2>\n',
        f'        <div class="bb-flow flow__chain flow__chain--{"h" if horizontal else "v"}'
        + ('' if horizontal else " flow__chain--base" if base else "")
        + f'" style="--flow-steps:{len(steps)}">\n'
        + arrow.join(blocks)
        + "        </div>\n",
    ]
    if base:
        parts.append(
            '        <div class="bb-surface flow__base">'
            f'<p class="bb-flow__base-text">{base}</p></div>\n'
        )
    parts.append(captions_markup(slide))
    return "".join(parts)


# — Крупные тезисы: две-четыре колонки без карточек —
#
# Карточка 530×320 рассчитана на шесть штук, и текст в ней встаёт только выше
# номера. Когда тезисов два-четыре и они крупные, рамка лишь съедает воздух:
# колонки идут полосами (номер, тезис, пояснение), поэтому строки выравниваются
# по самой высокой колонке, а блок центрируется в свободной полосе слайда.
PILLAR_GAP = 52          # тот же шаг по горизонтали, что у сетки карточек
PILLAR_AREA = 1697       # контентная область, см. --bb-content-width
PILLAR_COLS = 4          # больше четырёх колонок уже не читаются
PILLAR_NUM_LINE = 64     # var(--bb-size-card-num), строка безLeading
PILLAR_TITLE_FONT = 40   # var(--bb-size-head)
PILLAR_BODY_FONT = 30    # var(--bb-size-body)
PILLAR_LINE_TITLE = 56   # 40px под var(--bb-lh-head)
PILLAR_LINE_BODY = 40    # 30px под var(--bb-lh-body)
PILLAR_BAND_GAP = 28
PILLAR_TITLE_LINES = 3
PILLAR_BODY_LINES = 4
PILLAR_FREE = 700        # полоса между заголовком и подписью, см. layouts.css
PILLAR_CENTER = 600      # центр полосы колонок, см. .pillars__grid


def layout_pillars(slide: Slide, meta: dict[str, str]) -> str:
    items = [(cells + ["", "", ""])[:3] for cells in map(split_row, slide.items)]
    if not items:
        warn("Тезисы: пустые — добавьте `- номер | тезис | пояснение`")
    if len(items) > PILLAR_COLS:
        warn(f"Тезисы: их {len(items)}, лэйаут держит {PILLAR_COLS} колонки"
             " — сократите или возьмите cards")

    cols = max(1, min(PILLAR_COLS, len(items)))
    column = int((PILLAR_AREA - (cols - 1) * PILLAR_GAP) / cols)
    title_chars = line_capacity(column, PILLAR_TITLE_FONT, EM_CAPS)
    body_chars = line_capacity(column, PILLAR_BODY_FONT)

    numbers, titles, bodies = [], [], []
    title_lines = body_lines = 1
    for number, title, body in items:
        plain = strip_tags(title)
        widest = max(plain.split(), key=len, default="")
        if len(widest) > title_chars:
            warn(f"Тезисы: слово «{widest[:20]}» шире колонки — сократите тезис")
        elif wrap_lines(plain, title_chars) > PILLAR_TITLE_LINES:
            warn(f"Тезисы: тезис «{plain[:24]}» длиннее {PILLAR_TITLE_LINES} строк — сократите")
        if wrap_lines(strip_tags(body), body_chars) > PILLAR_BODY_LINES:
            warn(f"Тезисы: пояснение к «{plain[:20]}» длиннее {PILLAR_BODY_LINES} строк — сократите")
        title_lines = max(title_lines, wrap_lines(plain, title_chars))
        body_lines = max(body_lines, wrap_lines(strip_tags(body), body_chars))
        numbers.append(number)
        titles.append(title)
        bodies.append(body)

    height = title_lines * PILLAR_LINE_TITLE + body_lines * PILLAR_LINE_BODY + PILLAR_BAND_GAP
    if any(numbers):
        height += PILLAR_NUM_LINE + PILLAR_BAND_GAP
    if height > PILLAR_FREE:
        warn(f"Тезисы: блок вышел {height}px, свободная полоса {PILLAR_FREE}px — сократите")

    def band(cls: str, tag: str, values: list[str]) -> str:
        if not any(values):
            return ""
        cells = "".join(
            f'            <{tag} class="bb-pillars__{cls}">{value}</{tag}>\n' for value in values
        )
        return f'          <div class="bb-pillars__band">\n{cells}          </div>\n'

    return (
        f'        <h2 class="bb-head pillars__head">{slide.first(slide.head)}</h2>\n'
        + f'        <div class="bb-pillars pillars__grid" style="--pillars:{cols}">\n'
        + band("num", "p", numbers)
        + band("title", "h3", titles)
        + band("body", "p", bodies)
        + "        </div>\n"
        + captions_markup(slide, PILLAR_CENTER + height // 2)
    )


# — Расширение кита: композиции, которых нет в слое брендбука —
#
# Ниже шесть лэйаутов, собранных по принципам ББ 2.0 (та же контентная область
# 111→1808, те же кегли и поверхности, те же подписи на 967), но без опоры на
# конкретный узел макета: координаты сняты не с Figma, а с общей сетки. Это
# расширение кита, а не брендовый стандарт — в README они помечены отдельно.

# — Крупные числа (`metrics`) — один-три показателя, где число и есть слайд.
#
# Карточка 530×320 числу тесна: номер прибит к нижнему углу и съедает треть
# высоты, а в `pillars` число — мелкий номер колонки. Здесь кегль «Раздела»,
# подпись заголовочная, пояснение текстовое; полосы те же, что у тезисов.
METRIC_COLS = 3
METRIC_GAP = 52
METRIC_NUM_FONT = 86     # var(--bb-size-section)
METRIC_TITLE_FONT = 40   # var(--bb-size-head)
METRIC_BODY_FONT = 30    # var(--bb-size-body)
METRIC_NUM_LINE = 86
METRIC_TITLE_LINE = 56
METRIC_BODY_LINE = 40
METRIC_BAND_GAP = 24
METRIC_TITLE_LINES = 2
METRIC_BODY_LINES = 3
METRIC_FREE = 710        # полоса 240…950, см. layouts.css


def layout_metrics(slide: Slide, meta: dict[str, str]) -> str:
    items = [(cells + ["", "", ""])[:3] for cells in map(split_row, slide.items)]
    if not items:
        warn("Числа: пустые — добавьте `- 14 | Вариантов Rail | 5 iOS · 3 Android`")
    if len(items) > METRIC_COLS:
        warn(f"Числа: показателей {len(items)}, лэйаут держит {METRIC_COLS}"
             " — оставьте главные, остальные в `cards`")

    cols = max(1, min(METRIC_COLS, len(items)))
    column = int((PILLAR_AREA - (cols - 1) * METRIC_GAP) / cols)
    num_chars = line_capacity(column, METRIC_NUM_FONT)
    title_chars = line_capacity(column, METRIC_TITLE_FONT, EM_CAPS)
    body_chars = line_capacity(column, METRIC_BODY_FONT)

    numbers, titles, bodies = [], [], []
    title_lines = body_lines = 1
    for number, title, body in items:
        plain_title, plain_body = strip_tags(title), strip_tags(body)
        if wrap_lines(strip_tags(number), num_chars) > 1:
            warn(f"Числа: «{strip_tags(number)[:16]}» не влезает в колонку {column}px — "
                 "сократите значение или возьмите `cards`")
        if wrap_lines(plain_title, title_chars) > METRIC_TITLE_LINES:
            warn(f"Числа: подпись «{plain_title[:20]}» длиннее {METRIC_TITLE_LINES} строк — сократите")
        if wrap_lines(plain_body, body_chars) > METRIC_BODY_LINES:
            warn(f"Числа: пояснение к «{plain_title[:20]}» длиннее {METRIC_BODY_LINES} строк — сократите")
        title_lines = max(title_lines, wrap_lines(plain_title, title_chars))
        body_lines = max(body_lines, wrap_lines(plain_body, body_chars))
        numbers.append(number)
        titles.append(title)
        bodies.append(body)

    height = (METRIC_NUM_LINE + METRIC_BAND_GAP
              + title_lines * METRIC_TITLE_LINE + METRIC_BAND_GAP
              + body_lines * METRIC_BODY_LINE)
    if height > METRIC_FREE:
        warn(f"Числа: блок вышел {height}px, свободная полоса {METRIC_FREE}px — сократите")

    def band(cls: str, tag: str, values: list[str]) -> str:
        if not any(values):
            return ""
        cells = "".join(
            f'            <{tag} class="bb-metrics__{cls}">{value}</{tag}>\n' for value in values
        )
        return f'          <div class="bb-metrics__band">\n{cells}          </div>\n'

    return (
        f'        <h2 class="bb-head metrics__head">{slide.first(slide.head)}</h2>\n'
        + f'        <div class="bb-metrics metrics__grid" style="--metrics:{cols}">\n'
        + band("num", "p", numbers)
        + band("title", "h3", titles)
        + band("body", "p", bodies)
        + "        </div>\n"
        + captions_markup(slide, PILLAR_CENTER + height // 2)
    )


# — Две половины (`split`) — «до и после», «А против Б», «текст и скриншот».
#
# Половины делят область 1697 пополам (по 802), между ними — вертикальный
# разделитель цветом правила темы. Кадр в половине — 802×452, это 16:9: скриншот
# становится как есть, без обрезки. Метки половин — из `>`.
SPLIT_GAP = 92
SPLIT_PANEL_W = 802
SPLIT_LABEL_FONT = 36    # var(--bb-size-card-title)
SPLIT_LABEL_LINES = 1
SPLIT_MEDIA_H = 452
SPLIT_BODY_FONT = 30
SPLIT_BODY_LINES = 8     # в текстовой половине
SPLIT_BODY_LINES_MEDIA = 3
SPLIT_BAND = 670         # 280…950


def slide_images(slide: Slide) -> list[str]:
    """Кадры слайда из `src=`, `src2=`, … в порядке указания."""
    images = [slide.attrs.get("src", "")]
    for index in range(2, 9):
        extra = slide.attrs.get(f"src{index}", "")
        if not extra:
            break
        images.append(extra)
    return [image for image in images if image]


def layout_split(slide: Slide, meta: dict[str, str]) -> str:
    panels = [(cells + ["", ""])[:2] for cells in map(split_row, slide.items)]
    images = slide_images(slide)
    if len(panels) != 2:
        warn(f"Сравнение: половин {len(panels)}, лэйаут — две (`- текст` дважды)"
             " — иначе возьмите `pillars` или `gallery`")
    if len(images) > 2:
        warn(f"Сравнение: кадров {len(images)}, а половин две — лишние кадры не покажутся")

    labels = slide.leads[:2]
    blocks = []
    for index, (body, _) in enumerate(panels[:2]):
        label = labels[index] if index < len(labels) else ""
        image = images[index] if index < len(images) else ""
        limit = SPLIT_BODY_LINES_MEDIA if image else SPLIT_BODY_LINES
        if wrap_lines(strip_tags(body), line_capacity(SPLIT_PANEL_W, SPLIT_BODY_FONT)) > limit:
            warn(f"Сравнение: текст {'левой' if index == 0 else 'правой'} половины длиннее "
                 f"{limit} строк" + (" — под кадром места меньше" if image else "") + ", сократите")
        if label and wrap_lines(strip_tags(label), line_capacity(SPLIT_PANEL_W, SPLIT_LABEL_FONT, EM_CAPS)) > SPLIT_LABEL_LINES:
            warn(f"Сравнение: метка «{strip_tags(label)[:20]}» не влезает в одну строку — сократите")
        blocks.append(
            '          <figure class="bb-split__panel'
            + (' bb-split__panel--after' if index else "")
            + '">\n'
            + (f'            <p class="bb-split__label">{label}</p>\n' if label else "")
            + (f'            <div class="bb-split__media" style="background-image:url({data_uri(image)})"></div>\n'
               if image else "")
            + (f'            <p class="bb-split__body">{body}</p>\n' if body else "")
            + "          </figure>\n"
        )
    return (
        f'        <h2 class="bb-head split__head">{slide.first(slide.head)}</h2>\n'
        + '        <div class="bb-split split__grid'
        + (" split__grid--center" if not images else "")
        + '">\n'
        + blocks[0]
        + '          <span class="bb-split__rule" aria-hidden="true"></span>\n'
        + (blocks[1] if len(blocks) > 1 else "")
        + "        </div>\n"
        + captions_markup(slide)
    )


# — Демонстрация результата (`showcase`) — крупный кадр + колонка рядом.
#
# «photo» забирает кадр на весь слайд и тезисам места не оставляет, а кейс без
# рассказа — просто картинка. Здесь кадр 1105×622 (16:9) занимает правые
# две трети области, слева — заголовок, рассказ и до четырёх пунктов.
SHOWCASE_TEXT_W = 520
SHOWCASE_MEDIA_W = 1105
SHOWCASE_MEDIA_H = 622
SHOWCASE_POINTS = 4
SHOWCASE_POINT_FONT = 24


def layout_showcase(slide: Slide, meta: dict[str, str]) -> str:
    require_image(slide, "Демонстрация результата")
    image = slide.attrs.get("src", "")
    head = slide.first(slide.head)
    if wrap_lines(strip_tags(head), line_capacity(PILLAR_AREA, PILLAR_TITLE_FONT, EM_CAPS)) > 2:
        warn("Демонстрация: заголовок длиннее двух строк — сократите, кадр того же ряда")

    points = [inline(point) for point in slide.items]
    if len(points) > SHOWCASE_POINTS:
        warn(f"Демонстрация: пунктов {len(points)}, колонка держит {SHOWCASE_POINTS} — оставьте главные")
    for point in points:
        if wrap_lines(strip_tags(point), line_capacity(SHOWCASE_TEXT_W, SHOWCASE_POINT_FONT)) > 3:
            warn(f"Демонстрация: пункт «{strip_tags(point)[:22]}» длиннее трёх строк — сократите")

    return (
        f'        <h2 class="bb-head showcase__head">{head}</h2>\n'
        + '        <div class="showcase__text">\n'
        + "".join(f'          <p class="bb-body">{p}</p>\n' for p in split_paragraphs(slide))
        + "".join(f'          <p class="showcase__point">{p}</p>\n' for p in points)
        + "        </div>\n"
        + (f'        <div class="showcase__media" style="background-image:url({data_uri(image)})"></div>\n'
           if image else '        <div class="showcase__media"></div>\n')
        + (f'        <p class="bb-caption showcase__note">{slide.first(slide.leads)}</p>\n' if slide.leads else "")
        + captions_markup(slide)
    )


# — Галерея (`gallery`) — два-три кадра с подписями.
#
# Кадров ровно два или три: четыре в ряд дают 385px — скриншот интерфейса в
# такой колонке не читается, а два ряда не оставляют места подписи. Ширины
# 822 и 531 — это те же 16:9 (464 и 300 по высоте).
GALLERY_MIN = 2
GALLERY_MAX = 3
GALLERY_GAP = 52
GALLERY_HEIGHTS = {2: 464, 3: 300}


def layout_gallery(slide: Slide, meta: dict[str, str]) -> str:
    captions = [inline(caption) for caption in slide.items]
    images = slide_images(slide)
    count = max(len(captions), len(images))
    if not GALLERY_MIN <= count <= GALLERY_MAX:
        warn(f"Галерея: кадров {count}, лэйаут держит {GALLERY_MIN}–{GALLERY_MAX}"
             " — четыре это два слайда или `cards`")
    if len(images) < count:
        warn(f"Галерея: подписей {count}, а кадров {len(images)} (`src=`, `src2=`)"
             " — часть встанет плейсхолдером")
    count = max(1, min(GALLERY_MAX, count))
    width = int((PILLAR_AREA - (count - 1) * GALLERY_GAP) / count)
    note_chars = line_capacity(width, CAPTION_FONT)
    for caption in captions:
        if wrap_lines(strip_tags(caption), note_chars) > 2:
            warn(f"Галерея: подпись «{strip_tags(caption)[:22]}» длиннее двух строк — сократите")

    figures = []
    for index in range(count):
        image = images[index] if index < len(images) else ""
        media = (f'<div class="bb-gallery__media" style="background-image:url({data_uri(image)})"></div>'
                 if image else '<div class="bb-gallery__media"></div>')
        caption = captions[index] if index < len(captions) else ""
        figures.append(
            '          <figure class="bb-gallery__item">\n'
            + f'            {media}\n'
            + (f'            <figcaption class="bb-gallery__caption">{caption}</figcaption>\n' if caption else "")
            + "          </figure>\n"
        )
    return (
        f'        <h2 class="bb-head gallery__head">{slide.first(slide.head)}</h2>\n'
        + f'        <div class="bb-gallery gallery__grid" style="--gallery:{count};'
        + f'--media-h:{GALLERY_HEIGHTS.get(count, 464)}px">\n'
        + "".join(figures)
        + "        </div>\n"
        + captions_markup(slide)
    )


# — Иерархия и структура (`tree`) — файл за файлом, вниз по отступу.
#
# Отступ `-` = уровень (два пробела), связи рисует CSS: вертикальная линия
# ветки и короткая перемычка к строке. Строка держит имя и пояснение.
TREE_ROWS = 7
TREE_INDENT = 72
TREE_NAME_W = 520
TREE_GAP = 40
TREE_ROW_H = 84
TREE_NAME_FONT = 30
TREE_NOTE_FONT = 24
TREE_NOTE_W = PILLAR_AREA - TREE_NAME_W - TREE_GAP


def layout_tree(slide: Slide, meta: dict[str, str]) -> str:
    rows = [(cells + ["", ""])[:2] for cells in map(split_row, slide.items)]
    if not rows:
        warn("Иерархия: пустая — добавьте `- Имя | пояснение`, вложенные уровни — отступом в два пробела")
    if len(rows) > TREE_ROWS:
        warn(f"Иерархия: строк {len(rows)}, слот держит {TREE_ROWS} — сократите или поднимите уровень")

    depths = (slide.depths + [0] * len(rows))[: len(rows)]
    blocks = []
    for depth, (name, note) in zip(depths, rows):
        name_chars = line_capacity(max(160, TREE_NAME_W - depth * TREE_INDENT), TREE_NAME_FONT)
        if wrap_lines(strip_tags(name), name_chars) > 1:
            warn(f"Иерархия: имя «{strip_tags(name)[:22]}» не влезает в одну строку уровня {depth} — сократите")
        if wrap_lines(strip_tags(note), line_capacity(TREE_NOTE_W, TREE_NOTE_FONT)) > 2:
            warn(f"Иерархия: пояснение к «{strip_tags(name)[:20]}» длиннее двух строк — сократите")
        blocks.append(
            f'          <div class="bb-tree__row{" bb-tree__row--root" if depth == 0 else ""}" '
            f'style="--depth:{depth}">\n'
            f'            <p class="bb-tree__name">{name}</p>\n'
            + (f'            <p class="bb-tree__note">{note}</p>\n' if note else "")
            + "          </div>\n"
        )
    return (
        f'        <h2 class="bb-head tree__head">{slide.first(slide.head)}</h2>\n'
        + (f'        <p class="bb-body tree__lead">{slide.first(slide.leads)}</p>\n' if slide.leads else "")
        + '        <div class="bb-tree tree__list">\n'
        + "".join(blocks)
        + "        </div>\n"
        + captions_markup(slide)
    )


# — Связи и слои (`diagram`) — три сборки на одном узле-чипе.
#
# `layers` (по умолчанию): горизонтальные полосы, верхняя — ближе к человеку,
# последняя — фундамент. `dir=hub`: `>` — центр, `-` — спутники на эллипсе,
# связи из центра. `dir=cycle`: тот же эллипс, но стрелки идут по кругу.
# Узел — чип карточки ББ, как в `flow`; линии — акцентом, как стрелки `flow`.
DIAGRAM_LAYERS = 6
DIAGRAM_LAYER_NAME_W = 420
DIAGRAM_HUB_MAX = 6
DIAGRAM_RING_W = 1180
DIAGRAM_RING_H = 540
DIAGRAM_NODE_W = 380
DIAGRAM_HUB_W = 620
DIAGRAM_NAME_FONT = 24
DIAGRAM_NOTE_FONT = 22
DIAGRAM_LINK_GAP = 18      # отступ линии от края карточки узла
DIAGRAM_NODE_H = 84        # узел без пояснения
DIAGRAM_NODE_H_NOTE = 124  # узел с пояснением


def node_box(width: int, note: str) -> tuple[float, float]:
    """Половина габарита узла — чтобы связь начиналась за его краем."""
    return width / 2, (DIAGRAM_NODE_H_NOTE if note else DIAGRAM_NODE_H) / 2


def edge_distance(dx: float, dy: float, half_w: float, half_h: float) -> float:
    """Сколько пройти из центра узла до его края по направлению к связи."""
    length = math.hypot(dx, dy)
    if not length:
        return 0.0
    along_x = half_w / abs(dx / length) if dx else math.inf
    along_y = half_h / abs(dy / length) if dy else math.inf
    return min(along_x, along_y)


def place_on_ring(index: int, total: int) -> tuple[float, float]:
    """Точка на эллипсе: 0 — сверху, дальше по часовой стрелке."""
    angle = math.radians(index * 360 / max(1, total))
    return (DIAGRAM_RING_W / 2) * math.sin(angle), -(DIAGRAM_RING_H / 2) * math.cos(angle)


def diagram_link(x1: float, y1: float, x2: float, y2: float, arrow: bool,
                 first: tuple[float, float], second: tuple[float, float]) -> str:
    """Связь между узлами: от края до края, у `cycle` — со шевроном на конце.

    Линия идёт не из центра узла: карточка полупрозрачна, и отрезок под ней
    читается как лишняя связь.
    """
    dx, dy = x2 - x1, y2 - y1
    distance = math.hypot(dx, dy)
    if not distance:
        return ""
    unit_x, unit_y = dx / distance, dy / distance
    start = edge_distance(dx, dy, *first) + DIAGRAM_LINK_GAP
    finish = edge_distance(-dx, -dy, *second) + DIAGRAM_LINK_GAP
    length = distance - start - finish
    if length < 24:
        return ""
    return (
        '          <span class="bb-diagram__link'
        + (" bb-diagram__link--arrow" if arrow else "")
        + '" style="--x:'
        + f'{x1 + unit_x * start:.0f}px; --y:{y1 + unit_y * start:.0f}px;'
        + f' --len:{length:.0f}px; --angle:{math.degrees(math.atan2(dy, dx)):.1f}deg"'
        + ' aria-hidden="true"></span>\n'
    )


def diagram_node(x: float, y: float, name: str, note: str, hub: bool = False) -> str:
    width = DIAGRAM_HUB_W if hub else DIAGRAM_NODE_W
    return (
        '          <p class="bb-diagram__node'
        + (' bb-diagram__node--hub' if hub else "")
        + f'" style="--node-w:{width}px; --x:{x:.0f}px; --y:{y:.0f}px">\n'
        + f'            <span class="bb-diagram__name">{name}</span>\n'
        + (f'            <span class="bb-diagram__note">{note}</span>\n' if note else "")
        + "          </p>\n"
    )


def layout_diagram(slide: Slide, meta: dict[str, str]) -> str:
    mode = slide.attrs.get("dir", "layers").lower()
    head = slide.first(slide.head)
    if mode.startswith("h"):
        return diagram_orbit(slide, head, arrows=False)
    if mode.startswith("c"):
        return diagram_orbit(slide, head, arrows=True)
    return diagram_layers(slide, head)


def diagram_layers(slide: Slide, head: str) -> str:
    layers = [(cells + ["", ""])[:2] for cells in map(split_row, slide.items)]
    if not layers:
        warn("Слои: пустые — добавьте `- Название | что входит`, последним — фундамент")
    if len(layers) > DIAGRAM_LAYERS:
        warn(f"Слои: их {len(layers)}, слот держит {DIAGRAM_LAYERS} — укрупните схему")
    if slide.leads:
        warn("Слои: строку `>` лэйаут не показывает — фундамент это последний элемент `-`")

    note_chars = line_capacity(PILLAR_AREA - DIAGRAM_LAYER_NAME_W - TREE_GAP - 80, DIAGRAM_NOTE_FONT)
    blocks = []
    for name, note in layers:
        if wrap_lines(strip_tags(name), line_capacity(DIAGRAM_LAYER_NAME_W, DIAGRAM_NAME_FONT, EM_CAPS)) > 1:
            warn(f"Слои: название «{strip_tags(name)[:22]}» не влезает в одну строку — сократите")
        if wrap_lines(strip_tags(note), note_chars) > 2:
            warn(f"Слои: пояснение к «{strip_tags(name)[:20]}» длиннее двух строк — сократите")
        blocks.append(
            '          <div class="bb-diagram__layer">\n'
            + f'            <p class="bb-diagram__layer-name">{name}</p>\n'
            + (f'            <p class="bb-diagram__layer-note">{note}</p>\n' if note else "")
            + "          </div>\n"
        )
    return (
        f'        <h2 class="bb-head diagram__head">{head}</h2>\n'
        + '        <div class="bb-diagram diagram__stack">\n'
        + "".join(blocks)
        + "        </div>\n"
        + captions_markup(slide)
    )


def diagram_orbit(slide: Slide, head: str, arrows: bool) -> str:
    """Спутники на эллипсе: `hub` — связи из центра, `cycle` — стрелки по кругу."""
    nodes = [(cells + ["", ""])[:2] for cells in map(split_row, slide.items)]
    hub = slide.first(slide.leads)
    if not nodes:
        warn("Схема: нет спутников — добавьте `- Узел | пояснение`")
    if len(nodes) > DIAGRAM_HUB_MAX:
        warn(f"Схема: узлов {len(nodes)}, на эллипсе читается {DIAGRAM_HUB_MAX} — укрупните блоки")
    if arrows and len(nodes) < 3:
        warn(f"Цикл: шагов {len(nodes)}, замкнуть цикл можно от трёх")

    name_chars = line_capacity(DIAGRAM_NODE_W - 56, DIAGRAM_NAME_FONT, EM_CAPS)
    note_chars = line_capacity(DIAGRAM_NODE_W - 56, DIAGRAM_NOTE_FONT)
    for name, note in nodes:
        plain = strip_tags(name)
        if wrap_lines(plain, name_chars) > 1:
            warn(f"Схема: узел «{plain[:20]}» длиннее одной строки — сократите название")
        if wrap_lines(strip_tags(note), note_chars) > 2:
            warn(f"Схема: пояснение к «{plain[:20]}» длиннее двух строк — сократите")

    points = [place_on_ring(index, len(nodes)) for index in range(len(nodes))]
    boxes = [node_box(DIAGRAM_NODE_W, note) for _, note in nodes]
    hub_box = node_box(DIAGRAM_HUB_W, "")
    parts = [
        f'        <h2 class="bb-head diagram__head">{head}</h2>\n',
        '        <div class="bb-diagram diagram__orbit">\n',
    ]
    if hub:
        if wrap_lines(strip_tags(hub), line_capacity(DIAGRAM_HUB_W - 80, 32, EM_CAPS)) > 2:
            warn(f"Схема: центральный узел «{strip_tags(hub)[:22]}» длиннее двух строк — сократите")
        parts.append(diagram_node(0, 0, hub, "", hub=True))
    for index, ((x, y), box) in enumerate(zip(points, boxes)):
        if hub:
            parts.append(diagram_link(0, 0, x, y, arrows, hub_box, box))
        elif arrows:
            next_x, next_y = points[(index + 1) % len(points)]
            parts.append(diagram_link(x, y, next_x, next_y, True, box,
                                       boxes[(index + 1) % len(boxes)]))
    for (x, y), (name, note) in zip(points, nodes):
        parts.append(diagram_node(x, y, name, note))
    parts.append("        </div>\n")
    parts.append(captions_markup(slide))
    return "".join(parts)


LAYOUTS = {
    "title": layout_title,
    "section": layout_section,
    "contacts": layout_contacts,
    "final": layout_final,
    "head-left": layout_head,
    "head-center": layout_head,
    "manifest": layout_manifest,
    "conclusions": layout_conclusions,
    "cards": layout_cards,
    "table": layout_table,
    "chart": layout_chart,
    "chart-1-1": layout_chart,
    "greeting": layout_greeting,
    "greeting-photo": layout_greeting_photo,
    "photo": layout_photo,
    "empty": layout_empty,
    "flow": layout_flow,
    "pillars": layout_pillars,
    "metrics": layout_metrics,
    "split": layout_split,
    "showcase": layout_showcase,
    "gallery": layout_gallery,
    "tree": layout_tree,
    "diagram": layout_diagram,
}


def split_paragraphs(slide: Slide) -> list[str]:
    return [p for p in ("<br>".join(block) for block in slide.paragraphs) if p]


def columns(count: int) -> int:
    return max(1, min(3, count))


def avatar_photo(slide: Slide) -> str:
    """Кольцо аватара. Без `src` остаётся серым плейсхолдером, как в брендбуке."""
    src = slide.attrs.get("src", "")
    style = f' style="background-image:url({data_uri(src)})"' if src else ""
    return f'<div class="bb-avatar__ring"><div class="bb-avatar__photo"{style}></div></div>'


# — Инлайнинг ассетов и стилей —

_ASSET_CACHE: dict[str, str] = {}
DECK_DIR: pathlib.Path | None = None  # задаётся в main(): чтобы `src=` искался рядом с описанием


def resolve(relpath: str) -> pathlib.Path:
    """Ищет файл описания: рядом с декой, затем в ассетах кита."""
    path = pathlib.Path(relpath).expanduser()
    if path.is_absolute():
        if path.exists():
            return path
        raise SystemExit(f"Не нашёл файл: {relpath}")
    for root in (DECK_DIR, ASSETS, BASE):
        if root is not None and (root / relpath).exists():
            return root / relpath
    raise SystemExit(f"Не нашёл файл: {relpath} (искал в {DECK_DIR} и {ASSETS})")


def data_uri(relpath: str) -> str:
    path = resolve(relpath)
    mime = MIME.get(path.suffix.lower(), "application/octet-stream")
    payload = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{payload}"


def asset(relpath: str) -> str:
    """SVG внутрь HTML: currentColor наследуется от элемента, цвет задаёт тема."""
    if relpath not in _ASSET_CACHE:
        text = (ASSETS / relpath).read_text(encoding="utf-8")
        _ASSET_CACHE[relpath] = re.sub(r"\s+", " ", text).strip()
    return _ASSET_CACHE[relpath]


def inline_fonts() -> str:
    css = (FONTS / "fonts.css").read_text(encoding="utf-8")
    for path in sorted(FONTS.glob("*.woff2")):
        uri = data_uri(str(path))
        css = css.replace(f"url({path.name})", f"url({uri})")
    return css


def inline_css() -> str:
    chunks = []
    for name in STYLESHEETS:
        css = (KIT / name).read_text(encoding="utf-8")
        # Пути к фонам в токенах меняем на data:URI — файл должен быть единым.
        for path in sorted(ASSETS.glob("bg-*.jpg")):
            css = css.replace(
                f'url("../assets/{path.name}")', f'url("{data_uri(path.name)}")'
            )
        chunks.append(f"/* — {name} — */\n{css}")
    return "\n".join(chunks)


def build(meta: dict[str, str], slides: list[Slide]) -> str:
    title = html.escape(meta.get("title") or meta.get("topic") or "Презентация", quote=False)
    markup = "".join(render(slide, i + 1, meta) for i, slide in enumerate(slides))
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
{inline_fonts()}
{inline_css()}
</style>
</head>
<body>
  <div class="deck">
    <div class="deck__stage">
{markup}    </div>
    <div class="deck__hud">
      <button type="button" data-action="prev" aria-label="Предыдущий слайд">&#8592;</button>
      <span class="deck__count"></span>
      <button type="button" data-action="next" aria-label="Следующий слайд">&#8594;</button>
      <button type="button" data-action="print">PDF</button>
    </div>
  </div>
<script>
{(KIT / "deck.js").read_text(encoding="utf-8")}
</script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=pathlib.Path, help="описание деки (.deck.md)")
    parser.add_argument(
        "-o",
        "--out",
        type=pathlib.Path,
        default=None,
        help="куда положить HTML (по умолчанию docs/presentations/build/)",
    )
    args = parser.parse_args(argv)

    global DECK_DIR
    DECK_DIR = args.deck.resolve().parent
    source = args.deck.read_text(encoding="utf-8")
    meta, slides = parse(source)
    for slide in slides:
        if slide.layout not in LAYOUTS:
            raise SystemExit(
                f"Неизвестный лэйаут '{slide.layout}'. Доступны: {', '.join(sorted(LAYOUTS))}"
            )
    out = args.out or BASE.parent / "build" / f"{args.deck.stem.replace('.deck', '')}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(meta, slides), encoding="utf-8")
    print(
        f"{out} — {len(slides)} слайдов, {out.stat().st_size // 1024} КБ "
        f"(шрифтов {sum(p.stat().st_size for p in FONTS.glob('*.woff2')) // 1024} КБ)"
    )
    for message in WARNINGS:
        print(f"  внимательнее: {message}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
