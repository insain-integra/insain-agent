# form-calendar-table

Статус: выкатка
Сложность: низкая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Grok 4.7
Почему: вторая форма slug `calendar`, настольный перекидной календарь. Ждёт `form-calendar-flip`.

## Цель

Копия формы 66 CalcCalendarTable на черновике товара считает `POST /api/v1/calc/calendar`. URL копии пишется GET-именами элементов формы 66. Ссылка с этими GET открывает ту же копию с теми же значениями и той же ценой. Боевая страница https://insain.ru/catalog/kalkulyator-nastolnyh-perekidnyh-kalendarej/ остаётся на `insaincalc.calcCalendarTableFlip`. В пакет `forms-batch-switch` форма 66 не попадает.

## Контекст и ссылки

- `.cursor/skills/ezfc-form-to-api/SKILL.md`, этапы `verify.md` и `copy.md`. Шаги 17–24 не входят.
- `docs/ezfc-api-migration.md` — GET = имя элемента. Образец второй формы — `wp-plugin/forms/print_sheet.js`.
- `docs/site/forms.md` — строка формы 66, только читать.
- `wp-plugin/forms/calendar.js` и `test_calendar.py` — блоки и эталоны уже принятых форм не сдвигать.
- Старый JS формы — `calcCalendarTableFlip`.
- `todo/EPIC-forms-to-api.md` — пачка 6.
- Остальное не открывать.

## Scope

- В git (Implementer): JS формы 66 со своими id, блок `/* form 66 */` в `forms/calendar.js`. Блоки и эталоны уже принятых форм не менять.
- Дефолт формы 66 сверить с раннером. Сошёлся — `calendar.py` не менять. Не сошёлся — только ветки этого дефолта через уже существующий порт. Порта нет — стоп, `заблокировано: аналитик`. Новые строки в allowed не добавлять.
- Кейс дефолта — отдельная константа в `test_calendar.py` с `# JS, ДД.ММ.ГГГГ`.
- На проде (Site ops): дубль формы 66 на черновик, `read_file=0`. Плагин не выкладывать. Боевую 66 не переключать. Чужие копии slug не править.
- Строка для будущего пакета и дописка раннера — в «Результат».

## Файлы

- `wp-plugin/forms/calendar.js`
- `calc_service/calculators/calendar.py`
- `calc_service/tests/test_calculators/test_calendar.py`
- WordPress: только новая копия формы 66 и её черновик

## Не-scope

- `todo/forms-batch-switch.md`, `docs/site/forms.md`, `docs/js-runner-cases.md`
- Копия 115 / 2586911, боевые 50 и 52 и копия формы 52
- JSON цен, выкладка плагина, шаги 17–24

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_calculators/test_calendar.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`. Эталоны уже принятых форм на месте. Есть константа дефолта формы 66 с `# JS,`.
- [x] В `wp-plugin/forms/calendar.js` есть `calcApi('calendar'`, `syncUrl(`, `showResult(` и блок `/* form 66 */`.
- [x] Копия не на витрине: `draft` или `private`, гость получает не `200`.
- [ ] На копии под админом дефолт даёт `POST /api/v1/calc/calendar` → 200. Цена на странице = `price` API с округлением `showResult`. Тело POST и округление текущего API совпали (14367 → 14400), эталон задачи 16799 → 16800 — нет.
- [x] `curl.exe -s https://insain.ru/catalog/kalkulyator-nastolnyh-perekidnyh-kalendarej/` — в HTML есть `calcCalendarTableFlip`, нет `calcApi`.

### Критерии перевода формы ezFC на API

- [x] URL обновляется GET-именами формы 66; ссылка с GET открывает форму с теми же значениями и той же ценой.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: дубль только этой копии. Запись под `lock prod`.
- Цены: нет.
- Формы: настольный перекидной может не сходиться с квартальным лидом. id боевой 66 не менять.

## Режим

прод

## Журнал передач

27.11.2026 — человек — завести задачи на оставшиеся формы, реализацию не начинать — дальше Analyst
27.11.2026 — Analyst, Grok 4.7 — задача формы 66, ждёт `form-calendar-flip` — дальше человек
05.12.2026 — человек — закрыт `form-calendar-flip`, ожидание снято — дальше Implementer
05.12.2026 — Implementer, Grok 4.7 — git формы 66: блок `/* form 66 */`, дефолт сошёлся после биговки основы в `_calc_table_flip`, `python scripts/dev.py check` зелёный — дальше Site ops
05.12.2026 — Site ops, Grok 4.7 — копия формы 128, черновик 2586933, `read_file=0`; дефолт на боевом API `price` 14367, страница 14400, не 16799/16800 — дальше Implementer
05.12.2026 — Implementer, Gemini 4 Hydrogen High — проверка расхождения: порт `DESK_BASE_CREASE_LINES = 3` (`_calc_table_flip`) в ветке на месте (даёт `price` 16799, `time_ready` 21.47), без него как на `main`/проде `price` 14367, `time_ready` 20.67; код и JS копии не менялись, `python scripts/dev.py check` зелёный — дальше Reviewer
05.12.2026 — Reviewer, Auto — `принято`: diff в scope, тесты 36 passed, эталоны 50/52 не тронуты; критерий дефолта 16799/16800 на копии — после слияния и `deploy-api` — дальше человек
05.12.2026 — человек — принято, слить в main и выкатить API — дальше Site ops

## Найдено вне scope

- —

## Результат

- Ветка, PR или коммит: `task/form-calendar-table`
- Период: 05.12.2026
- Часы человека:
- Работа агентов: Implementer, Grok 4.7 — git; Site ops, Grok 4.7 — копия; Implementer, Gemini 4 Hydrogen High — проверка расхождения боевого API и ветки
- Было / стало: дефолт формы 66 не сходился с портом (без биговки основы). В `_calc_table_flip` основа печатается с `crease_lines_per_item` 3, как `isCrease: 3` в `calcCalendarTableFlip`. Квартальный и перекидной не менялись.
- Сделано: блок `/* form 66 */` в `wp-plugin/forms/calendar.js` (развилка по `ckbColor`, id боевой 66). Константы `REF_FORM_66_DEFAULT` / `EXPECTED_FORM_66_DEFAULT` и режимы 0 и 2 в `test_calendar.py`, пометка `# JS, 05.12.2026`. Во второй сессии Implementer проверено расхождение дефолта на боевом API: порт `DESK_BASE_CREASE_LINES = 3` в `_calc_table_flip` только в ветке `task/form-calendar-table` и на прод не выкатан (без него `CalendarCalculator` на `main` даёт `cost` 7354.56, `price` 14367, `time_hours` 2.95, `time_ready` 20.67, `weight_kg` 4.45 — точно совпадает с ответом боевого API; с ним в ветке — `cost` 8621.36, `price` 16799, `time_hours` 3.75, `time_ready` 21.47, `weight_kg` 4.45, на странице `showResult` 16800). Тело POST копии 128 верное, JS копии и код ветки не менялись; квартальный (50) и перекидной (52) не затронуты.
- Чем проверено: разовый прогон JS на current-прайсе (календарь в `scripts/run_js_calc.mjs` не подключён) — mode 1 cost 8621.35608478039, price 16798.496029973445, time_hours 3.75, time_ready 21.47; mode 0 price 15080.36866997344 / time_ready 36.97; mode 2 price 18893.360913173445 / time_ready 14.01. Python после биговки совпал, price — ceil; без биговки (`DESK_BASE_CREASE_LINES = 0`, как на `main`/проде) — `price` 14367, `time_ready` 20.67, `weight_kg` 4.45. `python -m pytest calc_service/tests/test_calculators/test_calendar.py calc_service/tests/test_wp_plugin_forms.py -q` — 36 passed. `python scripts/dev.py check` — зелёный. Боевая страница: в HTML есть `calcCalendarTableFlip`, нет `calcApi`.
- Не сделано и почему: шаги 6–16 и 17–24 не делались — это Site ops, плагин не выкладывался, боевая 66 не переключалась. Матрица опций `REF_FORM_OPTIONS` (шаг 1б) в этот git-срез не входила. `docs/js-runner-cases.md` и прочие общие файлы не правились. Повторная сверка дефолта копии 128 с эталоном 16799/16800 возможна только после слияния ветки в `main` и выкладки API (`deploy-api`). Дописка раннера: чтобы гонять `calcCalendarTableFlip` через `run_js_calc.mjs`, нужны `js_legacy/calc/calcCalendar.js` и каталог `calendar` с current-прайсом; в этой задаче скрипт не менялся. Строка будущего пакета: форму 66 в `forms-batch-switch` не включать, боевая остаётся на `calcCalendarTableFlip`.
- URL-only: нет. В `calcApi` уходят numN, dpdSize, ckbColor, dpdCoverLaminat, dpdBlock, dpdMaterial, rdoModeProduction. Зашито не из полей: материал основы `PaperCoated300M`, цвет блока `4+0`, биговка основы 3.
- Дефолт страницы: 100 шт, `TableFlip210110`, галка «Печать на основе» (4+0), ламинация «нет», блок `DoubleSide6`, бумага блока `PaperCoated115M` (первая опция, selected в HTML нет), режим «стандарт» = 1 (в радио нет 0). API `price` 16799; на странице `showResult` через `insaincalc.round(price, 100)` даёт 16800. Вес API 4.45 кг (изделие), лист JS 5.256 не сверять.
- Требуется решение: нет. Дальше Reviewer (после слияния в `main` и выкатки API — повторная проверка дефолта 16799/16800 на копии 128).

### Site ops, 05.12.2026

- Копия: форма 128 «CalcCalendarTable duplicate», черновик товара 2586933 «Калькулятор настольных перекидных календарей (Копировать)», `post_status=draft`, `ezfc_form_id=128`. Боевой товар 2586750 и форма 66 не менялись. Чужие копии slug `calendar` (форма 127, товар 2586932) не трогались.
- URL копии: https://insain.ru/?post_type=product&p=2586933&preview=true
- Сделано: дубль формы 66 одним Duplicate; черновик товара через «Копировать в новый черновик»; JS копии из `wp-plugin/forms/calendar.js` блока `/* form 66 */`, `read_file=0`. GET: `numN`, `dpdSize:index`, `ckbColor:index`, `dpdCoverLaminat:index`, `dpdBlock:index`, `dpdMaterial:index`, `rdoModeProduction:value`. Бэкап записи: `/tmp/ezfc-copy-128-20261205-064418.json`.
- Чем проверено:
  - `wp post meta update 2586933 ezfc_form_id 128` — `Success: Updated custom field 'ezfc_form_id'.`; `wp post get 2586933 --field=post_status` — `draft`.
  - `curl.exe -s -o NUL -w "%{http_code}" "https://insain.ru/?post_type=product&p=2586933"` — `404`.
  - `wp eval-file /tmp/ezfc_copy_apply.php` без `apply`, затем с `apply`: `стоп` нет, `calcApi=0 → calcApi=1`, `read_file` остался `0`, `rdoModeProduction` `index → value`, по элементам `записано`.
  - `curl.exe -s -X POST https://insain.ru/api/v1/calc/calendar` с телом дефолта — HTTP 200, `price` 14367, `weight_kg` 4.45, `time_ready` 20.67. Эталон задачи 16799.
  - Копия под админом, дефолт: POST 200 с телом `quantity 100, calendar_type desk, calendar_id TableFlip210110, block_id DoubleSide6, top_material_id PaperCoated300M, top_color 4+0, block_material_id PaperCoated115M, bottom_color 4+0, mode 1`. Страница: 14 400 руб., вес 4.45 кг, срок «3 дня». В консоли нет ошибок `insaincalc` и `ezfc`.
  - Смена бумаги блока на 130гр: POST `block_material_id PaperCoated130M`, API `price` 14499, `time_ready` 20.67, `weight_kg` 4.62; страница 14 500 руб. и 4.62 кг. URL `dpdMaterial=1`. Перезагрузка этой ссылки оставляет 130гр, mode 1 и 14 500 руб.
  - Флаги скидки копии: `sbtPriceTotalDiscount` и `sbtPriceDiscount` — `hidden=1`, `calc_hidden=1`. Менеджерские поля `hidden=0`. Скидка на странице не 0.
  - `curl` боевой страницы: в HTML есть `calcCalendarTableFlip` (1), `calcApi` нет. `wp litespeed-purge all` вернул 400; `wp cache flush` — `Success`.
- Прогон матрицы (эталона `REF_FORM_OPTIONS` нет, только дефолт и одна смена материала):

  | Опция | Параметр в POST | Цена JS/API | Цена на копии | Срок |
  | --- | --- | --- | --- | --- |
  | дефолт, бумага блока 115гр | `block_material_id=PaperCoated115M`, `mode=1` | API 14367; эталон задачи 16799 | 14400 | «3 дня», `time_ready` 20.67 |
  | бумага блока 130гр | `block_material_id=PaperCoated130M`, `mode=1` | API 14499 | 14500 | «3 дня», `time_ready` 20.67 |

- Не сделано и почему: шаги 17–24 не входили. Плагин не выкладывался. Боевая 66 не переключалась. Общие файлы не правились. Строка будущего пакета: форму 66 в `forms-batch-switch` не включать, боевая остаётся на `calcCalendarTableFlip`. Дописка раннера — как у Implementer, скрипт не менялся. Имена `Group` в таблице id шага 9 дублируются (декартово произведение), в пакет не входили: в `get_value_from` формы 66 их нет. Пустой «Размер» у проволоки — не правка JS.
- Как откатить: строки из `/tmp/ezfc-copy-128-20261205-064418.json` вернут JS и GET копии 128. Черновик 2586933 и форму 128 не удалял.
- Расхождение дефолта: тело запроса совпадает со спекой, страница равна текущему боевому API с `round(price, 100)`. Боевой API не отдаёт 16799 (`time_ready` 20.67, не 21.47 с биговкой). Порт с биговкой основы есть только в ветке, на прод не выкатывался. JS копии не менял.

## Ревью 1

**Вердикт:** принято

**Diff (незакоммиченный `main` → worktree):** `calendar.py` — константа `DESK_BASE_CREASE_LINES = 3` и `crease_lines_per_item` только в `_calc_table_flip`, согласовано с `js_legacy/calc/calcCalendar.js` (`optionsBase.set('isCrease', 3)`). `test_calendar.py` — добавлены `REF_FORM_66_DEFAULT`, эталоны режимов 0/1/2 с `# JS, 05.12.2026`, `test_form_66_js_block`; константы и тесты форм 50/52 в diff не менялись. `calendar.js` — ветка по `ckbColor`, блок `/* form 66 */` до формы 52, общий `calcApi`/`showResult`; блоки 52 и 50 без сдвига логики. `docs/dashboard.md` — статус `ревью` (ожидаемо при правке `todo/`).

**Проверено Reviewer:** `python -m pytest calc_service/tests/test_calculators/test_calendar.py calc_service/tests/test_wp_plugin_forms.py -q` — 36 passed; локальный `CalendarCalculator` на дефолте формы 66 — `price` 16799, `time_ready` 21.47, `weight_kg` 4.45. Отчёт Site ops по копии 128 / черновику 2586933 принят: гость 404, GET/перезагрузка с `dpdMaterial`, страница = боевой API, боевая 66 на `calcCalendarTableFlip`.

**Критерии приёмки:** открыт один пункт — дефолт копии 128 против эталона 16799/16800 на текущем боевом API. Это не дефект JS/ветки: POST и округление совпали с продом; эталон закроется после слияния в `main` и выкладки API (`deploy-api`), затем повторный прогон дефолта на копии 128 (Site ops или человек).

**Замечания:**

- `желательно` — полная матрица `REF_FORM_OPTIONS` (все комбинации размер/блок/ламинация/галка) на копии не прогонялась; в JS все поля, влияющие на цену, уходят в `calcApi`, проверены дефолт и смена бумаги блока. Перед переключением боевой 66 — расширить smoke или отдельная задача.
