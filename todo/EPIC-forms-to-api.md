# EPIC-forms-to-api

Статус: в работе
Цель: G1

## Цель

К 30.11.2026 все 45 боевых форм-калькуляторов на https://insain.ru считают через `insaincalc.calcApi`. Переключение пачками по 5–10 форм, копии принимаются выборочно. Форма 10 `_ExternalTest` и не-калькуляторы 71/72/77 в G1 не входят.

Решение человека 22.11.2026: боевое переключение форм ezFC на `insaincalc.calcApi` отложено, пока все 45 форм эпика не получат калькулятор в `calc_service` и принятую копию. `todo/forms-batch-switch.md` не запускать и не расширять, `forms-batch-2` не заводить. Сверка 26.11.2026: все slug эпика зарегистрированы в API; на API в бою только форма 79 `puzzle` (1 из 45). Копии приняты у 34 форм: 25 на срез 22.11 (пакет 1 из 14, плюс 12, 45, 35, хвост 19, 83, 29 и пачка 4: 30, 70, 38, 40, 80) и восемь лидов 23–27.11 (34, 64, 50, 56, 74, 75, 54, 36). Лид 36 закрыт 27.11.2026: копия 120 / 2586916, оклейка фона на странице 19 600 руб. / 3 дня (`form-tablets` (закрыто 2026-11-27, `docs/history/log.md`)). Форма 48 закрыта 29.11.2026: копия 121 / черновик 2586917, карманы, рамка, подвес и EVA меняют цену (`form-stands` (закрыто 2026-11-29, `docs/history/log.md`)). Форма 51 закрыта 29.11.2026: копия 122 / черновик 2586919, дефолт с фрезой считает `tablets` (`form-hashtags` (закрыто 2026-11-29, `docs/history/log.md`)). Форма 31 закрыта 29.11.2026: копия 123 / черновик 2586920, дефолт 14 400 руб., сложность 1.3 — 17 251 ₽ (`form-poly-badge` (закрыто 2026-11-29, `docs/history/log.md`)). Форма 60 закрыта 04.12.2026: копия 124 / черновик 2586929, дефолт 19 100 руб.; «Металлическая заготовка» портирована в `badge`, на копии заработает после выкатки API (`form-poly-pin` (закрыто 2026-12-04, `docs/history/log.md`)). Форма 61 закрыта 05.12.2026: копия 125 / черновик 2586930, дефолт 8 000 руб., три товара, одна копия (`form-pins` (закрыто 2026-12-05, `docs/history/log.md`)). Форма 84 закрыта 05.12.2026: копия 126 / черновик 2586931, дефолт 9 700 руб. (`form-badge-lamination` (закрыто 2026-12-05, `docs/history/log.md`)). Форма 52 закрыта 05.12.2026: копия 127 / черновик 2586932, дефолт 61 700 руб. (`form-calendar-flip` (закрыто 2026-12-05, `docs/history/log.md`)). Без принятой копии 4 формы: 76 `todo/form-tabs-9may.md`, 68 `todo/form-shields.md`; `calendar` 66 `todo/form-calendar-table.md`; `magnet_laminated` 57 `todo/form-magnet-poly.md`. Форма 68 вызывает `calcTablets` и идёт через slug `tablets`, не `shild`. Реестр `docs/site/forms.md` снят 25.10.2026 и ещё показывает старый JS — его обновит боевое переключение, не копии.

## Задачи в файлах

Открытые:

- `todo/forms-batch-switch.md` — боевой пакет, 14 принятых копий пакета 1; отложен решением 22.11.2026, не запускать и не расширять, пока нет копии у каждой из 45 форм
- `todo/presswall-banner-mode.md` — баннер и чехол `presswall` в режиме формы; правит калькулятор, форму 46 не переключает. Черновик с 15.11.2026, работы не было
- `form-hashtags` (закрыто 2026-11-29, `docs/history/log.md`) — форма 51, копия 122 / черновик 2586919
- `todo/form-tabs-9may.md` — форма 76, черновик, ожидание `form-hashtags` снято
- `todo/form-shields.md` — форма 68 через slug `tablets`, ждёт `form-tabs-9may`
- `form-poly-badge` (закрыто 2026-11-29, `docs/history/log.md`) — форма 31, копия 123 / черновик 2586920, slug `badge`. Первая в цепочке полимерный бейдж → полимерный значок → значки 61 → ламинация
- `form-poly-pin` (закрыто 2026-12-04, `docs/history/log.md`) — форма 60, ждёт `form-poly-badge`
- `form-pins` (закрыто 2026-12-05, `docs/history/log.md`) — форма 61, копия 125 / черновик 2586930, три товара, одна копия
- `form-badge-lamination` (закрыто 2026-12-05, `docs/history/log.md`) — форма 84, копия 126 / черновик 2586931, дефолт 9 700 руб.
- `form-calendar-flip` (закрыто 2026-12-05, `docs/history/log.md`) — форма 52, копия 127 / черновик 2586932, дефолт 61 700 руб.
- `todo/form-calendar-table.md` — форма 66, черновик (ожидание `form-calendar-flip` снято)
- `todo/form-magnet-poly.md` — черновик, форма 57, slug `magnet_laminated`

Закрытые (файла в `todo/` нет, запись в `docs/history/log.md`):

- `form-stands` (закрыто 2026-11-29, `docs/history/log.md`) — копия 121 / 2586917, форма 48, slug `tablets`; карманы, рамка, подвес и EVA. Боевая 48 на старом JS
- `form-tablets` (закрыто 2026-11-27, `docs/history/log.md`) — копия 120 / 2586916, форма 36, slug `tablets`; оклейка фона, аппликация, экосольвент и латекс. Боевая 36 на старом JS
- `form-magnet-laminated` (закрыто 2026-11-26) — копия 119 / 2586915, форма 54, slug `magnet_laminated`; нумерация, штрихкод и переменные данные. Форма 57 позже
- `form-magnet-acrylic` (закрыто 2026-11-24) — копия 118 / 2586914, форма 75, slug `magnet_acrylic`
- `form-badge` (закрыто 2026-11-24) — лид-копия 114 / 2586910, форма 64, slug `badge`, включая «УФ-печать». Формы 31, 60, 61, 84 позже
- `form-plastic-cards` (закрыто 2026-11-24) — копия 117 / 2586913, форма 56, slug `cards`
- `form-keychain` (закрыто 2026-11-23) — копия 116 / 2586912, форма 74, slug `keychain`
- `form-calendar` (закрыто 2026-11-23) — лид-копия 115 / 2586911, форма 50, slug `calendar`. Формы 52 и 66 позже
- `form-metal-pins` (закрыто 2026-11-23) — копия 113 / 2586909, форма 34, slug `metal_pins`
- `milling-cut-floor`, `form-poly-sticker-pack`, `form-milling`, `form-pad-print`, `form-vizitki-promo` (закрыто 2026-11-22) — пачка 4 и хвост slug: копии 70, 35 (111 / 2586907), 38 (110 / 2586906), 83
- `print-sheet-copy-result`, `print-sheet-big-sheet`, `form-vizitki`, `form-sticker-pack`, `form-poly-sticker`, `form-heat-press` (закрыто 2026-11-21) — блок результата копии 96, лист больше принтера, копии 19, 29, 30, 40
- `form-canvas` (закрыто 2026-11-20) — копия формы 80, slug `canvas`
- `form-notebook` (закрыто 2026-11-19) — копия формы 45 (102 / 2586897), slug `notebook`; боевая 45 ждёт следующий пакет, не этот
- `form-button-pins` (закрыто 2026-11-17) — калькулятор `button_pins` на проде, копия 101 / 2586896; боевая 12 ждёт следующий пакет, не этот
- `form-print-offset` (закрыто 2026-11-17) — копия формы 82, slug `print_offset`
- `print-offset-promo` (закрыто 2026-11-16) — порт `calcPrintOffsetPromo` в slug `print_offset`
- `form-print-roll` (закрыто 2026-11-16) — копия формы 23, slug `print_roll`
- `form-laser` (закрыто 2026-11-15) — копия формы 28, slug `laser`
- `form-sticker` (закрыто 2026-11-15) — копия формы 22, slug `sticker`
- `sticker-print-wide`, `cut-plotter-sheet-layout` (закрыто 2026-11-14) — предпосылки `form-sticker`
- `form-print-sheet` (закрыто 2026-11-14) — копия формы 6, slug `print_sheet`
- `print-sheet-port-fix`, `print-sheet-margins-minus-one` (закрыто 2026-11-13)
- `form-flag` (закрыто 2026-11-12) — копия 55; `flag-materials-size-mm` закрыт в тот же день
- `form-pennant` (закрыто 2026-11-11) — копия 73
- `form-presswall`, `form-rollup`, `presswall-banner-options` (закрыто 2026-11-09)
- `form-acrylic-prizes` (закрыто 2026-11-08) — копия 78
- `form-mug`, `form-embossing` (закрыто 2026-11-07)

## Порядок

Параллельная группа — задачи, у которых строки «Файлы» не пересекаются. Общие файлы (`docs/site/forms.md`, `todo/forms-batch-switch.md`, `docs/js-runner-cases.md`, `scripts/run_js_calc.mjs`) в ветках копий не править; дописка — в «Результат» задачи. `scripts/js_port_gaps_allowed.txt` каждая задача правит только снятием строк своего префикса.

1. `todo/presswall-banner-mode.md` — в любой момент: только `presswall.py` и его тест. Это не переключение формы 46, задача не отменяется. Не начата.
2. Лид-копии пачек 5–7 закрыты. Закрыты 23–27.11: `form-metal-pins`, `form-calendar` (лид 50), `form-keychain`, `form-badge` (лид 64, с «УФ-печатью»), `form-plastic-cards`, `form-magnet-acrylic`, `form-magnet-laminated` (лид 54, копия 119), `form-tablets` (лид 36, копия 120 / 2586916). Запись на проде (дубли форм) — последовательно под `lock prod`.
3. Вторые формы slug заведены 27.11.2026. `form-stands` (48) закрыта 29.11: копия 121, карманы, рамка, подвес и EVA считаются. `form-hashtags` (51) закрыта 29.11: копия 122 / черновик 2586919. `form-poly-badge` (31) закрыта 29.11: копия 123 / черновик 2586920. Дальше внутри slug `tablets` по одной: `form-tabs-9may` (76), затем `form-shields` (68); `badge` — `form-poly-pin` (60) закрыта 04.12, `form-pins` (61) закрыта 05.12, дальше `form-badge-lamination` (84); `calendar` — `form-calendar-flip` (52), затем `form-calendar-table` (66); `magnet_laminated` — `form-magnet-poly` (57). Разные slug файлами не пересекаются. Запись на проде — по-прежнему под `lock prod`.
4. Боевое переключение отложено, пока у всех 45 форм эпика нет принятой копии: `todo/forms-batch-switch.md` не запускать и не расширять, `forms-batch-2` не заводить. Как переключать оставшиеся формы (одним пакетом или несколькими) — решение человека после пункта 3.

## Пачки

Боевая на API: **79 puzzle**. Копии приняты (**38**), живые формы этих slug на старом JS. Форма **48** закрыта 29.11 (копия 121 / 2586917). Форма **51** закрыта 29.11 (копия 122 / 2586919). Форма **31** закрыта 29.11 (копия 123 / 2586920). Форма **60** закрыта 04.12 (копия 124 / 2586929). Форма **61** закрыта 05.12 (копия 125 / 2586930). Без принятой копии (**6**): **76, 68** `tablets`; **84** `badge`; **52, 66** `calendar`; **57** `magnet_laminated`.

Пакет 1 и срез 22.11, копии на месте: **69 plaque, 26 uv_print, 41 mug, 85 embossing, 78 acrylic_prizes, 46 presswall, 49 rollup, 73 pennant, 55 flag, 6 print_sheet, 22 sticker, 28 laser, 23 print_roll, 82 print_offset**; вне пакета 1 — **12 button_pins** (101 / 2586896), **45 notebook** (102 / 2586897), **35 milling** (111 / 2586907), **38 pad_print** (110 / 2586906), **19, 83, 29, 30, 70, 40, 80**. Лид-копии 23–26.11: **34** (113 / 2586909), **64** (114 / 2586910), **50** (115 / 2586911), **74** (116 / 2586912), **56** (117 / 2586913), **75** (118 / 2586914), **54** (119 / 2586915), **36** (120 / 2586916).

| Пачка | Формы (id, slug) | Статус 26.11.2026 |
| --- | --- | --- |
| 1 бой | 69 `plaque`, 26 `uv_print`, 41 `mug`, 85 `embossing`, 78 `acrylic_prizes`, 49 `rollup`, 73 `pennant`, 55 `flag`, 6 `print_sheet`, 22 `sticker`, 28 `laser`, 46 `presswall`, 23 `print_roll`, 82 `print_offset` | 14 копий приняты, живые формы на старом JS. `forms-batch-switch` отложен решением 22.11.2026 |
| Хвост slug | 19 `print_sheet`, 83 `print_offset`, 29 `sticker` | закрыто: копии приняты (`form-vizitki`, `form-vizitki-promo`, `form-sticker-pack`) |
| 4 копии | 30 `poly_sticker`, 70 `poly_sticker_pack`, 45 `notebook`, 35 `milling`, 38 `pad_print`, 40 `heat_press`, 80 `canvas` | закрыто: все 7 копий приняты |
| 5 копии | 31 60 61 64 84 `badge`, 34 `metal_pins`, 12 `button_pins` | копии 12, 34 (113 / 2586909) и лид 64 (114 / 2586910) приняты. Задачи 31, 60, 61, 84 заведены, не начаты |
| 6 копии | 36 48 51 76 68 `tablets`, 50 52 66 `calendar` | лид 50 закрыт (115 / 2586911). Лид 36 закрыт (120 / 2586916, оклейка фона 19 600 / 3 дня). Задачи 48, 51, 76, 68 и 52, 66 заведены, не начаты. 68 через `tablets`, не `shild` |
| 7 копии | 54 57 `magnet_laminated`, 56 `cards`, 74 `keychain`, 75 `magnet_acrylic` | закрыты лиды 54 (119 / 2586915), 56 (117 / 2586913), 74 (116 / 2586912), 75 (118 / 2586914). Форма 57: `form-magnet-poly`, не начата |

C1–C11 из `BACKLOG.md` — новых форм в реестре нет, в эти пачки не входят.
