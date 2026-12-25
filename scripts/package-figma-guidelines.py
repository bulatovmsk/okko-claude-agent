#!/usr/bin/env python3
"""Refresh a standalone Figma skill fallback and package library guidelines."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "figma-guidelines"
MARKER = "<!-- GENERATED GUIDELINES FALLBACK -->"
FILES = ("overview.md", "tokens.md", "components.md", "layouts.md",
         "platforms.md", "anti-patterns.md")


def package():
    skill = BASE / "skills/ui-type-rail-build.md"
    workflow = skill.read_text(encoding="utf-8").split(MARKER, 1)[0].rstrip()
    fallback = "\n\n".join((BASE / "ui-type" / name).read_text(encoding="utf-8").rstrip()
                             for name in FILES)
    tv_fallback = "\n\n".join((BASE / "ui-type-tv" / name).read_text(encoding="utf-8").rstrip()
                                for name in FILES)
    skill.write_text(workflow + "\n\n" + MARKER +
                     "\n\n# Резервный справочник правил\n\n"
                     "Используй, если библиотечные Guidelines недоступны в контексте. "
                     "Не заменяет реальные компоненты или проверку их наличия. "
                     "Читай только раздел выбранной платформенной группы.\n\n" +
                     "# Резерв: Web & Mobile (не TV)\n\n" + fallback +
                     "\n\n# Резерв: TV (не Web & Mobile)\n\n" + tv_fallback + "\n", encoding="utf-8")
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    archive = dist / "okko-ui-type-figma-guidelines.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(BASE.rglob("*.md")):
            bundle.write(path, path.relative_to(BASE).as_posix())
    tv_archive = dist / "okko-ui-type-tv-guidelines.zip"
    with zipfile.ZipFile(tv_archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for name in FILES:
            bundle.write(BASE / "ui-type-tv" / name, name)
    print("Updated universal standalone skill, " + archive.name + " and " + tv_archive.name)


if __name__ == "__main__":
    package()
