# form-tabs-9may

Статус: закрытие
Сложность: низкая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Grok 4.7
Почему: git-часть формы 76 сдана, `tablets.py` не менялся. Дубль формы и отладка копии — Site ops, после ревью.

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

- [x] `python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`. Эталоны уже принятых форм на месте. Есть константа дефолта формы 76 с `# JS,`.
- [x] В `wp-plugin/forms/tablets.js` есть `calcApi('tablets'`, `syncUrl(`, `showResult(` и блок `/* form 76 */`.
- [x] Копия не на витрине: `draft` или `private`, гость получает не `200`.
- [x] На копии под админом дефолт даёт `POST /api/v1/calc/tablets` → 200. Цена на странице = `price` API с округлением `showResult`.
- [x] `curl.exe -s https://insain.ru/catalog/transparanty-bessmertnyj-polk/` — в HTML есть `calcTablets`, нет `calcApi`.

### Критерии перевода формы ezFC на API

- [x] URL обновляется GET-именами формы 76; ссылка с GET открывает форму с теми же значениями и той же ценой.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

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
06.12.2026 — Implementer, Grok 4.7 — блок `/* form 76 */` в `tablets.js`, дефолт А3 price 2423.184, `python scripts/dev.py check` код 0 — дальше Reviewer
06.12.2026 — Reviewer, Auto — Ревью 1: git-часть формы 76 принято (`tablets.py` без diff, эталоны 36/48/51 не сдвинуты, pytest 105 passed) — дальше Site ops (дубль и копия)
06.12.2026 — Site ops, Grok 4.7 — копия 130 на черновике 2586935: дефолт POST /api/v1/calc/tablets 200, на странице 2500 (round 2423.184), GET восстанавливает значения; боевая 76 остаётся на calcTablets — дальше человек
06.12.2026 — человек — принято: слить git-часть, закрыть и запушить; боевую 76 не переключать, плагин не выкладывать — дальше close

## Ревью 1

**Вердикт:** принято (scope Implementer — git).

**Проверено по diff и командами**

| Критерий / инвариант | Результат |
| --- | --- |
| `tablets.py` не менялся | `git diff HEAD -- tablets.py` пустой |
| Блоки `/* form 36 */`, `/* form 48 */`, `/* form 51 */` и их эталоны в `test_tablets.py` | В diff только добавление после `REF_FORM76_SHAFT`; тела веток 48/51/36 не тронуты |
| Развилка по полям, не по `__form_id__` | `dpdFormat` → форма 76; тест запрещает `__form_id__ == 76` |
| Дефолт А3, mode 1 | `REF_FORM76_DEFAULT` = `REF_FORM76_SHAFT`, `EXPECTED_FORM76_DEFAULT` → price **2423.184**, time_ready 16.99; комментарии `# JS, 06.12.2026` |
| `calcApi` / `syncUrl` / `showResult`, блок `/* form 76 */` | Есть; `syncUrl`: `numN`, `dpdFormat` (index), `numLengthShaft`, `rdoModeProduction`; `fluAtrwork` не в API (URL-only, зафиксировано в «Результат») |
| Матрица опций формы 76 | `REF_FORM76_OPTIONS`: А4, древко 2 м, mode 2; зашитые PVC5 / Keencut / Technojet / PlasticShaft согласованы с legacy |
| Плейсхолдеры ezFC | `{{numN}}` только у 76; `{{numW}}`/`{{numH}}`/`{{numLengthShaft}}` в файле нет |
| `python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_wp_plugin_forms.py -q` | **105 passed** (Reviewer, 06.12.2026) |
| `docs/dashboard.md` | Статус `ревью` — пересборка от Implementer, замечаний нет |

**Не в этом круге (Site ops / человек):** копия на черновике, POST на копии, GET URL — критерии приёмки с `[ ]` остаются до Site ops.

**Замечания**

- `желательно`: `shaftLen = … \|\| 1` при нулевой длине подставит 1 м; для mode ноль обработан отдельно. На копии при приёмке стоит один раз проверить граничное поведение длины древка, если поле допускает 0.

**Найдено вне scope (без изменений):** см. раздел ниже. На копии добавлена строка про `insainParse`.

## Найдено вне scope

- Подпись поля 3042 на боевой странице: «Длинна пластивого древка,м».
- `calc_set_shaft` в `process_tools.py` — не формула `isShaft` таблички.
- На превью копии консоль: `TypeError` в `insainParse` (`scrtp.js`), не в `insaincalc` и не в `ezfc`. Расчёт от этого не останавливается.

## Результат

- Ветка, PR или коммит: `task/form-tabs-9may`, коммита нет
- Период: 06.12.2026
- Часы человека:
- Работа агентов: Implementer, Grok 4.7; Site ops, Grok 4.7
- Было / стало: `tablets.js` считал формы 36, 48 и 51. Стало: ветка по полю `dpdFormat` (форма 76, id боевой 3012, 3042, 3058, 3062). Эталоны форм 36, 48 и 51 не сдвинуты. Дефолт формы 76 — `REF_FORM76_DEFAULT` (тот же вход, что `REF_FORM76_SHAFT`). `tablets.py` не менялся.
- Сделано: блок `/* form 76 */`, `syncUrl` именами `numN`, `dpdFormat` (index), `numLengthShaft`, `rdoModeProduction` (value). В `calcApi` уходят размер из `dpdFormat`, зашитые PVC5 / KeencutEvolutionE2 / Technojet160ECO и древко PlasticShaft с длиной поля 3042. Матрица: А4, древко 2 м, mode 2.
- Чем проверено: раннер и `POST https://insain.ru/api/v1/calc/tablets` на дефолте (mode 0/1/2), А4 и древке 2 м — price и time_ready совпали. Дефолт mode 1: price 2423.184, time_ready 16.99; ORAJET3640 `size_mm` [1260, 0], quantity 0.6017. `python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_wp_plugin_forms.py -q` — 105 passed. `python scripts/dev.py check` — код 0 (1081 passed, 2 skipped; 82 passed). Боевая страница: в HTML есть `calcTablets`, нет `calcApi`.
- Не сделано и почему: шаги 17–24 не входят. Боевая форма 76 не переключалась. Плагин не выкладывался. Коммита, merge и push нет. Блокировка `prod` не снималась.
- Требуется решение: человек принимает копию. Переключение формы 76 и выкладка плагина в эту приёмку не входят.

### Site ops, копия

- `<copy>` 130 «CalcTabs9May duplicate» (одна новая строка после id 129). `<product>` 2586935 «Транспаранты Бессмертный полк (Копировать)», `post_status` `draft`. Боевой товар 2586659 по-прежнему `ezfc_form_id` 76.
- Гость: `curl.exe -s -o NUL -w "%{http_code}" "https://insain.ru/?post_type=product&p=2586935"` → `404`.
- Превью: https://insain.ru/?post_type=product&p=2586935&preview=true
- JS копии записан `ezfc_copy_apply.php` из `wp-plugin/forms/tablets.js` (id копии 4700, 4701, 4716). `read_file` остался `0`, `calcApi=1`. GET: `numN`, `dpdFormat` (`index`), `numLengthShaft`, `rdoModeProduction` (`value`). Бэкап: `/tmp/ezfc-copy-130-20261205-182812.json`.
- Элемент боевой 3045: `calcTablets`, без `calcApi`. Элемент копии 4703: `calcApi`, без `calcTablets`.
- Флаги шага 13а на копии уже верные: скидка `hidden=1`, `calc_hidden=1`; менеджерские `hidden=0`. Вёрстку в админке не менял.
- `wp cache flush` — Success. `wp litespeed-purge all` — `Error: Something went wrong! Got 400`. Превью под админом всё равно отдало новый расчёт.
- Дефолт под админом: `POST /api/v1/calc/tablets` 200, тело `width=297`, `height=420`, `material_id=PVC5`, `is_shaft.length=1`, `mode=1`. `price` API 2423.184, на странице **2500** руб. (`insaincalc.round`). Срок «2 дня» (16.99), вес 0.54 кг. Подсказка срока с датами. В таблице материалов нет внутренних `code`, есть колонка «Размер»; у клипсы размер пустой (как в допуске шага 3а, JS не правил).
- Консоль: ошибок `insaincalc` и `ezfc` нет.

| Опция | Параметр в POST | Цена JS/API | Цена на копии | Срок |
| --- | --- | --- | --- | --- |
| дефолт А3, древко 1 м, mode 1 | width=297, height=420, length=1, mode=1, PVC5 | 2423.184 | 2500 | 2 дня (16.99) |
| А4 | width=210, height=297, length=1, mode=1 | 2173.288 | 2200 | 2 дня (16.97) |
| древко 2 м | length=2, А3 297×420, mode=1 | 2589.184 | 2600 | 2 дня (16.99) |
| mode 2 «быстрее» | mode=2, А3, length=1 | 3246.184 | 3300 | 1 день (9.6) |

Чекбоксов на форме нет. Радио режима — оба (1 и 2). Dropdown формата — смена на А4; других dropdown нанесения/резки нет, они зашиты в JS. URL-only: `fluAtrwork` в `syncUrl` и в URL не пишется.

Ссылки с GET открывают те же значения:

- `…&preview=true&numN=1&dpdFormat=1&numLengthShaft=1&rdoModeProduction=2` — А3, древко 1, «быстрее», 3300 руб., срок «1 день».
- `…&preview=true&numN=1&dpdFormat=0&numLengthShaft=2&rdoModeProduction=1` — А4, древко 2, mode 1, 2400 руб. `POST` 200.

Боевая страница: `curl` HTML https://insain.ru/catalog/transparanty-bessmertnyj-polk/ — `calcTablets` есть (2), `calcApi` нет.

Откат копии: строки из `/tmp/ezfc-copy-130-20261205-182812.json`. Черновик 2586935 гостю недоступен; удаление товара или формы — только с подтверждением человека. Боевую 76 этот шаг не менял.

Дописка в общие файлы при слиянии, здесь не правились:

- `docs/js-runner-cases.md` — дефолт формы 76 уже в таблице (form 76 shaft). Дописать А4 и древко 2 м, сверка 06.12.2026, `--data current`:
  - `node scripts/run_js_calc.mjs calcTablets --data current --args '[1,[210,297],"PVC5",{"Material":"isMaterial","isCutManual":"KeencutEvolutionE2","isPrint":{"printerID":"Technojet160ECO","resolution":1,"surface":"isPlain","color":"4+0"},"isShaft":{"shaftID":"PlasticShaft","length":1}},1]'` — price 2173.288
  - `node scripts/run_js_calc.mjs calcTablets --data current --args '[1,[297,420],"PVC5",{"Material":"isMaterial","isCutManual":"KeencutEvolutionE2","isPrint":{"printerID":"Technojet160ECO","resolution":1,"surface":"isPlain","color":"4+0"},"isShaft":{"shaftID":"PlasticShaft","length":2}},1]'` — price 2589.184
- `docs/site/forms.md` — форма 76 по-прежнему на `insaincalc.calcTablets`. Строка копии, файл не правился: форма 130, товар 2586935 draft, превью `https://insain.ru/?post_type=product&p=2586935&preview=true`. В `todo/forms-batch-switch.md` форма 76 не входит.
- URL-only: `fluAtrwork` (3044), файл макета. В `syncUrl` и `calcApi` не пишется.
- Для Reviewer: обязательный `material_id` на форме поля не имеет — в старом `cjsCalc` зашит PVC5, вместе с резкой KeencutEvolutionE2, принтером Technojet160ECO и `shaftID` PlasticShaft. Радио режима — только data-value 1 и 2, пункта mode 0 нет; mode 0 проверен на калькуляторе и боевом API (price 1635.184 / 2423.184 / 3246.184). `isAdhesiveLayer` на форме 76 нет, в допуске `js_port_gaps_allowed.txt`.

```text
Orchestrator. todo/form-tabs-9may.md, ветка task/form-tabs-9may. Статус: закрытие. Копия формы 130 на черновике 2586935 принята Site ops: превью https://insain.ru/?post_type=product&p=2586935&preview=true, гость 404, дефолт POST /api/v1/calc/tablets 200 и 2500 руб. Боевая страница остаётся на calcTablets. Шаги 17–24, выкладка плагина, коммит, merge и переключение формы 76 не делать, пока человек сам не выберет закрытие. Остановись на человеке через AskQuestion: принять копию и закрыть задачу (коммит git-части и слияние, без переключения боевой формы 76 и без выкладки плагина) или отправить на доработку.
```