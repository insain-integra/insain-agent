# pilot-acrylic-medals-calc

Статус: выкатка
Сложность: высокая
Implementer: Gemini 4 Hydrogen High
Reviewer: Grok 4.7
Site ops: Opus 5.5
Почему: первый сквозной прогон `create-calc-with-form`; два контура (API + сборка формы на проде); вынос расчёта слоёв из боевого `acrylic_prizes` (форма 91) в общий модуль — полный трек с Reviewer.

## Цель

Калькулятор и форма ezFC **«Акриловые медали»** (`acrylic_medals`, C2 из `BACKLOG.md`): один или два слоя акрила (основа + накладка, склейка), круг 50/60/70/80 мм или свой размер, УФ-печать или лазерная гравировка, лента — универсальная Sportpriz (с кольцом и карабином) или с печатью Inari (пришивается). Акриловая часть считается общим модулем слоёв, вынесенным из `acrylic_prizes`, без изменения цен призов. Форма собрана конструктором по эталону 79 на черновике товара и принята владельцем.

## Контекст и ссылки

- `.cursor/skills/create-calc-with-form/SKILL.md` и этапы `backend.md` (Implementer), `form.md` (Site ops).
- `calc_service/calculators/acrylic_prizes.py` — расчёт слоёв (`LaserCalculator` + `UVPrintCalculator` + `calc_uv_gluing`), источник для выноса; `calc_service/tests/test_calculators/test_acrylic_prizes.py` — эталоны призов.
- `calc_service/calculators/laser.py` — `is_cut_laser.len_cut` (длина реза круга задаётся явно), `is_grave_fill`.
- `calc_service/common/process_tools.py` — `calc_set_insert` как образец ручной операции; `calc_service/data/equipment/tools.json` — `SetInsert`.
- `calc_service/common/helpers.py` — `find_in_table`: порог ступени цены — верхняя граница тиража включительно, выше последнего порога — последняя цена.
- `calc_service/data/materials/hardsheet.json` (`AcrylTrans3`, `AcrylTrans5`, `AcrylWhite3`, `AcrylColor3`), `calc_service/data/common.json` (`marginAcrilycPrizes`, `marginOperation`, `marginProcessManual`).
- `docs/data-formats.md`, «Цены поставщиков».
- `scripts/ezfc_build_form.py` (`options_from` с `sections`/`include`, `conditional`, `get`/`get_check`, `include_fileupload`), `scripts/ezfc_build_apply.php`, `wp-plugin/forms/acrylic_prizes.js` — образец JS.
- Прайсы лежат в `price/Sportpriz/`, `price/Inari/` (вне git, в worktree их нет) — все нужные позиции перенесены ниже, файлы открывать не нужно.
- Остальное не открывать.

## Решения интервью (06.12.2026, лента — 10.12.2026)

- **Переиспользование:** новый калькулятор `acrylic_medals`. Расчёт слоёв акрила выносится из `acrylic_prizes.py` в общий модуль `calc_service/common/acrylic_layers.py` (публичная функция `calc_acrylic_layers(quantity, layers, mode)`); `acrylic_prizes` и `acrylic_medals` вызывают её. Slug, `get_param_schema`, `get_tool_schema`, `get_options` и цены `acrylic_prizes` не меняются (форма 91 боевая).
- **Слои:** 1 слой — основа с нанесением; 2 слоя (чекбокс) — основа + накладка меньшего или равного размера, нанесение на накладке, склейка `calc_uv_gluing` как в призах.
- **Геометрия:** круг 50 / 60 / 70 / 80 мм (длина реза `π·d`) или свой размер ширина × высота 40–150 мм (длина реза — авто в `laser`). Тираж 1–1000, по умолчанию 10.
- **Акрил:** `AcrylTrans3` (по умолчанию), `AcrylTrans5`, `AcrylWhite3`, `AcrylColor3` — для основы и накладки.
- **Нанесение (одно на изделие):** УФ-печать с лица (по умолчанию), УФ-печать с оборота, УФ-печать с двух сторон — на всю площадь слоя; лазерная гравировка заливкой — доля площади слоя `acrylicMedalsGraveFill = 0.5` из `common.json`. Варианта «без нанесения» нет.
- **Лента — три варианта:** «Без ленты»; универсальная Sportpriz (кольцо и карабин уже в цене, отдельной фурнитуры и операции нет); с печатью Inari (без крепления, пришивается к медали операцией `SewRibbon`). Отдельных колец не закупаем.
- **Пришивание `SewRibbon`** (новая позиция в `equipment/tools.json`, новая функция `calc_sew_ribbon(n, mode)` в `process_tools.py`): «Пришивание ленты к медали», `costProcess = 15` руб/шт — себестоимость, цена `cost × (1 + marginOperation + marginProcessManual)`; `processPerHour = 50`, `timePrepare = 0.25` ч (× `mode`, как в `calc_set_insert`) — время идёт только в `time_hours`/`time_ready`, оператор и амортизация в `cost` не входят. Применяется только к лентам группы `RibbonPrint`, по одной на медаль.
- **Ленты в JSON:** новый файл `calc_service/data/materials/ribbon.json`, две группы (таблицы ниже); у каждой позиции `cost`, `cost_date: "2026-12-07"`, `cost_source`, `description`, `title`, `width`, `weight` — граммы на штуку, как в `attachment.json` (в `weight_kg` идёт `n × weight / 1000`). Веса — от владельца 10.12.2026 (таблицы ниже).
- **Наценка и режимы:** новый ключ `marginAcrylicMedals: 0.0` в `common.json`; собственное производство, стандартный контракт `mode` 0/1/2 (`docs/migration-guide.md`), `price(0) < price(1) < price(2)`; цена ленты от `mode` не зависит.
- **Форма:** эталон 79, загрузка макета (необязательная), черновик нового товара «Акриловые медали» (`draft`, 404 гостям).

### Группа `RibbonUniversal` — Sportpriz, розница сайта, руб/шт

`cost_source: "Sportpriz, розница сайта"`. Одна цена на любой тираж. Код — `Ribbon` + артикул без спецсимволов. Вес с карабином: 22 мм — `weight: 4`, 25 мм — `weight: 5` (г/шт; общий для ширины — можно вынести в `Default` подгрупп или задать у каждой позиции).

| Код | Артикул | Ширина, мм | Цвет / рисунок | `cost` |
| --- | --- | --- | --- | --- |
| `RibbonV2WBLR` | V2-W/BL/R | 22 | Триколор | 20 |
| `RibbonV2OLYMP` | V2-OLYMP | 22 | Олимпийская символика | 26 |
| `RibbonV2R` | V2-R | 22 | Красная | 26 |
| `RibbonV42G` | V42-G | 22 | Золото | 43 |
| `RibbonV42S` | V42-S | 22 | Серебро | 43 |
| `RibbonV42B` | V42-B | 22 | Бронза | 43 |
| `RibbonV2WBLRGold` | V2-W/BL/R & Gold | 22 | Триколор с золотом | 43 |
| `RibbonV10RU` | V10-/RU | 22 | Триколор + герб | 59 |
| `RibbonV25R` | V25-R | 25 | Красная | 26 |
| `RibbonV25GN` | V25-GN | 25 | Зелёная | 24 |

`title` — «Лента для медали <ширина> мм, <цвет>», `description` — то же + «, с кольцом и карабином».

### Группа `RibbonPrint` — Inari, печать, 85 см, без крепления, розница сайта, руб/шт

`cost_source: "Inari, розница сайта"`. Ступенчатый `cost` по тиражу: пороги `[9, 49, 199, 499, 999, 4999, 5000]` (1–9 / 10–49 / 50–199 / 200–499 / 500–999 / 1000–4999 / 5000+). Код — `RibbonPrint<Материал><Ширина>_<Печать>`: материал `Satin` (атлас), `SatinLux` (атлас люкс), `Reps` (репс), `MicroReps` (микрорепс), `Blackout` (блэкаут); ширина `20` / `25`; печать `40` (4+0) / `44` (4+4).

| Материал | 20 мм, 4+0 | 20 мм, 4+4 | 25 мм, 4+0 | 25 мм, 4+4 |
| --- | --- | --- | --- | --- |
| Атлас | 121, 96, 62, 48, 39, 32, 27 | 162, 131, 85, 65, 50, 43, 34 | 146, 114, 74, 57, 45, 40, 33 | 200, 149, 96, 70, 57, 51, 41 |
| Атлас люкс | 200, 146, 94, 66, 55, 49, 41 | 280, 204, 131, 92, 76, 66, 53 | 236, 172, 113, 83, 69, 61, 51 | 332, 228, 148, 109, 89, 78, 63 |
| Репс | 165, 120, 78, 55, 46, 42, 33 | 246, 170, 110, 76, 63, 55, 43 | 203, 147, 95, 70, 57, 49, 42 | 275, 192, 123, 90, 73, 65, 52 |
| Микрорепс | 175, 126, 81, 57, 48, 43, 36 | 248, 175, 112, 78, 66, 57, 45 | 209, 151, 98, 71, 60, 53, 44 | 287, 198, 126, 91, 76, 67, 54 |
| Блэкаут | 210, 152, 98, 68, 57, 53, 43 | 300, 214, 137, 94, 80, 70, 55 | 256, 186, 120, 85, 72, 64, 53 | 348, 245, 156, 111, 93, 82, 66 |

Цены в ячейке — по порогам слева направо. `title` — «Лента с печатью <материал> <ширина> мм, <4+0|4+4>», `description` — то же + «, 85 см».

Вес ленты с печатью — плотность × ширина × 0,85 м, округление до 0,1 г; 4+0 и 4+4 весят одинаково. В JSON у `weight` — комментарий с формулой, например `// 125 г/м² × 0,020 × 0,85 м`.

| Материал | Плотность, г/м² (100% полиэстер) | `weight` 20 мм, г | `weight` 25 мм, г |
| --- | --- | --- | --- |
| Атлас | 125 | 2.1 | 2.7 |
| Атлас люкс | 215 | 3.7 | 4.6 |
| Репс | 137 | 2.3 | 2.9 |
| Микрорепс | 137 | 2.3 | 2.9 |
| Блэкаут | 350 | 6.0 | 7.4 |

## Scope

- **В git (Implementer):**
  - `calc_service/common/acrylic_layers.py` — вынос расчёта слоёв из `acrylic_prizes.py`; `acrylic_prizes.py` — тонкая обёртка над ним.
  - `calc_service/data/materials/ribbon.json` — 30 позиций из таблиц выше; `calc_service/data/equipment/tools.json` — `SewRibbon`; `calc_service/data/common.json` — `marginAcrylicMedals`, `acrylicMedalsGraveFill`.
  - `calc_service/common/process_tools.py` — `calc_sew_ribbon(n, mode)` по образцу `calc_set_insert`, но без оператора и амортизации в `cost`; тест в `calc_service/tests/test_process_tools.py` (cost = 15 × n; время = n / 50 + 0.25 × mode).
  - `calc_service/calculators/acrylic_medals.py` + регистрация в `calc_service/calculators/__init__.py`; `calc_acrylic_layers` вызывается со слоями, собранными из параметров формы; лента — `material_line()` с ценой по тиражу (`get_cost(quantity)`); для `RibbonPrint` — `calc_sew_ribbon`.
  - `calc_service/tests/test_calculators/test_acrylic_medals.py`: эталоны на тиражах 10 и 100 (сверка `cost`, `price`, `unit_price`); круг и свой размер; 1 и 2 слоя; каждое нанесение; без ленты, универсальная, с печатью; ступень Inari на границе (9 и 10 шт дают 121 и 96 за ленту `RibbonPrintSatin20_40`); `price(0) < price(1) < price(2)`; обязательные поля и `materials` с `code`/`name`/`title`; `get_options`, `get_tool_schema`; негативные тесты с русским текстом (размер вне 40–150, тираж вне 1–1000, накладка больше основы, неизвестные `material_id`/`ribbon_id`/`decor`).
  - `wp-plugin/forms/acrylic_medals.js` (`syncUrl`, `calcApi`, `showResult`, `showError`, без числовых id) и спека `site/forms/specs/acrylic_medals.json` по таблице маппинга ниже.
  - Строки для `docs/site/forms.md` и `BACKLOG.md` (C2) — в «Результат», вносятся при слиянии в `main`.
- **На проде (Site ops):**
  - Деплой API (`deploy-api`) и плагина (`deploy-wp-plugin`) после слияния в `main`.
  - Проверка боевой формы 91 (призы) после деплоя: цена на дефолтах совпадает с замером до деплоя.
  - Черновик товара «Акриловые медали» (`draft`), сборка формы `ezfc_build_form.py` → `ezfc_build_apply.php` (dry-run, затем apply), привязка к черновику.
  - Проверка в браузере и передача владельцу на приёмку через `AskQuestion`.

## Таблица маппинга формы в API и JSON

| Поле ezFC (`name`) | Тип | Параметр API | Источник опций в JSON / дефолт | `GET` / `GET_check` | Условия (`conditional`) / примечание |
| --- | --- | --- | --- | --- | --- |
| `numN` | `numbers` | `quantity` | `10` (min `1`, max `1000`) | `numN` / — | обязательно |
| `dpdShape` | `dropdown` | `shape` + `width_mm`/`height_mm` | опции в спеке: `circle50`, `circle60`, `circle70` (по умолчанию), `circle80`, `custom` | `dpdShape` / `index` | круг: JS шлёт `shape=circle`, `width_mm=height_mm=d`; `custom` → `shape=custom` |
| `numWidth` | `numbers` | `width_mm` | `70` (min `40`, max `150`) | `numWidth` / — | показ при `dpdShape = custom` |
| `numHeight` | `numbers` | `height_mm` | `70` (min `40`, max `150`) | `numHeight` / — | показ при `dpdShape = custom` |
| `dpdMaterial` | `dropdown` | `material_id` | `materials/hardsheet.json`, `include`: `AcrylTrans3` (по умолчанию), `AcrylTrans5`, `AcrylWhite3`, `AcrylColor3` | `dpdMaterial` / `index` | основа (единственный слой при 1 слое) |
| `dpdDecor` | `dropdown` | `decor` | опции в спеке: `uv_front` (по умолчанию), `uv_back`, `uv_both`, `grave` | `dpdDecor` / `index` | на основе при 1 слое, на накладке при 2 слоях; гравировка — доля `acrylicMedalsGraveFill` из `common.json` |
| `ckbTwoLayers` | `checkbox` | `two_layers` | одна опция «Два слоя (основа + накладка)», по умолчанию выкл. | `ckbTwoLayers` / `value` | — |
| `dpdMaterialTop` | `dropdown` | `top_material_id` | как `dpdMaterial`, по умолчанию `AcrylWhite3` | `dpdMaterialTop` / `index` | показ при `ckbTwoLayers` |
| `numTopWidth` | `numbers` | `top_width_mm` | `50` (min `20`, не больше ширины основы — проверка в API) | `numTopWidth` / — | показ при `ckbTwoLayers` |
| `numTopHeight` | `numbers` | `top_height_mm` | `50` (min `20`, не больше высоты основы — проверка в API) | `numTopHeight` / — | показ при `ckbTwoLayers` |
| `dpdRibbonType` | `dropdown` | — (выбирает, из какого поля брать `ribbon_id`) | опции в спеке: `none` «Без ленты», `universal` «Универсальная с карабином» (по умолчанию), `print` «С печатью (пришивается)» | `dpdRibbonType` / `index` | при `none` JS не шлёт `ribbon_id` |
| `dpdRibbon` | `dropdown` | `ribbon_id` | `materials/ribbon.json`, `sections`: `RibbonUniversal`; по умолчанию `RibbonV2WBLR` | `dpdRibbon` / `index` | показ при `dpdRibbonType = universal` |
| `dpdRibbonPrint` | `dropdown` | `ribbon_id` | `materials/ribbon.json`, `sections`: `RibbonPrint`; по умолчанию `RibbonPrintSatin25_40` | `dpdRibbonPrint` / `index` | показ при `dpdRibbonType = print`; API добавляет `SewRibbon` |
| `rdoModeProduction` | `radio` | `mode` | шаблон 79 (`0`, `1` по умолчанию, `2`) | `rdoModeProduction` / `value` | внутри `grpTime` |
| загрузка макета | `fileupload` | — | `include_fileupload: true` | — | необязательная |

Блок результата — шаблон 79 (`grpCalc`, `grpPrice`, `grpTime`, `sbtWeightTotal`, `grpMaterial`) без изменений.

## Файлы

- `calc_service/common/acrylic_layers.py`
- `calc_service/common/process_tools.py` (только `calc_sew_ribbon`)
- `calc_service/calculators/acrylic_prizes.py` (только перевод на общий модуль, без изменения контракта и цен)
- `calc_service/calculators/acrylic_medals.py`
- `calc_service/calculators/__init__.py`
- `calc_service/data/materials/ribbon.json`
- `calc_service/data/equipment/tools.json` (только `SewRibbon`)
- `calc_service/data/common.json` (только `marginAcrylicMedals`, `acrylicMedalsGraveFill`)
- `calc_service/tests/test_calculators/test_acrylic_medals.py`
- `calc_service/tests/test_process_tools.py` (только тест `calc_sew_ribbon`)
- `wp-plugin/forms/acrylic_medals.js`
- `site/forms/specs/acrylic_medals.json`

## Не-scope

- Изменение slug, параметров, цен и формы 91 `acrylic_prizes`; правка `laser.py` и `uv_print.py`.
- Комбинация УФ-печати и гравировки на одном изделии; более двух слоёв; нанесение на основе при двух слоях.
- Отверстие или прорезь под ленту в длине реза; упаковка медалей; косой срез ленты Inari (+5 ₽); прочие ширины Sportpriz (10–35 мм).
- Закупочные цены и скидки поставщиков (в справочнике — розница сайтов).
- Публикация товара (`publish`) без отдельного решения владельца на приёмке.
- Калькуляторы C1, C3–C11 из `BACKLOG.md`.

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_calculators/test_acrylic_prizes.py -q` — `passed`, `failed` нет; `git diff main -- calc_service/tests/test_calculators/test_acrylic_prizes.py` — пусто (эталоны призов не тронуты).
- [x] Ответы `POST /api/v1/calc/acrylic_prizes` на локальном API для 3 запросов (дефолт формы 91; 2 слоя с УФ и склейкой; гравировка, `mode=2`), снятые до выноса и после, совпадают побайтно по `cost`, `price`, `time_hours`, `time_ready` (сравнение приложено в «Журнал передач»).
- [x] `python -m pytest calc_service/tests/test_calculators/test_acrylic_medals.py calc_service/tests/test_process_tools.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`, `failed` нет.
- [x] Тесты в `test_acrylic_medals.py`: 1 слой без ленты — `cost` равен `cost` у `calc_acrylic_layers` с теми же слоями; универсальная лента — больше ровно на `cost` ленты × тираж; лента с печатью — больше на `cost` ленты по ступени × тираж + `cost` `calc_sew_ribbon`, а `time_hours` — больше на время пришивания; `weight_kg` с лентой больше на `n × weight / 1000` (100 шт `RibbonV2WBLR` — +0.4 кг, 100 шт `RibbonPrintBlackout25_40` — +0.74 кг).
- [x] `python -c "import json5; d=json5.load(open('calc_service/data/materials/ribbon.json',encoding='utf-8')); print(len(d['RibbonUniversal'])-('Default' in d['RibbonUniversal']), len(d['RibbonPrint'])-('Default' in d['RibbonPrint']))"` — `10 20`.
- [x] Локальный API: `POST /api/v1/calc/acrylic_medals` и `GET /api/v1/tool_schema/acrylic_medals` — HTTP 200, ответ содержит `cost`, `price`, `unit_price`, `time_hours`, `time_ready`, `weight_kg`, `materials` (с `code`, `name`, `title`), `share_url`.
- [x] `python scripts/ezfc_build_form.py site/forms/specs/acrylic_medals.json --out $env:TEMP\acrylic-medals-pkg.json` — без ошибок, в пакете 15 полей из таблицы маппинга.
- [ ] Боевой API после деплоя: `POST https://insain.ru/api/v1/calc/acrylic_medals` на дефолтах формы — HTTP 200, `price` равен эталону теста тиража 10; `POST https://insain.ru/api/v1/calc/acrylic_prizes` на дефолтах формы 91 — `price` равен замеру до деплоя.
- [ ] `curl.exe -s -o NUL -w "%{http_code}" <URL черновика>` без cookies — `404`.
- [ ] На черновике (вход админом): в Network `POST /api/v1/calc/acrylic_medals` — 200; в консоли нет ошибок `insaincalc`/`ezfc`; блок результата по эталону 79; GET-ссылка восстанавливает все поля таблицы; смена `dpdShape`, `dpdMaterial`, `dpdDecor`, `ckbTwoLayers`, `dpdMaterialTop`, `dpdRibbonType`, `dpdRibbon`, `dpdRibbonPrint`, `rdoModeProduction` пересчитывает цену и материалы; поля накладки, своего размера и лент показываются только по условиям.
- [ ] Владелец принял форму через `AskQuestion`; товар остаётся `draft` до его отдельного решения.

## Проверки

- [ ] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Боевой калькулятор: вынос слоёв из `acrylic_prizes` может сдвинуть цены формы 91 — защищают неизменные тесты призов, побайтная сверка ответов до/после и проверка боевой формы 91 после деплоя. Откат — `infra/deploy.sh` на предыдущий коммит (`deploy-api`).
- Цены лент — розница сайтов на 07.12.2026, не закупка; новые цены — только правкой `ribbon.json` с новыми `cost_date`/`cost_source`. Остатки Sportpriz (`V25-R` — 5 шт) в расчёт не входят.
- Общие файлы `common.json`, `tools.json`, `process_tools.py`: правка в своей ветке, слияние по `lock merge` (`docs/agents/parallel-protocol.md`); пересечение по `common.json` с `todo/supplier-parser.md`.
- Прод: только новая форма и `draft`-товар; боевые формы и опубликованные товары не трогаются.

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату
[docs/agents/workflow.md](../docs/agents/workflow.md). Замечания ревью — ниже, в «Ревью N».

- 2026-12-06 — Analyst, Opus 5.5 — интервью по `create-calc-with-form` проведено, спецификация и маппинг заполнены — дальше человек (прайс лент и колец), затем Analyst → `черновик` → Implementer.
- 2026-12-10 — Analyst, Opus 5.5 — блокер снят: прайсы Sportpriz и Inari (07.12.2026) перенесены в «Решения интервью»; кольца не закупаются (Sportpriz — с карабином, Inari — пришивание `SewRibbon`) — дальше Implementer.
- 2026-12-10 — Analyst, Opus 5.5 — добавлены веса лент: Sportpriz 4/5 г, Inari по плотности материала — дальше Implementer.
- 2026-12-10 — Implementer, Gemini 4 Hydrogen — реализованы `acrylic_layers.py`, `ribbon.json` (10+20), `SewRibbon`/`calc_sew_ribbon`, `acrylic_medals.py`, `wp-plugin/forms/acrylic_medals.js`, `site/forms/specs/acrylic_medals.json`, тесты; сверка `POST /api/v1/calc/acrylic_prizes` до/после выноса слоёв совпала побайтно по всем 3 запросам:
  1. Дефолт формы 91 (`n=100`, `2×AcrylTrans3 20×20`, `mode=1`): до `{"cost": 5599.45, "price": 8977.92, "time_hours": 2.48, "time_ready": 35.169999999999995}` == после `{"cost": 5599.45, "price": 8977.92, "time_hours": 2.48, "time_ready": 35.169999999999995}`.
  2. Два слоя PVC3 (`n=10`, `100×100`, УФ `80×80`, склейка, `mode=1`): до `{"cost": 2092.45, "price": 3353.7200000000003, "time_hours": 2.67, "time_ready": 35.45}` == после `{"cost": 2092.45, "price": 3353.7200000000003, "time_hours": 2.67, "time_ready": 35.45}`.
  3. Гравировка + УФ (`n=100`, `2×AcrylTrans3 20×20`, `mode=2`): до `{"cost": 7236.400000000001, "price": 11595.440000000002, "time_hours": 4.23, "time_ready": 21.14}` == после `{"cost": 7236.400000000001, "price": 11595.440000000002, "time_hours": 4.23, "time_ready": 21.14}`.
  — дальше Reviewer.
- 2026-12-10 — Reviewer, Grok 4.7 — принято, блокеров нет — дальше человек (слияние).
- 2026-12-10 — человек — принято, слияние и выкатка — дальше Site ops.

## Ревью 1

2026-12-10 — Reviewer, Grok 4.7. **Итог: принято.** Статус остаётся `ревью`. Дальше человек: слияние (`finish-task`). Критерии прода (деплой, черновик, приёмка формы) остаются на Site ops после слияния.

Сверено по diff и командам в worktree:

- `acrylic_prizes`: `git diff main` по `test_acrylic_prizes.py` пустой. Старый `calculate` с `main` и новый на общем модуле совпали побайтно по `cost`, `price`, `time_hours`, `time_ready`, `weight_kg` и `materials` на трёх запросах из журнала (дефолт 100 шт / 2×AcrylTrans3 20×20 / mode 1; PVC3 10 шт / УФ 80×80; гравировка+УФ mode 2) и на mode 0 того же дефолта. `get_param_schema`, `get_options`, `get_tool_schema` совпали с `main`. `double_application` внутри `isUVPrint` общий модуль теперь учитывает: форма 91 его не шлёт, на её запросах цены те же; медалям флаг нужен для «УФ с двух сторон».
- `calc_sew_ribbon`: cost = 15 × n, время = n / 50 + 0.25 × mode, price = cost × (1 + marginOperation + marginProcessManual). На n=10 mode 1: cost 150, price 240, время 0.45. Оператор и амортизация в cost не входят.
- `ribbon.json`: 10 + 20 позиций, пороги, цены, веса, `title`/`description`, `cost_date` 2026-12-07 и источники Sportpriz/Inari совпали с таблицами задачи. `get_cost(9)=121`, `get_cost(10)=96`, выше 5000 — последняя ступень.
- `acrylic_medals`: 1 слой без ленты совпадает с `calc_acrylic_layers`; универсальная лента добавляет ровно cost × тираж и не меняет `time_hours`; лента с печатью добавляет ступень × тираж + cost пришивания, `time_hours` и `time_ready` растут на 0.45 ч при n=10 mode 1. Вес: 100 шт `RibbonV2WBLR` +0.4 кг, `RibbonPrintBlackout25_40` +0.74 кг. Гравировка — половина площади (`[w×0.5, h]`, доля 0.5 из `common.json`). Два слоя: резка основы, нанесение и склейка на накладке. Цена ленты от mode не зависит (добавка к price постоянная: 20 ₽ × 10 × (1 + marginMaterial 0.66) = 332 ₽). `price(0) < price(1) < price(2)`.
- Форма: в пакете `ezfc_build_form.py` есть все 15 полей таблицы (13 полей спеки, `rdoModeProduction`, `fluAtrwork` из шаблона 79) плюс блок результата 79. Индексы по умолчанию: круг 70, `AcrylTrans3`, `uv_front`, накладка `AcrylWhite3`, тип ленты «универсальная», `RibbonV2WBLR`, печать `RibbonPrintSatin25_40`, mode 1, два слоя выключены. JS без числовых id; `calcApi` / `syncUrl` / `showResult` / `showError`; при `none` `ribbon_id` не уходит.
- Команды: `python -m pytest` по `test_acrylic_prizes.py`, `test_acrylic_medals.py`, `test_process_tools.py`, `test_wp_plugin_forms.py`, `test_materials.py`, `test_mode_contract.py` — **155 passed**. `TestClient`: `POST /api/v1/calc/acrylic_medals` на дефолте формы — 200, cost 1786, price 2879, unit_price 287.9; `GET /api/v1/tool_schema/acrylic_medals` — 200, `calc_acrylic_medals`. Полный `python scripts/dev.py check` в этом круге не перезапускался: он пересобирает `docs/dashboard.md`, а точечный прогон и сверка призов закрывают критерии diff.

Замечания (сдачу не держат):

- `желательно` — в `get_param_schema` у `ribbon_id` default `RibbonV2WBLR`, а `calculate()` при отсутствии ключа ленту не добавляет (так и задумано для варианта «без ленты», это же пишет `get_tool_schema`). Дефолт формы и эталон тиража 10 ленту шлют, расхождение только у прямого вызова API без `ribbon_id`.
- `желательно` — клиентская цена ленты = розница из JSON × (1 + marginMaterial 0.66), не сама розница. На дефолте формы (10 шт, `RibbonV2WBLR`) лента даёт +200 ₽ к cost и +332 ₽ к price. Формула общая для материалов; на приёмке черновика её стоит сверить с ожиданием владельца.

## Найдено вне scope

- В `common.json` ключ `marginAcrilycPrizes` с опечаткой (`Acrilyc`) — не переименовывать в этой задаче.
- В `materials/presswall.json` в `cost_source` записана единица («руб/шт») вместо поставщика; у части акрила в `hardsheet.json` (например, `AcrylTrans3`) нет `cost_date`.

## Результат

- Ветка, PR или коммит: `task/pilot-acrylic-medals-calc` (локальные правки в worktree `..\insain-agent-pilot-acrylic-medals-calc`, без коммита — на ревью).
- Период: 2026-12-09 — 2026-12-10.
- Часы человека: —
- Работа агентов: Analyst (Opus 5.5), Implementer (Gemini 4 Hydrogen), Reviewer (Grok 4.7).
- Было / стало: расчёт слоёв акрила жил только внутри `acrylic_prizes.py`, калькулятора и формы `acrylic_medals` не было; вынесены общие слои в `calc_service/common/acrylic_layers.py`, добавлены каталог `ribbon.json` (10+20 лент), операция `SewRibbon` / `calc_sew_ribbon`, калькулятор `acrylic_medals.py`, JS формы `wp-plugin/forms/acrylic_medals.js`, спека `site/forms/specs/acrylic_medals.json` и тесты. Дополнительно для зелёного `make check` обновлены общие реестры `calc_service/materials/__init__.py`, `calc_service/tests/test_materials.py` (22 → 23 файла) и `calc_service/tests/test_mode_contract.py` (кейс `acrylic_medals`).
- Сделано:
  - Код расчёта, справочники, JS формы, спека конструктора и автотесты реализованы в ветке `task/pilot-acrylic-medals-calc`.
  - Дописки в общие файлы (внести при слиянии в `main` / завершении `Site ops`):
    - `docs/site/forms.md`: `| <URL черновика> (Акриловые медали, draft) | <id формы> CalcAcrylicMedals | acrylic_medals | API через \`insaincalc.calcApi\` (конструктор по эталону 79, read_file) |`
    - `BACKLOG.md` (C2): `C2 — акриловые медали и ленты (\`acrylic_medals\`, \`ribbon.json\`, \`SewRibbon\`): бэкенд, JS и спека формы готовы; форма на черновике — по итогам Site ops.`
- Чем проверено: `python scripts/dev.py check`, локальный API на порту 8011 (`acrylic_prizes` × 3 + `acrylic_medals` + `tool_schema`), `python scripts/ezfc_build_form.py site/forms/specs/acrylic_medals.json`, Node-прогон веток JS формы.
- Не сделано и почему: продовая часть (`deploy-api`, `deploy-wp-plugin`, сборка формы в WP на черновик, проверка формы 91 в проде и приёмка) относится к роли `Site ops` после `Reviewer`.
- Требуется решение: человек — слияние `task/pilot-acrylic-medals-calc` в `main` (`finish-task`). Ревью 1: принято, блокеров нет. После слияния — Site ops (деплой API и плагина, черновик формы, приёмка).
