#!/usr/bin/env python3
"""Переводит заметки докладчика в один HTML для чтения с телефона.

Заметки пишутся в `.md`, а показывать деку часто приходится с одного экрана,
так что подглядывать в текст удобно с телефона. Файл самодостаточен: шрифты
системные, картинок нет, работает офлайн. Тёмная тема по умолчанию, светлая —
если телефон сам просит светлое.

    python3 docs/presentations/bb2/tools/notes_html.py docs/presentations/decks/deck.notes.md \
        -o docs/presentations/build/deck.notes.html
"""

from __future__ import annotations

import argparse
import html
import pathlib
import re
import sys

TIMING = re.compile(r"~\s*(\d+)\s*(сек|мин)", re.I)
SLIDE_HEAD = re.compile(r"Слайд\s+(\d+)\.?\s*(.*)", re.I)
# Реплика считается закрытой, если закрывающая кавычка стоит в конце абзаца —
# с точкой или тире после неё, как это обычно и пишут.
SPOKEN_END = re.compile(r"»[.,;:!?\u2026\u2014-]*\s*$")

STYLE = """
:root { color-scheme: dark; --bg: #101012; --card: #191919; --ink: #fff;
  --muted: #9ea2ac; --accent: #42e3b4; --rule: #2c2c30; }
@media (prefers-color-scheme: light) {
  :root { color-scheme: light; --bg: #f4f4f6; --card: #fff; --ink: #101012;
    --muted: #6b6f78; --accent: #0f8f6a; --rule: #dcdce0; } }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink);
  font: 400 clamp(18px, 5vw, 21px)/1.55 -apple-system, "Segoe UI", Roboto, sans-serif;
  -webkit-text-size-adjust: 100%; }
.bar { position: sticky; top: 0; z-index: 2; background: var(--bg);
  border-bottom: 1px solid var(--rule); padding: 10px 14px 8px; }
.bar h1 { margin: 0 0 8px; font-size: 15px; font-weight: 600; color: var(--muted);
  letter-spacing: .02em; }
.bar .meta { color: var(--muted); font-weight: 500; }
.jump { display: flex; gap: 8px; overflow-x: auto; padding-bottom: 4px;
  scrollbar-width: none; }
.jump::-webkit-scrollbar { display: none; }
.jump a { flex: none; min-width: 42px; height: 42px; display: grid; place-items: center;
  border: 1px solid var(--rule); border-radius: 12px; background: var(--card);
  color: var(--ink); font: 600 17px/1 inherit; text-decoration: none; }
main { max-width: 34rem; margin: 0 auto; padding: 14px 16px 60vh; overflow-wrap: break-word; }
section p, .intro p { overflow-wrap: break-word; }
code { font: 500 .82em/1.4 ui-monospace, "SF Mono", Menlo, monospace;
  background: rgba(128,128,128,.16); border-radius: 6px; padding: 1px 5px;
  overflow-wrap: anywhere; word-break: break-all; }
.intro { background: var(--card); border-radius: 20px; padding: 16px 18px;
  margin: 0 0 22px; }
section { background: var(--card); border-radius: 20px; padding: 18px 18px 6px;
  margin: 0 0 16px; scroll-margin-top: 108px; }
.sh { display: flex; align-items: baseline; gap: 10px; margin: 0 0 14px; }
.sh .num { font: 700 30px/1 inherit; color: var(--accent); }
.sh .title { flex: 1; font-size: 20px; font-weight: 700; line-height: 1.25; }
.sh .time { flex: none; font: 600 15px/1 inherit; color: var(--muted);
  border: 1px solid var(--rule); border-radius: 999px; padding: 6px 9px; }
section p { margin: 0 0 16px; }
.speech { border-left: 3px solid var(--accent); padding-left: 14px; margin: 0 0 16px; }
.tag { display: block; font: 600 13px/1 inherit; letter-spacing: .06em;
  text-transform: uppercase; color: var(--muted); margin: 0 0 6px; }
.note { border-top: 1px solid var(--rule); padding-top: 14px; }
strong { font-weight: 700; }
@media (min-width: 700px) { body { font-size: 20px; } main { padding-bottom: 20vh; } }
"""

PAGE = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{bg}">
<title>{title}</title>
<style>{style}</style>
</head>
<body>
<div class="bar">
  <h1>{title} <span class="meta">· {meta}</span></h1>
  <nav class="jump">{jump}</nav>
</div>
<main>
{intro}{sections}</main>
</body>
</html>
"""


def inline(text: str) -> str:
    """Экранирует заметку и оставляет два выделения: полужирное и `код`."""
    escaped = html.escape(text, quote=False)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)


def paragraph(text: str, speech: bool) -> str:
    cls = "speech" if speech else "note"
    tag = "вслух" if speech else "себе"
    return (
        f'    <p class="{cls}">\n'
        f'      <span class="tag">{tag}</span>\n'
        f"      {inline(text)}\n"
        f"    </p>\n"
    )


def timing_seconds(head: str) -> int:
    match = TIMING.search(head)
    if not match:
        return 0
    value = int(match.group(1))
    return value * 60 if match.group(2).lower() == "мин" else value


def duration(total: int) -> str:
    minutes, seconds = divmod(total, 60)
    if not minutes:
        return f"{seconds} сек"
    return f"≈ {minutes} мин" if not seconds else f"≈ {minutes} мин {seconds} сек"


def parse(source: str) -> tuple[str, list[str], list[dict]]:
    """Разбирает заметки: заголовок файла, вводные абзацы, разделы по слайдам."""
    title = ""
    intro: list[str] = []
    sections: list[dict] = []
    block: list[str] = []
    current: dict | None = None

    def flush() -> None:
        if not block:
            return
        lines = [line.strip() for line in block]
        text = lines[0]
        for line in lines[1:]:
            # Дефис в конце строки — перенос составного слова («Дизайн-\nсистема»),
            # пробел при склейке лишний. Тире («—») всегда стоит отдельно.
            if text.endswith("-") and not text.endswith("—"):
                text += line
            else:
                text = f"{text} {line}"
        (current["blocks"] if current else intro).append(text)
        block.clear()

    for line in source.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            flush()
            head = stripped[3:]
            slide = SLIDE_HEAD.match(head)
            number = slide.group(1) if slide else ""
            caption = (slide.group(2) if slide else head).strip()
            current = {"number": number, "title": caption, "seconds": timing_seconds(head),
                       "blocks": []}
            sections.append(current)
        elif stripped.startswith("# "):
            flush()
            title = stripped[2:].strip()
        elif not stripped or stripped == "---":
            flush()
        elif current is not None or intro is not None:
            block.append(line)
    flush()
    return title or "Заметки докладчика", intro, sections


def speech_runs(blocks: list[str]) -> list[tuple[str, bool]]:
    """Реплика в кавычках может идти несколькими абзацами: до закрывающей
    кавычки в конце строки — всё речь, после неё — пометки себе."""
    runs: list[tuple[str, bool]] = []
    spoken = False
    for text in blocks:
        if not spoken and text.lstrip().startswith("«"):
            spoken = True
        runs.append((text, spoken))
        if spoken and SPOKEN_END.search(text):
            spoken = False
    return runs


def render(source: str, lang: str = "ru") -> str:
    title, intro, sections = parse(source)
    total = sum(section["seconds"] for section in sections)
    meta = f"{len(sections)} слайдов · {duration(total)}" if total else f"{len(sections)} слайдов"

    jump = "".join(
        f'<a href="#s{section["number"] or order}">{section["number"] or order}</a>'
        for order, section in enumerate(sections, start=1)
    )
    intro_html = "".join(paragraph(text, False) for text in intro)
    if intro_html:
        intro_html = f'  <div class="intro">\n{intro_html}  </div>\n'

    body = []
    for order, section in enumerate(sections, start=1):
        anchor = section["number"] or str(order)
        number = f'<span class="num">{section["number"]}</span>' if section["number"] else ""
        time = f'<span class="time">{section["seconds"]} сек</span>' if section["seconds"] else ""
        blocks = "".join(paragraph(text, spoken) for text, spoken in speech_runs(section["blocks"]))
        body.append(
            f'  <section id="s{anchor}">\n'
            f'    <h2 class="sh">{number}<span class="title">{inline(section["title"])}</span>{time}</h2>\n'
            f"{blocks}  </section>\n"
        )
    return PAGE.format(lang=lang, title=html.escape(title, quote=False), meta=meta,
                       bg="#101012", style=STYLE, jump=jump, intro=intro_html,
                       sections="".join(body))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes", type=pathlib.Path, help="заметки докладчика в .md")
    parser.add_argument("-o", "--out", type=pathlib.Path, required=True)
    args = parser.parse_args(argv)

    markup = render(args.notes.read_text(encoding="utf-8"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(markup, encoding="utf-8")
    size = args.out.stat().st_size // 1024
    print(f"{args.out} — {markup.count('<section ')} разделов, {size} КБ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
