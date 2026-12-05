# form-tabs-9may

Статус: черновик
Сложность: низкая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Grok 4.7
Почему: дефолт формы 76 по цене сошёлся (2423.184), `tablets.py` не менялся. Ждёт `print-roll-size-mm`: `size_mm` и длина ORAJET3640. Форму 76 не продолжать, пока предпосылка не закрыта.

## Цель

Копия формы 76 CalcTabs9May на черновике товара считает `POST /api/v1/calc/tablets`. URL копии пишется GET-именами элементов формы 76. Ссылка с этими GET открывает ту же копию с теми же значениями и той же ценой. Боевая страница https://insain.ru/catalog/transparanty-bessmertnyj-polk/ остаётся на `insaincalc.calcTablets`. В пакет `forms-batch-switch` форма 76 не попадает.

## Контекст и ссылки

- `.cursor/skills/ezfc-form-to-api/SKILL.md`, этапы `verify.md` и `copy.md`. Шаги 17–24 не входят.
- `docs/ezfc-api-migration.md` — GET = имя элемента. Образец второй формы — `wp-plugin/forms/print_sheet.js`.
- `docs/site/forms.md` — строка формы 76, только читать.
- `wp-plugin/forms/tablets.js` и `test_tablets.py` — блоки и эталоны уже принятых форм не сдвигать.
- `js_legacy/calc/calcTablets.js` — эталон. На сверке лида дефолт формы 76 включал экосольвент и древко.
- `tablets-isshaft-port` (закрыто 2026-12-05, `docs/history/log.md`) — порт `isShaft` и плейсхолдеры form 36 уже на проде.
- `print-roll-size-mm` (закрыто 2026-12-06, `docs/history/log.md`) — `size_mm` и длина плёнки ORAJET3640 в `print_roll.py`. Форму 76 не продолжать, пока не закрыта.
- `todo/EPIC-forms-to-api.md` — пачка 6.
- Остальное не открывать.

## Scope

- В git (Implementer): JS формы 76 со своими id, блок `/* form 76 */` в `forms/tablets.js`. Блоки и эталоны уже принятых форм не менять. Развилка по набору полей, не по id копии.
- Дефолт формы 76 совпал с раннером и боевым API (price 2423.184, time_ready 16.99). `tablets.py` не менять. Блок form 76 — после закрытия `print-roll-size-mm`.
- Кейс дефолта — отдельная константа в `test_tablets.py` с `# JS, ДД.ММ.ГГГГ`.
- На проде (Site ops): дубль формы 76 на черновик, `read_file=0`. Плагин не выкладывать. Боевую 76 не переключать. Чужие копии slug не править.
- Строка для будущего пакета и дописка раннера — в «Результат».

## Файлы

- `wp-plugin/forms/tablets.js`
- `calc_service/calculators/tablets.py`
- `calc_service/tests/test_calculators/test_tablets.py`
- WordPress: только новая копия формы 76 и её черновик

## Не-scope

- `todo/forms-batch-switch.md`, `docs/site/forms.md`, `docs/js-runner-cases.md`
- Порт `isShaft` и правка плейсхолдеров form 36 — `tablets-isshaft-port` (закрыто 2026-12-05, `docs/history/log.md`)
- `size_mm` и округление длины рулона — `print-roll-size-mm` (закрыто 2026-12-06, `docs/history/log.md`). `print_roll.py` и `isAdhesiveLayer` не трогать.
- Копия 120 / 2586916, боевые 36, 48, 51, 68 и их копии (кроме общего файла `tablets.js` после предпосылки)
- `shild.py`, JSON цен, выкладка плагина, шаги 17–24

## Критерии приёмки

- [ ] `python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`. Эталоны уже принятых форм на месте. Есть константа дефолта формы 76 с `# JS,`.
- [ ] В `wp-plugin/forms/tablets.js` есть `calcApi('tablets'`, `syncUrl(`, `showResult(` и блок `/* form 76 */`.
- [ ] Копия не на витрине: `draft` или `private`, гость получает не `200`.
- [ ] На копии под админом дефолт даёт `POST /api/v1/calc/tablets` → 200. Цена на странице = `price` API с округлением `showResult`.
- [ ] `curl.exe -s https://insain.ru/catalog/transparanty-bessmertnyj-polk/` — в HTML есть `calcTablets`, нет `calcApi`.

### Критерии перевода формы ezFC на API

- [ ] URL обновляется GET-именами формы 76; ссылка с GET открывает форму с теми же значениями и той же ценой.

## Проверки

- [ ] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: дубль только этой копии. Запись под `lock prod`.
- Цены: нет.
- Формы: id боевой 76 не менять. Копию не делать, пока не закрыта `print-roll-size-mm`.

## Режим

прод

## Журнал передач

27.11.2026 — человек — завести задачи на оставшиеся формы, реализацию не начинать — дальше Analyst
27.11.2026 — Analyst, Grok 4.7 — задача формы 76, ждёт `form-hashtags` — дальше человек
05.12.2026 — Implementer, Grok 4.7 — дефолт формы 76: нет порта `isShaft`, плейсхолдеры `numW`/`numH` — дальше Analyst
05.12.2026 — человек — вариант 1: предпосылка `tablets-isshaft-port` — дальше Analyst
05.12.2026 — Analyst, Grok 4.7 — оформлена `tablets-isshaft-port` (закрыто 2026-12-05, `docs/history/log.md`), задача ждёт её закрытия; форму 76 не продолжать — дальше Implementer (`tablets-isshaft-port`)
05.12.2026 — close — предпосылка закрыта, древко на проде API (`9d4a11b`, price 2423.184) — дальше Implementer
05.12.2026 — Implementer, Grok 4.7 — дефолт формы 76 совпал с раннером и боевым API (price 2423.184), `tablets.py` не менялся. Стоп шага 3а: ORAJET3640 без `size_mm` — дальше Analyst
05.12.2026 — человек — вариант 1: быстрая предпосылка `size_mm` и длины ORAJET3640 по образцу `flag-materials-size-mm`; форму 76 не продолжать, пока предпосылка не на main — дальше Analyst
05.12.2026 — Analyst, Grok 4.7 — оформлена `print-roll-size-mm`, задача ждёт её закрытия; форму 76 не продолжать — дальше Implementer (`print-roll-size-mm`)
06.12.2026 — close — предпосылка закрыта, у ORAJET3640 на проде `size_mm` [1260, 0] и длина 0.6017 (`4c9275f`) — дальше Implementer

## Найдено вне scope

- Подпись поля 3042 на боевой странице: «Длинна пластивого древка,м».
- `calc_set_shaft` в `process_tools.py` — не формула `isShaft` таблички.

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