# Этап 2. Бэкенд, данные, JS формы и JSON-спека (`Implementer`)

Часть skill `create-calc-with-form`. Правила роли — `docs/agents/roles/implementer.md`, работа идёт в worktree `..\insain-agent-<имя>` на ветке `task/<имя>` (`python scripts/dev.py wt-add <имя>`).

## 1. Данные и переиспользование каталогов (`calc_service/data/`)

1. Перед правкой данных ещё раз проверить существующие коды и наценки:

   ```powershell
   python scripts/calc_catalog_index.py --filter <ключевое_слово> --verbose
   ```

2. Новые материалы добавлять только в свой файл `calc_service/data/materials/<категория>.json` в формате JSON5 (`docs/data-formats.md`, подробный порядок переноса прайса — [.cursor/skills/import-supplier-price/SKILL.md](../import-supplier-price/SKILL.md)):
   - обязательны `title` (короткое название для UI и dropdown), `description` (полное имя для `materials[].name` в ответе API), `cost`, `cost_date` (`ГГГГ-ММ-ДД`), `cost_source` (поставщик/источник от владельца), плюс физические параметры (`size`, `density`, `thickness`, `weight`) либо наследование через `"Default"`;
   - сохранять существующие JSON5-комментарии; в Python никаких цен, наценок и сроков не хардкодить;
   - при создании **нового** файла `calc_service/data/materials/<категория>.json` зарегистрировать его в `calc_service/materials/__init__.py` и обновить счётчик файлов в `calc_service/tests/test_materials.py`.
3. Новое оборудование — в `calc_service/data/equipment/<категория>.json`; новую наценку `margin<Name>` или особый срок `baseTimeReady<Name>` — в `calc_service/data/common.json` (`docs/common-json-reference.md`; при параллельной разработке учитывать `docs/agents/parallel-protocol.md`).

## 2. Калькулятор и тесты (подэтап `new-calculator`)

1. Реализовать модуль `calc_service/calculators/<slug>.py`, регистрацию в `CALCULATORS` (`calc_service/calculators/__init__.py`) и тесты `calc_service/tests/test_calculators/test_<slug>.py` по шагам [.cursor/skills/new-calculator/SKILL.md](../new-calculator/SKILL.md).
2. **Обязательное переиспользование кода:**
   - раскрой листа и рулона — только через `calc_service/common/layout.py` (`layout_on_sheet`, `layout_on_roll`, `layout_on_roll_with_orientation`);
   - постпечатные операции, крепёж, упаковка, доставка — через `calc_service/common/process_tools.py`;
   - составное изделие (основа + печать/резка/гравировка/стикер) — вызов публичного метода существующего калькулятора (`TabletsCalculator().calculate(...)`, `StickerCalculator().calculate(...)` и т. п.), а не дублирование формул;
   - если общую логику приходится выносить из **боевого** калькулятора в `calc_service/common/<модуль>.py` — тесты боевого калькулятора (`test_<old>.py`) не трогать (`git diff main` пустой), снять и сравнить побайтно ответы 3+ контрольных запросов локального `POST /api/v1/calc/<old>` до и после выноса (записать в «Журнал передач»), а на проде замерить боевой расчёт до и после деплоя;
   - не импортировать приватные функции (`_имя`) из других модулей (`calc_service/AGENTS.md`).
3. **Режим производства `mode`:** строго 0-based (`0` — эконом, `1` — стандарт, `2` — экспресс) через хелперы `calc_service/calculators/base.py` (`parse_mode`, `calc_time_prepare`, `apply_mode_defects`, `pick_time_ready`) и `equipment.get_time_ready(mode)`. Кейс нового калькулятора обязательно добавить в `MODE_CONTRACT_CASES` в `calc_service/tests/test_mode_contract.py` (в `NON_STRICT_PRICE_EXCEPTIONS` — только если в задаче зафиксировано исключение подрядчика/логистики).
4. **Эталон формы и локальный API:**
   - в `calc_service/tests/test_calculators/test_<slug>.py` добавить константу `REF_FORM_DEFAULT` (проверяет `calc_service/tests/test_wp_plugin_forms.py`);
   - поднять локальный API (`python scripts/dev.py start calc`, для параллельного worktree задать свой `$env:CALC_PORT`), проверить `POST /api/v1/calc/<slug>` и `GET /api/v1/tool_schema/<slug>`, затем `python scripts/dev.py stop calc`.

## 3. Custom JS формы (`wp-plugin/forms/<slug>.js`)

Опора — `docs/ezfc-api-migration.md` и требования валидатора `validate_read_file_js` в `scripts/ezfc_build_form.py`.

1. Для новой формы с режимом `read_file` **не хардкодить числовые id элементов**:
   - числа и простые значения читать через `{{имя}}` (например, `{{numN}}`);
   - `dropdown`, `radio` и `checkbox` читать по имени через `__form_id__`:

     ```js
     function first(v) {
         return (v != null && typeof v === 'object') ? v[0] : v;
     }
     function optionIndex(v) {
         if (v == null || typeof v !== 'object' || v[0] == null || v[0] === '') return '';
         return v[0];
     }

     var qty = {{numN}};
     var matEl = ezfc_functions.get_element_id_by_name(__form_id__, 'dpdMaterial');
     var materialId = first(ezfc_functions.get_value_from(matEl, true)) || 'DEFAULT_CODE';
     var matIndex = optionIndex(ezfc_functions.get_value_from(matEl, true, false, { return_value: 'index' }));

     var modeEl = ezfc_functions.get_element_id_by_name(__form_id__, 'rdoModeProduction');
     var modeRaw = first(ezfc_functions.get_value_from(modeEl, true));
     var modeNum = Number(modeRaw);
     var mode = (modeRaw === '' || modeRaw == null || isNaN(modeNum)) ? 1 : modeNum;

     insaincalc.syncUrl({ numN: qty, dpdMaterial: matIndex, rdoModeProduction: mode });

     insaincalc.calcApi('SLUG', {
         quantity: Number(qty) || 1,
         material_id: materialId,
         mode: mode
     }).then(function (calcCost) {
         insaincalc.showResult(calcCost, qty, __form_id__);
     }).catch(function (err) {
         insaincalc.showError(err, __form_id__);
     });
     ```

2. **Опасные ошибки, которые запрещены:**
   - лишний, опечатанный или пробельный `{{…}}` (например `{{ numN }}` или неизвестное имя поля): ezFC заменяет такой скрипт на `return 0`, и форма перестаёт считать;
   - `modeRaw || 1` (съедает режим `mode = 0`);
   - прямое `[0]` на результате `get_value_from(..., { return_value: 'index' })` без проверки `typeof v === 'object'`: для скрытых полей (`ezfc-hidden`, `calculate_when_hidden="0"`) ezFC возвращает скаляр `0` вместо массива, и в URL (`syncUrl`) попадает неверный индекс `0`;
   - `querySelector`, чтение `select.options` из DOM, свой расчёт цены или прямой вывод в `.htmTime` / поля цен (вывод делает только `insaincalc.showResult`).
3. При наличии ветвлений, чекбоксов или радиопереключателей добавить unit-проверку `forms/<slug>.js` через `node -e` в `calc_service/tests/test_wp_plugin_forms.py` (по образцу `test_cards_js_*`).

## 4. JSON-спека формы для `scripts/ezfc_build_form.py`

1. Подготовить JSON-спеку формы (в файле по пути из `## Файлы` задачи, например `site/forms/specs/<slug>.json`). Схема поддерживается `scripts/ezfc_build_form.py` и шаблоном формы 79 (`scripts/ezfc_form_template_79.json`):
   - корень: `name` (название формы в ezFC, ≤ 300 символов), `slug`, `qty_element` (по умолчанию `numN`), `include_fileupload` (по умолчанию `true`), при необходимости `mode_options` и `mode_preselect`;
   - `fields`: список объектов в порядке UI сверху вниз (`name`, `type`: `numbers`/`num`, `dropdown`, `radio`, `checkbox`, `group`, `set`, `hidden`, `html`, `heading`, `fileupload`; `label`/`title`, `group` — по умолчанию `grpParam`, `required`, `value`/`min`/`max`/`precision`, `get`: `true` или имя GET-параметра, `get_check`: `index` для dropdown/checkbox и `value` для radio, `options` или `options_from`, `conditional`, `calculate`, `set`);
   - подтягивание опций из JSON-справочников через `options_from`: строка `"materials/puzzle.json:Puzzle"` или объект `{"file": "materials/hardsheet.json", "sections": ["PVCUnextStrong"], "include": [...], "exclude": [...], "prepend": [...], "append": [...]}`;
   - **условия показа (`conditional`):** в ezFC 2.14.0.2 для `dropdown`, `checkbox` и `radio` сравнение по `data-value` опции делается оператором `"operator": "selected"` (для чекбокса — `"value": "1"`). Оператор `equals` сравнивает числовое значение элемента, а `checked` в ezFC не существует — `scripts/ezfc_build_form.py` проверяет словарь операторов и падает на неверном;
   - **блок результата** (`grpCalc`, `grpPrice`, `grpTime`, `rdoModeProduction`, `sbtWeightTotal`, `grpMaterial`) и `cjsCalc` с `read_file` на `forms/<slug>.js` конструктор добавляет сам по эталону формы 79 — описывать их в `fields` не нужно;
   - скрытые расчётные поля задавать через `"type": "hidden"` или `"hidden": true` (конструктор ставит `data.hidden = "1"` и `calculate_when_hidden = "1"`, запрещённый `e_id = 10` не используется).
2. Проверить сборку пакета и валидацию `wp-plugin/forms/<slug>.js` локально:

   ```powershell
   python scripts/ezfc_build_form.py <путь_к_спеке.json> --out $env:TEMP\ezfc-build-<slug>.json
   ```

   Ожидается: строка `build: <Имя формы> (<slug>), элементов: …, опций: 192` и код выхода `0` (без ошибок валидации `{{…}}`, отсутствующих элементов и числовых id).

## 5. Проверка перед сдачей

1. Полный прогон:

   ```powershell
   python scripts/dev.py check
   ```

   Ожидается: код выхода `0`, `calc_service/tests` и `bot_service/tests` без `failed`.
2. Проверить `git status --short` и `git diff --stat main`, пройти чеклист «Перед сдачей» из `AGENTS.md`, обновить статус задачи (`ревью` при наличии `Reviewer`, иначе — к слиянию/проду) и «Журнал передач», подготовить промпт следующей сессии.
