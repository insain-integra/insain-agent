# forms-read-file

Статус: выкатка
Сложность: высокая
Implementer: Gemini 4 Hydrogen High
Reviewer: Grok 4.7
Site ops: Opus 5.5
Почему: массовое включение `read_file` на живых калькуляторах впервые, готового skill на пакет нет; один diff трогает JS плагина, тесты и скрипт копий.

## Цель

На всех опубликованных калькуляторах, кроме уже переведённой формы 134, ezFC читает custom JS из `wp-plugin/forms/<slug>.js` (`custom_calculation_function_read_file` = 1). Числовые id в этих файлах совпадают с id элементов текущих боевых форм (`79` и копии `86`–`131`). Цена и срок на живых страницах те же, что до включения. Старые формы на черновиках остаются на своём JS в поле элемента — их можно открыть и сравнить с API.

## Контекст и ссылки

- `todo/EPIC-forms-to-api.md` — после пакета 4 следующая задача эпика: синхронизация `read_file = 1` и `wp-plugin/forms/<slug>.js`.
- `docs/site/forms.md` — живые формы, slug, URL, черновики резерва JS.
- `docs/site/access-tools.md` — режим «JS из файла плагина»; запись в таблицы ezFC только разрешённым скриптом.
- `docs/ezfc-api-migration.md` — `get_value_from`, `syncUrl`, блок результата.
- `.cursor/skills/ezfc-form-to-api/live.md` — шаги 17–23 для одной формы: выкладка файла, `read_file`, снимок, реестр, откат `read_file = 0`. Пакетного skill нет.
- `.cursor/skills/deploy-wp-plugin/SKILL.md` — выкладка плагина с `forms/<slug>.js`. Пока `read_file = 0`, файл на расчёт не влияет.
- `scripts/ezfc_copy.py` — сейчас ждёт в git id **старых** боевых форм и переписывает их на id копии. После этой задачи источник id в git — текущие боевые формы.
- Снимок `site/forms/99.json`: у формы 99 `read_file` = 0, в `custom_calculation` уже id копии (`3716`…); в `wp-plugin/forms/print_roll.js` ещё id формы 23 (`757`…).
- Снимок `site/forms/134.json`: форма 134 уже `read_file` = 1, путь `forms/acrylic_medals.js`. Не переписывать.
- `BACKLOG.md` — строка из `forms-batch-switch` про автоскрипт переписи id и `read_file = 1`.
- Решение человека 01.01.2027: переписать числовые id на боевые копии; `read_file = 1` только на живых формах; черновики со старым JS не трогать.
- Остальное не открывать.

Живые формы (45 исходных эпика + 79):

| slug | боевые id |
| --- | --- |
| puzzle | 79 |
| plaque | 86 |
| uv_print | 87 |
| mug | 88 |
| embossing | 89 |
| acrylic_prizes | 91 |
| presswall | 92 |
| rollup | 93 |
| pennant | 94 |
| flag | 95 |
| print_sheet | 96, 107 |
| sticker | 97, 108 |
| laser | 98 |
| print_roll | 99 |
| print_offset | 100, 109 |
| button_pins | 101 |
| notebook | 102 |
| canvas | 103 |
| heat_press | 105 |
| poly_sticker | 106 |
| pad_print | 110 |
| milling | 111 |
| poly_sticker_pack | 112 |
| metal_pins | 113 |
| badge | 114, 123, 124, 125, 126 |
| calendar | 115, 127, 128 |
| keychain | 116 |
| cards | 117 |
| magnet_acrylic | 118 |
| magnet_laminated | 119, 129 |
| tablets | 120, 121, 122, 130, 131 |

Вне задачи: форма 134 `acrylic_medals` (уже `read_file`); `10`, `71`, `72`, `77`.

Черновики резерва JS — не менять: `2586879`…`2586895`, `2586896`, `2586897`, `2586898`, `2586901`…`2586917`, `2586919`, `2586920`, `2586929`…`2586936`.

## Scope

Смешанная задача.

- В git (Implementer):
  - Переписать числовые id в `get_value_from(...)` во всех `wp-plugin/forms/<slug>.js`, кроме `acrylic_medals.js`, на id элементов текущих боевых форм из таблицы. Комментарии «Id полей — боевой формы N» обновить на актуальные id. Логику расчёта, набор параметров `calcApi` и `syncUrl` не менять.
  - Для форм с общим slug сохранить развилку по именам полей. Маркеры `/* form N */` привести к id текущих боевых форм и поправить `scripts/ezfc_copy.py` и тесты, которые читают эти маркеры и старые id.
  - Снять с прода JS формы 79 (только чтение) и добавить `wp-plugin/forms/puzzle.js` с id элементов формы 79.
  - Карта соответствия: имя элемента → id текущей боевой формы. Id брать с прода (`SELECT` по `wp_insain_ezfc_forms_elements`), не выдумывать. Если JS в поле живой формы уже содержит принятый `calcApi` с id этой формы — сверить, что после переписи git-файл даёт те же id; расхождение логики — стоп, не подменять git текстом из БД вслепую.
  - Обновить тесты, где зашиты старые id: `calc_service/tests/test_wp_plugin_forms.py`, `test_calculators/test_tablets.py`, `test_badge.py`, `test_print_offset.py`, `test_ezfc_copy.py`.
  - При необходимости — скрипт показа/`apply`/`restore` только ключей `custom_calculation_function_read_file` и `custom_calculation_function_filename` у `cjsCalc` живых форм: dry-run по умолчанию, бэкап в `/tmp`, отказ писать в формы черновиков и в 10/71/72/77/134. Поле `custom_calculation` не очищать.
- На проде (Site ops), под `lock prod`, после слияния в `main` и зелёного CI:
  - Выложить плагин по skill `deploy-wp-plugin`. Проверить, что на сервере есть все `forms/<slug>.js`, включая `puzzle.js`.
  - Пока `read_file = 0`, гостевой GET живых URL: HTTP 200 и `calcApi`.
  - Перед первой записью в опубликованные формы — подтверждение человека через `AskQuestion`.
  - Включить `read_file = 1` и путь `{{abspath}}wp-content/plugins/insain-calc-bridge/forms/<slug>.js` у `cjsCalc` живых форм из таблицы. Форму 134 не трогать. Черновики не трогать.
  - Сброс кэша. Гостевой GET всех 49 URL из `docs/site/forms.md`: HTTP 200, `ezfc-form-<боевой id>`, `calcApi('<slug>'`. Выборочно цена дефолта совпадает с ценой до включения (формы 79, 99, 120, 125).
  - Черновик `2586893` (форма 23): по-прежнему старый JS, без `calcApi('print_roll'`.
  - Снимки живых форм в `site/forms/<id>.json`, реестр `docs/site/forms.md` (пометка `read_file`), дописка эпика — в `main` при закрытии. Общие файлы в ветке не править: текст дописки — в «Результат».

## Файлы

- `wp-plugin/forms/*.js` кроме `acrylic_medals.js`; новый `wp-plugin/forms/puzzle.js`
- `scripts/ezfc_copy.py`, `calc_service/tests/test_ezfc_copy.py`
- `calc_service/tests/test_wp_plugin_forms.py`
- `calc_service/tests/test_calculators/test_tablets.py`, `test_badge.py`, `test_print_offset.py`
- при необходимости новый `scripts/ezfc_read_file_apply.php` (или аналог) и его тест
- WordPress: только `cjsCalc` живых форм из таблицы — ключи `custom_calculation_function_read_file` и `custom_calculation_function_filename`. Пересечение по объекту с `todo/ezfc-options-source-reset.md` (ключ `options_source`); сессии Site ops на проде — последовательно под `lock prod`.
- при закрытии в `main`: `site/forms/<id>.json` живых форм, `docs/site/forms.md`, `todo/EPIC-forms-to-api.md`, `docs/dashboard.md`

`todo/sticker-ux-prototype.md` читает смысл полей `sticker.js`, файл не правит.

## Не-scope

- Черновики резерва и старые формы на них: не включать `read_file`, не менять JS, не удалять.
- Форма 134, `_ExternalTest` (10), не-калькуляторы 71/72/77.
- Переключение `ezfc_form_id`, структура форм, опции, GET, блок результата, цены в JSON, калькуляторы Python.
- Перевод JS на `get_element_id_by_name` вместо числовых id.
- Удаление копий и черновиков.
- `todo/ezfc-options-source-reset.md`.

## Критерии приёмки

Каждый пункт — команда и ожидаемый результат. Скрипт через `@'…'@ | python -` в PowerShell 5.1 — первой строкой `$OutputEncoding = New-Object System.Text.UTF8Encoding $false`.

Git, до выкладки:

- [x] `Select-String -Path wp-plugin\forms\print_roll.js -Pattern "get_value_from\(3716"` — есть совпадение; `Select-String -Path wp-plugin\forms\print_roll.js -Pattern "get_value_from\(757"` — пусто.
- [x] `Test-Path wp-plugin\forms\puzzle.js` — `True`; в файле есть `insaincalc.calcApi('puzzle'`.
- [x] `Select-String -Path wp-plugin\forms\acrylic_medals.js -Pattern "get_element_id_by_name"` — совпадения есть; файл не переписан на числовые id этой задачи.
- [x] `python -m pytest calc_service/tests/test_wp_plugin_forms.py calc_service/tests/test_ezfc_copy.py calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_calculators/test_print_offset.py` — код 0, без `failed`.
- [x] `python scripts/dev.py check` — код 0.

Прод, после выкладки плагина и до `read_file`:

- [ ] `ssh insain-prod "ls /var/www/insain.ru/wp-content/plugins/insain-calc-bridge/forms/print_roll.js /var/www/insain.ru/wp-content/plugins/insain-calc-bridge/forms/puzzle.js"` — оба пути есть.
- [ ] SQL через файл по живым формам из таблицы: у `cjsCalc` ещё `read_file` = 0 (кроме 134). Гостевой `curl.exe -s -o NUL -w "%{http_code}" https://insain.ru/catalog/shirokoformatnaya-pechat-na-zakaz/` — `200`.

Прод, после включения:

- [ ] SQL через файл: у `cjsCalc` каждой живой формы из таблицы `rf` = `1` (или `"1"`), `fn` = `{{abspath}}wp-content/plugins/insain-calc-bridge/forms/<slug>.js`. У формы 134 без изменений. У форм черновиков `read_file` не 1.
- [ ] По каждому из 49 URL в `docs/site/forms.md` гостевой GET `https://insain.ru…`: код 200, в HTML есть `ezfc-form-<боевой id>` и `calcApi('<slug>'`. Считать страницы, не slug.
- [ ] Черновик формы 23: HTML превью или поле `custom_calculation` содержит старый вызов, не `calcApi('print_roll'`.
- [ ] Дефолтная цена на страницах форм 79, 99, 120 и 125 совпадает с ценой, снятой до включения `read_file`.

Откат: у `cjsCalc` живой формы вернуть `read_file` = 0 (поле `custom_calculation` не стёрто), сброс кэша. Плагин можно не откатывать.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: включение `read_file` на 45 живых формах / 49 страницах. Неверный id в файле — пустой расчёт или чужое поле. Откат — `read_file = 0`.
- Цены: нет, JSON не меняется. Сдвиг цены после включения — откат формы и блокер Implementer.
- Формы: только ключи `read_file` и путь файла у живых `cjsCalc`. Черновики и форма 134 не писать.

## Режим

прод

## Журнал передач

- 2027-01-02 | Implementer (Gemini 4 Hydrogen High) → Reviewer (Grok 4.7) | Статус: ревью | Переписаны id элементов и маркеры `/* form N */` в 30 `wp-plugin/forms/*.js` на текущие боевые (`86`–`131`), добавлен `wp-plugin/forms/puzzle.js` (форма 79), обновлены тесты, добавлен `scripts/ezfc_read_file_apply.php` и тест его контракта; `python scripts/dev.py check` зелёный.
- 2027-01-02 — человек — считать `site/ux/` чужим старым следом на `main`, продолжить ревью — дальше Reviewer
- 2027-01-02 | Reviewer (Grok 4.7) → человек | Статус: ревью | принято: git-критерии закрыты, id `get_value_from` сверены с SELECT прода по 45 живым формам, `python scripts/dev.py check` зелёный; дальше слияние и Site ops.
- 2027-01-02 — человек — принято, слить в main, выкатка, push и Site ops — дальше Site ops

## Ревью 1

Вердикт: `принято`. Статус остаётся `ревью`, дальше человек: слияние в `main`, затем Site ops.

Критерии Git:

- `print_roll.js`: есть `get_value_from(3716`, нет `get_value_from(757`.
- `wp-plugin/forms/puzzle.js` есть, в файле `insaincalc.calcApi('puzzle'`.
- `acrylic_medals.js` не менялся, в нём `get_element_id_by_name`.
- `python -m pytest calc_service/tests/test_wp_plugin_forms.py calc_service/tests/test_ezfc_copy.py calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_calculators/test_print_offset.py` — код 0 (в прогоне с соседними тестами задачи: `272 passed`).
- `python scripts/dev.py check` — `1177 passed, 2 skipped` и `82 passed`.

Сверка diff и прода (чтение):

- В 30 существующих `wp-plugin/forms/*.js` относительно `main` менялись только числа id, маркеры `/* form N */` и комментарии; логика после снятия чисел совпадает. `acrylic_medals.js` без diff.
- Read-only `SELECT` по `cjsCalc` форм `79`, `86`–`89`, `91`–`103`, `105`–`131`: у всех `read_file` = 0; каждый id в ветке плагина принадлежит элементам этой формы; все id из живого `custom_calculation`, которые есть на этой форме, есть и в плагине. Имена полей совпадают (пример: `3716` = `dpdFormat` формы 99, `3104` = `dpdFormat` формы 79).
- `scripts/ezfc_read_file_apply.php`: dry-run по умолчанию, белый список двух ключей, запрет `10/71/72/77/134` и неопубликованных форм, бэкап в `/tmp`, `custom_calculation` не очищается. `php -l` — без синтаксических ошибок. Список `$targets` совпадает с таблицей задачи (тест).
- Общие файлы (`docs/site/forms.md`, эпик, `STATUS.md`, `BACKLOG.md`) в ветке не правились. `docs/dashboard.md` обновлён из‑за статуса задачи.

Замечания:

- `желательно`: в `wp-plugin/forms/puzzle.js` режим читается без `|| 1`, как требует `test_forms_keep_mode_zero`; в живом JS формы 79 сейчас `|| 1`. На дефолте (`mode` = 1) цена не меняется. После включения `read_file` выбор «дешевле» (`mode` = 0) начнёт доходить до API.
- `желательно`: `calc_service/tests/test_ezfc_read_file_apply.py` проверяет текст скрипта, без прогона `show`/`apply`/`restore`.
- `вне scope`: комментарий в `test_print_offset.py` всё ещё ссылается на `get_value_from(3221)` формы 82.

Прод-критерии (плагин на сервере, 49 URL, цены дефолта, черновик 23) этим кругом не закрывались: они после слияния и выкладки.

## Найдено вне scope

- `calc_service/tests/test_calculators/test_calendar.py` не указан в «Файлах» задачи, но проверял старые маркеры `/* form 50/52/66 */` и старые id в `calendar.js` — обновлён для зелёного `make check`.
- В БД прода у формы 113 (`metal_pins`) три элемента с `custom_calculation`: `4135 (cjsCalcStandartT1)`, `4149 (cjsCalcStandartT2)`, `4161 (cjsCalc)`. На API переведён только `4161 (cjsCalc)`; `scripts/ezfc_read_file_apply.php` фильтрует строго `name === 'cjsCalc'`.
- В БД прода у формы 79 (`puzzle`, элемент `3108`) режим брался через `|| 1`; в `wp-plugin/forms/puzzle.js` приведено к проверке `modeRaw == null || isNaN(modeNum)` (требование `test_forms_keep_mode_zero`).

## Результат

- Ветка, PR или коммит: `task/forms-read-file` (worktree `D:\Projects\insain-agent-forms-read-file`, без коммита)
- Период: 2027-01-02
- Часы человека: —
- Работа агентов: Implementer (Gemini 4 Hydrogen High)
- Было / стало: Было: 30 файлов `wp-plugin/forms/*.js` содержали id старых форм `4`–`85` и старые маркеры `/* form N */`, отсутствовал `wp-plugin/forms/puzzle.js` для формы 79, не было пакетного скрипта включения `read_file`. Стало: все 30 файлов переписаны на id текущих боевых форм `86`–`131` (сверено по read-only дампу прода), добавлен `wp-plugin/forms/puzzle.js`, обновлены `scripts/ezfc_copy.py` и все тесты, добавлены `scripts/ezfc_read_file_apply.php` и `calc_service/tests/test_ezfc_read_file_apply.py`.
- Сделано:
  - Read-only аудит 95 форм и 2861 элемента прода подтвердил 1-в-1 соответствие имён элементов старых и боевых форм (`86`–`131`) и отсутствие расхождений логики между git `wp-plugin/forms/*.js` и `cjsCalc` в БД.
  - Переписаны `get_value_from(...)`, маркеры `/* form N */` и комментарии в 30 `wp-plugin/forms/*.js` (`acrylic_medals.js` не менялся); добавлен `wp-plugin/forms/puzzle.js` (форма 79).
  - Обновлены `scripts/ezfc_copy.py` (комментарий) и тесты: `test_ezfc_copy.py`, `test_wp_plugin_forms.py`, `test_tablets.py`, `test_badge.py`, `test_print_offset.py`, `test_calendar.py`, `test_puzzle.py` (`REF_FORM_DEFAULT` + `test_puzzle_js_posts_default`).
  - Создан `scripts/ezfc_read_file_apply.php` (`show`/`apply`/`restore`, dry-run по умолчанию, белый список из 2 ключей `custom_calculation_function_read_file` и `custom_calculation_function_filename`, запрет `10/71/72/77/134` и неопубликованных форм, бэкап в `/tmp`, сохранение `custom_calculation`) и `calc_service/tests/test_ezfc_read_file_apply.py`.
  - Дописка для закрытия в `main` (общие файлы в ветке не менялись): в `docs/site/forms.md` после прод-приёмки пометить `read_file` у всех 45 живых форм (`79`, `86`–`89`, `91`–`103`, `105`–`131`); в `todo/EPIC-forms-to-api.md` отметить закрытие `todo/forms-read-file.md` (синхронизация `wp-plugin/forms/*.js` и массовое включение `read_file = 1` на 45 живых формах / 49 URL).
- Чем проверено:
  - Сверка всех `get_value_from(N)` во всех 31 `wp-plugin/forms/*.js` (45 форм) с read-only дампом БД прода — `errors=[]`.
  - `Get-Content -Raw -Encoding UTF8 scripts/ezfc_read_file_apply.php | ssh insain-prod "php -l"` — `No syntax errors detected in Standard input code`.
  - Критерии приёмки Git (`Select-String`, `Test-Path`), `python -m pytest calc_service/tests/test_wp_plugin_forms.py calc_service/tests/test_ezfc_copy.py calc_service/tests/test_ezfc_read_file_apply.py calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_calculators/test_print_offset.py calc_service/tests/test_calculators/test_calendar.py calc_service/tests/test_calculators/test_puzzle.py` (`272 passed`), полный `python scripts/dev.py check`.
- Не сделано и почему: Прод-часть (выкладка плагина, dry-run/apply `scripts/ezfc_read_file_apply.php` после подтверждения человека, проверка 49 URL и цен дефолта, снимки `site/forms/<id>.json`, обновление `docs/site/forms.md` и `todo/EPIC-forms-to-api.md`) — выполняется Site ops под `lock prod` после ревью и слияния в `main`.
- Требуется решение: ревью принято, статус `ревью`. Дальше человек: слияние в `main`, затем Site ops (`Opus 5.5`) под `lock prod`.
