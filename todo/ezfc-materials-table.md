# ezfc-materials-table

Статус: выкатка
Сложность: средняя
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Opus 5.5
Почему: на боевой форме 99 нет блока материалов, а `ezfc_swap.py check`/`smoke` его не проверяют; правка живой формы и ворота переключения — два контура.

## Цель

На https://insain.ru/catalog/shirokoformatnaya-pechat-na-zakaz/ пользователь с правом `read_material` видит таблицу «Расход материалов» (название, размер, количество, без внутренних `code`). `python scripts/ezfc_swap.py check` останавливает переключение, если у копии нет `htmMaterial` с `data-material-table`. `smoke` проверяет этот блок у залогиненного пользователя с `read_material`.

## Контекст и ссылки

- Сверка БД прода 01.01.2027: среди боевых API-форм блок отсутствует только у формы **99** `CalcPrintWide duplicate` (`print_roll`). У старой формы 23 блока тоже не было; в пакете 1 это записали как «не регрессия».
- Остальные боевые API-формы (`79`, `86–89`, `91–98`, `100`, `102`, `103`, `105–112`, `134`) содержат `htmMaterial` с `hidden=0`. У формы 88 `htmMaterial` лежит в `grpCalc`, отдельной `grpMaterial` нет — таблица при этом есть.
- Копии `101–131` и ещё не переключённые боевые формы блок содержат.
- Эталон разметки: `docs/ezfc-api-migration.md`, «Блок результата» (`grpMaterial` + `htmMaterial`, `[access capability="read_material"]`, `.data-material-table`). Вывод заполняет `insaincalc.showResult` в `wp-plugin/js/insain-calc-bridge.js`.
- Проверка swap: `scripts/ezfc_swap.py`, `scripts/ezfc_swap_apply.php`, `calc_service/tests/test_ezfc_swap.py`. Сейчас `check` смотрит `calcApi`, скидку и GET; `smoke` — HTTP 200, `ezfc-form-<copy>` и `calcApi('<slug>'`.
- Гостевой HTML таблицу не содержит: блок закрыт `read_material`. Проверка smoke — только с сессией пользователя, у которого есть это право.
- Структура формы правится в админке ezFC, не импортом снимка (`docs/site/access-tools.md`).
- Остальное не открывать.

## Scope

Смешанная задача.

- В git (Implementer):
  1. В `scripts/ezfc_swap_apply.php` для каждой копии требовать элемент `htmMaterial`, в HTML которого есть `data-material-table`. Нет блока — ошибка `check`/`apply`, запись не выполняется.
  2. В `scripts/ezfc_swap.py smoke` после проверки `calcApi` запросить страницу от пользователя с `read_material` и убедиться, что в HTML есть `data-material-table`. Гостевой запрос для этой проверки не использовать. Учётные данные в git и в вывод не писать.
  3. Тесты в `calc_service/tests/test_ezfc_swap.py`: отсутствие блока — ошибка проверки; smoke без `data-material-table` — FAIL.
  4. `python scripts/dev.py check`.
- На проде (Site ops, после слияния git-части, под `lock prod`):
  1. Бэкап БД: `sudo -u www-data wp db export /tmp/insain-db-ezfc-materials-table-<ГГГГММДД-ЧЧММ>.sql --path=/var/www/insain.ru`.
  2. В админке ezFC на форме **99** добавить `grpMaterial` и `htmMaterial` по эталону формы 79 / `docs/ezfc-api-migration.md`. Id полей ввода и custom JS не менять. Форму не импортировать. Резервную форму 23 на черновике 2586893 не трогать.
  3. `wp cache flush`. Под пользователем с `read_material` открыть URL из цели: после расчёта в `.data-material-table` есть строки материалов, внутренних `code` нет. `POST /api/v1/calc/print_roll` → 200.
  4. `python scripts/ezfc_swap.py check --batch 2` — код 0 (форма 99 в пакете 2 не входит; команда проверяет, что новый критерий не ломает уже переключённые копии пакета 2). Отдельно SQL/check по форме 99: `htmMaterial` и `data-material-table` на месте.
  5. Снимок `site/forms/99.json` после правки. Дописку для `docs/site/forms.md` при необходимости — в «Результат».

## Файлы

- `scripts/ezfc_swap.py`, `scripts/ezfc_swap_apply.php`, `calc_service/tests/test_ezfc_swap.py`
- `todo/ezfc-materials-table.md`
- `site/forms/99.json`
- WordPress: элементы формы ezFC **99** (`grpMaterial`, `htmMaterial`)

## Не-scope

- Форма 88: вынос `htmMaterial` в отдельную `grpMaterial`.
- Остальные боевые API-формы и копии `101–131`: блок уже есть.
- Переключение пакета 3 — `todo/forms-batch-switch-3.md` после этой задачи.
- Цены, калькуляторы, `wp-plugin/forms/print_roll.js`, `read_file = 1`.
- Показ таблицы гостю: доступ остаётся `read_material`.

## Критерии приёмки

- [x] `python -m pytest -q calc_service/tests/test_ezfc_swap.py` — зелёный; тест падает, если у копии нет `htmMaterial`/`data-material-table` или smoke не видит таблицу.
- [ ] SQL на проде: у формы 99 есть `htmMaterial` и `data-material-table`, `hidden=0`. У формы 23 по-прежнему нет `htmMaterial`.
- [ ] Под пользователем с `read_material` страница из цели после расчёта показывает «Расход материалов» с названием, размером и количеством; внутренних `code` нет. `POST /api/v1/calc/print_roll` → 200.
- [ ] `python scripts/ezfc_swap.py check --batch 2` — код 0.
- [x] `python scripts/dev.py check` — код 0.

## Проверки

- [x] `python scripts/dev.py check` — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: правка структуры живой формы 99. Откат — restore элементов из бэкапа БД `/tmp/insain-db-ezfc-materials-table-….sql` либо удаление добавленных `grpMaterial`/`htmMaterial` в админке.
- Цены: нет.
- Формы: только блок результата формы 99; поля ввода и JS не менять.

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату [docs/agents/workflow.md](../docs/agents/workflow.md).

- 01.01.2027 — Analyst, Grok 4.7 — сверка прода: нет таблицы только у формы 99; задача на блок материалов и ворота swap — дальше человек
- 01.01.2027 — человек — сначала очистить main (коммит или убрать чужие правки), затем Implementer — дальше человек
- 01.01.2027 — человек — сам очистит main и напишет «продолжай» — дальше человек
- 01.01.2027 — человек — запустить Implementer сейчас, `site/ux/` не трогать — дальше Implementer
- 01.01.2027 — Implementer, Grok 4.7 — git-ворота: check требует htmMaterial/data-material-table, smoke с сессией read_material; pytest и dev.py check зелёные — дальше Reviewer
- 01.01.2027 — Reviewer, Auto — принято по git-diff; критерии прода открыты — дальше человек (слияние), затем Site ops
- 01.01.2027 — человек — принято: слить в main, выкатить git-часть и передать Site ops — дальше Site ops

## Ревью 1

**Вердикт:** принято (git-часть scope).

**Критерии (git):**

| Критерий | Проверка |
| --- | --- |
| pytest `test_ezfc_swap.py` | `11 passed` (повтор Reviewer), тесты на PHP `mat`, `check_copy_material_block`, smoke FAIL без таблицы/учётки |
| `dev.py check` | `check --auto` → 1161 passed, 2 skipped; 82 passed; код 0 |
| PHP check/apply — блок материалов | `ezfc_swap_apply.php`: счётчик `has_material`, ошибка «нет htmMaterial с data-material-table», `ezfc_swap_stop` до записи; колонка `mat` в выводе |
| smoke — сессия read_material | Гость: форма + `calcApi`; затем `_fetch_page` с `auth_opener`; без `INSAIN_SMOKE_*` или без маркера — exit 1; пароль/логин в вывод тестами не утекают |
| Инварианты AGENTS.md | Цен/кода калькуляторов нет; секреты в git не добавлены; комментарии по-русски |

**Критерии (прод):** SQL форма 99, браузер с расчётом, `check --batch 2`, `site/forms/99.json` — не проверялись локально; по задаче это Site ops после слияния, не блокер ревью git-части.

**`docs/dashboard.md`:** смена статуса задачи на «ревью» — ожидаемо при `make check` / правке `todo/` (reviewer.md), вне scope как замечание нет.

**Замечания:**

- `желательно`: в `run_smoke` один `auth_opener` передаётся в `ThreadPoolExecutor` (до 4 потоков); `CookieJar`/opener не гарантированно thread-safe — при флаках на проде рассмотреть opener на поток или последовательные auth-запросы.
- `желательно`: `check_copy_material_block` в Python только для unit-тестов; боевой `check` идёт через PHP — ок по scope, но дублирования логики на стороне `ezfc_swap.py check` нет (осознанно).

**Сверка полноты опций ezFC:** не применимо — задача не перевод формы на API и не копия для приёмки, только ворота swap и блок материалов.

## Найдено вне scope

- Форма 88: `htmMaterial` внутри `grpCalc`, без `grpMaterial`.

## Результат

- Ветка, PR или коммит: `task/ezfc-materials-table`, без коммита (по правилу сессии)
- Период: 01.01.2027
- Часы человека: 0
- Работа агентов: Implementer Grok 4.7, git-часть
- Было / стало: `ezfc_swap.py check`/`apply` не смотрели блок материалов, `smoke` ходил только гостем. Стало: копия без `htmMaterial` с `data-material-table` — ошибка check/apply; smoke после `calcApi` запрашивает страницу с сессией `read_material` и требует `data-material-table`.
- Сделано: в `scripts/ezfc_swap_apply.php` для каждой копии обязателен `htmMaterial` с `data-material-table` (иначе ошибка, запись не идёт; в таблице check колонка `mat`). В `scripts/ezfc_swap.py smoke` гостевой HTML по-прежнему проверяет форму и `calcApi`, затем отдельный запрос с логином `INSAIN_SMOKE_USER` / `INSAIN_SMOKE_PASSWORD` (окружение или локальный `.env`); без учётки или без таблицы — FAIL; логин и пароль в вывод не пишутся. Тесты: отсутствие блока — ошибка проверки; smoke без `data-material-table` — FAIL.
- Чем проверено: `python -m pytest -q calc_service/tests/test_ezfc_swap.py` → `11 passed in 0.21s`. `python scripts/dev.py check` → `1161 passed, 2 skipped in 177.21s`; `82 passed in 4.22s`; код 0.
- Не сделано и почему: прод, форма 99, SQL, браузер с `read_material`, `check --batch 2`, снимок `site/forms/99.json` — контур Site ops после слияния. Коммит и push не делались.
- Требуется решение: нет. Для smoke на проде Site ops задаёт `INSAIN_SMOKE_USER` и `INSAIN_SMOKE_PASSWORD` пользователя с `read_material` в окружении или локальном `.env`.
