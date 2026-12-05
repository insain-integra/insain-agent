# print-roll-size-mm

Статус: выкатка
Сложность: низкая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Grok 4.7
Почему: тот же класс, что закрытые `flag-materials-size-mm` и `pennant-materials-size-mm`: у плёнки рулона нет `size_mm`, длина округлена до 2 знаков. Цена tablets уже совпала.

## Цель

На дефолте формы 76 (1 шт., 297×420, PVC5, экосольвент Technojet160ECO, древко PlasticShaft 1 м, mode 1) строка ORAJET3640 в `materials` ответа tablets совпадает со старым JS: `size_mm` `[1260, 0]`, длина `0.6017` м (в таблице `showMaterials` это 0.61 м, не 0.60). `price` 2423.184 и `time_ready` 16.99 не меняются.

## Контекст и ссылки

- Блокер — `todo/form-tabs-9may.md`, журнал 05.12.2026, шаг 3а `.cursor/skills/ezfc-form-to-api/verify.md`. Skill починки — `.cursor/skills/port-fix-prerequisite/SKILL.md`, шаги 8–11.
- Образец — закрытые `flag-materials-size-mm` и `pennant-materials-size-mm` (`docs/history/log.md`): строка материала через `material_line()` с `size_mm` из каталога. Копировать этот приём, не схему флага.
- JS: `js_legacy/calc/calcPrintRoll.js` около строки 124 — `result.material.set(materialID,[material.name,sizeMaterial,lenMaterial/1000])`, без округления длины. Вызов из `js_legacy/calc/calcTablets.js` около строки 107.
- Python: `calc_service/calculators/print_roll.py` строки 350–356 — `quantity: round(len_with_defects / 1000.0, 2)`, ключа `size_mm` нет. Цена считается из `len_with_defects` до этого округления (строки 249–256 и 331–336).
- Каталог: `calc_service/data/materials/roll.json`, `ORAJET3640.size` включает `[1260, 0]`. Число не хардкодить: в ответ писать выбранный размер рулона.
- Вход и цена — `REF_FORM76_SHAFT` / `EXPECTED_FORM76_SHAFT_BY_MODE[1]` в `calc_service/tests/test_calculators/test_tablets.py`. Файл не менять.
- Раннер дефолта: `node scripts/run_js_calc.mjs calcTablets --data current --args '[1,[297,420],"PVC5",{"Material":"isMaterial","isCutManual":"KeencutEvolutionE2","isPrint":{"printerID":"Technojet160ECO","resolution":1,"surface":"isPlain","color":"4+0"},"isShaft":{"shaftID":"PlasticShaft","length":1}},1]'` — price 2423.184, time_ready 16.99; у плёнки `[1260, 0]` и длина 0.6017.
- Боевой `POST https://insain.ru/api/v1/calc/tablets` на этом входе уже отдаёт price 2423.184, time_ready 16.99; у ORAJET3640 `quantity` 0.6 и нет `size_mm`.
- Остальное не открывать.

## Scope

- В git (Implementer): в строке материала `print_roll` писать `size_mm` выбранного рулона и длину `len_with_defects / 1000` без `round(..., 2)`, через `material_line()`. Тест на дефолт формы 76: `size_mm` `[1260, 0]`, `quantity` 0.6017 (rel 0.001), `price` 2423.184 и `time_ready` 16.99. Эталоны длины и размера — только с раннера, пометка `# JS, 05.12.2026`.
- Существующие эталоны `price` / `time_ready` в `test_print_roll.py` не сдвигать. Если у дефолта формы 23 (`quantity` 1.2, price 1544) длина без округления выйдет за rel 0.001 — поправить только этот assert длины по раннеру, цену не трогать.
- На проде (Site ops): после merge в `main` и зелёного CI — skill `deploy-api`; smoke `POST /api/v1/calc/tablets` телом `REF_FORM76_SHAFT`. Ожидается `size_mm` `[1260, 0]`, `quantity` около 0.6017, `price` 2423.184, `time_ready` 16.99.

## Файлы

- `calc_service/calculators/print_roll.py`
- `calc_service/tests/test_calculators/test_print_roll.py`
- `docs/js-runner-cases.md` — команда дефолта формы 76 и длина/размер ORAJET3640, если такой строки ещё нет. Строку цены `calcTablets form 76 shaft` (2423.184) не дублировать.

Соседи — только прогон, файлы не менять: `test_tablets.py`, `test_presswall.py`, `test_rollup.py`, `test_canvas.py`, `test_heat_press.py`.

## Не-scope

- `calc_service/calculators/tablets.py`, `calc_service/tests/test_calculators/test_tablets.py`, `wp-plugin/forms/tablets.js`, копия формы 76, `todo/form-tabs-9may.md` (кроме снятия «ждёт» при close).
- `isAdhesiveLayer` и `scripts/js_port_gaps_allowed.txt`.
- Такой же пробел `size_mm` в других калькуляторах (sticker, cut_plotter, print_wide и остальные), если этот блокер их не сверял.
- `calc_service/data/`, цены и наценки.
- `presswall.py` и `test_presswall.py` (их держит `todo/presswall-banner-mode.md`).
- `docs/site/forms.md`, `STATUS.md`, `BACKLOG.md`, `todo/EPIC-*.md`, `todo/forms-batch-switch.md`. В `BACKLOG.md` уже есть заметка про `size_mm` формы print-roll: эта строка `print_roll.py` её закрывает по калькулятору, файл бэклога не править.

## Критерии приёмки

Каждый пункт — команда и ожидаемый результат.

- [x] Дефолт формы 76. В тесте ORAJET3640: `size_mm` `[1260, 0]`, `quantity` 0.6017 (rel 0.001). `price` 2423.184, `time_ready` 16.99 (rel 0.001). Без правки `print_roll.py` кейс падает.

```powershell
python -m pytest calc_service/tests/test_calculators/test_print_roll.py -q -k "form76 or size_mm or orajet"
```

- [x] Старые эталоны рулона на месте: `price` и `time_ready` прежние, в том числе дефолт формы 23 — price 1544, time_ready 16.52.

```powershell
python -m pytest calc_service/tests/test_calculators/test_print_roll.py -q
```

- [x] Тест падает без правки: `git stash push -- calc_service/calculators/print_roll.py`, затем pytest нового кейса — `failed`; старые эталоны цены — `passed`. После `git stash pop` — снова `passed`.

- [x] Соседи не сдвинулись по цене и сроку. Упал эталон `price` или `time_ready` — стоп, `заблокировано: аналитик`, файл соседа не переснимать.

```powershell
python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_calculators/test_presswall.py calc_service/tests/test_calculators/test_rollup.py calc_service/tests/test_calculators/test_canvas.py calc_service/tests/test_calculators/test_heat_press.py -q
```

- [ ] Боевой API после деплоя, тело `REF_FORM76_SHAFT`: у ORAJET3640 есть `size_mm` `[1260, 0]`, `quantity` около 0.6017, `price` 2423.184, `time_ready` 16.99.

```powershell
Invoke-RestMethod -Method Post -Uri https://insain.ru/api/v1/calc/tablets -ContentType 'application/json' -Body '{"quantity":1,"width":297,"height":420,"material_id":"PVC5","material_mode":"isMaterial","is_cut_manual":"KeencutEvolutionE2","is_print":{"printer_id":"Technojet160ECO","resolution":1,"surface":"plain","color":"4+0"},"is_shaft":{"shaft_id":"PlasticShaft","length":1},"mode":1}' | ConvertTo-Json -Depth 6
```

## Проверки

- [x] `python scripts/dev.py check` — код выхода 0
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: деплой API добавит `size_mm` и снимет округление длины у всех вызовов `print_roll` (таблички 36, 48, 51, 68, прессвол, роллап, холст, термопресс, прямой вызов). `price` и `time_ready` не должны сдвинуться: стоимость считается до округления строки материала.
- Цены: JSON не трогать. Дефолт формы 76 — price 2423.184.
- Формы: форму 76, плагин и копию не трогать.

## Режим

обычный

## Журнал передач

05.12.2026 — человек — вариант 1 для `form-tabs-9may`: быстрая предпосылка `size_mm` и длины ORAJET3640 по образцу `flag-materials-size-mm` — дальше Analyst
05.12.2026 — Analyst, Grok 4.7 — задача заведена, `form-tabs-9may` ждёт закрытия; форму 76 не продолжать — дальше Implementer
05.12.2026 — Implementer, Grok 4.7 — строка ORAJET3640 через `material_line()`: `size_mm` выбранного рулона и длина без `round`; эталон раннера `[1260, 0]` и `0.6017`, price `2423.184` и time_ready `16.99` на месте; соседи зелёные — дальше Reviewer
05.12.2026 — Reviewer, Auto — ревью 1: **принято**; diff в scope (`print_roll.py`, `test_print_roll.py`, `docs/dashboard.md`, задача); боевой smoke — Site ops после merge — дальше человек
05.12.2026 — человек — принято: слить в main, статус выкатка, push — дальше Site ops

## Ревью 1

**Вердикт:** принято. Статус задачи остаётся `ревью`.

### Diff и scope

- Изменены: `calc_service/calculators/print_roll.py`, `calc_service/tests/test_calculators/test_print_roll.py`, `docs/dashboard.md`, `todo/print-roll-size-mm.md`.
- Не тронуты (как требовалось): `tablets.py`, `test_tablets.py`, `docs/js-runner-cases.md`, общие файлы из не-scope.

### Код

- `print_roll.py`: строка рулона через `material_line()`; `size_mm` из `best_size_material` (выбранный рулон, не хардкод); `quantity` = `len_with_defects / 1000` без `round(..., 2)`. Себестоимость/цена по-прежнему от `len_with_defects` до строки материала — инвариант цены соблюдён.
- Комментарий по JS уместен; русский текст в норме.

### Тесты

- `test_form76_orajet_size_mm`: вход `REF_FORM76_SHAFT` совпадает с каноном в `test_tablets.py`; эталоны `cost`/`price`/`time_ready` mode 1 и ORAJET3640 `[1260, 0]` / `0.6017` с пометкой `# JS, 05.12.2026`; проверки `name`/`title`.
- Старые кейсы `test_print_roll.py`: 19 passed, в т. ч. форма 23 — price 1544, time_ready 16.52, `quantity` 1.2 без сдвига.
- Соседи: 143 passed (`test_tablets`, presswall, rollup, canvas, heat_press).
- Stash только `print_roll.py`: новый кейс failed (`size_mm` None, `quantity` 0.6), остальные 18 passed; после pop — зелёный.

### Команды (Reviewer, 05.12.2026)

```text
python -m pytest calc_service/tests/test_calculators/test_print_roll.py -q -k "form76 or size_mm or orajet"  → 1 passed
python -m pytest calc_service/tests/test_calculators/test_print_roll.py -q  → 19 passed
python -m pytest … test_tablets.py test_presswall.py test_rollup.py test_canvas.py test_heat_press.py -q  → 143 passed
python scripts/dev.py check --auto  → 1076 passed, 2 skipped, код 0
```

### Критерии приёмки

| Пункт | Статус |
| --- | --- |
| Дефолт формы 76 в тесте | выполнен |
| Старые эталоны print_roll | выполнен |
| Тест падает без правки калькулятора | выполнен |
| Соседи по price/time_ready | выполнен |
| Боевой POST после деплоя | не проверялось (Site ops) |

### Self-review (AGENTS.md)

- Scope: только заявленные файлы; цены/JSON не тронуты; внутренние `code` в ответе как были.
- `make check` / `check --auto` зелёный на полном diff ветки.

### Замечания

- `желательно`: при слиянии в `main` перенести дописку в `docs/js-runner-cases.md` из раздела «Результат» задачи (в ветке файл не менялся — осознанно).
- `желательно`: дублирование `REF_FORM76_SHAFT` в `test_print_roll.py` при неизменном `test_tablets.py` — приёмлемо; при расхождении канона упадут оба контура.

## Найдено вне scope

- Пусто.

## Результат

- Ветка, PR или коммит: ветка `task/print-roll-size-mm`, worktree `D:\Projects\insain-agent-print-roll-size-mm`. Коммита нет.
- Период: 2026-12-05
- Часы человека: оценка 1 ч — 1 ч на коммит задачи
- Работа агентов: Implementer, Grok 4.7, одна сессия 05.12.2026
- Было / стало: строка рулона писалась словарём, длина `round(len_with_defects / 1000, 2)`, без `size_mm`. Стало: `material_line()` с `size_mm` выбранного рулона и длиной `len_with_defects / 1000`. На дефолте формы 76 у ORAJET3640 было `quantity` 0.6 без `size_mm`; стало `[1260, 0]` и `0.6017`. `price` 2423.184 и `time_ready` 16.99 те же.
- Сделано: правка `print_roll.py` и тест `test_form76_orajet_size_mm` (эталон раннера `# JS, 05.12.2026`). Дефолт формы 23: раннер дал длину `1.2001000000000002` и size `[1260, 0]`; assert `quantity` 1.2 (rel 0.001) и price 1544 не трогал — длина внутри допуска.
- Чем проверено: команды ниже. `python scripts/dev.py check` — код 0: calc_service 1076 passed, 2 skipped; bot_service 82 passed.
- Не сделано и почему: деплой API и smoke боевого `POST /api/v1/calc/tablets` — Site ops после push и зелёного CI. Строка про ORAJET3640 внесена в `docs/js-runner-cases.md` при слиянии. Цену `calcTablets form 76 shaft` не дублировал.
- Требуется решение: нет, человек принял слияние и выкатку.

Дописка в `docs/js-runner-cases.md` (строку цены `calcTablets form 76 shaft` / 2423.184 не дублировать). В блок команд:

```powershell
node scripts/run_js_calc.mjs calcTablets --data current --args '[1,[297,420],"PVC5",{"Material":"isMaterial","isCutManual":"KeencutEvolutionE2","isPrint":{"printerID":"Technojet160ECO","resolution":1,"surface":"isPlain","color":"4+0"},"isShaft":{"shaftID":"PlasticShaft","length":1}},1]'
```

Абзац: 05.12.2026, `--data current`. Дефолт формы 76: у ORAJET3640 size `[1260, 0]`, длина `0.6017` м. `price` 2423.184 и `time_ready` 16.99 уже в таблице.

Команды:

```text
python -m pytest calc_service/tests/test_calculators/test_print_roll.py -q -k "form76 or size_mm or orajet"
1 passed, 18 deselected

python -m pytest calc_service/tests/test_calculators/test_print_roll.py -q
19 passed

git stash push -- calc_service/calculators/print_roll.py
pytest того же файла: 1 failed (test_form76_orajet_size_mm: size_mm None == [1260.0, 0.0]), 18 passed
git stash pop — файл калькулятора вернулся; повтор -k form76: 1 passed

python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_calculators/test_presswall.py calc_service/tests/test_calculators/test_rollup.py calc_service/tests/test_calculators/test_canvas.py calc_service/tests/test_calculators/test_heat_press.py -q
143 passed
```

Раннер 05.12.2026 (`--data current`), материалы сняты тем же `run_js_calc.mjs` с дампом `material`: форма 76 — cost 1497.74, price 2423.184, time_ready 16.99, ORAJET3640 `[1260, 0]`, длина 0.6017; форма 23 — price 1544, time_ready 16.52, длина 1.2001000000000002.
