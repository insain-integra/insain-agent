# form-pins

Статус: закрытие
Сложность: низкая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Grok 4.7
Почему: форма 61 CalcPins одна на трёх товарах. Одна копия формы, не три. Ждёт `form-poly-pin`.

## Цель

Копия формы 61 CalcPins на черновике товара считает `POST /api/v1/calc/badge`. URL копии пишется GET-именами элементов формы 61. Ссылка с этими GET открывает ту же копию с теми же значениями и той же ценой. Боевые страницы остаются на `insaincalc.calcBadge`: https://insain.ru/catalog/znachki-plastikovye-s-gravirovkoj/ , https://insain.ru/catalog/znachki-plastikovye-s-uf-pechatyu/ , https://insain.ru/catalog/znachki-derevyannye/ . В пакет `forms-batch-switch` форма 61 не попадает.

## Контекст и ссылки

- `.cursor/skills/ezfc-form-to-api/SKILL.md`, этапы `verify.md` и `copy.md`. Шаги 17–24 не входят.
- `docs/ezfc-api-migration.md` — GET = имя элемента. Образец второй формы — `wp-plugin/forms/print_sheet.js`.
- `docs/site/forms.md` — три строки формы 61, только читать.
- `wp-plugin/forms/badge.js` и `test_badge.py` — блоки и эталоны уже принятых форм не сдвигать.
- `js_legacy/calc/calcBadge.js` — эталон.
- `todo/EPIC-forms-to-api.md` — пачка 5.
- Остальное не открывать.

## Scope

- В git (Implementer): JS формы 61 со своими id, блок `/* form 61 */` в `forms/badge.js`. Блоки и эталоны уже принятых форм не менять. Одна форма — один блок, не по товару.
- Дефолт формы 61 сверить с раннером. Сошёлся — `badge.py` не менять. Не сошёлся — только ветки этого дефолта через уже существующий порт. Порта нет — стоп, `заблокировано: аналитик`. Новые строки в allowed не добавлять.
- Кейс дефолта — отдельная константа в `test_badge.py` с `# JS, ДД.ММ.ГГГГ`.
- На проде (Site ops): один дубль формы 61 на один черновик, `read_file=0`. Плагин не выкладывать. Три боевых товара не переключать. Чужие копии slug не править.
- Строка для будущего пакета — одна на форму 61, с пометкой трёх товаров. Дописка раннера — в «Результат».

## Файлы

- `wp-plugin/forms/badge.js`
- `calc_service/calculators/badge.py`
- `calc_service/tests/test_calculators/test_badge.py`
- WordPress: только новая копия формы 61 и её черновик

## Не-scope

- `todo/forms-batch-switch.md`, `docs/site/forms.md`, `docs/js-runner-cases.md`
- Копия 114 / 2586910, боевые 64, 31, 60, 84 и их копии
- `uv_badge.py`, JSON цен, выкладка плагина, шаги 17–24
- Отдельные копии на каждый из трёх товаров

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`. Эталоны уже принятых форм на месте. Есть константа дефолта формы 61 с `# JS,`.
- [x] В `wp-plugin/forms/badge.js` есть `calcApi('badge'`, `syncUrl(`, `showResult(` и блок `/* form 61 */`.
- [x] Копия не на витрине: `draft` или `private`, гость получает не `200`.
- [x] На копии под админом дефолт даёт `POST /api/v1/calc/badge` → 200. Цена на странице = `price` API с округлением `showResult`.
- [x] `curl.exe -s` трёх боевых страниц — в HTML есть `calcBadge`, нет `calcApi`.

### Критерии перевода формы ezFC на API

- [x] URL обновляется GET-именами формы 61; ссылка с GET открывает форму с теми же значениями и той же ценой.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: один дубль на одну форму. Три товара переключатся вместе, когда дойдёт боевой пакет. Запись под `lock prod`.
- Цены: нет.
- Формы: id боевой 61 не менять.

## Режим

прод

## Журнал передач

27.11.2026 — человек — завести задачи на оставшиеся формы, реализацию не начинать — дальше Analyst
27.11.2026 — Analyst, Grok 4.7 — задача формы 61 на трёх товарах, ждёт `form-poly-pin` — дальше человек
05.12.2026 — Implementer, Grok 4.7 — JS формы 61 и эталон дефолта, раннер и боевой API сошлись, badge.py не менялся — дальше Site ops
05.12.2026 — Site ops, Grok 4.7 — копия 125 на черновике 2586930, дефолт и матрица сошлись, три боевых товара на calcBadge — дальше Reviewer
05.12.2026 — Reviewer, Auto — принято по diff и отчёту Site ops, `check --auto` зелёный — дальше человек (слияние)
05.12.2026 — человек — принято — закрытие

Промпт человек (слияние, не finish-task):

```text
form-pins. Ревью принято, статус «ревью».
Рабочая папка слияния: D:\Projects\insain-agent (main). Worktree: D:\Projects\insain-agent-form-pins, ветка task/form-pins, коммита ещё нет.
Проверь todo/form-pins.md («Ревью 1», «Результат», копия 125 / 2586930). При приёмке: коммит в worktree → fast-forward в main → make check → finish-task или свой порядок.
Шаги 17–24 и выкладка плагина не входят. Боевые 4918/4922/4926 на calcBadge.
```

Промпт Reviewer:

```text
Reviewer. todo/form-pins.md, ветка task/form-pins.
Рабочая папка: D:\Projects\insain-agent-form-pins. Основную папку D:\Projects\insain-agent на main не трогай. Коммит не делай.
Прочитай docs/agents/roles/reviewer.md. Reviewer: Auto. Статус задачи «ревью».
Проверь diff ветки и «Результат» Site ops: копия формы 125, черновик 2586930, read_file=0, боевые 4918/4922/4926 на форме 61, матрица в задаче. Общие файлы (docs/site/forms.md, todo/EPIC-*.md, todo/forms-batch-switch.md, docs/js-runner-cases.md, STATUS.md, BACKLOG.md) не правь.
Шаги 17–24 не делать. В финале: принято или замечания, статус, строка журнала и промпт следующей сессии.
```

## Найдено вне scope

- Вес дефолта формы 61: раннер 1.22 кг, порт 1.44 кг. У формы 64 то же расхождение (раннер 1.22, порт 1.65). Состав материалов совпал. `badge.py` не менялся.
- `chkPocket` («Окошко для имени») на форме 61 и на копии 125: `hidden=1`, `calculate_when_hidden=0`. В интерфейсе чекбокса нет. Ветку JS проверили временным показом в DOM, в базу это не писалось.
- В консоли превью ошибки `insainParse/scrtp.js`, не `insaincalc` и не `ezfc`.
- `wp litespeed-purge all` вернул `Error: Something went wrong! Got 400`. `wp cache flush` — Success. Превью отдало новый JS.

## Результат

- Ветка, PR или коммит: `task/form-pins`
- Период: 05.12.2026
- Часы человека:
- Работа агентов: Implementer, Grok 4.7; Site ops, Grok 4.7; Reviewer, Auto
- Было / стало: форма 61 считалась старым `calcBadge` и в `badge.js` не была выделена. Стало: блок `/* form 61 */` со своими id; копия 125 на черновике 2586930 считает `POST /api/v1/calc/badge`. Боевые товары 4918, 4922, 4926 остаются на форме 61. `badge.py` без правок.
- Сделано: JS боевой формы 61 (id из SQL, не копии). Дефолт и матрица опций в `REF_FORM61_DEFAULT` / `REF_FORM61_OPTIONS`, пометка `# JS, 05.12.2026`. Эталоны форм 31, 60 и 64 не сдвигались. На проде один дубль формы 61 → 125 «CalcPins duplicate» (следующий id после 124), черновик 2586930 «Значки пластиковые с гравировкой (Копировать)» с `ezfc_form_id=125`, `read_file=0`. JS и GET записаны `ezfc_copy_apply.php` только в элементы копии. Бэкап `/tmp/ezfc-copy-125-20261204-170025.json`.
- Чем проверено: раннер и pytest — в строке Implementer (88 passed; `python scripts/dev.py check` — 1034 passed, 2 skipped). Site ops: гость `curl.exe -s -o NUL -w "%{http_code}" "https://insain.ru/?post_type=product&p=2586930"` → 404, `post_status=draft`. Превью под админом `?p=2586930&preview=true`: дефолт `POST /api/v1/calc/badge` 200, тело `quantity 100, 50×50, difficulty 1, PET07, is_print false, is_uv_print false, color 4+0, is_epoxy false, is_packing true, mode 0, attachment_id Magnet4513`, price 7949, на странице 8 000 руб. Боевой элемент 2478: `calcApi` нет, `read_file=0`. Копия 4565: `calcApi=1`, `read_file=0`. Три боевых страницы: `curl.exe -s` — по 2 вхождения `calcBadge`, 0 `calcApi`. `wp post meta get` у 4918, 4922, 4926 — форма 61.
- Не сделано и почему: шаги 17–24 не входят в задачу. Плагин не выкладывался. Три боевых товара не переключались. Чужие копии slug `badge` не правились. Общие файлы не правились. Режим 2 на форме не выбирается: в радио только 0 и 1 (эталон режима 2 уже у Implementer).
- Требуется решение: нет. Принято человеком 05.12.2026, закрытие.
- Откат: JS копии — строки из `/tmp/ezfc-copy-125-20261204-170025.json`. Черновик 2586930 и форма 125 в корзину только по решению человека. Боевая форма 61 и товары 4918, 4922, 4926 не менялись.
- Дописка раннера (в `docs/js-runner-cases.md` не писалась): `node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"PET07",{"isAttachment":"Magnet4513","isPacking":"","isCutLaser":{"sizeItem":50,"density":0,"difficulty":1,"lenCut":0}},0]'` — cost 4201, price 7948.8, time_hours 0.73, time_ready 40.96. Режимы 0/1/2 и строки `REF_FORM61_OPTIONS` тем же вызовом, 05.12.2026.
- Строка будущего пакета (в `todo/forms-batch-switch.md` не писалась): форма 61 CalcPins, одна на трёх товарах (гравировка, УФ-печать, деревянные). Один дубль, не три. В пакет не входит, пока не будет отдельного решения.
- URL-only: `fluAtrwork` (файл) и `Image` в URL и в `calcApi` не входят. `dpdColor` без УФ и `numGraveW`/`numGraveH` без гравировки цену не меняют, в `syncUrl` пишутся всегда. `is_print` на форме нет: боевой JS его не ставит, в API уходит `false`.
- GET для шага 10: `--get numN --get numW --get numH --get dpdMaterial:index --get dpdDifficulty:index --get chkPocket:index --get chkPacking:index --get dpdAttachment:index --get chkGrave:index --get numGraveW --get numGraveH --get chkUVPrint:index --get dpdColor:index --get chkEpoxy:index --get rdoModeProduction:value`
- Порт: пропуски `isAdhesiveLayer` и `calcManualRoll` в allowed и в docstring. На форме 61 клеевого слоя нет, дефолт сошёлся, новые строки в allowed не добавлялись.
- Копия: форма `<copy>` 125, товар `<product>` 2586930, `post_status` draft, код шага 8 — 404. Дефолт шага 13: API price 7949, на странице 8 000 руб. Флаги шага 13а: скидка `hidden=1` и `calc_hidden=1`, менеджерские `hidden=0`. Блок результата: «цена» и «со скидкой» в одной строке, режим внутри `grpTime` (4576), вес 1.44 кг, таблица материалов с «Размер» и без внутренних `code`. Подсказка срока с `data-bs-original-title`.
- Матрица на копии (API price — ответ прод, страница — `showResult`; срок — текст на странице). Режим 2 в радио нет.

| Опция | Параметр в POST | Цена JS/API | Цена на копии | Срок |
| --- | --- | --- | --- | --- |
| дефолт | mode 0, PET07, Magnet4513, is_packing true | 7949 | 8 000 руб. | 5 дней |
| pocket | pocket_id Pocket | 9594 | 9 600 руб. | 5 дней |
| no-packing | is_packing false | 7164 | 7 200 руб. | 5 дней |
| epoxy | is_epoxy true | 16612 | 16 700 руб. | 8 дней |
| grave | is_grave 2, is_grave_fill [50,50] | 43270 | 43 300 руб. | 11 дней |
| uv-4+0 | is_uv_print true, color 4+0 | 12113 | 12 200 руб. | 5 дней |
| uv-4+1 | is_uv_print true, color 4+1 | 14610 | 14 700 руб. | 5 дней |
| uv-1+0 | is_uv_print true, color 1+0 | 12113 | 12 200 руб. | 5 дней |
| difficulty-1.3 | difficulty 1.3 | 8070 | 8 100 руб. | 5 дней |
| attachment-No | attachment_id нет | 1532 | 1 600 руб. | 5 дней |
| attachment-BC | attachment_id BC | 2986 | 3 000 руб. | 5 дней |
| attachment-PinMetall20 | attachment_id PinMetall20 | 2795 | 2 800 руб. | 5 дней |
| attachment-PinMetall25 | attachment_id PinMetall25 | 2986 | 3 000 руб. | 5 дней |
| attachment-PinMetall30 | attachment_id PinMetall30 | 3177 | 3 200 руб. | 5 дней |
| attachment-PinPlastic | attachment_id PinPlastic | 3749 | 3 800 руб. | 5 дней |
| attachment-Magnet17 | attachment_id Magnet17 | 5086 | 5 100 руб. | 5 дней |
| material-Plywood4 | material_id Plywood4 | 8852 | 8 900 руб. | 5 дней |
| mode 0 | mode 0 | 7949 | 8 000 руб. | 5 дней |
| mode 1 | mode 1 | 9053 | 9 100 руб. | 2 дня |
| mode 2 | на форме нет, радио только 0 и 1 | — | — | — |

- Перезагрузка ссылки с `rdoModeProduction=1`: режим 1, материал 6, крепление 6, упаковка включена, цена 9 100 руб., POST mode 1, price 9053. `dpdColor=2` без УФ и `numGraveW=40` без гравировки цену не меняют (7949 / 8 000), в URL остаются. `fluAtrwork` и `Image` в URL нет. `GET_check`: dropdown и чекбоксы `index`, `rdoModeProduction` `value` (в том числе 0).
- Промпт Reviewer:

```text
Reviewer. todo/form-pins.md, ветка task/form-pins.
Рабочая папка: D:\Projects\insain-agent-form-pins. Основную папку D:\Projects\insain-agent на main не трогай. Коммит не делай.
Прочитай docs/agents/roles/reviewer.md. Reviewer: Auto. Статус задачи «ревью».
Проверь diff ветки и «Результат» Site ops: копия формы 125, черновик 2586930, read_file=0, боевые 4918/4922/4926 на форме 61, матрица в задаче. Общие файлы (docs/site/forms.md, todo/EPIC-*.md, todo/forms-batch-switch.md, docs/js-runner-cases.md, STATUS.md, BACKLOG.md) не правь.
Шаги 17–24 не делать. В финале: принято или замечания, статус, строка журнала и промпт следующей сессии.
```

## Ревью 1

**Итог:** принято. Статус задачи: `ревью` (слияние и приёмка — человек).

**Diff (main, без коммита на ветке):** только `wp-plugin/forms/badge.js`, `calc_service/tests/test_calculators/test_badge.py`, `todo/form-pins.md`. `calc_service/calculators/badge.py` без изменений.

**Инварианты и scope:** блоки форм 31, 60 и 64 не сдвинуты; развилка `MetalBlank` → 60, `dpdMetallBlank` → 31, `PET07` → 61, иначе 64. В блоке 61 — боевые id, `syncUrl` по GET-именам из задачи, `is_print: false`, `calcApi('badge'`. Новых строк в allowed порта нет.

**Тесты (Reviewer):** `python -m pytest calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_wp_plugin_forms.py -q` → 88 passed; `python scripts/dev.py check --auto` → 1034 passed, 2 skipped.

**Опции формы 61:** `REF_FORM61_DEFAULT`, `REF_FORM61_OPTIONS` и `EXPECTED_FORM61_MODES` покрывают строки матрицы в «Результат» (режимы 0/1 — отдельные тесты; режим 2 на форме нет). `fluAtrwork` / `Image` — URL-only, в JS нет.

**Прод (отчёт Site ops + выборочно Reviewer):** копия 125, черновик 2586930, `read_file=0`; гость на 2586930 — 404; превью — дефолт и матрица как в таблице; боевые страницы — `calcBadge`, не `calcApi` (curl: гравировка и УФ по 2× `calcBadge`; деревянные — по отчёту Site ops). Товары 4918/4922/4926 на форме 61 — по отчёту Site ops.

**Вне scope:** расхождение веса раннер/порт — уже в «Найдено вне scope», блокером не является.
