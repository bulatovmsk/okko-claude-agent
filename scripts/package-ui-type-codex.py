#!/usr/bin/env python3
"""Prepare an installable extension of the existing repo-scoped UI Type skill.

Never writes the installed .agents skill; creates a full package and a focused
patch for an authorized maintainer to apply. TV rules are sourced from the same
six Guidelines used by Figma's universal skill.
"""
from pathlib import Path
import difflib
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / ".agents/skills/build-ui-type"
DIST = ROOT / "dist"
STAGE = DIST / "build-ui-type"
FILES = ("overview.md", "tokens.md", "components.md", "layouts.md",
         "platforms.md", "anti-patterns.md")
ROUTER = """## Сначала выбери платформенную ветку

- Явно TV (Smart TV/Android TV/Apple TV) или рабочий контекст каталога TV без иного указания → только [TV](references/tv.md). Прочитай этот reference вместо нижеследующих Web & Mobile references и workflow: он содержит полный TV-процесс, источники, геометрию, токены, компоненты и проверку. Не применять 14 размеров W&M, их формулы, boolean-свойства, шкалу радиусов или токены. При работе с Figma прочитай применимые figma-use и figma-generate-library; ограничение инструментов не повод выдумывать результат. Без Figma выдай контракт и расчёт, а не заявление о готовом макете.
- Явный Web/iOS/Android Mobile или общий запрос без TV-контекста → существующий Web & Mobile workflow ниже без изменений (5/3/6, Android без TV = Mobile). Одно подключение TV-библиотеки не расширяет охват.
- Явно обе группы/все четыре платформы → обе ветки независимо: 14 W&M и один базовый TV-экран 1920×1080, дополнительные состояния только по задаче. Не смешивай источники.
- В любой ветке не создавай новые переменные/токены. Явное ограничение дизайнера, подтверждённые актуальные решения и живые зависимости имеют приоритет.

Перед новой сборкой в Web & Mobile сохрани быстрый поиск аналога: пропусти, если дизайнер уже проверил библиотеку или выбрал мастер. Один узкий поиск по назначению в соответствующей UI Type, при необходимости Structure, максимум два близких кандидата. Подходящий аналог/расширение предложи до создания нового мастера и дождись решения; нет близких кандидатов — собирай. Не сканируй всю библиотеку. Если поиск недоступен, сообщи ограничение и продолжай.

## Web & Mobile — существующий workflow

"""


def prepare():
    DIST.mkdir(exist_ok=True)
    shutil.copytree(SOURCE, STAGE, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".DS_Store"))
    original = (SOURCE / "SKILL.md").read_text(encoding="utf-8")
    if "## Сначала выбери платформенную ветку" in original:
        updated = original
    else:
        assert "для iOS, Android Mobile и Web" in original
        updated = original.replace("для iOS, Android Mobile и Web", "для iOS, Android Mobile, Web и TV", 1)
        anchor = "Собери законченный Rail"
        assert anchor in updated
        updated = updated.replace(anchor, ROUTER + anchor, 1)
    (STAGE / "SKILL.md").write_text(updated, encoding="utf-8")
    meta = (SOURCE / "agents/openai.yaml").read_text(encoding="utf-8").replace(
        "Rail для iOS, Android и Web по правилам Okko",
        "Rail для iOS, Android, Web и TV по правилам Okko")
    (STAGE / "agents/openai.yaml").write_text(meta, encoding="utf-8")
    tv = "\n\n".join((ROOT / "figma-guidelines/ui-type-tv" / f).read_text(encoding="utf-8").rstrip()
                     for f in FILES) + "\n"
    (STAGE / "references/tv.md").write_text(tv, encoding="utf-8")
    # Three small changes only; unchanged W&M references are shipped byte-for-byte.
    changes = ("SKILL.md", "agents/openai.yaml", "references/tv.md")
    patch = []
    for rel in changes:
        oldpath = SOURCE / rel
        old = oldpath.read_text(encoding="utf-8").splitlines(keepends=True) if oldpath.exists() else []
        new = (STAGE / rel).read_text(encoding="utf-8").splitlines(keepends=True)
        repo = ".agents/skills/build-ui-type/" + rel
        patch.extend(difflib.unified_diff(old, new, "a/" + repo if oldpath.exists() else "/dev/null", "b/" + repo))
    (DIST / "build-ui-type-tv.patch").write_text("".join(patch), encoding="utf-8")
    with zipfile.ZipFile(DIST / "build-ui-type.zip", "w", zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(STAGE.rglob("*")):
            if path.is_file():
                bundle.write(path, path.relative_to(DIST).as_posix())
    print("Prepared dist/build-ui-type/, build-ui-type.zip and build-ui-type-tv.patch (not installed)")


if __name__ == "__main__":
    prepare()
