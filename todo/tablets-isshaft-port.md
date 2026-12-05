# tablets-isshaft-port

Статус: черновик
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

- [ ] `python scripts/js_port_gaps.py calcTablets --check --allowed scripts/js_port_gaps_allowed.txt` — в отчёте нет `нет в Python: option isShaft`; строки `calcTablets option isShaft` в allowed нет.
- [ ] `node scripts/run_js_calc.mjs calcTablets --data current --args '[1,[297,420],"PVC5",{"Material":"isMaterial","isCutManual":"KeencutEvolutionE2","isPrint":{"printerID":"Technojet160ECO","resolution":1,"surface":"isPlain","color":"4+0"},"isShaft":{"shaftID":"PlasticShaft","length":1}},1]'` и `python -m pytest calc_service/tests/test_calculators/test_tablets.py -k form76 -q` (или имя нового кейса) — `cost`/`price`/`time_ready`/`weight_kg` как в журнале `form-tabs-9may`, `rel=0.001`.
- [ ] `python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_js_port_gaps.py -q` — `passed`; эталоны form 36/48/51 без сдвига.
- [ ] В `wp-plugin/forms/tablets.js` в блоке `/* form 36 */` нет `{{numW}}` и `{{numH}}`; есть обращения к id 1337 и 1373.
- [ ] Откат только `tablets.py` — новый кейс с древком `failed`, старые эталоны `passed` (числа в отчёте).
- [ ] После деплоя API: `curl` на прод `POST /api/v1/calc/tablets` с телом эталона древка — `price` и `time_ready` как у раннера.

## Проверки

- [ ] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: деплой API меняет ответ для запросов с `is_shaft`; копии с плагином без передачи древка в API не затронуты. Плагин с правкой form 36 не выкладывать в этой задаче без отдельного решения.
- Цены: только из JSON (`PlasticShaft`, `PlasticClips`, `costOperator`, margin из common).
- Формы: принятые копии slug `tablets` (36, 48, 51) — не ломать дефолты.

## Режим

прод

## Журнал передач

05.12.2026 — Analyst, Grok 4.7 — предпосылка из `form-tabs-9may`, вариант 1 человека — дальше Implementer

## Найдено вне scope

- `calc_set_shaft` — другая операция (флажок), см. журнал `form-tabs-9may`.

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