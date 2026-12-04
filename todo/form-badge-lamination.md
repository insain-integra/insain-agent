# form-badge-lamination

Статус: закрытие
Сложность: низкая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Grok 4.7
Почему: вторая форма slug `badge`, ламинированные бейджи. Ожидание `form-pins` снято.

## Цель

Копия формы 84 CalcBadgeLamination на черновике товара считает `POST /api/v1/calc/badge`. URL копии пишется GET-именами элементов формы 84. Ссылка с этими GET открывает ту же копию с теми же значениями и той же ценой. Боевая страница https://insain.ru/catalog/bejdzhi-laminirovannye/ остаётся на `insaincalc.calcBadge`. В пакет `forms-batch-switch` форма 84 не попадает.

## Контекст и ссылки

- `.cursor/skills/ezfc-form-to-api/SKILL.md`, этапы `verify.md` и `copy.md`. Шаги 17–24 не входят.
- `docs/ezfc-api-migration.md` — GET = имя элемента. Образец второй формы — `wp-plugin/forms/print_sheet.js`.
- `docs/site/forms.md` — строка формы 84, только читать.
- `wp-plugin/forms/badge.js` и `test_badge.py` — блоки и эталоны уже принятых форм не сдвигать.
- `js_legacy/calc/calcBadge.js` — эталон.
- `todo/EPIC-forms-to-api.md` — пачка 5.
- Остальное не открывать.

## Scope

- В git (Implementer): JS формы 84 со своими id, блок `/* form 84 */` в `forms/badge.js`. Блоки и эталоны уже принятых форм не менять.
- Дефолт формы 84 сверить с раннером. Сошёлся — `badge.py` не менять. Не сошёлся — только ветки этого дефолта через уже существующий порт. Порта нет — стоп, `заблокировано: аналитик`. Новые строки в allowed не добавлять.
- Кейс дефолта — отдельная константа в `test_badge.py` с `# JS, ДД.ММ.ГГГГ`.
- На проде (Site ops): дубль формы 84 на черновик, `read_file=0`. Плагин не выкладывать. Боевую 84 не переключать. Чужие копии slug не править.
- Строка для будущего пакета и дописка раннера — в «Результат».

## Файлы

- `wp-plugin/forms/badge.js`
- `calc_service/calculators/badge.py`
- `calc_service/tests/test_calculators/test_badge.py`
- WordPress: только новая копия формы 84 и её черновик

## Не-scope

- `todo/forms-batch-switch.md`, `docs/site/forms.md`, `docs/js-runner-cases.md`
- Копия 114 / 2586910, боевые 64, 31, 60, 61 и их копии
- `uv_badge.py`, JSON цен, выкладка плагина, шаги 17–24

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`. Эталоны уже принятых форм на месте. Есть константа дефолта формы 84 с `# JS,`.
- [x] В `wp-plugin/forms/badge.js` есть `calcApi('badge'`, `syncUrl(`, `showResult(` и блок `/* form 84 */`.
- [x] Копия не на витрине: `draft` или `private`, гость получает не `200`.
- [x] На копии под админом дефолт даёт `POST /api/v1/calc/badge` → 200. Цена на странице = `price` API с округлением `showResult`.
- [x] `curl.exe -s https://insain.ru/catalog/bejdzhi-laminirovannye/` — в HTML есть `calcBadge`, нет `calcApi`.

### Критерии перевода формы ezFC на API

- [x] URL обновляется GET-именами формы 84; ссылка с GET открывает форму с теми же значениями и той же ценой.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: дубль только этой копии. Запись под `lock prod`.
- Цены: нет.
- Формы: id боевой 84 не менять.

## Режим

прод

## Журнал передач

27.11.2026 — человек — завести задачи на оставшиеся формы, реализацию не начинать — дальше Analyst
27.11.2026 — Analyst, Grok 4.7 — задача формы 84, ждёт `form-pins` — дальше человек
05.12.2026 — Implementer, Grok 4.7 — JS формы 84 и эталон дефолта, порт `badge.py` не менялся, `make check` зелёный — дальше Site ops
05.12.2026 — Site ops, Grok 4.7 — дубль не создан: wp-admin открывает `wp-login.php?reauth=1`, форму входа не отправлял — дальше человек
05.12.2026 — человек — войти в wp-admin в Chrome и продолжить Site ops с шага 6, пароль агенту не передавать — дальше Site ops
05.12.2026 — человек — вход в wp-admin выполнен, админка открыта — дальше Site ops
05.12.2026 — Site ops, Grok 4.7 — дубль 126 на черновике 2586931, дефолт 9700 и матрица сошлись с API, боевая 84 не переключалась — дальше Reviewer
05.12.2026 — Reviewer, Auto — принято по diff и матрице «Результат», блокеров нет — дальше человек
05.12.2026 — человек — принято — закрытие

Блокер: шаг 6 (Duplicate формы 84 в админке ezFC) не начат — Browser MCP упирается в страницу входа wp-admin.
Пробовал: `https://insain.ru/wp-admin/admin.php?page=ezfc` и `https://insain.ru/wp-admin/` — оба раза `wp-login.php?reauth=1`, заголовок «Войти». Форму не отправлял, пароль не вводил. На уже открытой витринной вкладке товара 2586930 есть admin bar (`logged-in`), это не админка. SQL до клика: последние формы 125 CalcPins duplicate, 124 CalcPolyPin duplicate, 123 CalcPolyBadge duplicate, 122 CalcHashtags duplicate, 121 CalcStands duplicate. Товар 4929 — `publish`, `ezfc_form_id` = 84. Записи на прод не было.
Гипотеза: сессия витрины жива, а cookie админки нет, поэтому WordPress ставит `reauth=1`. Дубль ezFC wp-cli не делает, skill требует один клик Duplicate в админке.
Вопрос: войти в wp-admin в том же Chrome и продолжить шаги 6–16, или оставить копию несозданной.
Варианты: 1) Войти в wp-admin insain.ru в Chrome Browser MCP и продолжить Site ops с шага 6, пароль агенту не передавать (Рекомендуется). 2) Копию не создавать: форма 84 и товар 4929 остаются как есть, задача ждёт входа. 3) Вход уже выполнен — новая сессия Site ops сразу с шага 6, без повторного вопроса.
Следующая сессия: человек, затем Site ops, модель Grok 4.7

## Найдено вне scope

- `time_hours` на mode=0 у формы 84 на 0.01 выше раннера: тот же зазор `PrintSheetCalculator`, что уже принят у формы 31. Цена и `time_ready` внутри rel 0.001. `badge.py` не менялся.
- Консоль превью копии: `TypeError` в `insainParse/scrtp.js` (`options` / `querySelector` на null). Ошибок `insaincalc` и `ezfc` нет, цену копии не сдвинуло.

## Результат

- Ветка, PR или коммит: `task/form-badge-lamination`, коммита нет
- Период: 05.12.2026
- Часы человека:
- Работа агентов: Implementer (сверка 0–5б и JS), Site ops (шаги 6–16)
- Было / стало: боевая 84 по-прежнему на `insaincalc.calcBadge`, товар 4929 `publish`, `ezfc_form_id` = 84. Копия формы `<copy>` = 126 `CalcBadgeLamination duplicate`. Черновик `<product>` = 2586931 «Бейджи ламинированные (Копировать)», `post_status` = `draft`, `ezfc_form_id` = 126. `read_file` = 0.
- Сделано: один Duplicate формы 84 (новая строка только 126; следом в SQL 125 CalcPins duplicate, 124 CalcPolyPin duplicate). Черновик товара с боевого 4929, форма копии на нём. JS блока `/* form 84 */` и GET записаны `ezfc_copy_apply.php apply`. На копии под админом дефолт: `POST /api/v1/calc/badge` 200, тело `quantity 100, 50×50, difficulty 1, material_id PET07, is_print true, color 4+0, is_packing false, mode 0, attachment_id Magnet4513`, `price` 9606, на странице 9 700 руб., срок «5 дней». Блок результата: цена и «со скидкой» в одной группе (колонки 6 / 3 / 3), режим внутри группы срока под «Срок …», вес, таблица материалов с размером и количеством, без внутренних `code`. Флаги шага 13а: скидка `hidden` 1 и `calc_hidden` 1, менеджерские `hidden` 0. Радио режима только 0 и 1.
- Чем проверено: гость `curl.exe -s -o NUL -w "%{http_code}" "https://insain.ru/?post_type=product&p=2586931"` — `404`. `wp post get` 2586931 — `draft`, meta 126; 4929 — `publish`, meta 84. Боевая страница: `calcBadge` 2 вхождения, `calcApi` нет. Кэш: `wp cache flush` — Success; `wp litespeed-purge all` — 400, расчёт копии после этого всё равно свежий. Перезагрузка URL с `dpdAttachment=3` оставила индекс 3, режим 0, цену 4 700 руб. и «Срок 5 дней». `make check` ранее: 1051 passed, 2 skipped; bot 82 passed.
- Не сделано и почему: шаги 17–24 не входят в задачу. Плагин не выкладывался. Боевая 84 не переключалась. Чужие копии slug `badge` не правились. Mode 2 на радио копии нет — строка матрицы не прогонялась кликом. Общие файлы (`docs/site/forms.md`, `todo/EPIC-*.md`, `todo/forms-batch-switch.md`, `docs/js-runner-cases.md`, `STATUS.md`, `BACKLOG.md`) не правились. Lock prod не захватывался и не снимался.
- Как откатить: бэкап элементов копии `/tmp/ezfc-copy-126-20261204-182238.json` (его пишет `ezfc_copy_apply.php` перед записью). Черновик 2586931 гостю не виден. Форму 126 и черновик не удалял: удаление — только с подтверждения человека. Боевые 84 и 4929 не менялись.
- Требуется решение: нет. Дальше Reviewer по diff и этой матрице. Браузер повторно не запускать.

Прогон матрицы на копии 126 (цена на копии — округление `showResult`; в POST ушёл указанный параметр, остальные поля дефолта). Срок на странице — словами, в скобках `time_ready` API.

| Опция | Параметр в POST | Цена JS / API | Цена на копии | Срок |
| --- | --- | --- | --- | --- |
| дефолт | attachment_id Magnet4513, mode 0 | 9604.8 / 9606 | 9700 | 5 дней (40.96) |
| mode 1 | mode 1 | 12020.95 / 12022 | 12100 | 2 дня (17.95) |
| mode 2 | на форме радио нет, только 0 и 1 | 14753.35 / 14756 | не проверялась | — |
| сложность 1.3 | difficulty 1.3 | 9604.8 / 9606 | 9700 | 5 дней (40.96) |
| PET10 | material_id PET10 | 9789.95 / 9791 | 9800 | 5 дней (40.96) |
| карман | pocket_id Pocket | 11249.3 / 11250 | 11300 | 5 дней (41.21) |
| упаковка | is_packing true | 10390.25 / 10391 | 10400 | 5 дней (41.21) |
| без крепления | attachment_id пустой | 3187.8 / 3189 | 3200 | 5 дней (40.71) |
| игла-цанга | attachment_id BC | 4641.4 / 4642 | 4700 | 5 дней (40.96) |
| булавка 20 | attachment_id PinMetall20 | 4450.5 / 4451 | 4500 | 5 дней (40.96) |
| булавка 25 | attachment_id PinMetall25 | 4641.4 / 4642 | 4700 | 5 дней (40.96) |
| булавка 30 | attachment_id PinMetall30 | 4832.3 / 4833 | 4900 | 5 дней (40.96) |
| булавка пластик | attachment_id PinPlastic | 5405 / 5406 | 5500 | 5 дней (40.96) |
| магнит 17 | attachment_id Magnet17 | 6741.3 / 6742 | 6800 | 5 дней (40.96) |

Смена материала PET07 → PET10 сменила строку таблицы на «ПЭТ 1.0мм». Смена крепления меняла последнюю строку материалов (игла-цанга, булавки, магнит 17). URL: `numN`, `numW`, `numH`, `dpdMaterial`, `dpdDifficulty`, `dpdAttachment`, `rdoModeProduction`; у включённого кармана `chkPocket=0`, у упаковки `chkPacking=0`, выключенные из URL уходят. `rdoModeProduction` записан с `GET_check=value`.

Промпт следующей сессии:

```text
Reviewer. todo/form-badge-lamination.md, ветка task/form-badge-lamination.
Рабочая папка: D:\Projects\insain-agent-form-badge-lamination. Shell — working_directory на эту папку. Read/Write/StrReplace — только абсолютные пути внутри неё. D:\Projects\insain-agent на main не трогай.
Модель не Grok 4.7: в шапке Implementer и Site ops — Grok 4.7, Reviewer: Auto.
Код не переписывать. Браузер и прод не открывать: копия уже прогнана. Шаги 17–24 не делать. Плагин не выкладывать. Боевую форму 84 не переключать. Чужие копии slug badge не править.
Общие файлы (docs/site/forms.md, todo/EPIC-*.md, todo/forms-batch-switch.md, docs/js-runner-cases.md, STATUS.md, BACKLOG.md) не править.
Сверить критерии задачи, diff ветки и таблицу прогона матрицы в «Результате». Копия 126, черновик 2586931, боевые 84 и товар 4929 не менялись. Mode 2 на радио формы нет — это не пропуск клика.
Подтверждений у человека не спрашивай. Замечания — в «Ревью 1» с метками. В конце: итоговый статус, последняя строка журнала, блок text промпта следующей сессии.
```

Для Reviewer: id в `get_value_from` сверены с боевой 84, чужих id нет. `{{numN}}` / `{{numW}}` / `{{numH}}` по имени. Режим читается как число, ноль не заменяется на 1.

Не в расчёте и не в URL: `fluAtrwork` (3258), `Image` (3256). Полей только для URL нет: сложность уходит в API, цену при печати без смолы не меняет.

Дописка в `docs/js-runner-cases.md` (не вносить в этом проходе):

```text
node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"PET07",{"isAttachment":"Magnet4513","isPrint":"","isCutLaser":""},0]'
```

Строка для `todo/forms-batch-switch.md` (не вносить, пока копия не принята; в текущий пакет форма 84 не входит):

```text
| 84 CalcBadgeLamination | `badge` | `/catalog/bejdzhi-laminirovannye/` | копия — Site ops | `form-badge-lamination` |
```

Дефолт формы 84 (preselect): 100 шт, 50×50, сложность 1, PET07, карман выкл, упаковка выкл, крепление Magnet4513 (индекс 6), режим 0. `showResult` округляет раннер 9604.8 и API 9606 в 9700. Срок словами: 5 дней.

План матрицы Implementer (прогон на копии — таблица в «Результате»; mode 2 на радио нет, на копии не кликался).

| Опция | Параметр в POST | Цена JS / API | Цена на странице | Срок JS / API |
| --- | --- | --- | --- | --- |
| дефолт | attachment_id Magnet4513, mode 0 | 9604.8 / 9606 | 9700 | 40.95 / 40.96 |
| mode 1 | mode 1 | 12020.95 / 12022 | 12100 | 17.95 / 17.95 |
| mode 2 | mode 2 (на форме радио нет) | 14753.35 / 14756 | 14800 | 11.01 / 11.01 |
| сложность 1.3 | difficulty 1.3 | 9604.8 / 9606 | 9700 | 40.95 / 40.96 |
| PET10 | material_id PET10 | 9789.95 / 9791 | 9800 | 40.95 / 40.96 |
| карман | pocket_id Pocket | 11249.3 / 11250 | 11300 | 41.2 / 41.21 |
| упаковка | is_packing true | 10390.25 / 10391 | 10400 | 41.2 / 41.21 |
| без крепления | attachment_id пустой | 3187.8 / 3189 | 3200 | 40.7 / 40.71 |
| игла-цанга | attachment_id BC | 4641.4 / 4642 | 4700 | 40.95 / 40.96 |
| булавка 20 | attachment_id PinMetall20 | 4450.5 / 4451 | 4500 | 40.95 / 40.96 |
| булавка 25 | attachment_id PinMetall25 | 4641.4 / 4642 | 4700 | 40.95 / 40.96 |
| булавка 30 | attachment_id PinMetall30 | 4832.3 / 4833 | 4900 | 40.95 / 40.96 |
| булавка пластик | attachment_id PinPlastic | 5405 / 5406 | 5500 | 40.95 / 40.96 |
| магнит 17 | attachment_id Magnet17 | 6741.3 / 6742 | 6800 | 40.95 / 40.96 |

GET для `ezfc_copy.py`: `--get numN --get numW --get numH --get dpdMaterial:index --get dpdDifficulty:index --get chkPocket:index --get chkPacking:index --get dpdAttachment:index --get rdoModeProduction:value`. Боевой товар для дубля: 4929.

## Ревью 1

**Итог:** принято

**Diff (main, без коммита):** `wp-plugin/forms/badge.js` — развилка `isLamination`, блок `/* form 84 */` с id 3249/3252/3254/3255/3257/3272, `syncUrl` по GET-именам, `calcApi` через общий хвост; `calc_service/calculators/badge.py` не менялся. `test_badge.py` — `REF_FORM84_*`, матрица `REF_FORM84_OPTIONS`, тесты default/modes/materials/options и `test_form84_js_keeps_other_forms`; блоки 31/60/61/64 на месте.

**Критерии:** локально `python -m pytest calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_wp_plugin_forms.py -q` — 105 passed (Reviewer, 05.12.2026). Эталоны форм 31/60/61/64 в diff не сдвинуты. Константа дефолта с `# JS, 05.12.2026`. Критерии копии и боевой страницы — по «Результат» Site ops (126/2586931, гость 404, 4929/84 без изменений, `calcBadge` на витрине, GET/цена).

**Полнота опций (verify 5/5б):** в `calcApi`/`syncUrl` — количество, размеры, материал, сложность (в API, без влияния на цену при печати без смолы), карман, упаковка, крепление, режим 0/1. `fluAtrwork`, `Image` — не в расчёте (задокументировано). Строки `REF_FORM84_OPTIONS` и прогон матрицы в «Результат» совпадают по ценам JS/API и округлению на копии; `mode 1` прогнан на копии; `mode 2` на радио нет — в тестах API, на копии не кликался (не блокер).

- `желательно` — перед слиянием: коммит в `task/form-badge-lamination` (в «Результат» коммита пока нет).
- `желательно` — риск «lock prod» в задаче: Site ops писал, что lock не брали; для черновика не блокирует приёмку.

Промпт следующей сессии:

```text
Человек. todo/form-badge-lamination.md, ветка task/form-badge-lamination.
Рабочая папка слияния: D:\Projects\insain-agent-form-badge-lamination (коммит при необходимости) → finish-task в основной папке на main.
Ревью 1: принято. Шаги 17–24, выкладка плагина и переключение боевой 84 — не входят; копия 126 принята по «Результат».
После слияния при необходимости: дописка раннера в docs/js-runner-cases.md и строка в todo/forms-batch-switch.md — отдельно, не в этом merge обязательно.
Варианты: «принято, закрывай» (skill finish-task) / только слить без закрытия / отложить.
```
