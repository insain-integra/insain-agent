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

- [x] `ssh insain-prod "ls /var/www/insain.ru/wp-content/plugins/insain-calc-bridge/forms/print_roll.js /var/www/insain.ru/wp-content/plugins/insain-calc-bridge/forms/puzzle.js"` — оба пути есть.
- [x] SQL через файл по живым формам из таблицы: у `cjsCalc` ещё `read_file` = 0 (кроме 134). Гостевой `curl.exe -s -o NUL -w "%{http_code}" https://insain.ru/catalog/shirokoformatnaya-pechat-na-zakaz/` — `200`.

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
- 2027-01-02 — человек — Site ops на Opus 5.6 (`claude-opus-5-6-medium`), Opus 5.5 недоступен — дальше Site ops
- 2027-01-02 | Site ops (Opus 5.6) → человек | Статус: заблокировано: человек | Плагин с `cfd8661` выложен, 49 из 49 страниц отвечают при `read_file` = 0, цены дефолта 79/99/120/125 сняты, в таблицы ezFC не писали. Блокер: включать весь пакет нельзя — на форме 120 `tablets.js` уходит в ветку формы 131, API отвечает 400. Пробовал: расчёт по файлам плагина в памяти браузера на 48 страницах — запрос совпал на 47, не совпал на форме 120. Гипотеза: развилка `isShields` смотрит на поле `mtxCut`, а оно есть и у 120 (4357), и у 131 (4726). Вопрос: какой вариант из «Результат Site ops». Следующая сессия при варианте 1: Implementer, модель Gemini 4 Hydrogen High.
- 2027-01-02 — человек — исправить `tablets.js`, ревью, выкладка, затем включить все 45 форм — дальше Implementer
- 2027-01-02 — человек — пересобрать дашборд, закоммитить задачу, запушить, создать worktree и запустить Implementer — дальше Implementer
- 2027-01-02 | Implementer (Gemini 4 Hydrogen High) → Reviewer (Grok 4.7) | Статус: ревью | Исправлена развилка `isShields` в `wp-plugin/forms/tablets.js` (`!get_element_id_by_name(__form_id__, 'dpdTypeCut')` по сверке с живыми полями 120/131), добавлен тест `test_tablets_js_form120_posts_default` в `test_tablets.py`, `python scripts/dev.py check` зелёный.
- 2027-01-02 | Reviewer (Grok 4.7) → человек | Статус: ревью | принято: блокер формы 120 закрыт — `isShields` требует `mtxCut` и отсутствие `dpdTypeCut`; SELECT прода: `dpdTypeCut` только у 120 (`4358`), `mtxCut` у 120 (`4357`) и 131 (`4726`); без новой развилки форма 120 снова шлёт width/height 0; `python scripts/dev.py check` — `1178 passed, 2 skipped` и `82 passed`; дальше слияние, повторная выкладка плагина и Site ops.
- 2027-01-02 — человек — принято: слить в main, запушить, после зелёного CI повторная выкладка плагина — дальше Site ops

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

## Ревью 2

Вердикт: `принято`. Статус остаётся `ревью`, дальше человек: слияние в `main`, повторная выкладка плагина, затем Site ops.

Смотрелся только незакоммиченный diff после «Ревью 1»: `wp-plugin/forms/tablets.js`, `calc_service/tests/test_calculators/test_tablets.py`, `todo/forms-read-file.md`, `docs/dashboard.md`. Перепись id первого круга повторно не разбиралась.

Блокер Site ops (форма 120):

- В `tablets.js` условие `isShields`: есть `mtxCut` и нет `dpdTypeCut`. Комментарий развилки обновлён. Ветки 120/121/122/130/131 и набор `calcApi` не менялись.
- Read-only `SELECT` по элементам форм `120`, `121`, `122`, `130`, `131`: `mtxCut` есть у 120 (`4357`) и 131 (`4726`); `dpdTypeCut` только у 120 (`4358`); `dpdFormat` только у 130 (`4700`); `dpdProfile` только у 121 (`4431`); `inpText` только у 122 (`4458`). На форме 120: `4353` = `numW`, `4354` = `numH`. У `cjsCalc` форм 120 (`4386`) и 131 (`4732`) `read_file` = 0.
- Со старым условием (только `mtxCut`) тот же прогон формы 120 в Node уходит в ветку 131 и шлёт `width`/`height` 0 — как в отчёте Site ops. С новым условием `test_tablets_js_form120_posts_default` ждёт `REF_FORM_DEFAULT` (цена эталона `12754`).
- `test_tablets_js_form68_posts_default` по-прежнему отдаёт форме 131 только `mtxCut` (`4726`) и без `dpdTypeCut` — ветка шильдов сохраняется.

Критерии Git (повтор):

- `print_roll.js`: есть `get_value_from(3716`, нет `get_value_from(757`.
- `wp-plugin/forms/puzzle.js` есть, в файле `insaincalc.calcApi('puzzle'`.
- `acrylic_medals.js`: есть `get_element_id_by_name`.
- `python -m pytest calc_service/tests/test_wp_plugin_forms.py calc_service/tests/test_ezfc_copy.py calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_calculators/test_print_offset.py` — `239 passed`.
- `python scripts/dev.py check` — `1178 passed, 2 skipped` и `82 passed`.

Замечания «Ревью 1» с меткой `желательно` / `вне scope` этот круг не пересматривал: блокеров среди них нет.

Замечания этого круга: нет.

Прод-критерии после включения `read_file` этим кругом не закрывались. На сервере сейчас плагин с `cfd8661` (ещё без этой правки `tablets.js`); включать `read_file` можно только после слияния и повторной выкладки.

## Найдено вне scope

- `calc_service/tests/test_calculators/test_calendar.py` не указан в «Файлах» задачи, но проверял старые маркеры `/* form 50/52/66 */` и старые id в `calendar.js` — обновлён для зелёного `make check`.
- В БД прода у формы 113 (`metal_pins`) три элемента с `custom_calculation`: `4135 (cjsCalcStandartT1)`, `4149 (cjsCalcStandartT2)`, `4161 (cjsCalc)`. На API переведён только `4161 (cjsCalc)`; `scripts/ezfc_read_file_apply.php` фильтрует строго `name === 'cjsCalc'`.
- В БД прода у формы 79 (`puzzle`, элемент `3108`) режим брался через `|| 1`; в `wp-plugin/forms/puzzle.js` приведено к проверке `modeRaw == null || isNaN(modeNum)` (требование `test_forms_keep_mode_zero`).

- Страница https://insain.ru/catalog/kalkulyator-nagradnyh-plaketok/ (форма 86) при открытии показывает «Ошибка: material_id обязателен» вместо цены: материал по умолчанию не выбран. Так уже сейчас, при `read_file` = 0; расчёт по файлу даёт то же.
- Skill `deploy-wp-plugin` (шаг 8) и ещё несколько skill вызывают `wp litespeed-purge all`, но такой команды на проде нет: `litespeed-cache` деактивирован 12.12.2026. Достаточно `wp cache flush`.

## Результат

### Результат Site ops, 2027-01-02 (до включения `read_file`)

Сделано:

- Плагин `insain-calc-bridge` 0.2.6 выложен с `main` `cfd8661`. Версия не менялась: bridge JS и PHP те же.
- `wp cache flush` — `Success`. `wp litespeed-purge` на сервере не зарегистрирован, страничного кэша нет.
- `read_file` не включался, в таблицы ezFC не писали. Форма 134 и черновики не тронуты.

Чем проверено:

- `python scripts/dev.py check` перед выкладкой: `1177 passed, 2 skipped` и `82 passed`, код 0.
- `wp plugin install … --force --activate`: «Плагин успешно обновлён», `Installed 1 of 1 plugins`; версия `0.2.6`, `ACTIVE`.
- `md5sum` на сервере: все 34 файла совпали с архивом, в `forms/` 32 файла, `puzzle.js` и `print_roll.js` есть. `acrylic_medals.js` не изменился.
- `GET /api/v1/calculators` — 200.
- Гостевой GET 49 URL из `docs/site/forms.md`: 49 раз 200, на каждой есть `ezfc-form-<id>` и `calcApi('<slug>'`.
- Чтение всех 97 элементов с custom JS до и после: `md5` поля `data` совпали у всех. `read_file` = 0 у 45 живых форм и у старых форм, `1` только у 134.
- `scripts/ezfc_read_file_apply.php` в показе без записи: 45 форм в плане, код 0. Ошибку формы 120 он не видит.
- Расчёт по файлам плагина в памяти браузера (гость, 48 страниц без 134, только значения по умолчанию): тело запроса к API совпало с текущим на 47, не совпало на форме 120. Ответы сверены на 46: на странице формы 123 ответ по текущему JS не записался. Остальные варианты полей не проверялись.

Цены дефолта до включения:

| Форма | Страница | Цена на странице | Со скидкой | Срок | `price` API |
| --- | --- | ---: | ---: | --- | ---: |
| 79 | `/catalog/kalkulyator-pazlov/` | 1200 | 925 | 1 день | 1152 |
| 99 | `/catalog/shirokoformatnaya-pechat-na-zakaz/` | 1600 | 1242 | 2 дня | 1544 |
| 120 | `/catalog/tablichki-s-uf-pechatyu/` | 12800 | 10348 | 7 дней | 12754 |
| 125 | три страницы значков, одинаково | 8000 | 5462 | 5 дней | 7949 |

Блокер, форма 120: в `wp-plugin/forms/tablets.js` `isShields` определяется по полю `mtxCut`. Оно есть у формы 131 (4726) и у формы 120 (4357), поэтому форма 120 попадает в ветку 131, шлёт размеры 0 × 0 и получает 400 «Ширина и высота должны быть положительными». Сейчас сайт не затронут: при `read_file` = 0 файл не читается.

Проверенное исправление: добавить к `isShields` условие «нет поля `dpdTypeCut`» (есть у 120, нет у 131). В памяти браузера с ним запрос и цена совпали с текущими на 120 (12754) и на 131 (5571,19). В git не внесено.

Варианты для человека:

1. Исправить и включить всё (рекомендуется): Implementer правит развилку в `tablets.js` и добавляет тест на форму 120, ревью, слияние, повторная выкладка плагина, затем `read_file` = 1 на 45 формах.
2. Включить сейчас 44 формы без 120, её — после исправления. Скрипт исключать формы не умеет, поэтому сначала нужна его правка в git.
3. Не включать: оставить `read_file` = 0, плагин не откатывать.

Не сделано и почему: включение `read_file`, проверки после него, снимки `site/forms/<id>.json`, реестр и эпик — ждут решения. `docs/dashboard.md` после смены статуса не пересобран, нужен в коммите с этим файлом.

Как откатить плагин: skill `deploy-wp-plugin`, шаг 13, прежний коммит `3a2e6bf`; до выкладки файлы на проде побайтно совпадали с ним.

На сервере в `/tmp` остались `rf_state.php`, `rf_js86.php`, `rf_dump.php`, `rf_dump.json`, `ezfc_read_file_apply.php` и `insain-calc-bridge.zip`: без подтверждения не удалялись.

### Результат Implementer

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
- Требуется решение: слияние сделано, плагин выложен; решение по включению `read_file` — варианты в «Результат Site ops».

### Результат Implementer, 2027-01-02 (фикс развилки формы 120)

- Ветка, PR или коммит: `task/forms-read-file` (worktree `D:\Projects\insain-agent-forms-read-file`, без коммита)
- Работа агентов: Implementer (Gemini 4 Hydrogen High)
- Было / стало: Было: в `wp-plugin/forms/tablets.js` развилка `isShields` проверяла только `mtxCut`, который есть и на форме 131 (`4726`), и на форме 120 (`4357`), из-за чего форма 120 попадала в ветку 131. Стало: по сверке `SELECT` по `wp_insain_ezfc_forms_elements` для форм `120, 121, 122, 130, 131` добавлено условие `!ezfc_functions.get_element_id_by_name(__form_id__, 'dpdTypeCut')` (поле `dpdTypeCut` / `4358` есть у формы 120 и отсутствует у формы 131); добавлен тест `test_tablets_js_form120_posts_default` в `calc_service/tests/test_calculators/test_tablets.py`.
- Сделано:
  - Read-only `SELECT` на проде подтвердил состав полей форм `120, 121, 122, 130, 131`: `dpdFormat` только на 130 (`4700`), `dpdProfile` только на 121 (`4431`), `inpText` только на 122 (`4458`), `mtxCut` на 120 (`4357`) и 131 (`4726`), `dpdTypeCut` только на 120 (`4358`). Все id в `tablets.js` для формы 120 совпадают с боевым `cjsCalc` (`4386`).
  - В `wp-plugin/forms/tablets.js` обновлено условие `isShields` (`mtxCut` и нет `dpdTypeCut`) и комментарий к развилке. Логика форм 120, 121, 122, 130, 131 не менялась.
  - В `calc_service/tests/test_calculators/test_tablets.py` добавлен `test_tablets_js_form120_posts_default` (прогон JS в Node с `get_element_id_by_name` формы 120: `mtxCut -> 4357`, `dpdTypeCut -> 4358`, проверка `REF_FORM_DEFAULT`, `syncUrl`, `mode=0` и пустого режима) и проверка наличия `dpdTypeCut` в `test_tablets_js_form68_posts_default`.
  - Пересобран `docs/dashboard.md` (`python scripts/dev.py dashboard`) под `Статус: ревью`.
- Чем проверено:
  - `python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_wp_plugin_forms.py -q` — `117 passed`.
  - `python scripts/dev.py check` — зелёный.
- Не сделано и почему: коммит, push, повторная выкладка плагина и включение `read_file = 1` на проде не выполнялись (после `Reviewer: Grok 4.7` и слияния в `main` — к `Site ops`).
- Требуется решение: ревью правки (`Reviewer: Grok 4.7`), затем слияние в `main`, выкладка плагина и включение `read_file = 1` на 45 формах.
