# pilot-acrylic-medals-calc

Статус: заблокировано: человек
Сложность: высокая
Implementer: Gemini 4 Hydrogen High
Reviewer: Grok 4.7
Site ops: Opus 5.5
Почему: первый сквозной прогон `create-calc-with-form`; два контура (API + сборка формы на проде); вынос расчёта слоёв из боевого `acrylic_prizes` (форма 91) в общий модуль — полный трек с Reviewer.

## Цель

Калькулятор и форма ezFC **«Акриловые медали»** (`acrylic_medals`, C2 из `BACKLOG.md`): один или два слоя акрила (основа + накладка, склейка), круг 50/60/70/80 мм или свой размер, УФ-печать или лазерная гравировка, лента с кольцом. Акриловая часть считается общим модулем слоёв, вынесенным из `acrylic_prizes`, без изменения цен призов. Форма собрана конструктором по эталону 79 на черновике товара и принята владельцем.

## Контекст и ссылки

- `.cursor/skills/create-calc-with-form/SKILL.md` и этапы `backend.md` (Implementer), `form.md` (Site ops).
- `calc_service/calculators/acrylic_prizes.py` — расчёт слоёв (`LaserCalculator` + `UVPrintCalculator` + `calc_uv_gluing`), источник для выноса; `calc_service/tests/test_calculators/test_acrylic_prizes.py` — эталоны призов.
- `calc_service/calculators/laser.py` — `is_cut_laser.len_cut` (длина реза круга задаётся явно), `is_grave_fill`.
- `calc_service/data/materials/hardsheet.json` (`AcrylTrans3`, `AcrylTrans5`, `AcrylWhite3`, `AcrylColor3`), `calc_service/data/common.json` (`marginAcrilycPrizes`, `marginOperation`).
- `scripts/ezfc_build_form.py` (`options_from` с `include`, `conditional`, `get`/`get_check`, `include_fileupload`), `scripts/ezfc_build_apply.php`, `wp-plugin/forms/acrylic_prizes.js` — образец JS.
- Скан `python scripts/calc_catalog_index.py` (06.12.2026): лент для медалей и колец в базе нет; `misc.json` пуст; `tape.json` — только клейкие ленты.
- Остальное не открывать.

## Решения интервью (06.12.2026)

- **Переиспользование:** новый калькулятор `acrylic_medals`. Расчёт слоёв акрила выносится из `acrylic_prizes.py` в общий модуль `calc_service/common/acrylic_layers.py` (публичная функция `calc_acrylic_layers(quantity, layers, mode)`); `acrylic_prizes` и `acrylic_medals` вызывают её. Slug, `get_param_schema`, `get_tool_schema`, `get_options` и цены `acrylic_prizes` не меняются (форма 91 боевая).
- **Слои:** 1 слой — основа с нанесением; 2 слоя (чекбокс) — основа + накладка меньшего или равного размера, нанесение на накладке, склейка `calc_uv_gluing` как в призах.
- **Геометрия:** круг 50 / 60 / 70 / 80 мм (длина реза `π·d`) или свой размер ширина × высота 40–150 мм (длина реза — авто в `laser`). Тираж 1–1000, по умолчанию 10.
- **Акрил:** `AcrylTrans3` (по умолчанию), `AcrylTrans5`, `AcrylWhite3`, `AcrylColor3` — для основы и накладки.
- **Нанесение (одно на изделие):** УФ-печать с лица (по умолчанию), УФ-печать с оборота, УФ-печать с двух сторон — на всю площадь слоя; лазерная гравировка заливкой — доля площади слоя `acrylicMedalsGraveFill = 0.5` из `common.json`. Варианта «без нанесения» нет.
- **Лента и кольцо:** выбор ленты из справочника или «Без ленты»; при ленте на каждую медаль добавляется металлическое кольцо. Позиции раскладываются по категориям (`docs/data-formats.md`, «Цены поставщиков»): ленты — новый файл `calc_service/data/materials/ribbon.json` (группы по виду ленты), кольца — `calc_service/data/materials/attachment.json`, группа `Attachment`; у каждой позиции `cost`, `cost_date`, `cost_source`, `description`, `title`, `weight`. **Виды и цены лент и колец пришлёт владелец — до этого Implementer не стартует.**
- **Наценка и режимы:** новый ключ `marginAcrylicMedals: 0.0` в `common.json`; собственное производство, стандартный контракт `mode` 0/1/2 (`docs/migration-guide.md`), `price(0) < price(1) < price(2)`; лента и кольцо — материал без зависимости от `mode`.
- **Форма:** эталон 79, загрузка макета (необязательная), черновик нового товара «Акриловые медали» (`draft`, 404 гостям).

## Scope

- **В git (Implementer):**
  - `calc_service/common/acrylic_layers.py` — вынос расчёта слоёв из `acrylic_prizes.py`; `acrylic_prizes.py` — тонкая обёртка над ним.
  - `calc_service/data/materials/ribbon.json` — ленты, `calc_service/data/materials/attachment.json` — кольца (только новые позиции) по прайсу владельца; `calc_service/data/common.json` — `marginAcrylicMedals`, `acrylicMedalsGraveFill`.
  - `calc_service/calculators/acrylic_medals.py` + регистрация в `calc_service/calculators/__init__.py`; `calc_service/common/acrylic_layers.py` вызывается со слоями, собранными из параметров формы; лента и кольцо — `material_line()`.
  - `calc_service/tests/test_calculators/test_acrylic_medals.py`: эталоны на тиражах 10 и 100 (сверка `cost`, `price`, `unit_price`); круг и свой размер; 1 и 2 слоя; каждое нанесение; с лентой и без; `price(0) < price(1) < price(2)`; обязательные поля и `materials` с `code`/`name`/`title`; `get_options`, `get_tool_schema`; негативные тесты с русским текстом (размер вне 40–150, тираж вне 1–1000, накладка больше основы, неизвестные `material_id`/`ribbon_id`/`decor`).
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
| `dpdRibbon` | `dropdown` | `ribbon_id` | первая опция «Без ленты» (`""`) + все группы `materials/ribbon.json`; по умолчанию первая лента | `dpdRibbon` / `index` | при ленте API добавляет кольцо из `materials/attachment.json:Attachment` на каждую медаль |
| `rdoModeProduction` | `radio` | `mode` | шаблон 79 (`0`, `1` по умолчанию, `2`) | `rdoModeProduction` / `value` | внутри `grpTime` |
| загрузка макета | `fileupload` | — | `include_fileupload: true` | — | необязательная |

Блок результата — шаблон 79 (`grpCalc`, `grpPrice`, `grpTime`, `sbtWeightTotal`, `grpMaterial`) без изменений.

## Файлы

- `calc_service/common/acrylic_layers.py`
- `calc_service/calculators/acrylic_prizes.py` (только перевод на общий модуль, без изменения контракта и цен)
- `calc_service/calculators/acrylic_medals.py`
- `calc_service/calculators/__init__.py`
- `calc_service/data/materials/ribbon.json`
- `calc_service/data/materials/attachment.json` (только новые позиции колец)
- `calc_service/data/common.json` (только `marginAcrylicMedals`, `acrylicMedalsGraveFill`)
- `calc_service/tests/test_calculators/test_acrylic_medals.py`
- `wp-plugin/forms/acrylic_medals.js`
- `site/forms/specs/acrylic_medals.json`

## Не-scope

- Изменение slug, параметров, цен и формы 91 `acrylic_prizes`; правка `laser.py` и `uv_print.py`.
- Комбинация УФ-печати и гравировки на одном изделии; более двух слоёв; нанесение на основе при двух слоях.
- Отверстие под кольцо в длине реза; упаковка медалей.
- Публикация товара (`publish`) без отдельного решения владельца на приёмке.
- Калькуляторы C1, C3–C11 из `BACKLOG.md`.

## Критерии приёмки

- [ ] `python -m pytest calc_service/tests/test_calculators/test_acrylic_prizes.py -q` — `passed`, `failed` нет; `git diff main -- calc_service/tests/test_calculators/test_acrylic_prizes.py` — пусто (эталоны призов не тронуты).
- [ ] Ответы `POST /api/v1/calc/acrylic_prizes` на локальном API для 3 запросов (дефолт формы 91; 2 слоя с УФ и склейкой; гравировка, `mode=2`), снятые до выноса и после, совпадают побайтно по `cost`, `price`, `time_hours`, `time_ready` (сравнение приложено в «Журнал передач»).
- [ ] `python -m pytest calc_service/tests/test_calculators/test_acrylic_medals.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`, `failed` нет.
- [ ] Тест в `test_acrylic_medals.py`: 1 слой, без ленты — `cost` равен `cost` у `calc_acrylic_layers` с теми же слоями; с лентой — больше ровно на стоимость ленты и кольца на тираж.
- [ ] Локальный API: `POST /api/v1/calc/acrylic_medals` и `GET /api/v1/tool_schema/acrylic_medals` — HTTP 200, ответ содержит `cost`, `price`, `unit_price`, `time_hours`, `time_ready`, `weight_kg`, `materials` (с `code`, `name`, `title`), `share_url`.
- [ ] `python scripts/ezfc_build_form.py site/forms/specs/acrylic_medals.json --out $env:TEMP\acrylic-medals-pkg.json` — без ошибок, в пакете 13 полей из таблицы маппинга.
- [ ] Боевой API после деплоя: `POST https://insain.ru/api/v1/calc/acrylic_medals` на дефолтах формы — HTTP 200, `price` равен эталону теста тиража 10; `POST https://insain.ru/api/v1/calc/acrylic_prizes` на дефолтах формы 91 — `price` равен замеру до деплоя.
- [ ] `curl.exe -s -o NUL -w "%{http_code}" <URL черновика>` без cookies — `404`.
- [ ] На черновике (вход админом): в Network `POST /api/v1/calc/acrylic_medals` — 200; в консоли нет ошибок `insaincalc`/`ezfc`; блок результата по эталону 79; GET-ссылка восстанавливает все поля таблицы; смена `dpdShape`, `dpdMaterial`, `dpdDecor`, `ckbTwoLayers`, `dpdMaterialTop`, `dpdRibbon`, `rdoModeProduction` пересчитывает цену и материалы; поля накладки и своего размера показываются только по условиям.
- [ ] Владелец принял форму через `AskQuestion`; товар остаётся `draft` до его отдельного решения.

## Проверки

- [ ] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Боевой калькулятор: вынос слоёв из `acrylic_prizes` может сдвинуть цены формы 91 — защищают неизменные тесты призов, побайтная сверка ответов до/после и проверка боевой формы 91 после деплоя. Откат — `infra/deploy.sh` на предыдущий коммит (`deploy-api`).
- Цены лент и колец: только из прайса владельца с `cost_date`, `cost_source`; заглушки и выдуманные цены запрещены.
- Общий файл `common.json`: правка в своей ветке, слияние по `lock merge` (`docs/agents/parallel-protocol.md`); пересечение с `todo/supplier-parser.md` (может писать в `common.json`).
- Прод: только новая форма и `draft`-товар; боевые формы и опубликованные товары не трогаются.

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату
[docs/agents/workflow.md](../docs/agents/workflow.md). Замечания ревью — ниже, в «Ревью N».

- 2026-12-06 — Analyst, Opus 5.5 — интервью по `create-calc-with-form` проведено, спецификация и маппинг заполнены — дальше человек (прайс лент и колец), затем Analyst → `черновик` → Implementer.

```
Блокер: нет видов и цен лент для медалей и металлических колец — в calc_service/data их нет (скан calc_catalog_index.py 06.12.2026).
Пробовал: python scripts/calc_catalog_index.py; rg по calc_service на «лент|ribbon|medal» — только клейкие ленты tape.json.
Гипотеза: позиции закупаются у поставщика лент; прайс есть у владельца.
Вопрос: для каждой ленты — название, ширина, цвет/принт, цена за шт или за м и длина на медаль, вес, поставщик, дата прайса; для кольца — то же (тип, диаметр, цена за шт).
Следующая сессия: Analyst, модель Grok 4.7 — вписать позиции в «Решения интервью», статус `черновик`.
```

## Найдено вне scope

- В `common.json` ключ `marginAcrilycPrizes` с опечаткой (`Acrilyc`) — не переименовывать в этой задаче.

## Результат

- Ветка, PR или коммит:
- Период:
- Часы человека:
- Работа агентов:
- Было / стало:
- Сделано:
- Чем проверено:
- Не сделано и почему:
- Требуется решение:
