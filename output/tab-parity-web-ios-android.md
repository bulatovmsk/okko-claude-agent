# Паритет свойств Tab / TabGroup: Web vs iOS vs Android (2026-11-20)

Проверено в рамках этапа 2 (страница 05 · Tab Group, Lib-Web ветка xcihvtffzG6td4aMUgfOEK).
Источники: plugin API (Web), design-system/components/tabgroup.md + tabgroup-item.md (iOS, снятие 2026-08-21), references/android-mobile-components.json (Android).

> **ОБНОВЛЕНИЕ (применено 2026-11-20):** ось `Shape` (Rectangle/Square) переименована в `Content` (Text+Icon/Number) на сетах 🟢 Tab `22485:322415` (126 вар.) и 🟢 TabGroup `27582:112036` (27 вар.) — по решению пользователя «приведём к iOS и Android». После следующей публикации библиотеки стоит выборочно проверить инстансы в потребительских файлах (переименование свойства меняет его ключ в REST/публикации).

## Tab (элемент)

| Ось | Web `22485:322415` (126) | iOS `24233:1463` (60) | Android `21808:840` (60) |
|---|---|---|---|
| Устройство | Breakpoint: 320+/600+/1720+ | Device: iPhone/iPad | Device: Phone/Tablet |
| State | Rest, Active, Hover, Active Hover, Pressed, Disabled, Active Pressed | без Hover | без Hover |
| Size | Small/Default/Large | Small/Default/Large | Small/Default/Large |
| Контент | Shape: Rectangle/Square (перегружена: кодирует тип контента) | Content: Text+Icon/Number | Content: Text & Icon/Season Number |
| Иконка | Icon (bool) + Swap icon | Icon (bool) + Swap Icon | Show Icon (bool) + Swap icon |
| Label | Label (bool) | Label (bool) | Show Label (bool) |
| Background | **отсутствует** | bool | bool |
| Текст как API | **есть** (String Text / String Number) | нет (запрещено карточкой) | нет |
| Theme | Main (единств.) | нет | Main (единств.) |

## TabGroup (сборка)

| Ось | Web `27582:112036` (27) | iOS `24233:1389` (18) | Android `15426:1007` (18) |
|---|---|---|---|
| Устройство | Breakpoint: 320+/600+/1720+ | Device: iPhone/iPad | Device: Phone/Tablet |
| Ширина | Tab width: Scrollable/Stretch | Tab width: Scrollable/Stretch | Layout: Scrollable/Stretch |
| Форма/контент | Shape: Rectangle/Square | Shape: Rectangle/Square | Content: Text & Icon/Season Number |
| Size | Small/Default/Large | Small/Default/Large | Small/Default/Large |
| web-специфика | Arrows (Hover) (bool) | — | Top Padding (bool, только Android) |

## Выводы

1. Web-набор клонирован из Android (node-ключи Icon#32006:0, ↳ Swap icon#32006:61 идентичны) — структура наследована корректно.
2. Ожидаемые отличия web: Hover/Active Hover, Arrows (Hover), Breakpoint вместо Device.
3. Расхождения паритета:
   - у Web-Tab нет bool-оси Background (есть у iOS/Android);
   - Web публикует тексты (String Text/Number) как API верхнего уровня, iOS этого не делает;
   - ось типа контента названа Shape (перегруженное имя) вместо Content; имена оси на платформах расходятся: Shape/Content/Content;
   - Theme=Main — единственное значение, избыточная ось (как у Android Tab).
4. Дубли на странице: Seasons `6151:36169` vs ⛔️itemSeasons `6151:36115` — кандидат в deprecated, требует решения.
5. 27 вариантов Web-TabGroup при 36 теоретических — матрица неполная (как и мобильные 18 при 36, отсутствует Stretch+Square).

## Применённые правки этапа 2 (страница 05)
- Tab → 🟢 Tab (22485:322415)
- TabGroup → 🟢 TabGroup (27582:112036)
- Вне сайта: Rail - DoubleTab (бывш. TabNavigationGroup) перенесён пользователем на 22 · Rail; 🟢 TabNavigation маркер добавлен пользователем.
