#!/usr/bin/env python3
"""Build the updated documentation skill and an install patch without mutating .agents.

The Figma agent instructions embed the same SDD contract so they work independently.
"""
from pathlib import Path
import difflib
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / '.agents/skills/design-doc-writer'
DIST = ROOT / 'dist'
STAGE = DIST / 'design-doc-writer'
REFERENCE = ROOT / 'design-system/guidelines/SDD-SPECIFICATION.md'
FIGMA = ROOT / 'figma-agent-skills/component-doc-writer.md'
DESCRIPTION = 'Создаёт или обновляет документацию компонентов ДС Okko: визуальный гайд, технический паспорт и обязательную самостоятельную SDD-спецификацию Markdown с бизнес- и системными требованиями, трассируемостью и QA-сценариями. Работает с Figma и без неё; не использовать для README кода или общей документации проекта.'
CONTRACT = '''## Обязательный комплект и режим работы

При стандартном запуске подготовь **все три артефакта**: визуальный гайд, технический паспорт и отдельный файл `<component>-<platform>-sdd.md` для Dev, QA и AI-агентов. Сразу прочитай [SDD Specification](references/SDD-SPECIFICATION.md) — это обязательный контракт полноты, структуры и проверки для каждого компонента. Не жди отдельного запроса на SDD. Только явно ограниченная пользователем правка части документации позволяет не собирать весь комплект. При отсутствии Figma подготовь текстовые гайд и паспорт плюс тот же Markdown SDD. Не объявляй задачу завершённой, пока не создана SDD (при отсутствии записи файла выдай полный Markdown для копирования и сообщи об ограничении). Сохраняй каноническое визуальное оформление Okko.

'''


def build():
    DIST.mkdir(exist_ok=True)
    reference = REFERENCE.read_text(encoding='utf-8')
    assert FIGMA.read_text(encoding='utf-8').endswith(reference), 'SDD contract diverged between Figma and Codex'
    shutil.copytree(SOURCE, STAGE, dirs_exist_ok=True, ignore=shutil.ignore_patterns('.DS_Store'))
    original = (SOURCE / 'SKILL.md').read_text(encoding='utf-8')
    lines = original.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith('description: '):
            lines[i] = 'description: ' + DESCRIPTION + '\n'
            break
    else:
        raise ValueError('No description in SKILL.md')
    updated = ''.join(lines)
    if '## Обязательный комплект и режим работы' not in updated:
        anchor = '## Источники\n'
        assert updated.count(anchor) == 1
        updated = updated.replace(anchor, CONTRACT + anchor, 1)
        updated = updated.replace('двумя отдельными фреймами со взаимными ссылками:', 'двумя отдельными визуальными фреймами со взаимными ссылками (дополнительно обязательно создай SDD Markdown по отдельному контракту выше):', 1)
        updated = updated.replace('Если записи нет, выдай полный план гайдлайна и черновики текстов, не утверждая, что Figma-фрейм создан.', 'Если записи в Figma нет, выдай полный текст гайда и паспорта и создай SDD Markdown; не утверждай, что Figma-фреймы созданы.', 1)
        updated = updated.replace('- где находится созданный или обновлённый фрейм;', '- где находятся созданные или обновлённые гайд, паспорт и самостоятельный файл SDD Markdown (или полный текст при отсутствии записи);\n- результат проверки ID, трассируемости и критериев приёмки SDD;', 1)
    (STAGE / 'SKILL.md').write_text(updated, encoding='utf-8')
    (STAGE / 'references/SDD-SPECIFICATION.md').write_text(reference, encoding='utf-8')
    metadata = (SOURCE / 'agents/openai.yaml').read_text(encoding='utf-8')
    metadata = metadata.replace('Гайдлайны компонентов Okko в Figma', 'Документация компонентов Okko: гайд, паспорт, SDD')
    metadata = metadata.replace('создать гайдлайн для компонента Okko в Figma.', 'создать визуальный гайд, паспорт и SDD Markdown для компонента Okko.')
    (STAGE / 'agents/openai.yaml').write_text(metadata, encoding='utf-8')
    changes = ('SKILL.md', 'agents/openai.yaml', 'references/SDD-SPECIFICATION.md')
    patch = []
    for rel in changes:
        src = SOURCE / rel
        old = src.read_text(encoding='utf-8').splitlines(keepends=True) if src.exists() else []
        new = (STAGE / rel).read_text(encoding='utf-8').splitlines(keepends=True)
        path = '.agents/skills/design-doc-writer/' + rel
        patch.extend(difflib.unified_diff(old, new, 'a/' + path if src.exists() else '/dev/null', 'b/' + path))
    (DIST / 'design-doc-writer-sdd.patch').write_text(''.join(patch), encoding='utf-8')
    for name in ('design-doc-writer', 'okko-doc-writer'):
        # Maintain compatibility for users importing the old standalone archive.
        with zipfile.ZipFile(DIST / f'{name}.zip', 'w', zipfile.ZIP_DEFLATED) as bundle:
            for path in sorted(STAGE.rglob('*')):
                if not path.is_file():
                    continue
                rel = path.relative_to(STAGE).as_posix()
                arc = f'{name}/{rel}'
                if name != 'design-doc-writer' and rel in ('SKILL.md', 'agents/openai.yaml'):
                    body = path.read_text(encoding='utf-8').replace('name: design-doc-writer\n', 'name: okko-doc-writer\n').replace('$design-doc-writer', '$okko-doc-writer')
                    bundle.writestr(arc, body)
                else:
                    bundle.write(path, arc)
    print('Prepared design-doc-writer.zip, okko-doc-writer.zip, design-doc-writer-sdd.patch (not installed)')


if __name__ == '__main__':
    build()
