# Журнал крупных задач

Формат и правила — [README.md](README.md). Новая запись — сверху.

Записи до 04.11.2026 восстановлены задним числом по `git log`, `docs/refactoring-plan.md` и
`docs/archive/`. Число сессий агентов — файлы чатов Cursor за период, включая субагентов.
Часы человека — оценка по правилу 1 ч на коммит. Вне этапов — 1 коммит (`cd640ec`, правило ролей, 1 ч).

## 2027-01-01 — forms-batch-switch-3

- Период: 2027-01-01 — 2027-01-01 (1 дн.)
- Часы человека: 0 сообщ. в чатах Cursor; активно 0.0 ч (ходы агента > 30 мин — с коэфф. 0.5) (чаты Cursor не найдены)
- Работа агентов: чаты Cursor не найдены; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Opus 5.5
- Было / стало: Было: 10 боевых товаров пакета 3 (7 форм пачки 5: `button_pins`, `metal_pins`, `badge`) работали на старом JS; `smoke` в `ezfc_swap.py` блокировался reCAPTCHA на `wp-login.php`. Стало: все 10 боевых товаров переключены на принятые копии API (`101`, `113`, `114`×2, `123`, `124`, `125`×3, `126`; резерв JS на 7 черновиках), бэкап `/tmp/ezfc-swap-batch-3-20270101-152027.json`; `smoke` переведён на короткую WP-сессию через `wp-cli`/SSH; на API 32 из 45 форм эпика (33 из 46 в `docs/site/forms.md`).
- Эффект: —
- Источник: задача `todo/forms-batch-switch-3.md`, коммиты 968a8c6 fade75c 6ff1026 36e4d0f 4555ac7 6d678e9

## 2027-01-01 — ezfc-materials-table

- Период: 2027-01-01 — 2027-01-01 (1 дн.)
- Часы человека: 0 сообщ. в чатах Cursor; активно 0.0 ч (ходы агента > 30 мин — с коэфф. 0.5) (чаты Cursor не найдены)
- Работа агентов: чаты Cursor не найдены; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Opus 5.5
- Было / стало: `ezfc_swap.py check`/`apply` не смотрели блок материалов, `smoke` ходил только гостем. Стало: копия без `htmMaterial` с `data-material-table` — ошибка check/apply; smoke после `calcApi` запрашивает страницу с сессией `read_material` и требует `data-material-table`.
- Эффект: —
- Источник: задача `todo/ezfc-materials-table.md`, коммиты ec339d9 4555ac7

## 2026-12-17 — forms-batch-switch-2

- Период: 2026-12-17 — 2026-12-17 (1 дн.)
- Часы человека: 0 сообщ. в чатах Cursor; активно 0.0 ч (ходы агента > 30 мин — с коэфф. 0.5) (чаты Cursor не найдены)
- Работа агентов: чаты Cursor не найдены; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Opus 5.5
- Было / стало: на API в бою было 15 из 45 форм эпика (`79 puzzle` + пакет 1), 10 форм пакета 2 считали старым JS. Стало: в `scripts/ezfc_swap.py` добавлен `--batch 2` с тестом, все 10 боевых товаров пакета 2 (хвост slug + пачка 4) переключены через swap `ezfc_form_id` на принятые копии API (`102, 103, 105–112`), на API в бою 25 из 45 форм эпика; нетронутые старые формы (`19, 83, 29, 30, 70, 45, 35, 38, 40, 80`) переехали на скрытые черновики (`2586897, 2586898, 2586901..2586908`) для сравнения и мгновенного отката.
- Эффект: —
- Источник: задача `todo/forms-batch-switch-2.md`, коммиты 4155c25 7b8ea28

## 2026-12-13 — EPIC-ai-calc-builder

- Период: 2026-11-19 — 2026-12-10 (22 дн.)
- Часы человека: 0 сообщ. в чатах Cursor; активно 0.0 ч (ходы агента > 30 мин — с коэфф. 0.5) (чаты Cursor не найдены)
- Работа агентов: чаты Cursor не найдены; модели — из шапки
- Было / стало: не было единого процесса создания калькулятора и формы по описанию владельца / закрыты все 3 задачи: создан конструктор ezFC по эталону 79, в `create-calc-with-form` описаны интервью, подбор данных и сборка калькулятора с формой, опубликован пилот «Акриловые медали» (товар 2586937).
- Эффект: —
- Источник: задача `todo/EPIC-ai-calc-builder.md`, коммиты f29e410 d3c5632 6603e92 6e7829f

## 2026-12-12 — acrylic-medals-top-layer

- Период: 2026-12-12 — 2026-12-12 (1 дн.)
- Часы человека: 0 сообщ. в чатах Cursor; активно 0.0 ч (ходы агента > 30 мин — с коэфф. 0.5) (чаты Cursor не найдены)
- Работа агентов: чаты Cursor не найдены; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: при `two_layers=True` нанесение `decor` переносилось с основы на накладку, двухслойного пластика и `dpdTopDecor` не было; стало — основа и накладка считаются независимо, в накладке `ZENOMARKLASER` и `ROWMARKLASERMAX`, на товаре 2586937 форма 134.
- Эффект: —
- Источник: задача `todo/acrylic-medals-top-layer.md`, коммиты 564dbb0 06710e8

## 2026-12-12 — search-db-cleanup

- Период: 2026-12-10 — 2026-12-12 (3 дн.)
- Часы человека: 0 сообщ. в чатах Cursor; активно 0.0 ч (ходы агента > 30 мин — с коэфф. 0.5) (чаты Cursor не найдены)
- Работа агентов: чаты Cursor не найдены; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: поиск `prg` 32,70 с → 1,36 с (страница) и 0,60 с (живой); `wp_insain_wc_product_meta_lookup` 2 006 632 строк / 577 МБ → 13 470 / 4,63 МБ (сирот 0); `wp_insain_term_relationships` 72 895 → 20 782 (сирот 0); товары INS 104; буфер InnoDB 128 МБ → 512 МБ; `yith-woocommerce-ajax-search` и `litespeed-cache` деактивированы
- Эффект: —
- Источник: задача `todo/search-db-cleanup.md`, коммиты e3ff770 0b5e1f6

## 2026-12-10 — pilot-acrylic-medals-calc

- Период: 2026-12-06 — 2026-12-10 (5 дн.)
- Часы человека: 20 сообщ. в чатах Cursor; активно 3.0 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 9 чатов Cursor, 20 сообщ. человека, 3.0 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: расчёт слоёв акрила жил только внутри `acrylic_prizes.py`, калькулятора и формы `acrylic_medals` не было; вынесены общие слои в `calc_service/common/acrylic_layers.py`, добавлены каталог `ribbon.json` (10+20 лент), операция `SewRibbon` / `calc_sew_ribbon`, калькулятор `acrylic_medals.py`, JS формы `wp-plugin/forms/acrylic_medals.js`, спека `site/forms/specs/acrylic_medals.json` и тесты. Дополнительно для зелёного `make check` обновлены общие реестры `calc_service/materials/__init__.py`, `calc_service/tests/test_materials.py` (22 → 23 файла) и `calc_service/tests/test_mode_contract.py` (кейс `acrylic_medals`).
- Эффект: —
- Источник: задача `todo/pilot-acrylic-medals-calc.md`, коммиты c6460a6 11b4b97 ad3bd3f c007420 4589351 6c24dd8 d3c5632 6e7829f

## 2026-12-06 — ai-calc-authoring-skill

- Период: 2026-11-20 — 2026-12-06 (17 дн.)
- Часы человека: 20 сообщ. в чатах Cursor; активно 2.1 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 9 чатов Cursor, 20 сообщ. человека, 2.1 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7
- Было / стало: 0 сквозных skill создания калькулятора и формы / 1 сквозной skill `.cursor/skills/create-calc-with-form/` (4 файла) + CLI-индекс `scripts/calc_catalog_index.py` (44 калькулятора, 22 файла материалов / 326 поз., 11 файлов оборудования / 78 поз., 41 ключ `margin*`) + 4 unit/CLI-теста
- Эффект: —
- Источник: задача `todo/ai-calc-authoring-skill.md`, коммиты 203901a 6603e92 68fb57d 6e7829f

## 2026-12-06 — forms-batch-switch

- Период: 2026-11-04 — 2026-12-06 (33 дн.)
- Часы человека: 540 сообщ. в чатах Cursor; активно 65.7 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 316 чатов Cursor, 540 сообщ. человека, 65.7 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Opus 5.5
- Было / стало: на API в бою была 1 форма (`79 puzzle`), 14 форм пакета 1 считали старым JS. Стало: все 14 боевых товаров пакета 1 переключены через swap `ezfc_form_id` на принятые формы API (`86–89`, `91–100`), на API в бою 15 форм; нетронутые старые формы (`69, 26, 41, 85, 78, 46, 49, 73, 55, 6, 22, 28, 23, 82`) переехали на скрытые черновики (`2586879..2586895`) для сравнения и мгновенного отката.
- Эффект: —
- Источник: задача `todo/forms-batch-switch.md`, коммиты 20ea4f1 665ff91 b9f125e 1797516 ebfe3a5 a487ab2 03d3336 d5b8302

## 2026-12-06 — presswall-banner-mode

- Период: 2026-11-22 — 2026-12-06 (15 дн.)
- Часы человека: 8 сообщ. в чатах Cursor; активно 0.5 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 6 чатов Cursor, 8 сообщ. человека, 0.5 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: при заданном `material_id` баннер и чехол считались в mode 1 (`REF_EYELET_MODE2` `price` 14040.704, `time_ready` 19.99). Стало: печать баннера и чехол получают mode формы; эталон mode 2 — `price` 15072.704, `time_ready` 12.72; API выкачен `a9264ab`.
- Эффект: —
- Источник: задача `todo/presswall-banner-mode.md`, коммиты a9264ab 2c62133 a487ab2

## 2026-12-06 — form-shields

- Период: 2026-12-06 — 2026-12-06 (1 дн.)
- Часы человека: 15 сообщ. в чатах Cursor; активно 1.8 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 9 чатов Cursor, 15 сообщ. человека, 1.8 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: боевая 68 на `insaincalc.calcTablets` (не менялось). Дефолт: материал `AluminiumSU055` (индекс 4), нанесение `isSublimation` (индекс 3), раскрой по `mtxCut` для selected_id 4 — опция `isCutManualMetal` (резак `AccusheadPro12`). В git блок `/* form 68 */` и `REF_FORM68_DEFAULT`. Копия: форма 131 `CalcShild duplicate`, товар 2586936 `draft`, `ezfc_form_id` 131, `read_file` 0. `tablets.py` не менялся.
- Эффект: —
- Источник: задача `todo/form-shields.md`, коммиты a561750 58aae2e 3ec6051

## 2026-12-06 — form-tabs-9may

- Период: 2026-12-05 — 2026-12-06 (2 дн.)
- Часы человека: 35 сообщ. в чатах Cursor; активно 3.1 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 16 чатов Cursor, 35 сообщ. человека, 3.1 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: `tablets.js` считал формы 36, 48 и 51. Стало: ветка по полю `dpdFormat` (форма 76, id боевой 3012, 3042, 3058, 3062). Эталоны форм 36, 48 и 51 не сдвинуты. Дефолт формы 76 — `REF_FORM76_DEFAULT` (тот же вход, что `REF_FORM76_SHAFT`). `tablets.py` не менялся.
- Эффект: —
- Источник: задача `todo/form-tabs-9may.md`, коммиты 4001384 4212e39 0c80d79 db4acd3 d61eae9 a19ce55 3ec6051

## 2026-12-06 — print-roll-size-mm

- Период: 2026-12-05 — 2026-12-06 (2 дн.)
- Часы человека: 4 сообщ. в чатах Cursor; активно 0.3 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 4 чатов Cursor, 4 сообщ. человека, 0.3 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: строка рулона писалась словарём, длина `round(len_with_defects / 1000, 2)`, без `size_mm`. Стало: `material_line()` с `size_mm` выбранного рулона и длиной `len_with_defects / 1000`. На дефолте формы 76 у ORAJET3640 было `quantity` 0.6 без `size_mm`; стало `[1260, 0]` и `0.6017`. `price` 2423.184 и `time_ready` 16.99 те же.
- Эффект: —
- Источник: задача `todo/print-roll-size-mm.md`, коммиты 4c9275f 0c80d79

## 2026-12-05 — tablets-isshaft-port

- Период: 2026-12-05 — 2026-12-05 (1 дн.)
- Часы человека: 7 сообщ. в чатах Cursor; активно 0.6 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 5 чатов Cursor, 7 сообщ. человека, 0.6 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: `tablets.py` не считал опцию древка `isShaft` (`calcTablets option isShaft` в `js_port_gaps_allowed.txt`), в `/* form 36 */` `wp-plugin/forms/tablets.js` использовались плейсхолдеры `{{numW}}`/`{{numH}}` → портирована ветка `_shaft_part` по `calcTablets.js` (139–158), снят пропуск `isShaft`, в `/* form 36 */` `{{numW}}`/`{{numH}}` заменены на `numFrom(ezfc_functions.get_value_from(1337, true))` / `1373`.
- Эффект: —
- Источник: задача `todo/tablets-isshaft-port.md`, коммиты 9d4a11b d61eae9

## 2026-12-05 — form-magnet-poly

- Период: 2026-12-05 — 2026-12-05 (1 дн.)
- Часы человека: 12 сообщ. в чатах Cursor; активно 1.6 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 5 чатов Cursor, 12 сообщ. человека, 1.6 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: форма 57 на сайте считает старым `calcMagnetLamination`. В git расчёт формы 57 готовится в `magnet_laminated.js` (ветка по `dpdLaminat`) и шлёт `is_epoxy`. Ветка `is_epoxy` передаёт в `calc_epoxy` уже существующий `isLayout`.
- Эффект: —
- Источник: задача `todo/form-magnet-poly.md`, коммиты 34a2195 3ec6051

## 2026-12-05 — form-calendar-table

- Период: 2026-12-05 — 2026-12-05 (1 дн.)
- Часы человека: 16 сообщ. в чатах Cursor; активно 2.0 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 9 чатов Cursor, 16 сообщ. человека, 2.0 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: дефолт формы 66 не сходился с портом (без биговки основы). В `_calc_table_flip` основа печатается с `crease_lines_per_item` 3, как `isCrease: 3` в `calcCalendarTableFlip`. Квартальный и перекидной не менялись.
- Эффект: —
- Источник: задача `todo/form-calendar-table.md`, коммиты 92720a0 d5bb36d 3ec6051

## 2026-12-05 — form-calendar-flip

- Период: 2026-12-05 — 2026-12-05 (1 дн.)
- Часы человека: 11 сообщ. в чатах Cursor; активно 1.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 8 чатов Cursor, 11 сообщ. человека, 1.4 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: до выкатки боевой API на 297×420 отвечал price 35446 (старый flip как А4). После `48ee196` тот же дефолт отвечает price 61620 — ceil от JS 61619.117474619576. `cost` 31304.436962760832, `time_hours` 10.76, `time_ready` 35.22, `weight_kg` 15.23. Flip без ширины и высоты по-прежнему считает А4 (short 297×210, price 35446).
- Эффект: —
- Источник: задача `todo/form-calendar-flip.md`, коммиты 48ee196 3ec6051

## 2026-12-05 — form-badge-lamination

- Период: 2026-12-05 — 2026-12-05 (1 дн.)
- Часы человека: 14 сообщ. в чатах Cursor; активно 1.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 7 чатов Cursor, 14 сообщ. человека, 1.4 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: боевая 84 по-прежнему на `insaincalc.calcBadge`, товар 4929 `publish`, `ezfc_form_id` = 84. Копия формы `<copy>` = 126 `CalcBadgeLamination duplicate`. Черновик `<product>` = 2586931 «Бейджи ламинированные (Копировать)», `post_status` = `draft`, `ezfc_form_id` = 126. `read_file` = 0.
- Эффект: —
- Источник: задача `todo/form-badge-lamination.md`, коммиты d06784a a7e515d 3ec6051

## 2026-12-05 — form-pins

- Период: 2026-12-05 — 2026-12-05 (1 дн.)
- Часы человека: 13 сообщ. в чатах Cursor; активно 1.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 6 чатов Cursor, 13 сообщ. человека, 1.4 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: форма 61 считалась старым `calcBadge` и в `badge.js` не была выделена. Стало: блок `/* form 61 */` со своими id; копия 125 на черновике 2586930 считает `POST /api/v1/calc/badge`. Боевые товары 4918, 4922, 4926 остаются на форме 61. `badge.py` без правок.
- Эффект: —
- Источник: задача `todo/form-pins.md`, коммиты df5ecc1 89e7724 3ec6051

## 2026-12-04 — form-poly-pin

- Период: 2026-11-29 — 2026-12-04 (6 дн.)
- Часы человека: 11 сообщ. в чатах Cursor; активно 2.0 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 6 чатов Cursor, 11 сообщ. человека, 2.0 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: боевая форма 60 и страница `/catalog/znachki-polimernye/` на `calcBadge`. Копия формы 124 `CalcPolyPin duplicate` на черновике товара 2586929 считает `POST /api/v1/calc/badge`. `read_file=0`.
- Эффект: —
- Источник: задача `todo/form-poly-pin.md`, коммиты a15b681 6bc74a0 3ec6051

## 2026-12-04 — ai-seo-ins-products

- Период: 2026-12-03 — 2026-12-04 (2 дн.)
- Часы человека: 13 сообщ. в чатах Cursor; активно 2.0 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 8 чатов Cursor, 13 сообщ. человека, 2.0 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: пилотные карточки `INS…` с описанием, таблицей, Yoast-метой без `{region_*}` и валидным JSON-LD `Product`/`Offer` — 0 → 4 из 62 (`2586792`, `3141`, `4818`, `5610`); `Product` с `RUB`/`PreOrder`/`seller → #organization` — 0 → 4 (`AggregateOffer` 276–448, 80–355, 20–269 ₽; `Offer` 35 ₽); штатный WC `Product` с заглушками (`_price=1`, `InStock`) у `INS…` — отключён mu-plugin; `ezfc_form_id` 79/34/12 и `_price` не изменились.
- Эффект: —
- Источник: задача `todo/ai-seo-ins-products.md`, коммиты b5678bc 65a86c8

## 2026-12-03 — site-content-speedup

- Период: 2026-12-03 — 2026-12-03 (1 дн.)
- Часы человека: 8 сообщ. в чатах Cursor; активно 1.0 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 5 чатов Cursor, 8 сообщ. человека, 1.0 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: `bot_service/tests`: было ~3 мин (сетевые запросы в Yandex Wiki API при `token=""`) → стало 1.43 с (82 passed);
- Эффект: —
- Источник: задача `todo/site-content-speedup.md`, коммиты cb4a913 7e950c9

## 2026-12-03 — ai-seo-faq-and-facts

- Период: 2026-12-02 — 2026-12-03 (2 дн.)
- Часы человека: 26 сообщ. в чатах Cursor; активно 4.6 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 14 чатов Cursor, 26 сообщ. человека, 4.6 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Opus 5.5
- Было / стало: демо-FAQ Porto без FAQPage, счётчики 11/7 лет и 3900/22000/3781/99%, контакты 173-63-16 и рубрика календарей 2020–2021 / страница `/faq/` с 19 вопросами `FAQPage`, 18 и 14 лет, 9100/36000/6200, телефон +7 (343) 383-02-73 и ekb@insain.ru, рубрика отдаёт 404.
- Эффект: —
- Источник: задача `todo/ai-seo-faq-and-facts.md`, коммиты e485af8 e70204c b5b3eed 9a66fea f7d498a ee15091

## 2026-12-01 — ai-seo-rekvizity-geo

- Период: 2026-11-29 — 2026-12-01 (3 дн.)
- Часы человека: 3 сообщ. в чатах Cursor; активно 0.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 3 чатов Cursor, 3 сообщ. человека, 0.4 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Opus 5.5
- Было / стало: `/rekvizity/` (стр. 5518) для любого города — одна таблица ООО «ИНСАЙН» / Екатеринбург и по умолчанию — ООО «ИНСАЙН-ПРИНТ» (ИНН 6671350438), Снежинск, Челябинск, Пермь и Тюмень — ООО «ИНСАЙН» (ИНН 7423023065); сверка — `scripts/check_rekvizity.py`, 6 ok.
- Эффект: —
- Источник: задача `todo/ai-seo-rekvizity-geo.md`, коммиты dca6260 3760486 25e7dc4 468b4b8

## 2026-11-29 — ai-seo-org-schema

- Период: 2026-11-29 — 2026-11-29 (1 дн.)
- Часы человека: 4 сообщ. в чатах Cursor; активно 0.7 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 4 чатов Cursor, 4 сообщ. человека, 0.7 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Opus 5.5
- Было / стало: в git не было разметки Organization/LocalBusiness / mu-plugin дописывает граф Yoast из записей `region` WT, скрипт сверяет 6 страниц с `docs/site/facts.md`
- Эффект: —
- Источник: задача `todo/ai-seo-org-schema.md`, коммиты 5067018 98bbbb6 9d48942 f9259f5 dd75e1f 7749645

## 2026-11-29 — form-poly-badge

- Период: 2026-11-29 — 2026-11-29 (1 дн.)
- Часы человека: 5 сообщ. в чатах Cursor; активно 0.9 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 4 чатов Cursor, 5 сообщ. человека, 0.9 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: при печати лазер брал сложность формы в периметр (сложность 1.3: 17588 ₽). Теперь при is_print лазер режет с difficulty 1, сложность остаётся у смолы (17251 ₽ при JS 17250). Без печати поведение лида 64 прежнее. Копия формы 31: 123 на черновике товара 2586920, дефолт на странице 14 400 руб.
- Эффект: —
- Источник: задача `todo/form-poly-badge.md`, коммиты 3b17955 3ec6051

## 2026-11-29 — form-hashtags

- Период: 2026-11-29 — 2026-11-29 (1 дн.)
- Часы человека: 4 сообщ. в чатах Cursor; активно 0.5 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 4 чатов Cursor, 4 сообщ. человека, 0.5 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: боевая форма 51 по-прежнему на `insaincalc.calcTablets`. API на проде — `64e7aab`, фреза дефолта больше не отдаёт `price` 0. Копия 122 считает `POST /api/v1/calc/tablets`. Плагин не выкладывался.
- Эффект: —
- Источник: задача `todo/form-hashtags.md`, коммиты b5f6109 7e2ff26 0306c1c 96ea4d8 3ec6051

## 2026-11-29 — ai-seo-fact-sheet

- Период: 2026-11-23 — 2026-11-27 (5 дн.)
- Часы человека: 19 сообщ. в чатах Cursor; активно 1.6 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 11 чатов Cursor, 19 сообщ. человека, 1.6 ч активных; модели — из шапки
- Было / стало: факты только в чате и черновике `todo/` / `docs/site/facts.md`, 21 вопрос FAQ, 4 открытых вопроса
- Эффект: —
- Источник: задача `todo/ai-seo-fact-sheet.md`, коммиты cfcf74f

## 2026-11-29 — form-stands

- Период: 2026-11-29 — 2026-11-29 (1 дн.)
- Часы человека: 12 сообщ. в чатах Cursor; активно 1.7 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 8 чатов Cursor, 12 сообщ. человека, 1.7 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: карманы, рамка, подвес и EVA формы 48 писались только в URL. Стало: порт в `tablets`, JS формы 48 шлёт их в `calcApi`, на копии 121 цена совпадает с API. Дефолт 4780 / 48.9 и эталоны лида 36 не сдвинуты.
- Эффект: —
- Источник: задача `todo/form-stands.md`, коммиты a7790fe 0306c1c 96ea4d8 c613afb 3ec6051

## 2026-11-29 — form-stands

- Период: 2026-11-29 — 2026-11-29 (1 дн.)
- Часы человека: 4 сообщ. в чатах Cursor; активно 0.6 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 3 чатов Cursor, 4 сообщ. человека, 0.6 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: `forms/tablets.js` считал только форму 36. Стало: развилка по полю `dpdProfile`, блок `/* form 48 */` со своими id. Калькулятор `tablets.py` не менялся.
- Эффект: —
- Источник: задача `todo/form-stands.md`, коммиты c613afb 3ec6051

## 2026-11-27 — ezfc-options-testing-rules

- Период: 2026-11-27 — 2026-11-27 (1 дн.)
- Часы человека: 7 сообщ. в чатах Cursor; активно 0.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 5 чатов Cursor, 7 сообщ. человека, 0.4 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7
- Было / стало: в регламенте перевода форм проверялся в основном дефолт (из-за чего опции терялись по дороге на `form-tablets`, `form-magnet-laminated`, `form-badge`, `form-notebook`), а чекбоксы в `syncUrl` мимо `calcApi` не отслеживались тестом / добавлена обязательная матрица опций (`REF_FORM_OPTIONS`), таблица прогона на копии, сверка опций в `reviewer.md`, уточнение `Reviewer: не нужен` в `analyst.md` и контрактный тест `test_sync_url_checkboxes_reach_calc_api` в `test_wp_plugin_forms.py`.
- Эффект: —
- Источник: задача `todo/ezfc-options-testing-rules.md`, коммиты 2902094 b6de993

## 2026-11-27 — form-tablets

- Период: 2026-11-26 — 2026-11-27 (2 дн.)
- Часы человека: 45 сообщ. в чатах Cursor; активно 4.2 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 26 чатов Cursor, 45 сообщ. человека, 4.2 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: оклейка фона таблички (поле 1427) не меняла цену / `isBackgroundFilm` считается через `CutRollerCalculator` (`KWTrio3026`) и `calc_manual_roll`, копия 120 на черновике 2586916 показывает фон Avery500c 19 600 руб. / 3 дня, «без оклейки» оставляет 13 700.
- Эффект: —
- Источник: задача `todo/form-tablets.md`, коммиты 332638e e3912dc da579d0 90db16d e3b7c2c 279b248 d3cea58 03a28cf

## 2026-11-27 — form-tablets

- Период: 2026-11-26 — 2026-11-27 (2 дн.)
- Часы человека: 39 сообщ. в чатах Cursor; активно 3.5 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 21 чатов Cursor, 39 сообщ. человека, 3.5 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: аппликация `isFilm` не уходила в расчёт, рулон с `length_min` занижался и ключ `length_min` не читался из JSON / `isFilm` считается через `StickerCalculator`, формула рулона и чтение `length_min` починены, копия 120 на черновике 2586916 показывает аппликацию Avery500w 13 700 руб. / 3 дня.
- Эффект: —
- Источник: задача `todo/form-tablets.md`, коммиты 90db16d e3b7c2c 279b248 d3cea58 03a28cf 7b0aacc 5944aea f3a1fb8

## 2026-11-26 — form-tablets

- Период: 2026-11-26 — 2026-11-26 (1 дн.)
- Часы человека: 16 сообщ. в чатах Cursor; активно 1.8 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 11 чатов Cursor, 16 сообщ. человека, 1.8 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: экосольвент и латекс на копии 120 в расчёт не уходили / `is_print` считает `PrintRollCalculator` и `calc_manual_roll`. На копии: УФ 12 800 руб. / 7 дней, экосольвент 13 000 / 3 дня, латекс 14 500 / 5 дней. Боевая форма 36 на `calcTablets`. `REF_FORM_DEFAULT` 12754 / 52.82 не сдвинут.
- Эффект: —
- Источник: задача `todo/form-tablets.md`, коммиты d3cea58 03a28cf 7b0aacc 5944aea f3a1fb8

## 2026-11-26 — form-tablets

- Период: 2026-11-26 — 2026-11-26 (1 дн.)
- Часы человека: 10 сообщ. в чатах Cursor; активно 1.2 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 6 чатов Cursor, 10 сообщ. человека, 1.2 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: 0 перенесённых веток ручной роликовой резки в `tablets.py` и 14 пропусков `calcTablets` в allowed / портированы `is_cut_manual` (`CutRollerCalculator`) + `material_mode` + `double_application`, в allowed осталось 12 строк `calcTablets`, добавлен `wp-plugin/forms/tablets.js` (id 36) и `REF_FORM_DEFAULT` (`mode=0,1,2`). Копия формы 120 на черновике 2586916 считает `tablets` (дефолт 12754 / 52.82); боевая форма 36 осталась на `calcTablets`.
- Эффект: —
- Источник: задача `todo/form-tablets.md`, коммиты 5944aea f3a1fb8

## 2026-11-26 — form-magnet-laminated

- Период: 2026-11-25 — 2026-11-26 (2 дн.)
- Часы человека: 31 сообщ. в чатах Cursor; активно 1.7 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 8 чатов Cursor, 31 сообщ. человека, 1.7 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: на копии 119 галочки нумерации, штрихкода и переменных данных цену не меняли; опции есть в калькуляторе и в JS элемента 4333. Боевая форма 54 на старом JS.
- Эффект: —
- Источник: задача `todo/form-magnet-laminated.md`, коммиты 6aa286e 9a5e91f 6a36019 cb72e4a 00ae367 f3a1fb8

## 2026-11-25 — form-magnet-laminated

- Период: 2026-11-25 — 2026-11-25 (1 дн.)
- Часы человека: 29 сообщ. в чатах Cursor; активно 1.5 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 6 чатов Cursor, 29 сообщ. человека, 1.5 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: форма 54 на старом JS; копия — форма 119 `CalcMagnetLamination duplicate` на черновике товара 2586915. Боевая страница не переключалась.
- Эффект: —
- Источник: задача `todo/form-magnet-laminated.md`, коммиты cb72e4a 00ae367 f3a1fb8

## 2026-11-24 — form-magnet-acrylic

- Период: 2026-11-24 — 2026-11-24 (1 дн.)
- Часы человека: 2 сообщ. в чатах Cursor; активно 0.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 2 чатов Cursor, 2 сообщ. человека, 0.4 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: боевая форма 75 по-прежнему на `insaincalc.calcAcrylicMagnets`. Копия 118 «CalcАcrylicMagnets duplicate» на черновике 2586914 «Акриловые магниты (Копировать)» считает `POST /api/v1/calc/magnet_acrylic`. Боевой API отдаёт `size_mm` заготовки 65×65 и зиплока 80×120.
- Эффект: —
- Источник: задача `todo/form-magnet-acrylic.md`, коммиты 4bb45fd f3a1fb8

## 2026-11-24 — form-badge

- Период: 2026-11-23 — 2026-11-24 (2 дн.)
- Часы человека: 24 сообщ. в чатах Cursor; активно 2.5 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 18 чатов Cursor, 24 сообщ. человека, 2.5 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: 0/5 форм `calcBadge` в git-плагине → `wp-plugin/forms/badge.js` для лид-формы 64 с поддержкой опций «Окошко для имени», «Гравировка», «Полимерная заливка смолой» и «УФ-печать», паритет `badge.py` по цене/сроку/size_mm с JS-раннером
- Эффект: —
- Источник: задача `todo/form-badge.md`, коммиты f62769f 9d39ee8 fad8ea4 0c5534f 9a247eb 58ebe31 6ae6cb7 f3a1fb8

## 2026-11-24 — form-plastic-cards

- Период: 2026-11-23 — 2026-11-24 (2 дн.)
- Часы человека: 15 сообщ. в чатах Cursor; активно 1.9 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 10 чатов Cursor, 15 сообщ. человека, 1.9 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: форма 56 на `calcPlasticCards`, эталона дефолта в тесте нет; стало — `forms/cards.js` на `calcApi('cards')`, дефолт JS price 3154 / time_ready 40 ч (API ceil 3155), в materials `size_mm` 86×54. Боевая страница не менялась.
- Эффект: —
- Источник: задача `todo/form-plastic-cards.md`, коммиты 38e98b7 c2c6001 f3a1fb8

## 2026-11-23 — form-keychain

- Период: 2026-11-23 — 2026-11-23 (1 дн.)
- Часы человека: 6 сообщ. в чатах Cursor; активно 1.0 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 5 чатов Cursor, 6 сообщ. человека, 1.0 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: боевой дефолт `keychain` price 5715.6 / time_ready 17.61 → 5742.6 / 17.65 (JS 5743.30, rel цены 0.00012). Копия формы 116 «CalcАcrylicKeychains duplicate» на черновике товара 2586912. Боевая 74 и товар 2586783 не менялись.
- Эффект: —
- Источник: задача `todo/form-keychain.md`, коммиты fa9534b f3a1fb8

## 2026-11-23 — form-badge

- Период: 2026-11-23 — 2026-11-23 (1 дн.)
- Часы человека: 18 сообщ. в чатах Cursor; активно 2.1 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 13 чатов Cursor, 18 сообщ. человека, 2.1 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: 0/5 форм `calcBadge` в git-плагине → `wp-plugin/forms/badge.js` для лид-формы 64 с поддержкой опций «Окошко для имени», «Гравировка» и «Полимерная заливка смолой» и паритетом `badge.py` по цене/сроку/size_mm с JS-раннером
- Эффект: —
- Источник: задача `todo/form-badge.md`, коммиты 9a247eb 58ebe31 6ae6cb7 f3a1fb8

## 2026-11-23 — form-calendar

- Период: 2026-11-23 — 2026-11-23 (1 дн.)
- Часы человека: 6 сообщ. в чатах Cursor; активно 1.1 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 5 чатов Cursor, 6 сообщ. человека, 1.1 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: дефолт формы 50 на боевом API price 42071 и time_ready 31.73; после выкатки price 45069 и time_ready 31.85 (JS 45068.72 и 31.85). Копия формы 115 на черновике товара 2586911.
- Эффект: —
- Источник: задача `todo/form-calendar.md`, коммиты ac0f900 015992f f3a1fb8

## 2026-11-23 — form-metal-pins

- Период: 2026-11-22 — 2026-11-22 (1 дн.)
- Часы человека: 4 сообщ. в чатах Cursor; активно 0.7 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 3 чатов Cursor, 4 сообщ. человека, 0.7 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: боевая форма 34 по-прежнему на `calcMetalPins`. Копия формы 113 `CalcMetalPins duplicate` на черновике товара 2586909, `ezfc_form_id` 113. Дефолт копии считает `metal_pins`: API price 27615, на странице 27 700.
- Эффект: —
- Источник: задача `todo/form-metal-pins.md`, коммиты 517ad05 f3a1fb8

## 2026-11-22 — milling-cut-floor

- Период: 2026-11-22 — 2026-11-22 (1 дн.)
- Часы человека: 4 сообщ. в чатах Cursor; активно 0.3 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 3 чатов Cursor, 4 сообщ. человека, 0.3 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7
- Было / стало: при `cost_cut + cost_material + cost_operator <= 500` нижняя ветка возвращала `(500 + доставка)`, из-за чего пустой материал и короткий рез при `noMaterial` не зависели от длины реза и `difficulty`. Теперь резка и `difficulty` считаются независимо от наличия `material_id`, при `has_cut and cost_cut > 0` нижняя ветка считает `(500 + cost_cut + доставка)`, при `has_cut and not material_id and cost_cut == 0` — `(500 * difficulty + доставка)`, без резки — `(500 + доставка)`. Пустой материал 100 шт 50×50 (`mode=1`): `1360` / `1600` / `1920` для `difficulty` `1` / `1.3` / `1.7`; ПВХ 3 мм `noMaterial` 1 шт 1000×500 (`density=0`): `1744.0` / `1792.0` / `1888.0`.
- Эффект: —
- Источник: задача `todo/milling-cut-floor.md`, коммиты 88acfbd ffe2cfa

## 2026-11-22 — form-poly-sticker-pack

- Период: 2026-11-22 — 2026-11-22 (1 дн.)
- Часы человека: 2 сообщ. в чатах Cursor; активно 0.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 2 чатов Cursor, 2 сообщ. человека, 0.4 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: боевая форма 70 и страница https://insain.ru/catalog/stikerpaki-s-polimernoj-zalivkoj/ остаются на `insaincalc.calcPolyStickerPack`. Копия формы 112 `CalcPolyStickerPack duplicate` на черновике товара 2586908 «Стикерпаки с полимерной заливкой (Копировать)», `ezfc_form_id` 112, `post_status` draft. URL: https://insain.ru/?post_type=product&p=2586908&preview=true&numN=100&numW=50&numH=50&dpdMaterial=0&dpdPrint=1&chkBackground=0&rdoModeProduction=1
- Эффект: —
- Источник: задача `todo/form-poly-sticker-pack.md`, коммиты 21b98fd 22a14ba

## 2026-11-22 — form-milling

- Период: 2026-11-22 — 2026-11-22 (1 дн.)
- Часы человека: 6 сообщ. в чатах Cursor; активно 1.0 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 5 чатов Cursor, 6 сообщ. человека, 1.0 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: боевой `/api/v1/calc/milling` на дефолте формы 35 (`material_id=""`, `100 шт, 50×50 мм, mode=1`) отдавал `price=719.0` (JS: `1360.0`); на `c3cf2e4` тот же POST отдаёт `price=1360.0`, `time_ready=56.05`. Копия формы 111 на черновике товара 2586907 считает через API. Боевая страница остаётся на `calcMilling`. Откат API: `7d76f73` и образ `insain-agent-calc-api:rollback`. Форму 111 и черновик 2586907 не удалять.
- Эффект: —
- Источник: задача `todo/form-milling.md`, коммиты d7218be 22a14ba

## 2026-11-22 — form-pad-print

- Период: 2026-11-22 — 2026-11-22 (1 дн.)
- Часы человека: 6 сообщ. в чатах Cursor; активно 0.9 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 4 чатов Cursor, 6 сообщ. человека, 0.9 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: не было `wp-plugin/forms/pad_print.js` и `REF_FORM_DEFAULT`; `calcPadPrint option Material` числился в `js_port_gaps_allowed.txt` / добавлен `wp-plugin/forms/pad_print.js` (id боевой формы 38), в docstring `pad_print.py` зафиксирован перенос `Material` → `material_mode` и убрана строка из `scripts/js_port_gaps_allowed.txt` (логика и ответы `pad_print.py` не менялись, `deploy-api` не требуется), в `test_pad_print.py` добавлены `REF_FORM_DEFAULT`, режимы `0/1/2` и тест опций. Строка для будущего `forms-batch-2` (не в текущий пакет): форма 38 CalcPadPrint → `pad_print`, копия 110, черновик 2586906, превью https://insain.ru/?post_type=product&p=2586906&preview=true . Боевая https://insain.ru/catalog/tampopechat/ остаётся на `insaincalc.calcPadPrint`.
- Эффект: —
- Источник: задача `todo/form-pad-print.md`, коммиты 4e5a74f 22a14ba

## 2026-11-22 — form-vizitki-promo

- Период: 2026-11-22 — 2026-11-22 (1 дн.)
- Часы человека: 4 сообщ. в чатах Cursor; активно 0.7 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 3 чатов Cursor, 4 сообщ. человека, 0.7 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: `print_offset.js` считал только форму 82. Стало: развилка по полю `dpdFormat` (есть у 82, нет у 83). Форма 83 шлёт `num_sheet`, зашитый `OffsetPromoViz1000` и `mode` из data-value радио 3242. `REF_FORM_DEFAULT` формы 82 не сдвинут. Добавлен `REF_FORM83_DEFAULT`.
- Эффект: —
- Источник: задача `todo/form-vizitki-promo.md`, коммиты ec4f143 22a14ba

## 2026-11-21 — print-sheet-copy-result

- Период: 2026-11-21 — 2026-11-21 (1 дн.)
- Часы человека: 2 сообщ. в чатах Cursor; активно 0.1 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 2 чатов Cursor, 2 сообщ. человека, 0.1 ч активных; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: без записи. На копии 96 `htmCost` (элемент 3624) уже содержит `{{sbtPriceTotalDiscount}}` и `{{sbtPriceDiscount}}`; у `sbtPriceTotalDiscount` (3617) и `sbtPriceDiscount` (3618) `hidden=1`, `calculate_when_hidden=1`. Менеджерские 3613/3614 не трогались.
- Эффект: —
- Источник: задача `todo/print-sheet-copy-result.md`, коммиты 263963c 00fb59a

## 2026-11-21 — print-sheet-big-sheet

- Период: 2026-11-21 — 2026-11-21 (1 дн.)
- Часы человека: 6 сообщ. в чатах Cursor; активно 0.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 4 чатов Cursor, 6 сообщ. человека, 0.4 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: `MAJESTIC` 100 шт 90×50 было `price` 4522.503 и 6 листов 1020×720; стало `price` 1962.9526181818183 (`cost` 1202.0618181818181, `time_hours` 0.34, `time_ready` 8.5, `weight_kg` 0.1305) и 2 листа 1020×720 (совпадает с раннером `calcPrintSheet`, кроме веса по изделиям). Дефолт `PaperCoated300M` не сдвинулся: `price` 1011.4034181818182 и 6 листов 320×450.
- Эффект: —
- Источник: задача `todo/print-sheet-big-sheet.md`, коммиты d00901f 83554b7

## 2026-11-21 — form-vizitki

- Период: 2026-11-21 — 2026-11-21 (1 дн.)
- Часы человека: 13 сообщ. в чатах Cursor; активно 1.2 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 9 чатов Cursor, 13 сообщ. человека, 1.2 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: `print_sheet.js` считал только форму 6 → развилка: форма 19 по имени `dpdLaminat`, форма 6 прежними id. `REF_FORM_DEFAULT` на месте, добавлен `REF_FORM19_DEFAULT`. `ezfc_copy.py` с main оставлен: чужие id живут в блоках `/* form N */`. В `print_sheet.js` ветка визиток в `/* form 19 */`, ветка листовок в `/* form 6 */`. `isCards = ezfc_functions.get_element_id_by_name(null, 'dpdLaminat')` (с `null` в DOM ищется регистрозависимо и возвращает `false`) → `ezfc_functions.get_element_id_by_name(__form_id__, 'dpdLaminat')` (находит элемент формы 19 и копии 107, на форме 6 возвращает `false`).
- Эффект: —
- Источник: задача `todo/form-vizitki.md`, коммиты a12ea40 d5cd0fd 1818cfa 22a14ba

## 2026-11-21 — form-sticker-pack

- Период: 2026-11-21 — 2026-11-21 (1 дн.)
- Часы человека: 2 сообщ. в чатах Cursor; активно 0.6 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 2 чатов Cursor, 2 сообщ. человека, 0.6 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: `sticker.js` считал только форму 22. Теперь ветка по полю `dpdFormat` (его нет у формы 22): форма 29 читает id 1062, 1039, 1056. Id формы 22, включая `get_value_from(1064, true)`, на месте. В ветке 22 `{{numSizeItem}}` и `{{numDensity}}` заменены на `get_value_from(651)` и `get_value_from(649)` — так ezFC и подставлял эти имена, а фигурные скобки ломали расчёт копии формы 29. `REF_FORM_DEFAULT` формы 22 на месте, дефолт формы 29 — `REF_FORM_PACK_DEFAULT`. На проде копия формы 108 «CalcStickerPack duplicate» на черновике 2586904, гость получает 404. URL: https://insain.ru/?post_type=product&p=2586904&preview=true . Боевая https://insain.ru/catalog/stikerpak/ остаётся на `insaincalc.calcSticker`. Строка для будущего forms-batch-2: форма 29 `sticker`, копия 108, черновик 2586904; в `forms-batch-switch` не входит.
- Эффект: —
- Источник: задача `todo/form-sticker-pack.md`, коммиты c3e3286 22a14ba

## 2026-11-21 — form-poly-sticker

- Период: 2026-11-21 — 2026-11-21 (1 дн.)
- Часы человека: 6 сообщ. в чатах Cursor; активно 0.9 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 4 чатов Cursor, 6 сообщ. человека, 0.9 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: форма 30 на `insaincalc.calcPolySticker`. В git есть `wp-plugin/forms/poly_sticker.js` (`calcApi`, `syncUrl`, `showResult`) и `REF_FORM_DEFAULT`. Боевая форма и плагин не менялись. На проде копия формы 106 «CalcPolySticker duplicate» на черновике товара 2586902, `ezfc_form_id` 106. URL копии: https://insain.ru/?post_type=product&p=2586902&preview=true&numN=100&numW=50&numH=50&dpdMaterial=0&dpdDifficulty=0&dpdPrint=0&rdoModeProduction=1
- Эффект: —
- Источник: задача `todo/form-poly-sticker.md`, коммиты 8fedac2 22a14ba

## 2026-11-21 — form-heat-press

- Период: 2026-11-21 — 2026-11-21 (1 дн.)
- Часы человека: 14 сообщ. в чатах Cursor; активно 1.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 10 чатов Cursor, 14 сообщ. человека, 1.4 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: `heat_press.py` считал только `sublimation`, `dtf`, `silk`, дефолт формы 40 (`film`) и ветки `filmSublimation`, `filmEcosolvent`, `paperLaser` не считались, чекбокс «Изделие заказчика» цену не менял / API на `a5214c3` считает эти ветки и наценку ×1.25, копия формы 105 на черновике 2586901 считает `heat_press`, боевая форма 40 осталась на `calcHeatPress`
- Эффект: —
- Источник: задача `todo/form-heat-press.md`, коммиты 2a9bde3 62f1805 d2dc227 22a14ba

## 2026-11-21 — ai-seo-geo-yoast

- Период: 2026-11-18 — 2026-11-21 (4 дн.)
- Часы человека: 13 сообщ. в чатах Cursor; активно 1.5 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 9 чатов Cursor, 13 сообщ. человека, 1.5 ч активных; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: маски `{region_*}` утекали в OG и JSON-LD, боты и запросы без IPv4 били DaData, город в шапке включался со второго клика / утечек `0`, боты и IPv6 отсекает `mu-plugin`, кэш IP создан, город переключается с первого клика
- Эффект: —
- Источник: задача `todo/ai-seo-geo-yoast.md`, коммиты 309a9d3 52778cd 6ef63b0 8b6a148 6abe52e 66e81b9

## 2026-11-21 — wt-geotargeting-update

- Период: 2026-11-21 — 2026-11-21 (1 дн.)
- Часы человека: 1 сообщ. в чатах Cursor; активно 0.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 1 чатов Cursor, 1 сообщ. человека, 0.4 ч активных; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: плагин `wt_geotargeting_pro` `1.7.6` → `1.18.1` (`active`), warning `Wt::__wakeup()` пропал, cookie геотаргетинга `wt_geo_data` → `wt_geolocation_data`, лицензия активна (`status='1'`, `3 года`, до `2030-02-20`).
- Эффект: —
- Источник: задача `todo/wt-geotargeting-update.md`, коммиты 52778cd

## 2026-11-20 — ezfc-form-builder

- Период: 2026-11-20 — 2026-11-20 (1 дн.)
- Часы человека: 5 сообщ. в чатах Cursor; активно 0.6 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 5 чатов Cursor, 5 сообщ. человека, 0.6 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: не было инструмента программного создания форм ezFC по эталону формы 79; добавлены шаблон `scripts/ezfc_form_template_79.json`, генератор `scripts/ezfc_build_form.py`, wp-cli скрипт `scripts/ezfc_build_apply.php`, тесты `calc_service/tests/test_ezfc_form_builder.py`, обновлены `AGENTS.md` (130 строк) и `docs/site/access-tools.md`. Прод после проверки — как до неё: в `wp_insain_ezfc_*` 67 форм (max id 103), 1966 элементов, 12860 опций; тестовой формы 104 и черновика 2586899 нет. Инструмент на проде не установлен постоянно — скрипт кладётся в `/tmp` на время запуска.
- Эффект: —
- Источник: задача `todo/ezfc-form-builder.md`, коммиты 57f5021 6e7829f

## 2026-11-20 — form-canvas

- Период: 2026-11-20 — 2026-11-20 (1 дн.)
- Часы человека: 6 сообщ. в чатах Cursor; активно 0.7 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 5 чатов Cursor, 6 сообщ. человека, 0.7 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: форма 80 на `calcCanvas`, порт canvas без сборки углов и `time_ready` / копия 103 на черновике 2586898 считает `POST /api/v1/calc/canvas` (`price` 2543 → на странице 2 600), боевая https://insain.ru/catalog/canvas/ на `calcCanvas`; строка для будущего `forms-batch-2` (не в текущий пакет): форма 80, копия 103, черновик 2586898, превью `https://insain.ru/?post_type=product&p=2586898&preview=true`
- Эффект: —
- Источник: задача `todo/form-canvas.md`, коммиты 75e34ba 22a14ba

## 2026-11-20 — mode-logic-and-checks

- Период: 2026-11-20 — 2026-11-20 (1 дн.)
- Часы человека: 11 сообщ. в чатах Cursor; активно 0.9 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 4 чатов Cursor, 11 сообщ. человека, 0.9 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: Было: 1-based `EquipmentSpec.get_time_ready(mode)` (требовал `mode.value + 1` в `laser.py`), 6 калькуляторов зажимали подготовку через `max(1, mode.value)` (в `mode=0` цена и время совпадали со стандартом вопреки `js_legacy`), отсутствовал общий контрактный тест режимов и единый регламент `mode` в доках/skills.
- Эффект: —
- Источник: задача `todo/mode-logic-and-checks.md`, коммиты 68fb57d 25a7a43 d08a549

## 2026-11-19 — form-notebook

- Период: 2026-11-19 — 2026-11-19 (1 дн.)
- Часы человека: 16 сообщ. в чатах Cursor; активно 2.3 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 10 чатов Cursor, 16 сообщ. человека, 2.3 ч активных; Implementer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: боевой `POST /api/v1/calc/notebook` на `REF_FORM_DEFAULT` был `price` 11869. После выкатки `cc68867`: `price` 16062, `time_ready` 22.61, `cost` 8990.798224489796. `REF_PARAMS`: `price` 20800, `time_ready` 58.15. Копия 102 на `calcApi('notebook')` с GET, дефолт на странице 16 100 руб., «Срок 3 дня». Mode 2 до фикса: API `price` 16722 / 45273 / 52319 (страница 16 800 / 45 300 / 52 400). После `print-sheet-mode2-defects`: `price` 16704 / 45164 / 52282, `time_ready` 14.81 / 21.47 / 22.47, страница 16 800 / 45 200 / 52 300.
- Эффект: —
- Источник: задача `todo/form-notebook.md`, коммиты f249eed e26f831 45989fa 9740b15 cc68867 22a14ba

## 2026-11-19 — print-sheet-mode2-defects

- Период: 2026-11-19 — 2026-11-19 (1 дн.)
- Часы человека: 6 сообщ. в чатах Cursor; активно 0.3 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 4 чатов Cursor, 6 сообщ. человека, 0.3 ч активных; Implementer — Gemini 4 Hydrogen High; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: `print_sheet` 100 шт 148×210 4+0 `PaperCoated250M` mode 2: было `cost` 1391.4213, `price` 2267.8194, 28 листов → стало `cost` 1381.5213, `price` 2251.3854, 27 листов (как JS раннер, `time_ready` 1.83). Тот же вход в mode 1: `cost` 1094.512, `price` 1789.8599, 27 листов — без изменений.
- Эффект: —
- Источник: задача `todo/print-sheet-mode2-defects.md`, коммиты 42087af 9740b15

## 2026-11-17 — form-button-pins

- Период: 2026-11-17 — 2026-11-17 (1 дн.)
- Часы человека: 9 сообщ. в чатах Cursor; активно 2.2 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 6 чатов Cursor, 9 сообщ. человека, 2.2 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: формы ezFC для `button_pins` (12) и реестра API не было — добавлен калькулятор `button_pins` (выкачен на прод `291810f`), `wp-plugin/forms/button_pins.js`, копия ezFC `101` на черновике `2586896` (гость 404, превью POST 200); боевая форма 12 на старом JS до переключения.
- Эффект: —
- Источник: задача `todo/form-button-pins.md`, коммиты 7238fab 601d8ec 9b8c3f6 7791fb7

## 2026-11-17 — ai-seo-cleanup-noindex

- Период: 2026-11-17 — 2026-11-17 (1 дн.)
- Часы человека: 16 сообщ. в чатах Cursor; активно 2.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 8 чатов Cursor, 16 сообщ. человека, 2.4 ч активных; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: 6 карт в sitemap_index.xml (36 URL в page-sitemap.xml, 23 в porto_builder, 3 в faq) → 4 карты (22 живых URL в page-sitemap.xml; porto_builder и faq дают 404); 17 объектов (6 Woo, 8 заглушек + `/blog/`, 2 `faq`) и CPT `faq`/`porto_builder` закрыты `noindex`.
- Эффект: —
- Источник: задача `todo/ai-seo-cleanup-noindex.md`, коммиты 66e81b9

## 2026-11-17 — form-print-offset

- Период: 2026-11-16 — 2026-11-17 (2 дн.)
- Часы человека: 13 сообщ. в чатах Cursor; активно 1.7 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 6 чатов Cursor, 13 сообщ. человека, 1.7 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: форма 82 `CalcPrintPromo` была только на старом JS `calcPrintOffsetPromo`; сделаны `wp-plugin/forms/print_offset.js`, `REF_FORM_DEFAULT` в `test_print_offset.py` и копия формы 100 на черновике 2586895 (GET `numN`, `dpdFormat=index`, `rdoModeProduction=value`, расчёт через `POST /api/v1/calc/print_offset`). Боевая форма 82 не переключалась.
- Эффект: —
- Источник: задача `todo/form-print-offset.md`, коммиты 61d677a 9a7878b 8ce35e7 2c125b2 45aa2f6

## 2026-11-16 — ai-seo-h1-structure

- Период: 2026-11-16 — 2026-11-16 (1 дн.)
- Часы человека: 11 сообщ. в чатах Cursor; активно 1.7 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 6 чатов Cursor, 11 сообщ. человека, 1.7 ч активных; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: главная — 0 `<h1>` → 1 видимый `<h1>` с `[wt_contacts get="region_name_prepositional"]`; рубрики `119`, `356`, `358` — по 2 `<h1>` → по 1 `<h1>` (`<h2>` в `description`), всего 305/305 рубрик и карточки `INS…` с ровно 1 `<h1>`. (`curl.exe -A "GPTBot/1.0"`, Python-разбор `<h1\b[^>]*>(.*?)</h1>`):
- Эффект: —
- Источник: задача `todo/ai-seo-h1-structure.md`, коммиты ddf9873 3b612bf 66e81b9

## 2026-11-16 — print-offset-promo

- Период: 2026-11-16 — 2026-11-16 (1 дн.)
- Часы человека: 3 сообщ. в чатах Cursor; активно 0.3 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 3 чатов Cursor, 3 сообщ. человека, 0.3 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: до выкатки боевой `print_offset` на `OffsetPromoА51000` (коммит `7e61511`) отдавал price 0 и time_ready 8. После `e11ac75`: `POST https://insain.ru/api/v1/calc/print_offset` с `{"num_sheet":1000,"material_id":"OffsetPromoА51000","mode":0}` → 200, cost 2250.0, price 4244.4 (abs 0, rel 0), time_hours 0.0, time_ready 56.0, weight_kg 3.5742. Локально до выкатки (TestClient, то же тело): 200, cost 2250.0, price 4244.4, time_hours 0.0, time_ready 56.0, weight_kg 3.5742.
- Эффект: —
- Источник: задача `todo/print-offset-promo.md`, коммиты 0fc2784 2c125b2

## 2026-11-16 — form-print-roll

- Период: 2026-11-15 — 2026-11-16 (2 дн.)
- Часы человека: 25 сообщ. в чатах Cursor; активно 3.6 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 13 чатов Cursor, 25 сообщ. человека, 3.6 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: форма 23 на старом `calcPrintRoll`, API без ламинации (дефолт А0 оставался 1544) / копия 99 на черновике 2586893 считает `print_roll`, с ламинацией API 2335 и на странице 2 400, без неё 1 600; боевая форма не переключена
- Эффект: —
- Источник: задача `todo/form-print-roll.md`, коммиты 64db38c 45aa2f6

## 2026-11-16 — site-content-guardrails

- Период: 2026-11-16 — 2026-11-16 (1 дн.)
- Часы человека: 6 сообщ. в чатах Cursor; активно 0.6 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 6 чатов Cursor, 6 сообщ. человека, 0.6 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7
- Было / стало: были разрозненные оговорки в таблице `access-tools.md` и одна строка про бэкап в правиле; стали пять явных правил правки контента, ссылка на них из правила прода и skill `site-page-seo` с чеклистом до/после и откатом.
- Эффект: —
- Источник: задача `todo/site-content-guardrails.md`, коммиты 1f10b7c 66e81b9

## 2026-11-15 — dashboard-harness

- Период: 2026-11-07 — 2026-11-15 (9 дн.)
- Часы человека: 1 сообщ. в чатах Cursor; активно 0.1 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 1 чатов Cursor, 1 сообщ. человека, 0.1 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7
- Было / стало: журнал и план руками / close + дашборд из todo и vision
- Эффект: —
- Источник: задача `todo/dashboard-harness.md`, коммиты 7791fb7

## 2026-11-15 — form-laser

- Период: 2026-11-15 — 2026-11-15 (1 дн.)
- Часы человека: 20 сообщ. в чатах Cursor; активно 2.7 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 16 чатов Cursor, 20 сообщ. человека, 2.7 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: до выкатки боевой расчёт со слоем жил на `5aa08e9` (слой в `laser.py` ещё без каталога `tape`). Стало: без слоя price 23638, `time_ready` 27.17; `AdhesiveLayer50` cost 15959, price 25626, `time_ready` 27.44, `weight_kg` 0.9389; `AdhesiveLayer130` cost 16152, price 25946, `time_ready` 27.44, `weight_kg` 0.9852; `noMaterial` + `AdhesiveLayer130` price 24772, `time_ready` 27.44; пустой `material_id` + `AdhesiveLayer50` cost 1512, price 2468, `time_ready` 16.47, в `materials` только лист скотча 7952. На копии: пустой материал 500 → 2 500 ₽ (вес на экране 0.05 кг), акрил молочный 3 мм 2 600 → 4 600 ₽, в таблице лист скотча 7952 рядом с акрилом. Код калькулятора — отчёт Implementer, «Ревью 4».
- Эффект: —
- Источник: задача `todo/form-laser.md`, коммиты 9f79009 9fb942d 3bf89e4 45aa2f6

## 2026-11-15 — form-sticker

- Период: 2026-11-14 — 2026-11-15 (2 дн.)
- Часы человека: 50 сообщ. в чатах Cursor; активно 6.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 26 чатов Cursor, 50 сообщ. человека, 6.4 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: до выкатки (`5157373`) рулон ORAJET3640 1000×1000 1 шт без печати — `POST /api/v1/calc/sticker` `price` 1934.19008 и расход 4.16 м; после `5a17faf` тот же запрос — `price` 890.0634854960001, `[1260, 0]` × 1.386667 м, на копии 97 `900 руб.` и «Срок 2 дня». 100 шт: было 57081.12 и 218.4 м / стало 39485.3264 и 72.8 м, на странице `39 500 руб.`. 604×604 1 шт — `price` 555.9914752, ширина 1520. Контроль 500×500 и 1000×500 — `price` 421.77376 и 674.54752. Дефолт RAFLACOAT 50×50 100 шт — `price` 662.134, на странице `700 руб.` и «Срок 2 дня». Боевая форма 22 на `calcSticker`, черновик 2586891 — `draft`.
- Эффект: —
- Источник: задача `todo/form-sticker.md`, коммиты c23037b a3775c2 7a65859 73a52f6 45aa2f6

## 2026-11-14 — sticker-print-wide

- Период: 2026-11-14 — 2026-11-14 (1 дн.)
- Часы человека: 4 сообщ. в чатах Cursor; активно 0.5 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 4 чатов Cursor, 4 сообщ. человека, 0.5 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: ORAJET3640 + Technojet160ECO 558.59 → 979.368832; + LaminatDLCLAM 558.59 → 1732.368832; HPLatex335 558.59 → 2750.368832; RAFLACOAT + широкий принтер HTTP 200 662.134 → HTTP 400.
- Эффект: —
- Источник: задача `todo/sticker-print-wide.md`, коммиты 6f33bbf 7a65859

## 2026-11-14 — cut-plotter-sheet-layout

- Период: 2026-11-14 — 2026-11-14 (1 дн.)
- Часы человека: 4 сообщ. в чатах Cursor; активно 0.5 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 3 чатов Cursor, 4 сообщ. человека, 0.5 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: листовая резка клала изделия на max_plotter [603, 5000] без size_mm; на проде стало — лист материала, RAFLACOAT 3×[320, 450] price 662.134, VHI80 4+0 4×[297, 420] price 1307.28
- Эффект: —
- Источник: задача `todo/cut-plotter-sheet-layout.md`, коммиты 7c88dfb 4e440fa

## 2026-11-14 — form-print-sheet

- Период: 2026-11-12 — 2026-11-14 (3 дн.)
- Часы человека: 33 сообщ. в чатах Cursor; активно 3.9 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 9 чатов Cursor, 33 сообщ. человека, 3.9 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: файла `wp-plugin/forms/print_sheet.js` не было → custom JS боевой формы 6 (`calcApi('print_sheet')`, `syncUrl`, `showResult`). На проде форма 6 без копии → копия 96 `CalcPrint duplicate` на черновике товара 2586890, JS копии через `calcApi`, GET проставлен. Боевая форма 6 по-прежнему на `calcPrintSheet`. Строки пакета для формы 6 не было → строка копии 96 / черновика 2586890 в «Состав пакета».
- Эффект: —
- Источник: задача `todo/form-print-sheet.md`, коммиты 8661d98 7083a9e c89b821 45aa2f6

## 2026-11-13 — print-sheet-margins-minus-one

- Период: 2026-11-13 — 2026-11-13 (1 дн.)
- Часы человека: 6 сообщ. в чатах Cursor; активно 0.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 3 чатов Cursor, 6 сообщ. человека, 0.4 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: при `margins: -1` список `[0,0,0,0]` считался истинным и к нему прибавлялись поля принтера — боевой API `price` 3214.3125999999997, `time_ready` 8.6. Стало: поля принтера не прибавляются — боевой API `price` 1811.964386666667, `time_ready` 8.4.
- Эффект: —
- Источник: задача `todo/print-sheet-margins-minus-one.md`, коммиты bd3f0d3 479f42e

## 2026-11-13 — print-sheet-port-fix

- Период: 2026-11-12 — 2026-11-13 (2 дн.)
- Часы человека: 4 сообщ. в чатах Cursor; активно 0.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 2 чатов Cursor, 4 сообщ. человека, 0.4 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: прод до выкатки — `e1bad60`. Mode 0 готовил как mode 1, `time_ready` без ceil печати. Стало: API `e2349a7` — mode 1 `price` 5266.918472727273, `time_ready` 10.2; mode 0 `price` 4864.332072727273, `time_ready` 25.02
- Эффект: —
- Источник: задача `todo/print-sheet-port-fix.md`, коммиты e2349a7 ab20cf5

## 2026-11-12 — form-flag

- Период: 2026-11-11 — 2026-11-12 (2 дн.)
- Часы человека: 24 сообщ. в чатах Cursor; активно 3.4 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 7 чатов Cursor, 24 сообщ. человека, 3.4 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: боевая форма 55 по-прежнему на `insaincalc.calcFlagPaper`. Появились копия формы 95 `CalcFlagPaper duplicate` и черновик товара 2586888 «Калькулятор флажков бумажных (Копировать)» с `ezfc_form_id` 95. На копии `cjsCalc` 3568 вызывает `insaincalc.calcApi('flag'`, GET-имена прописаны.
- Эффект: —
- Источник: задача `todo/form-flag.md`, коммиты 6133386 9c5ee35 54f7237 9b8c3f6 b041905 437a5d1 f3ee1a5

## 2026-11-12 — flag-materials-size-mm

- Период: 2026-11-11 — 2026-11-12 (2 дн.)
- Часы человека: 3 сообщ. в чатах Cursor; активно 0.2 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 3 чатов Cursor, 3 сообщ. человека, 0.2 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: в `materials` дефолта формы 55 не было `size_mm` у бумаги, скоб и трубочки; на проде стало `PaperCoated115M` `[320, 450]`, `Staples26_6` `[6, 0]`, `PlasticShaft380` `[5, 380]`. `price` 4052.296608, `time_ready` 9.442.
- Эффект: —
- Источник: задача `todo/flag-materials-size-mm.md`, коммиты 4e68ca0

## 2026-11-11 — form-pennant

- Период: 2026-11-10 — 2026-11-11 (2 дн.)
- Часы человека: 34 сообщ. в чатах Cursor; активно 6.3 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 15 чатов Cursor, 34 сообщ. человека, 6.3 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: файла `wp-plugin/forms/pennant.js` не было → custom JS боевой формы 73 (`calcApi('pennant')`, `syncUrl`, `showResult`). На проде форма 73 без копии → копия 94 `CalcPennantPaper duplicate` на черновике товара 2586887, JS копии через `calcApi`, GET проставлен. Боевая форма 73 по-прежнему на `calcPennantPaper`. На свежей загрузке копии колонка «Размер» заполнена: плёнка `330,0`, бумага `320,450`, шнур `4,350`. Строки пакета для формы 73 не было → строка копии 94 / черновика 2586887 в «Состав пакета».
- Эффект: —
- Источник: задача `todo/form-pennant.md`, коммиты 323213e c0bd9f3 c14d415 a95ece5 4da4cfc 9b8c3f6 7598bb1 b041905

## 2026-11-11 — pennant-materials-size-mm

- Период: 2026-11-11 — 2026-11-11 (1 дн.)
- Часы человека: 5 сообщ. в чатах Cursor; активно 0.3 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 3 чатов Cursor, 5 сообщ. человека, 0.3 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: прод был на `297c7fb`, в ответе `pennant` не было `size_mm`. Стало: `6a9e14b`, дефолт формы 73 — `PaperCoated170M` `[320, 450]`, `Laminat32G` `[330, 0]`, `RopeForPack` `[4, 350]`, price `5976.340906666667` (rel 0 к эталону).
- Эффект: —
- Источник: задача `todo/pennant-materials-size-mm.md`, коммиты 6450045 4cf89c2

## 2026-11-11 — print-sheet-weight-port-fix

- Период: 2026-11-10 — 2026-11-11 (2 дн.)
- Часы человека: 4 сообщ. в чатах Cursor; активно 0.6 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 2 чатов Cursor, 4 сообщ. человека, 0.6 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: попытка считать лазерный вес по листу, как JS, возвращена. Снова тираж × размер изделия. Вымпел 50×80×120 `PaperCoated115M`: Python `weight_kg` 0.1052, JS 0.1328.
- Эффект: —
- Источник: задача `todo/print-sheet-weight-port-fix.md`, коммиты 8960a31

## 2026-11-09 — form-rollup

- Период: 2026-11-09 — 2026-11-09 (1 дн.)
- Часы человека: 15 сообщ. в чатах Cursor; активно 2.6 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 8 чатов Cursor, 15 сообщ. человека, 2.6 ч активных; Implementer — Grok 4.7; Reviewer — Auto; Site ops — Grok 4.7
- Было / стало: боевая страница https://insain.ru/catalog/kalkulyator-rollapov/ по-прежнему на `insaincalc.calcRollup`. Боевой API `297c7fb`: дефолт без постера `price` 4482, `time_hours` 0, `time_ready` 24; эталон `price` 7910, `time_ready` 24.95. Копия 93 на черновике считает `POST /api/v1/calc/rollup`.
- Эффект: —
- Источник: задача `todo/form-rollup.md`, коммиты cdb0755 297c7fb 3a047ee 9b8c3f6 6342d2d b041905 437a5d1 f3ee1a5

## 2026-11-09 — form-presswall

- Период: 2026-11-08 — 2026-11-09 (2 дн.)
- Часы человека: 15 сообщ. в чатах Cursor; активно 2.8 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 8 чатов Cursor, 15 сообщ. человека, 2.8 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: у формы 46 нет JS на API → `forms/presswall.js` с креплением и чехлом в `calcApi`, эталон дефолта формы в тесте
- Эффект: —
- Источник: задача `todo/form-presswall.md`, коммиты ba10d36 94f1838 f0d1f4b 047395b b041905 437a5d1 f3ee1a5

## 2026-11-09 — presswall-banner-options

- Период: 2026-11-08 — 2026-11-08 (1 дн.)
- Часы человека: 7 сообщ. в чатах Cursor; активно 0.8 ч (ходы агента > 30 мин — с коэфф. 0.5)
- Работа агентов: 3 чатов Cursor, 7 сообщ. человека, 0.8 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7; Site ops — Grok 4.7
- Было / стало: прод API `511c660` → `7799935`. Боевой `POST /api/v1/calc/presswall` с креплением отдаёт price и time_ready раннера.
- Эффект: —
- Источник: задача `todo/presswall-banner-options.md`, коммиты 047395b

## 2026-11-08 — form-acrylic-prizes

- Период: 2026-11-07 — 2026-11-08 (2 дн.)
- Часы человека: 28 сообщ. в чатах Cursor; активно 1.2 ч (паузы > 30 мин не в счёт)
- Работа агентов: 8 чатов Cursor, 28 сообщ. человека, 1.2 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: копия формы 78 (**91** / товар **2586884**, draft) считает API; дефолт `price` 9559.92→8977.92 (страница 9000 = боевая 78), `time_ready` 58.97→35.17. Боевая 78 на витрине по-прежнему старый JS.
- Эффект: —
- Источник: задача `todo/form-acrylic-prizes.md`, коммиты fdd22c9 26f8320 c8cd1a6 c51ea33 b041905 437a5d1 5f9dfd0 f3ee1a5

## 2026-11-08 — acrylic-prizes-port-fix

- Период: 2026-11-08 — 2026-11-08 (1 дн.)
- Часы человека: 5 сообщ. в чатах Cursor; активно 0.0 ч (паузы > 30 мин не в счёт)
- Работа агентов: 4 чатов Cursor, 5 сообщ. человека, 0.0 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: на проде дефолт формы 78 `time_ready` 58.97 → ≈35.17; гравировка с `isGraveFill` `price` до 10241.92 (как JS)
- Эффект: —
- Источник: задача `todo/acrylic-prizes-port-fix.md`, коммиты aa4d291 511c660

## 2026-11-08 — uv-print-prepare

- Период: 2026-11-08 — 2026-11-08 (1 дн.)
- Часы человека: 6 сообщ. в чатах Cursor; активно 0.2 ч (паузы > 30 мин не в счёт)
- Работа агентов: 3 чатов Cursor, 6 сообщ. человека, 0.2 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: plain mode 0 готовил как mode 1 (`max(1, …)`); круговая брала `time_prepare` 0.2 вместо `timePrepareAround` 0.5. Стало: `time_prepare * mode` / `time_prepare_around * mode`.
- Эффект: —
- Источник: задача `todo/uv-print-prepare.md`, коммиты 9f56fc1 e3ee707 c8cd1a6

## 2026-11-07 — form-embossing

- Период: 2026-11-07 — 2026-11-07 (1 дн.)
- Часы человека: 12 сообщ. в чатах Cursor; активно 1.0 ч (паузы > 30 мин не в счёт)
- Работа агентов: 2 чатов Cursor, 12 сообщ. человека, 1.0 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: формы `embossing.js` не было → `calcApi`+`syncUrl`+`showResult` с id боевой 85; эталон `rel=0.001`; на WP — копия 89 на draft 2586883
- Эффект: —
- Источник: задача `todo/form-embossing.md`, коммиты f7b7bb6 b041905 437a5d1 f3ee1a5

## 2026-11-07 — form-mug

- Период: 2026-11-04 — 2026-11-07 (4 дн.)
- Часы человека: 23 сообщ. в чатах Cursor; активно 1.7 ч (паузы > 30 мин не в счёт)
- Работа агентов: 2 чатов Cursor, 23 сообщ. человека, 1.7 ч активных; Implementer — Opus 5.5; Reviewer — Grok 4.7; Site ops — Opus 5.5
- Было / стало: боевая 41 на `calcMug`; копия 88 на draft 2586882 считает `POST /api/v1/calc/mug`
- Эффект: —
- Источник: задача `todo/form-mug.md`, коммиты b041905 62fb341 67f4e23 6541660 78bcfdf 437a5d1 5f9dfd0 f3ee1a5

## 2026-11-05 — Копия формы УФ-печати на API

- Период: 2026-11-04 — 2026-11-05 (2 дн.), 2 коммита
- Часы человека: оценка 2 ч
- Работа агентов: Implementer — Opus 5.5, Reviewer — Grok 4.7
- Было: форма 26 «УФ-печать на сувениры» считает старым JS `calcUVPrint`.
- Стало: копия 87 на черновике товара считает `POST /api/v1/calc/uv_print`; эталон совпал со старым JS (относительное расхождение 0). Боевая форма 26 на старом JS. Переключение — в пакете `todo/forms-batch-switch.md`. На форме нет значения разрешения 0: индекс 0 у `dpdResolution` уходит как 1, эталон с разрешением 0 проверен раннером и API.
- Эффект: вторая форма готова к пакетному переключению, боевая страница не менялась.
- Источник: коммиты `21236b8`, `8508480`

## 2026-11-04 — Пилот перевода формы плакеток на API

- Период: 2026-10-29 — 2026-11-04 (7 дн.), параллельно с эпиком структуры калькуляторов, 16 коммитов
- Часы человека: оценка 16 ч
- Работа агентов: в счёте сессий эпика ниже; Implementer — Opus 5.5 и Grok 4.7
- Было: форма 69 «Наградные плакетки» считает старым JS; цены JS и API на одних ставках расходятся.
- Стало: копия формы считает через API тремя нанесениями (УФ, гравировка, сублимация),
  совпадение с JS до 0,1 %; ссылка с параметрами открывает форму с той же ценой; плагин-мост 0.2.6
  на проде. Боевая форма 69 переключается пакетом с другими формами (`todo/forms-batch-switch.md`).
- Эффект: отработан и записан в skill рецепт перевода формы через копию без риска для боевой страницы.
- Источник: коммиты `663864d`…`df8b5df`, skill `ezfc-form-to-api`

## 2026-11-02 — Структура калькуляторов (эпик 5.7)

- Период: 2026-10-31 — 2026-11-02 (3 дн.), 30 коммитов
- Часы человека: оценка 30 ч
- Работа агентов: 24 сессии за 01–04.11 вместе с пилотом формы
- Было: порт JS → Python шёл по итоговым числам; плакетки — 464 строки копий чужой логики,
  у табличек из 15 опций JS перенесено 4, струйная печать считалась лазерной логикой.
- Стало: проверка полноты порта `js_port_gaps` в `make check` (список пропусков только уменьшается);
  контракт `materials` проверяется в базовом классе, клиент не видит внутренние коды; струйная печать,
  термопресс, кружки, таблички и плакетки сверены с JS; плакетки — обёртка над табличками.
- Эффект: ошибка неполного переноса ловится автоматически до перевода формы.
- Источник: `todo/EPIC-calc-port-structure.md`, `docs/refactoring-plan.md` п. 5.7

## 2026-10-30 — Конвейер агентов и сверка JS ↔ API (фаза 5)

- Период: 2026-10-27 — 2026-10-30 (4 дн.), 30 коммитов
- Часы человека: оценка 30 ч
- Работа агентов: в счёте октября ниже
- Было: агенту задачу ставили устно, модель выбиралась наугад, сверить API со старым JS было нечем.
- Стало: задачи-спецификации в `todo/`, четыре роли (Analyst, Implementer, Reviewer, Site ops),
  три режима работы, выбор модели по сложности; 4 skills — деплой плагина, новый калькулятор,
  смена цены, перевод формы; запуск старого JS-калькулятора в Node для эталонов.
- Эффект: типовая задача проходит цикл без устных пояснений; дешёвая модель делает, сильная ревьюит.
- Источник: `docs/refactoring-plan.md` п. 5.1–5.6, `.cursor/skills/`

## 2026-10-26 — Аудит и наведение порядка (фазы 0–4)

- Период: 2026-09-28 — 2026-10-26 (29 дн.; коммиты 24–26.10), 24 коммита
- Часы человека: оценка 24 ч
- Работа агентов: 53 сессии за сентябрь–октябрь, включая фазу 5
- Было: прод и репозиторий расходятся, деплоя с `main` и отката нет, CI нет, 5 падающих тестов,
  нет описания прода и сайта.
- Стало: прод собран из `main`; деплой одной командой с проверкой и автооткатом (откат проверен
  на проде); снимок прода `STATUS.md`, реестр 49 форм, карта контента; мёртвый код и устаревшие
  доки убраны; `AGENTS.md` с правилами; `make check` (495 тестов на 27.10) в GitHub Actions.
- Эффект: выкатка API — минуты и без ручных шагов; неудачная выкатка откатывается сама.
- Источник: `docs/refactoring-plan.md` фазы 0–4

## 2026-06-05 — Переезд сайта на VDS и API на проде

- Период: 2026-04-04 — 2026-06-05 (63 дн.), 5 коммитов
- Часы человека: оценка 5 ч
- Работа агентов: 28 сессий за апрель–июнь
- Было: API и бот только локально.
- Стало: новый сервер с WordPress, nginx и Docker; API расчёта в контейнере за nginx на insain.ru;
  плагин-мост ezFC ↔ API; форма пазлов считает через API; DNS insain.ru переключён на новый сервер 25.05.2026;
  настроена автономная работа агента с сайтом из Cursor.
- Эффект: расчётное ядро доступно сайту; агент работает с продом по правилам.
- Источник: `docs/archive/vds-wordpress-docker-setup.md`, `docs/archive/production-cutover-plan.md`,
  коммиты `538f4ef`…`bb80f7a`

## 2026-03-26 — Расчётное ядро и прототип ИИ-консультанта

- Период: 2026-02-19 — 2026-03-26 (36 дн.), 21 коммит
- Часы человека: оценка 21 ч
- Работа агентов: 52 сессии за февраль–март
- Было: 39 калькуляторов на JS внутри форм сайта.
- Стало: сервис калькуляторов на FastAPI с ценами и справочниками в JSON; схемы параметров для форм
  и LLM; Telegram-бот на Gemini и YandexGPT, который считает через API.
- Эффект: цены и логика расчёта в одном месте и под контролем версий.
- Источник: коммиты `85abd2d`…`06bd011`
