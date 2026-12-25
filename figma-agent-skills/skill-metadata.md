# Имена и описания скилов для Figma

## Сборка UI Type Rail

**Skill name:** `okko-ui-type-builder`

**Description:** Собирает Rail Okko по концепту любой детализации для iOS, Android Mobile, всех Web-брейкпойнтов и TV из связанных библиотечных компонентов. Проверяет слоты, скрытые элементы, размеры, токены и покрытие платформ.

**Instructions:** `ui-type-builder.md` — самостоятельный файл со всеми правилами; локальные references Codex не нужны.

## Сетки UI Type Rail

**Skill name:** `okko-rail-layout-guides`

**Description:** Создаёт и проверяет нативные сетки Rail для Web и Android по существующим токенам и добавляет подписи Web breakpoint. Сохраняет существующие iOS guides.

**Instructions:** `rail-layout-guides.md`.

Для обновления этих двух файлов из исходных правил запускайте `python scripts/export-ui-type-figma-skills.py`. Экспорт также создаёт `dist/ui-type-figma-agent.zip`. При переносе в Figma Agent укажите имя/описание выше и загрузите соответствующую инструкцию доступным в интерфейсе способом. Экспорт файлов не устанавливает навыки в Figma автоматически.

## Навигация по библиотекам

**Skill name:** `okko-library-navigator`

**Description:** Находит Figma-библиотеки Okko, страницы, компоненты, fileKey и nodeId и проверяет источник в живом файле. Использовать для навигации и поиска нод; не использовать для выбора UI-компонента по продуктовому сценарию.

**Instructions:** `library-navigator.md`

## Библиотекарь дизайн-системы

**Skill name:** `okko-ds-librarian`

**Description:** Помогает выбрать существующий компонент, токен или правило дизайн-системы Okko и проверяет lifecycle. Использовать для вопросов «что применить» и «есть ли решение в ДС»; не использовать для аудита целого экрана или создания макета.

**Instructions:** `ds-librarian.md`

## Аудит макета

**Skill name:** `okko-ds-auditor`

**Description:** Проверяет Figma-макет на соответствие компонентам, токенам и платформенным правилам Okko и предлагает конкретные исправления. Использовать для ревью готового экрана; не изменять макет без отдельного запроса.

**Instructions:** `ds-auditor.md`

## UX/UI-ревью компонента ДС

**Skill name:** `okko-ux-reviewer`

**Description:** Анализирует компонент дизайн-системы, его сценарии применения, варианты, состояния, документацию, UX/UI и релевантные практики из интернета. Использовать для критической обратной связи; не использовать для аудита всего экрана и не менять компонент без запроса.

**Instructions:** `ux-reviewer.md`

## Компоновка экранов

**Skill name:** `okko-layout-helper`

**Description:** Собирает и адаптирует экраны из готовых компонентов Okko с учётом платформы, состояний и навигации. Использовать для компоновки экранов и флоу; изменять Figma только по явному запросу.

**Instructions:** `layout-helper.md`

## Overview вариантов компонента

**Skill name:** `okko-component-overview`

**Description:** Создаёт тестовый Overview всех существующих вариантов component set из связанных инстансов и проверяет покрытие. Использовать для variant matrix и regression board; не использовать вместо пользовательского гайда.

**Instructions:** `component-overview.md`

## Документация компонента

**Skill name:** `okko-component-doc-writer`

**Description:** Создаёт комплект документации компонента Okko: визуальный гайд в Figma, технический паспорт и обязательную самостоятельную SDD-спецификацию Markdown с бизнес- и системными требованиями, ID, трассируемостью и сценариями QA. Итог требует дизайнерского и технического ревью.

**Instructions:** `component-doc-writer.md`

## Оптимизация библиотеки

**Skill name:** `okko-library-optimizer`

**Description:** Проверяет структуру Figma-библиотеки Okko: порядок страниц и Assets, naming, lifecycle, descriptions и Sections. Использовать для аудита и согласованной оптимизации библиотеки; не менять внутреннее устройство компонентов без отдельного решения.

**Instructions:** `library-optimizer.md`


## Миграция цветов Web

**Skill name:** `okko-web-color-migration`

**Description:** Переводит мастера Web-библиотеки Okko с устаревших цветов на существующие color и проверяет все оставшиеся Deprecated. Сохраняет light, Kids, инстансы и цвета без токенов; согласовывает неоднозначные замены.

**Instructions:** `web-color-migration.md`
