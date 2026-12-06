# presswall-banner-mode

Статус: выкатка
Сложность: высокая
Implementer: Gemini 4 Hydrogen High
Reviewer: Grok 4.7
Site ops: Grok 4.7
Почему: решение человека 08.11.2026 меняет цену `presswall` на проде относительно JS (`calcPresswall.js:50`); выкатка API — по skill `deploy-api`.
Чат: человек открывает новый чат с моделью из поля Implementer.

## Цель

Печать баннера и чехол в `presswall` считаются в режиме формы (`mode` 0, 1 или 2), а не в режиме 1, который JS записывает в `modeProduction` на строке 50 `js_legacy/calc/calcPresswall.js`. Каркас по-прежнему в режиме формы. Боевая форма 46 остаётся на старом JS, пока её не возьмёт пакет переключения — и только после этой выкатки.

## Контекст и ссылки

- `todo/EPIC-forms-to-api.md` — форма 46 в боевом пакете; переключать её после выкатки этой задачи.
- `calc_service/calculators/presswall.py` — сейчас `banner_bag_mode = 1`, если задан `material_id` (комментарий на строку 50 JS).
- `js_legacy/calc/calcPresswall.js:50` — `modeProduction = 1` внутри вызова `calcPrintRoll`; из-за присваивания чехол ниже тоже получает режим 1, если баннер печатается.
- `calc_service/tests/test_calculators/test_presswall.py` — `EXPECTED_EYELET_MODE2` (`price` 14040.704) фиксирует старое поведение «баннер на mode 1».
- `presswall-banner-options` (закрыто 2026-11-09, `docs/history/log.md`) — крепление и люверсы уже в API; режим не менять повторно.
- Остальное не открывать.

## Scope

- В git (Implementer): в `presswall.py` печать баннера (`PrintRollCalculator`) и чехол (`calc_sewing_covers`) получают `mode` запроса. Без баннера чехол по-прежнему в режиме формы. Каркас (`calc_cut_profile`) не трогать. Docstring модуля описывает расхождение с JS как решение 08.11.2026, не как порт.
- Эталон mode 1 с баннером не менять (`price` 13914.624 у люверсов). Эталон mode 2 с баннером переснять: баннер и чехол в mode 2, не 14040.704. В тесте пометка, что число нарочно не совпадает с JS.
- На проде (Site ops): после слияния в `main` и зелёного CI — выкатка API по `.cursor/skills/deploy-api/SKILL.md`. Боевую форму 46 и копию 92 не править.

## Файлы

- `calc_service/calculators/presswall.py`
- `calc_service/tests/test_calculators/test_presswall.py`

## Не-scope

- `wp-plugin/forms/presswall.js`, боевая форма 46, копия 92, `todo/forms-batch-switch.md`
- Цены в JSON, `marginPresswall`, состав прессвола
- `scripts/js_port_gaps_allowed.txt` — вызов `calcPrintRoll` остаётся, меняется только режим

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_calculators/test_presswall.py -q` — `passed`, `failed` нет. Тест mode 2 с баннером падает, если баннер снова считается в mode 1.
- [x] Mode 1, люверсы, баннер: `price` 13914.624, как `EXPECTED_EYELET_MODE1` (совпадает с JS).
- [x] Mode 2, тот же баннер: `price` не 14040.704. В «Результат» — новый `price` и `time_ready` для mode 0 и mode 2 с баннером (и с чехлом `bag160`, если чехол в тесте).
- [x] `Select-String -Path calc_service\calculators\presswall.py -Pattern "banner_bag_mode = 1"` — совпадений нет.
- [ ] После выкатки: `POST https://insain.ru/api/v1/calc/presswall` с тем же телом, что эталон mode 2, — `price` равен новому эталону из теста, не 14040.704.

## Проверки

- [x] `python scripts/dev.py check` — код выхода 0
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: выкатка меняет цену API для mode 0 и 2, когда задан баннер. Боевая страница формы 46 на JS и до переключения пакета эту цену не показывает. Копия 92 считает через API — ускоренный и экономный режим с баннером на ней изменятся.
- Цены: JSON не менять. Расхождение с JS по режиму баннера и чехла — намеренное, не повод для `port-fix-prerequisite`.
- Формы: форму 46 в `forms-batch-switch` не переключать, пока этот `price` не на боевом API.

## Режим

прод

## Журнал передач

- 15.11.2026 — Analyst, Grok 4.7 — задача заведена, режим баннера и чехла = режим формы — дальше Implementer
- 06.12.2026 — Implementer, Gemini 4 Hydrogen High — печать баннера и чехол переведены на mode формы, тесты mode 0/2 обновлены, check зелёный — дальше Reviewer
- 06.12.2026 — Reviewer, Grok 4.7 — принято: баннер и чехол в mode формы, эталон mode 1 на месте, mode 2 переснят — дальше человек
- 06.12.2026 — человек — принято, слить и выкатить — дальше Site ops

## Найдено вне scope

- —

## Результат

- Ветка, PR или коммит: ветка `task/presswall-banner-mode`
- Было / стало:
  - Было: при заданном `material_id` `banner_bag_mode = 1`, из-за чего в `mode` 0 и `mode` 2 печать баннера и чехол `bag160` считались в `mode 1` (для `REF_EYELET_MODE2` было `price = 14040.704`, `time_ready = 19.99`).
  - Стало: `PrintRollCalculator` и `calc_sewing_covers` получают `mode.value` запроса (как с баннером, так и без него); каркас (`calc_cut_profile`) не тронут; docstring модуля обновлён как намеренное расхождение по решению 08.11.2026.
  - Новые эталоны с баннером (`Joker30_20_eyelet`, `BannerFronlitCoat400`, `is_eyelet=[300,300,300,300]`):
    - без чехла: `mode 0` — `price` `13121.544`, `time_ready` `27.23`; `mode 1` — `price` `13914.624`, `time_ready` `19.94` (без изменений); `mode 2` — `price` `15072.704`, `time_ready` `12.72`;
    - с чехлом `bag160`: `mode 0` — `price` `14839.1615`, `time_ready` `51.85`; `mode 1` — `price` `15932.2415`, `time_ready` `28.66` (без изменений); `mode 2` — `price` `17390.3215`, `time_ready` `21.48`.
- Сделано: обновлены `calc_service/calculators/presswall.py` (убран `banner_bag_mode = 1`, передаётся `mode.value`, обновлён docstring) и `calc_service/tests/test_calculators/test_presswall.py` (обновлён `EXPECTED_EYELET_MODE2`, добавлены тесты `mode 0`, `bag160` в `mode 0`/`2` и без баннера).
- Чем проверено: `python -m pytest calc_service/tests/test_calculators/test_presswall.py -q` (15 passed); `Select-String -Path calc_service\calculators\presswall.py -Pattern "banner_bag_mode = 1"` (0 совпадений); `python scripts/dev.py check` (код выхода 0).
- Не сделано и почему: выкатка API на прод и проверка `POST https://insain.ru/api/v1/calc/presswall` — выполняются Site ops после ревью и слияния в `main`.
- Требуется решение: —

## Ревью 1

принято. Статус остаётся `ревью`, дальше человек: слияние. Выкатка API и `POST` боевого `/api/v1/calc/presswall` — Site ops после слияния в `main` и зелёного CI; чекбокс этого критерия открыт намеренно.

- `python -m pytest calc_service/tests/test_calculators/test_presswall.py -q` — 15 passed. `Select-String` по `banner_bag_mode = 1` в `presswall.py` — совпадений нет.
- Mode 1, люверсы, баннер: `EXPECTED_EYELET_MODE1.price` `13914.624` в diff не менялся. Mode 2: `price` `15072.704`, не `14040.704`. Допуск теста 0.1%: если баннер снова считать в mode 1, `test_js_ref_eyelet_mode2` падает. В тесте есть пометка, что число нарочно не совпадает с JS.
- Каркас по-прежнему `calc_cut_profile(..., mode.value)`. `PrintRollCalculator` и `calc_sewing_covers` получают `mode.value` и с баннером, и без. Docstring описывает расхождение как решение 08.11.2026.
- Инварианты: новых цен в Python нет, набор полей ответа не сужен, diff в scope (`presswall.py`, тест, карточка задачи). `docs/dashboard.md` не замечание.
- Блокеров нет.
