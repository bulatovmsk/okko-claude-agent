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


TAG = re.compile(r"<[^>]+>")

# Замечания сборки: переполнения и прочее, о чём стоит знать автору описания.
WARNINGS: list[str] = []


def warn(message: str) -> None:
    WARNINGS.append(message)


def strip_tags(text: str) -> str:
    return TAG.sub("", text)


def inline(text: str) -> str:
    """Экранирует текст и превращает **акцент** в фирменный цвет."""
    escaped = html.escape(text, quote=False)
    return re.sub(r"\*\*(.+?)\*\*", r'<span class="bb-accent">\1</span>', escaped)


def split_row(item: str) -> list[str]:
    return [inline(cell.strip()) for cell in item.split("|")]


# — Рендер лэйаутов —


def render(slide: Slide, number: int, meta: dict[str, str]) -> str:
    theme = slide.theme or default_theme(slide)
    chrome = chrome_kind(slide)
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
    """Сколько строк выйдет при переносе по словам. Словом короче ширины строки не экономится."""
    lines = used = 0
    for word in text.split():
        needed = len(word) if not used else len(word) + 1
        if used + needed > width:
            lines += bool(used)
            used = len(word)
        else:
            used += needed
    return lines + bool(used)


def card_overflows(title: str, body: str) -> bool:
    """Дотрагивается ли текст карточки 530×320 до номера в её углу."""
    title_lines = wrap_lines(title, CARD_TITLE_CHARS)
    body_lines = wrap_lines(body, CARD_BODY_CHARS)
    return title_lines * LINE_TITLE + GAP + body_lines * LINE_BODY > CARD_TEXT_FLOOR


def layout_cards(slide: Slide, meta: dict[str, str]) -> str:
    cards = []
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
    return (
        f'        <h2 class="bb-head">{slide.first(slide.head)}</h2>\n'
        f'        <div class="bb-cards cards__grid" style="--cards:{columns(len(slide.items))}">\n'
        + "".join(cards)
        + "        </div>\n"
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
        + "".join(f'        <p class="bb-caption table__caption">{c}</p>\n' for c in slide.captions)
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
    parts.extend(f'        <p class="bb-caption table__caption">{c}</p>\n' for c in slide.captions)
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
