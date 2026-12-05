# tablets-isshaft-port

Статус: выкатка
Сложность: средняя
Implementer: Gemini 4 Hydrogen High
Reviewer: Auto
Site ops: Grok 4.7
Почему: предпосылка `form-tabs-9may` — древко `isShaft` в дефолте формы 76 не считается в `tablets.py`; плейсхолдеры `{{numW}}`/`{{numH}}` в блоке формы 36 ломают формы без этих полей.

## Цель

Калькулятор `tablets` на боевом API считает опцию древка `isShaft` по формуле `js_legacy/calc/calcTablets.js` (строки 139–158): труба по длине, две клипсы `PlasticClips`, 0,13 ч оператора на изделие; не через `calc_set_shaft`. Пропуск `calcTablets option isShaft` снят из `scripts/js_port_gaps_allowed.txt`. В `wp-plugin/forms/tablets.js` в блоке `/* form 36 */` ширина и высота читаются через `get_value_from(1337)` и `get_value_from(1373)`, без плейсхолдеров `{{numW}}`/`{{numH}}`. После закрытия задачи `form-tabs-9may` может продолжить блок `/* form 76 */`.

## Контекст и ссылки

- Блокер и числа — журнал 05.12.2026 в `todo/form-tabs-9may.md` (worktree `form-tabs-9may`).
- `.cursor/skills/port-fix-prerequisite/SKILL.md` — порядок эталонов, соседи, деплой API.
- `js_legacy/calc/calcTablets.js` — эталон `isShaft`; `calc_service/common/process_tools.py::calc_set_shaft` — не подставлять (флажковая палочка, другие cost/price/time).
- `calc_service/calculators/tablets.py`, docstring «не перенесено» — обновить после порта древка.
- `calc_service/data/materials/flag.json` — `PlasticShaft`, `PlasticClips` (как `findMaterial('misc', …)` в JS).
- Раннер дефолта формы 76 (mode 1):  
  `node scripts/run_js_calc.mjs calcTablets --data current --args '[1,[297,420],"PVC5",{"Material":"isMaterial","isCutManual":"KeencutEvolutionE2","isPrint":{"printerID":"Technojet160ECO","resolution":1,"surface":"isPlain","color":"4+0"},"isShaft":{"shaftID":"PlasticShaft","length":1}},1]'`  
  → cost 1497.74, price 2423.184, time_hours 0.63, time_ready 16.99, weight_kg 0.54 (# JS, 05.12.2026).
- Без `isShaft` на том же входе Python и JS уже сходятся (price 1928.584) — эталоны форм 36/48/51 не переснимать без расхождения.
- Остальное не открывать.

## Scope

- В git (Implementer): порт ветки `isShaft` в `tablets.py` (параметры API — camelCase/snake_case как у соседних опций); строки в `materials`; схема `get_param_schema` / `get_options` при необходимости. Удалить `calcTablets option isShaft` из `scripts/js_port_gaps_allowed.txt`; поправить `calc_service/tests/test_js_port_gaps.py`, если assert завязан на пропуск. Эталон раннера дефолта формы 76 с древком в `test_tablets.py` (`# JS, 05.12.2026`), строка в `docs/js-runner-cases.md`. Тест: новый кейс падает без правки `tablets.py`. Эталоны `REF_FORM_DEFAULT`, `REF_FORM48_*`, `REF_FORM51_*` — без сдвига `price`/`time_ready`. В `wp-plugin/forms/tablets.js` только блок `/* form 36 */`: заменить `{{numW}}`/`{{numH}}` на `numFrom(ezfc_functions.get_value_from(1337, …))` / `…(1373, …)` по образцу соседних полей; комментарий в шапке файла согласовать с фактом. При необходимости — правка harness-тестов JS (form 36/51), чтобы не подставляли `0` в несуществующие плейсхолдеры.
- На проде (Site ops): после слияния в `main` и зелёного CI — skill `deploy-api`; smoke `POST /api/v1/calc/tablets` на теле эталона формы 76 с древком; принятые копии 120/121/122 — дефолты без изменения цены (древко в API на копиях пока не уходит, пока не выкладывают плагин).

## Файлы

- `calc_service/calculators/tablets.py`
- `calc_service/tests/test_calculators/test_tablets.py`
- `scripts/js_port_gaps_allowed.txt`
- `calc_service/tests/test_js_port_gaps.py`
- `docs/js-runner-cases.md`
- `wp-plugin/forms/tablets.js`
- `calc_service/tests/test_wp_plugin_forms.py` — только если меняется контракт form 36

## Не-scope

- `todo/form-tabs-9may.md` — блок `/* form 76 */`, копия, эталон формы 76 в тесте (после закрытия этой задачи).
- `calcTablets option isAdhesiveLayer` — остаётся в allowed; `chkAdhesiveLayer` в JS без изменений.
- `shild.py`, JSON цен, боевые страницы и переключение формы 76.
- Фрезеровка формы 36 в `calcApi` (уже в URL-only).

## Критерии приёмки

- [x] `python scripts/js_port_gaps.py calcTablets --check --allowed scripts/js_port_gaps_allowed.txt` — в отчёте нет `нет в Python: option isShaft`; строки `calcTablets option isShaft` в allowed нет.
- [x] `node scripts/run_js_calc.mjs calcTablets --data current --args '[1,[297,420],"PVC5",{"Material":"isMaterial","isCutManual":"KeencutEvolutionE2","isPrint":{"printerID":"Technojet160ECO","resolution":1,"surface":"isPlain","color":"4+0"},"isShaft":{"shaftID":"PlasticShaft","length":1}},1]'` и `python -m pytest calc_service/tests/test_calculators/test_tablets.py -k form76 -q` (или имя нового кейса) — `cost`/`price`/`time_ready`/`weight_kg` как в журнале `form-tabs-9may`, `rel=0.001`.
- [x] `python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_js_port_gaps.py -q` — `passed`; эталоны form 36/48/51 без сдвига.
- [x] В `wp-plugin/forms/tablets.js` в блоке `/* form 36 */` нет `{{numW}}` и `{{numH}}`; есть обращения к id 1337 и 1373.
- [x] Откат только `tablets.py` — новый кейс с древком `failed`, старые эталоны `passed` (числа в отчёте).
- [ ] После деплоя API: `curl` на прод `POST /api/v1/calc/tablets` с телом эталона древка — `price` и `time_ready` как у раннера.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: деплой API меняет ответ для запросов с `is_shaft`; копии с плагином без передачи древка в API не затронуты. Плагин с правкой form 36 не выкладывать в этой задаче без отдельного решения.
- Цены: только из JSON (`PlasticShaft`, `PlasticClips`, `costOperator`, margin из common).
- Формы: принятые копии slug `tablets` (36, 48, 51) — не ломать дефолты.

## Режим

прод

## Ревью 1

**Вердикт:** принято (статус `ревью` — слияние и выкатка у человека / Site ops).

**Сверка с критериями (локально):**

| Критерий | Проверка |
| --- | --- |
| Пропуск `isShaft` снят | `js_port_gaps.py calcTablets --check` → `ok`; строки `calcTablets option isShaft` в allowed нет; `test_js_port_gaps` — `isShaft` не в «нет в Python» |
| Эталон формы 76 с древком | `_shaft_part` по `calcTablets.js` 139–158: труба по длине, 2× `PlasticClips`, 0,13 ч×n, наценки material/operation + `marginTablets` в `calculate`; `calc_set_shaft` не используется. `pytest -k form76_shaft` и смежные кейсы — `passed` |
| Соседи 36/48/51 | Старые `REF_FORM*` в diff не тронуты; harness без подстановки `{{numW}}`/`{{numH}}`, stub id 1337/1373 |
| `tablets.js` form 36 | `{{numW}}`/`{{numH}}` только `{{numN}}`; width/height через `get_value_from(1337/1373, true)`; блоки 48/51 не менялись по смыслу |
| Регрессия | `python scripts/dev.py check --auto` → 1075 passed, 2 skipped; откат `tablets.py` — в отчёте Implementer новые кейсы падают, старые эталоны проходят |

**Инварианты AGENTS.md:** цены из JSON (`flag`/`misc`), `materials` с `code`/`name`/`title`, обязательные поля ответа через `execute`, комментарии по-русски — без замечаний.

**Желательно (не блокер):**

- При слиянии в `main` внести строку раннера из «Результат» в `docs/js-runner-cases.md` (в diff её нет по согласованию).
- В `_shaft_part` сначала каталог `flag`, в JS — `findMaterial('misc', …)`; для `PlasticShaft` эталоны совпадают, при будущих id стоит держать паритет каталогов.

**Вне scope:** критерий smoke на проде после `deploy-api` — Site ops после слияния; `time_hours` 0,88 vs 0,89 без древка при n=5 — уже в «Найдено вне scope».

## Журнал передач

05.12.2026 — Analyst, Grok 4.7 — предпосылка из `form-tabs-9may`, вариант 1 человека — дальше Implementer
05.12.2026 — Implementer, Gemini 4 Hydrogen High — портирована опция `is_shaft` (`PlasticShaft` + `PlasticClips`) в `tablets.py`, убраны `{{numW}}`/`{{numH}}` из `/* form 36 */` в `wp-plugin/forms/tablets.js`, `make check` зелёный — дальше Reviewer
05.12.2026 — Reviewer, Auto — ревью 1: принято (`check --auto` зелёный, эталоны isShaft и form 36/48/51); при слиянии — строка в `docs/js-runner-cases.md` из «Результат» — дальше человек (коммит, merge в main), затем Site ops (`deploy-api`, smoke POST tablets с древком)
05.12.2026 — человек — принято: слить в main, статус выкатка, push — дальше Site ops

## Найдено вне scope

- `calc_set_shaft` — другая операция (флажок), см. журнал `form-tabs-9may`.
- На входе `n=5` без `is_shaft` (PVC5, KeencutEvolutionE2, Technojet160ECO) `time_hours` в Python 0.88 ч против 0.89 ч в JS (при этом `time_ready` укладывается в `rel <= 0.001`).

## Результат

- Ветка, PR или коммит: `task/tablets-isshaft-port`, слияние в `main` после приёмки 05.12.2026.
- Период: 05.12.2026
- Часы человека:
- Работа агентов: Implementer (Gemini 4 Hydrogen High), Reviewer (Auto)
- Было / стало: `tablets.py` не считал опцию древка `isShaft` (`calcTablets option isShaft` в `js_port_gaps_allowed.txt`), в `/* form 36 */` `wp-plugin/forms/tablets.js` использовались плейсхолдеры `{{numW}}`/`{{numH}}` → портирована ветка `_shaft_part` по `calcTablets.js` (139–158), снят пропуск `isShaft`, в `/* form 36 */` `{{numW}}`/`{{numH}}` заменены на `numFrom(ezfc_functions.get_value_from(1337, true))` / `1373`.
- Сделано:
  - `calc_service/calculators/tablets.py`: добавлен метод `_shaft_part` (поддержка `is_shaft`/`isShaft`, `shaft_id`/`shaftID`, `length`), расход `PlasticShaft` (по длине) и `PlasticClips` (2 шт на изделие), 0.13 ч оператора на изделие (`COST_OPERATOR`, `MARGIN_MATERIAL`, `MARGIN_OPERATION`, общая наценка `marginTablets` без добавления `time_ready` в `max`), обновлены `get_tool_schema`, `get_param_schema` и docstring.
  - `scripts/js_port_gaps_allowed.txt` и `calc_service/tests/test_js_port_gaps.py`: удалена строка `calcTablets option isShaft`, `MAX_ALLOWED` снижен до 23, обновлена проверка цепочки `calcTablets`.
  - `wp-plugin/forms/tablets.js`: в блоке `/* form 36 */` `{{numW}}`/`{{numH}}` заменены на `numFrom(ezfc_functions.get_value_from(1337, true))` и `numFrom(ezfc_functions.get_value_from(1373, true))`, шапка файла приведена к факту.
  - `calc_service/tests/test_calculators/test_tablets.py`: добавлены эталоны JS от 05.12.2026 (`REF_FORM76_SHAFT` на `mode` 0/1/2, `REF_SHAFT_SCALED` на 5 шт × 1.5 м, проверки camelCase/no-op/ошибок и `materials`), обновлены harness-тесты форм 36/48/51 (без подстановки `{{numW}}`/`{{numH}}`, с id 1337/1373).
  - `docs/js-runner-cases.md`: строка `calcTablets` form 76 shaft, `tablets`, 2423.184.
- Чем проверено:
  - `node scripts/run_js_calc.mjs calcTablets --data current --args '[1,[297,420],\"PVC5\",{\"Material\":\"isMaterial\",\"isCutManual\":\"KeencutEvolutionE2\",\"isPrint\":{\"printerID\":\"Technojet160ECO\",\"resolution\":1,\"surface\":\"isPlain\",\"color\":\"4+0\"},\"isShaft\":{\"shaftID\":\"PlasticShaft\",\"length\":1}},1]'` → `cost 1497.74, price 2423.184, time_hours 0.63, time_ready 16.99, weight_kg 0.54`.
  - `python scripts/js_port_gaps.py calcTablets --check --allowed scripts/js_port_gaps_allowed.txt` → `ok`; в отчёте `calcTablets` только `option isAdhesiveLayer`.
  - `python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_js_port_gaps.py calc_service/tests/test_wp_plugin_forms.py calc_service/tests/test_calculators/test_pockets.py calc_service/tests/test_calculators/test_plaque.py -q` → `130 passed`.
  - Откат только `tablets.py` (`git stash push -- calc_service/calculators/tablets.py`): `8 failed` (новые тесты `is_shaft` и схем, например `REF_FORM76_SHAFT` `cost 1192.74` вместо `1497.74`), `78 passed` (все старые эталоны). После `git stash pop` и `python scripts/dev.py check` — зелёный.
- Не сделано и почему: деплой API (`deploy-api`) и smoke `POST /api/v1/calc/tablets` с древком — Site ops после push и зелёного CI. Плагин с правкой form 36 не выкладывать.
- Требуется решение: нет, человек принял слияние и выкатку.