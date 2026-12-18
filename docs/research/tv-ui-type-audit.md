# TV UI Type — аудит Lib-TV (этап 1)

Дата: 18 декабря 2026. Статус: аудит дизайн-библиотеки завершён, ожидает проверки владельцем ДС. Это снимок текущего состояния, а не требования к будущему компоненту и не инструкция для автоматической миграции.

## Цель, исходники и границы

Инвентаризация TV UI Type и их запчастей перед проектированием базовой карточки, адаптацией $build-ui-type и пересборкой общего каталога. Платформы в проекте: Smart TV и Android TV; одна расчётная геометрия 1920×1080.
- [Lib-TV](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV) — источник текущих мастеров.
- [Structure](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=43775-8) — навигационная структура в файле (не доказательство актуальности в проде).
- [Общий каталог UI Type](https://www.figma.com/design/TGfdPRzrhCA6CbiHsRjBSD) — целевой файл последующего этапа.
- [Grid & Safezones & Spacing](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12902-105094), [Component Tokens](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=42772-12385), [Tokens TV](https://www.figma.com/design/Zn2JrOHhSURjCuUEp6JcI8).
- Сопутствующий [машиночитаемый снимок](tv-ui-type-audit.json) содержит исходные ID, размеры, иерархию, варианты, часть привязок, скрытые элементы, свойства и состав кандидатов. Деревья ограничены глубиной; повторяющиеся узлы сгруппированы. Значения округлены там, где считаны округлённо; для точной сборки перепроверять живой мастер.

Метод: read-only запросы Figma Plugin API, инвентаризация страниц, мастеров и DevKit, чтение геометрии, вложенных экземпляров, части переменных и свойств; выборочная визуальная сверка Main, SquareSmall2Story, Person, Review. Файл Figma, скилл и токены не изменялись. Продакшен-код, фактическая частота использования и интерактивная навигация пультом не проверялись.

## 1. Реестр

В Structure — **20 позиций** (15 рейлов, 3 топа, 2 грида). На специализированных страницах — **28 мастер-семейств UI Type**, 29 верхнеуровневых вариантов: 20 в Structure, 4 вне Structure без явной WIP-метки, 4 WIP. Варианты запчастей в этот счёт не входят. Rail - Base — не самостоятельный UI Type. Старый Grid и WIP Grid / Main — два разных мастера, не два разных подтверждённых продуктовых типа. Наличие в файле не доказывает наличие в коде.

Источник: [UI type Rail](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12110-88723), [UI Type Top](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=38028-22631), [UI Type Reviews](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=20870-30267), [UI Type Grid 🛠️](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=40010-600).

Размеры в px, первая пара — габарит мастера рейла/грида, вторая — карточка или видимая ячейка по умолчанию, далее — особенности. N — расчётная плотность в контейнере, не количество эмпирических карточек в длинной карусели.

### 1.1. Рейлы — основной Structure

| UI Type / Figma | Мастер, Ш×В | Карточка / обложка, Ш×В | Механика |
|---|---:|---:|---|
| [Main](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-145156) | 1712×290 | 416×234 | 16:9, N=4, R20; сложный Cover: labels, availability, progress, cold start |
| [Medium](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=32726-32303) | 1712×371 | 560×315 | 16:9, N=3, R20; подпись 560×94 опциональна |
| [Large](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-145451) | 1712×533 | 848×477 | 16:9, N=2, R28 |
| [Continue](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-145191) | 1712×290 | 416×234 | N=4; progress, доступность и опциональная подпись высотой 34 |
| [Circle](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-146350) | 1712×375 | ≈230.86×319; обложка ≈230.86² | N=7; круг, подпись, состояния Rest/Focus, Selected, Skeleton |
| [Circle2](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=18123-24424) | 1712×724 | ≈231×319 | N=7, два ряда, 16 между рядами; Rail - Base имеет высоту 710 (расхождение 14) |
| [Square](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12403-112723) | 1712×472 / 386 | 416² / ≈330² | row=4 и row=5; R20, подпись при включении |
| [SquareSmall2Story](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12406-109010) | 1712×616 | 272² | N=6, два ряда, wrapper 272×560, R20 |
| [SquareSmall1Story](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=16473-136057) | 1712×328 | 272² | N=6, один ряд; опциональная подпись 74 + gap16, отдельный мастер |
| [Vertical](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-145339) | 1712×680 | 416×624 | 2:3, N=4, R20 |
| [Games](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=16339-137467) | 1712×692 | 848×636 | N=2, 4:3; Text + button 848×192 внутри (y=444), составной контент; радиусы root/cover различаются |
| [Marketing](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=23892-23555) | 1712×616 | 560² | N=3; Cover R28, root R32, optional caption 96; вложенный Rail - Base шириной 4592 |
| [Person](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=24142-18690) | 1720×280 | 416×104; аватар 104² | N=4, два ряда 416×224, gap16, аватар+текст gap24, специальная конечная кнопка |
| [Ticket](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=32846-20854) | 1712×680 | 416×624 | N=4, составной Cover, titleCover=true/false |
| [Widget](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=33549-21334) | 1712×646 | 560×646 / 560×315 | N=3; Small/Medium в DevKit, Kino/Sport, прогресс и метаданные; header скрыт в данном мастере |

### 1.2. Другие рейлы

| UI Type / Figma | Мастер | Ячейка | Статус и особенности |
|---|---:|---:|---|
| [TabNavigation](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=33905-32252) | 1712×92 | 189×92 | Вне Structure; selector, без heading. Проверить принадлежность к UI Type, а не Navigation |
| [Announces](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=37060-29858) | 1712×326 | 416×270 | Вне Structure; фон 414×250 + постер 180×270, 3 варианта Loading/Focus, особая рамка |
| [Catch up (in progress..)](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=44899-21760) | 1712×366 | 416×310 | WIP; производный Continue, композиция с подписью |

### 1.3. Топы и отзывы

| UI Type / Figma | Мастер | Ячейка | Особенности |
|---|---:|---:|---|
| [Top Titles](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=14097-103192) | 1783×474 | 415×414; cover 272×414 | В Structure; цифры 1–10, отдельные Focus/Rest, старые запчасти фокуса; heading 44 |
| [Top Collections](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=14098-104824) | 1784×666 | 560×666 | В Structure; составная обложка, focus меняет ширину группы 486→512 и показывает кнопку с deprecated-меткой |
| [Mixed Top](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=14102-105494) | 1784×628 | 849×628 | В Structure; отдельный Title 416×279, орнаменты, изменения композиции в фокусе |
| [Top Titles NY Edition](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=22554-64786) | 1783×474 | 415×414 | Вне Structure; сезонные цифры 1–10, отдельный набор |
| [Review](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=20870-30490) | 3005×532 | 847×476 | Вне Structure; без Cover, R28, 8 вариантов: отзыв/рецензия × focus × heading; старый заголовок/фокус, скрытый TabGroup |

### 1.4. Гриды

| UI Type / Figma | Мастер | Ячейка | Геометрия |
|---|---:|---:|---|
| [Grid (Main)](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-144840) | 1728×1450 | 416×234 | В Structure; 4 колонки, 5 рядов, gutter20, row/heading gap48; скрытый deprecated выбор сезона |
| [Grid - Ticket](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=32896-23088) | 1728×3400 | 416×624 | В Structure; 4 колонки, 20 карточек, горизонтальный gap20 |
| [Grid / Main](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=40018-15592) | 1712×1136 | 416×234 | WIP; 4×4 видимых +4 скрытых, hgap16/vgap48; отдельная карточка |
| [Grid / Vertical](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=41166-15625) | 1712×1320 | 416×624 | WIP; 4×2 видимых +4 скрытых, hgap16/vgap16 |
| [Grid / Square](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=41166-15926) | 1712×1714 | 416×542 | WIP; cover416² + gap16 + title110; 4×3 видимых +4 скрытых, hgap16/vgap16 |

### 1.5. Продуктовые кандидаты вне специализированных страниц

В [Контент🦍](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=8253-43479) найдены исторические разделы (в том числе прямо помеченные «Не используем» / «Старый рейл»), альтернативные старые композиции и отдельные продуктовые компоненты. Обзор состава проведён, но не все 288 мастер-семейств этой страницы подробно разобраны: они не подтверждены как современные UI Type. Не включать автоматически в число 28 и не переносить без решения владельца.

| Кандидат | Источник | Наблюдение |
|---|---|---|
| Контентный баннер | [9041:58437](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=9041-58437) | 1712×760, 10 вариантов: Content, Sport, Kids × Trailer False/True (6 без красной метки); 4 варианта Movie/Movie New/Series с 🔴; градиент, медиа-фон, info+button, rich label. Отдельный кандидат Banner для общего каталога |
| Рейл ТВ-каналы | [8976:53724](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=8976-53724) | 3 состояния скролла; 1712/1720×276, ячейки высотой 192, старый заголовок |
| Грид ТВ-каналы | [8976:55545](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=8976-55545) | 4 варианта бокового меню/скролла, ширины 1648/1712/1732/1824; требуется отдельная проверка актуальности |
| Двойной рейл | [11424:81725](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=11424-81725) | 2144×558, два ряда 235, старая композиция |
| Рейл в «Новый рейл» / грид в «Новый грид» | [10344:64267](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=10344-64267), [10349:82431](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=10349-82431) | Старые заголовки/рамки и альтернативные геометрии, не отдельные доказанные актуальные типы |
| Промоблоки | [Баннер](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=8669-50738), [Баннер WIP](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=7872-40018), [Action Banner](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=21947-8611), [Pop-up banner](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=23321-1193) | Отдельные продуктовые/overlay компоненты; принадлежность к каталогу UI Type не подтверждена |

В отдельной явно названной UI Type Featured странице/Structure нет подтверждённого Featured-семейства TV. Не считать, что его нет в продукте: сверить терминологию и фактические фичарды (в т.ч. большой фокус/контентный баннер) с продуктовой командой.

## 2. Единая жёсткая сетка TV (подтверждено владельцем ДС)

[Гайд «Сетка»](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=10189-62314) и [живой фрейм TV](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=31434-173) совпадают по параметрам. Сетка едина для экранов TV; в подавляющем большинстве случаев карточки UI Type располагаются внутри этого контейнера. Одна фиксированная расчётная ширина, не набор мобильных или web breakpoints.

| Параметр | Значение |
|---|---:|
| Экран | 1920×1080 |
| Отступ слева | 148 |
| Отступ справа | 60 |
| Контейнер | 1712 |
| Колонки | 12 × 128 |
| Межколонник | 16 |
| Обычный gap карточек | 16 |

Формула ширины карточки, занимающей целое число колонок k: **W = 128k + 16(k−1)**. Формула равномерного ряда из N карточек в контейнере: **W = (1712−16(N−1))/N**. При N=5 или 7 деление даёт дробные размеры; не округлять каждый экземпляр независимо и не менять сетку ради получения целого числа. Square row=5 и Circle — наблюдаемые исключения из целого span, но не из контейнера.

| N | Span | Ширина | Примеры |
|---:|---:|---:|---|
| 1 | 12 | 1712 | Контентный баннер / полноширинные композиции |
| 2 | 6 | 848 | Large, Games |
| 3 | 4 | 560 | Medium, Marketing, Widget |
| 4 | 3 | 416 | Main, Continue, Vertical, Ticket, Square row=4 |
| 5 | дробный | 329.6 | Square row=5 (≈330) |
| 6 | 2 | 272 | SquareSmall |
| 7 | дробный | ≈230.857 | Circle/Circle2 (≈231) |

Привязки живой сетки: offset — VariableID:9bb918d0fd23d746518635627830667138232bb9/3610:845, gutter — VariableID:56d2fbf5affc58816d243d7f22f0f45f8a3f8be6/3610:828. У стандартного Rail Heading 40 px, gap до карусели 16 px. Модульная шкала в старом гайде: 8 px, допускаются подшаги 6/4/2. Не путать safezone и контентную сетку: отдельные исторические иллюстрации safezone и красные направляющие TV не совпадают по полям; красные линии актуального фрейма дают 48/27. Для UI Type использовать именно подтверждённую 12-колоночную сетку, а не безопасную зону. Ширины 1720, 1728, 1783/1784, 3005 и локальный overflow 4592 — фактические размеры существующих мастеров, не новая норма.

## 3. Фокус (контракт подтверждён владельцем ДС)

Единственный существующий токен толщины рамки карточки — **rail/focus/width** (VariableID:43506:24369; оба считанных режима = 4 px). Источник: [_Rail / : focus](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-199764). Stroke всегда **INSIDE**. Физический видимый зазор между внешним краем карточки и внутренним краем рамки равен толщине рамки t. Поэтому граница фрейма фокуса отстоит от карточки на 2t с каждой стороны. Размер фрейма фокуса:
- Wfocus = Wcard + 4t; Hfocus = Hcard + 4t;
- x = −2t, y = −2t относительно фокусируемого фрейма;
- при t=4: W/H +16 px, x/y −8 px. Видимый зазор 4 px, stroke 4 px.
- рамка позиционируется вне Auto Layout карточки (absolute), не меняет её размеры, gap и ширину контейнера. Проверять, что родитель не клипует рамку. Фокус на обложке, а не на всей карточке с подписью — наблюдаемая практика Circle/Continue и других; для специальных композиций отдельно согласовать фокусируемую область.

Пример в живом Main 416×234 → 432×250, x/y −8, focus R28 при Cover R20. Large 848×477 → 864×493, focus R36 при Cover R28; Circle ≈230.857² → ≈246.857² и круглый вариант в Focus. При сохранении концентрической геометрии скругления прямоугольной обложки наблюдается +2t к радиусу; не обобщать на нестандартные формы без проверки. У Continue зафиксировано 432×251 при карточке 416×234, то есть лишний 1 px; правило выше определяет ожидаемое 432×250, не менять в этом этапе.

В мастер-наборе два варианта color=brand, color=active (второй белый 56%); цвета привязаны к существующим переменным. Не путать с [Base - Focus Frame](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=13109-105617): для controls толщина 3, другая привязка; [Component Tokens](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=42772-12385) отдельно документирует control.focus.*.width=3. У Top/Reviews/Announces и конечных кнопок существуют отдельные реализации, которые нужно сопоставить с подтверждённым контрактом, а не считать автоматически корректными.

## 4. Переиспользование существующих запчастей и анатомия

| Запчасть | Figma | Текущее состояние |
|---|---|---|
| Rail - Base | [12164:143996](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12164-143996) | Focus True/False, heading boolean, Magic Mouse left/right; 1712, gap16, Carousel gap16 |
| _Rail / Layout Ui Type | [32713:18893](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=32713-18893) | Layout=1x1/1x2, vertical gap16, Insert Card — INSTANCE_SWAP (не настоящий SLOT), placeholder 152 |
| _Rail / headingRail | [12160:144586](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-144586) | 40 px, заголовок/logo/arrow |
| 🚧 Rail Heading | [45173:20494](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=45173-20494) | WIP, Base1712×40 / Rich1712×132, настоящий SLOT изображения, description/logo/mini slot |
| _Rail / : focus | [12160:199764](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-199764) | brand/active, Inside 4, существующие variables |
| _Rail / skeletonLoading | [12160:144535](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-144535) | отдельная запчасть покрывает Cover; также есть Base - Skeleton 34606:208151 |
| _Rail / coldStart | [12160:144483](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-144483) | три комбинации liked/hover |
| _Rail / buttonRail | [12160:144539](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-144539) | кнопки «Показать всё» / «В начало», rest/focus; W158, outline W170, особый отступ 6; Circle/Person отдельно |
| _Rail / carouselButton | [12273:124954](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12273-124954) | left/right Magic Mouse |
| _Rail / Sponsor | [12160:144559](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-144559) | логотип + label; 312×44 |
| _Rail / Slot, _Rail / Slot mini | [32445:21058](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=32445-21058), [36031:41648](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=36031-41648) | заглушки component/instance swap |

Типичная текущая архитектура: Rail → Rail - Base → Heading + Carousel → Layout Ui Type 1x1/1x2 → собственный Card мастера DevKit → Cover и absolute Focus, опциональный Caption. Main Cover (12160:144281) имеет публичные свойства ProgressOverlay, price, time, editor, matchScore, live, labelGroup, availability, coldStart, skeletonLoading, betting, Cstm Cover, RichLabel. Main Card (12160:144571) — boolean focus. Другие Cover часто повторяют skeleton/labels/изображение. Общий шаблон карточки для TV в новом каталоге пока не создан; семь boolean из Web/Mobile не следует автоматически считать полный контракт TV. Нужно описать общие области и TV-специфичные свойства после согласования требований.

Семейства карточек (ID мастеров для следующего этапа): Main 12160:144571, Continue 12160:144568, Vertical 12160:145320, Large 12160:145432, Medium 26592:17917, Games 16337:135384, Marketing 23892:13947, Square 12403:111994, SquareSmall2Story 13119:131940, SquareSmall1Story 16473:135472, Circle 28305:17683 (Technical 16976:131431), Person 24142:18629, Ticket 32849:21474, Widget Small 33548:21430 / Medium 33548:21428, Announces 37060:29866, Top Titles 14097:103214, Top Collections 14098:104809, Mixed Top 14102:105358, Review 20870:30377, Grid Main WIP 40010:17292, Grid Vertical WIP 40018:15880, Grid Square WIP 40018:17437.

### Обязательные компонентные токены Rail Card и Focus — уточнение владельца ДС

Повторно прочитаны **живые** переменные коллекции Component TV в Lib-TV, режимы Main/Meta. Это приоритетный источник над статической таблицей Component Tokens. Радиусы карточки и фокуса — два отдельных семейства, одинаковую ступень выбираем для пары; не заменяем привязку числом. Токены рамки обязательны.

| Ступень | `rail/card/radius/*` Main / Meta | `rail/focus/radius/*` Main / Meta |
|---|---:|---:|
| 500 | 20 / 24 | 28 / 32 |
| 600 | 20 / 28 | 28 / 36 |
| 700 | 20 / 40 | 28 / 48 |
| 800 | 28 / 52 | 36 / 60 |
| 900 | 20 / 64 | 28 / 72 |

Все десять пар значений подтверждают `Rfocus = Rcard + 8` (2 × толщина 4). В Main некоторые ступени имеют одинаковые значения, но идентичность токенов различна: не выбирать токен лишь по получившемуся числу. В [_Main / Main Card](https://www.figma.com/design/Q3DVcDJnhMCtpdQAUoDPrp/Lib-TV?node-id=12160-144571) четыре угла Cover привязаны к `rail/card/radius/600`; четыре угла Focus — к `rail/focus/radius/600`, stroke — к `rail/focus/width` (4 в обоих режимах). Цвета существующих вариантов brand и active: `color/border/focus` и `color/border/active` соответственно (Color, библиотечные).

**Расхождение:** ранее считанный визуальный справочник Component Tokens показывал для rail.card.radius.500–900 Main 20/28/32/36/40 и Meta 28/40/48/52/56. Это не значения живой коллекции Component TV на дату аудита. Не использовать эти устаревшие числа для построения или выбирать произвольно между таблицей и переменной; сверить документацию и токены на следующем этапе.

Существуют отличающиеся root/cover радиусы (Games, Marketing, Widget), круглые 9999 у Circle/Person. Их нельзя автоматически нормализовать.

### Межкарточный gap — отдельное требование к этапу 2

В Rail - Base, Carousel (12160:144741), двухрядном Layout=1x2 (32713:18896), TV layout grid и Grid / Main WIP горизонтальный gap сейчас 16 px с привязкой к существующей библиотечной переменной `spacing/200` (Semantic TV, VariableID:56d2fbf5affc58816d243d7f22f0f45f8a3f8be6/3610:828). В локальном Component TV (46 переменных) и проверенном инвентаре Tokens TV (43 переменные) отдельного rail-specific gap по имени не обнаружено. Вертикальный gap грида может отличаться (Main WIP = 48).

Владелец ДС просит завести отдельную семантическую компонентную переменную для горизонтального gap между карточками рейла. Предварительное имя `rail/gap-horizontal`, по аналогии с существующим W&M-семейством; целевое значение 16 px, связанное с утверждённой сеткой. Окончательное имя, место хранения, способ согласования с сеткой и публикация — решение этапа 2. Не подменять ею автоматически gap heading/row/caption: это другие роли отступов. До появления утверждённой переменной сохранять существующую привязку `spacing/200`. Новые переменные, токены, коллекции и алиасы агент не создаёт, в том числе временные.

## 5. Выводы и вопросы до проектирования

1. **Фундамент подтверждён:** единственная TV-сетка 1920×1080/1712, gutter16; существующий rail/focus/width с Inside и расчётом +4t на ось. Это исходные правила, не предложения.
2. Обычные карточки с изображением и опциональной подписью могут стать общим фундаментом Rail и Grid. У Main/Continue/Vertical/Grid заметны повторяющиеся Cover/Focus/Label/Skeleton. Не превращать специализированные карточки Games, Widget, Ticket, Announces, Person, Top, Review в одинаковые постеры; для них требуется контракт расширения, а не насильственная унификация.
3. SquareSmall1Story/2Story и Circle/Circle2 содержат дубли карточек/композиции. Проверить возможность общего мастера и одного/двух рядов по аналогии с принятой схемой каталога Web/Mobile. На этом этапе ничего не объединять.
4. Несовпадения: старый Grid — gutter20 и width1728 против 16/1712 в WIP; Grid Main WIP имеет вертикальный gap48 против 16 у Vertical/Square; Person width1720, Circle2 root +14, Marketing inner4592, Top/Review нестандартный overflow. Задача следующего этапа — отделить сознательное оформление/скролл от наследия.
5. Фокус стандартного Rail реализован общей запчастью, но Top/Reviews/Announces, отдельные конечные кнопки и контролы используют другие реализации. Проверить размер, stroke, радиус, область фокуса и реакцию композиции, не заменять вслепую.
6. Согласовать актуальность 4 типов вне Structure (TabNavigation, Announces, NY Edition, Review), WIP и старого Grid; подтвердить включение контентного баннера, TV-channel Rail/Grid и существование отдельного Featured на TV. Уточнить, что относится к продуктовому шаблону, а что к отдельному базовому компоненту.
7. Перед переносом сверить и устранить расхождение статической таблицы Component Tokens с живыми Main/Meta токенами; согласовать отдельную компонентную переменную rail gap и актуальность Heading (существующий vs WIP). Обновление дизайна, скилла и Figma Guidelines — последующие этапы с отдельным согласованием.

## Приёмка этапа 1

- [x] Все 4 специализированные страницы UI Type инвентаризированы, 28 мастер-семейств и 29 верхнеуровневых вариантов сверены с 20 позициями Structure.
- [x] Состав DevKit, размеры, пропорции, сетка, focus, подписи, состояния, переиспользуемые запчасти и заметные исключения зафиксированы.
- [x] Кандидаты за пределами Structure отделены от основного реестра; отдельно считаны баннер/TV-каналы и ряд исторических композиций.
- [x] Уточнения владельца ДС о жёсткой сетке и фокусе включены.
- [x] Снимок источников и ссылки на мастера сохранены; дизайн, скилл и токены не изменены.
- [x] Владелец ДС поручил завершить этап 1 и сохранить результаты в Git.
- [ ] Классификация спорных WIP/продуктовых кандидатов и ТЗ на этап 2 остаются на следующую неделю; реализация не начата.
