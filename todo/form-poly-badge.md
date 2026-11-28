# form-poly-badge

Статус: выкатка
Сложность: низкая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Grok 4.7
Почему: вторая форма уже выкатанного slug `badge` по skill `ezfc-form-to-api`; лид 64 и копию 114 не пересматривать.

## Цель

Копия формы 31 CalcPolyBadge на черновике товара считает `POST /api/v1/calc/badge`. URL копии пишется GET-именами элементов формы 31. Ссылка с этими GET открывает ту же копию с теми же значениями и той же ценой. Боевая страница https://insain.ru/catalog/bejdzhi-s-polimernoj-zalivkoj/ остаётся на `insaincalc.calcBadge`. В пакет `forms-batch-switch` форма 31 не попадает.

## Контекст и ссылки

- `.cursor/skills/ezfc-form-to-api/SKILL.md`, этапы `verify.md` и `copy.md`. Шаги 17–24 не входят.
- `docs/ezfc-api-migration.md` — GET = имя элемента. Образец второй формы — `wp-plugin/forms/print_sheet.js`.
- `docs/site/forms.md` — строка формы 31, только читать.
- `wp-plugin/forms/badge.js` — JS лида 64. `calc_service/tests/test_calculators/test_badge.py` — эталоны лида не сдвигать.
- `js_legacy/calc/calcBadge.js` — эталон, если подключён в `scripts/run_js_calc.mjs`.
- `todo/EPIC-forms-to-api.md` — пачка 5. Формы 60, 61, 84 — отдельные задачи после этой.
- Остальное не открывать.

## Scope

- В git (Implementer): JS формы 31 со своими id. Расчёт формы 64 остаётся: её id и эталоны не менять. Блоки `/* form 64 */` и `/* form 31 */`. Без блоков `scripts/ezfc_copy.py` не примет чужие `get_value_from`. Развилка по набору полей, не по id копии. Если развилка не собирается без сдвига цены лида — стоп, `заблокировано: аналитик`.
- Дефолт формы 31 сверить с раннером. Сошёлся — `badge.py` не менять. Не сошёлся — только ветки этого дефолта через уже существующий порт. Порта нет — стоп, `заблокировано: аналитик`. Новые строки в allowed не добавлять.
- Кейс дефолта — отдельная константа в `test_badge.py` с `# JS, ДД.ММ.ГГГГ`.
- На проде (Site ops): дубль формы 31 на черновик, `read_file=0`. Плагин не выкладывать. Боевые 31 и 64 не переключать. Копию 114 / 2586910 не править.
- Строка для будущего пакета и дописка раннера — в «Результат».

## Файлы

- `wp-plugin/forms/badge.js`
- `calc_service/calculators/badge.py`
- `calc_service/tests/test_calculators/test_badge.py`
- WordPress: только новая копия формы 31 и её черновик

## Не-scope

- `todo/forms-batch-switch.md`, `docs/site/forms.md`, `docs/js-runner-cases.md`
- Копия 114 / 2586910, боевые формы 64, 60, 61, 84
- `uv_badge.py`, JSON цен, выкладка плагина, шаги 17–24

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`. Эталоны лида 64 на месте. Есть константа дефолта формы 31 с `# JS,`.
- [x] В `wp-plugin/forms/badge.js` есть `calcApi('badge'`, `syncUrl(`, `showResult(` и блоки `/* form 64 */` и `/* form 31 */`. Id формы 64 на месте.
- [ ] Копия не на витрине: `draft` или `private`, гость получает не `200`.
- [ ] На копии под админом дефолт даёт `POST /api/v1/calc/badge` → 200. Цена на странице = `price` API с округлением `showResult`.
- [ ] `curl.exe -s https://insain.ru/catalog/bejdzhi-s-polimernoj-zalivkoj/` — в HTML есть `calcBadge`, нет `calcApi`.

### Критерии перевода формы ezFC на API

- [ ] URL обновляется GET-именами формы 31; ссылка с GET открывает форму с теми же значениями и той же ценой.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: дубль только этой копии. Запись под `lock prod`.
- Цены: нет. Эталоны лида не сдвигать.
- Формы: id боевой 31 не менять.

## Режим

прод

## Журнал передач

27.11.2026 — человек — завести задачи на оставшиеся формы, реализацию не начинать — дальше Analyst
27.11.2026 — Analyst, Grok 4.7 — черновик второй формы slug `badge`, форма 31 — дальше человек
29.11.2026 — Implementer, Grok 4.7 — дефолт формы 31 сходится с раннером и боевым API; сложность 1.3 нет (JS 17250 ₽ / 63.21 ч, API 17588 ₽ / 63.36 ч). badge.py не менялся. JS формы 31 в git. Копию не создавать — дальше человек
29.11.2026 — человек — чинить порт в этой ветке: при is_print лазер с difficulty 1, сложность остаётся у смолы; лид 64 не сдвигать; копию не создавать, пока правка не на боевом API — дальше Implementer
29.11.2026 — Implementer, Grok 4.7 — при is_print лазер режет с difficulty 1; сложность 1.3 сходится с раннером (price 17251 при JS 17250, time_ready 63.21). Эталоны лида 64 на месте. Копию не создавать до выкатки API — дальше Reviewer
29.11.2026 — Reviewer, Auto — git-часть принята; критерии прода/копии после слияния, деплоя API и Site ops — дальше человек (коммит, merge, deploy-api), затем Site ops
29.11.2026 — человек — принято: слить в main и выкатить API, затем копия формы — дальше выкатка

Блокер: опция «сложная» (dpdDifficulty 1.3) на форме 31 меняет цену иначе, чем боевой API
Пробовал: раннер calcBadge на дефолте и матрице; локальный BadgeCalculator; POST https://insain.ru/api/v1/calc/badge. Дефолт, режимы 0/1/2, оба чекбокса, все 8 креплений и Plywood3 по price и time_ready в допуске rel 0.001. Сложность 1.3: раннер cost 9383, price 17250, time_hours 4.03, time_ready 63.21; порт и прод — cost 9565.92, price 17588, time_hours 4.18, time_ready 63.36.
Гипотеза: пустой isCutLaser в calcBadge.js фиксирует difficulty лазера в 1, а сложность формы уходит только в смолу. badge.py кладёт difficulty формы в периметр резки изделия. На дефолте difficulty 1, поэтому дефолт сходится. Лид 64 шлёт is_print=false, эта правка его цену не двигает, но задача прямо говорит: дефолт сошёлся — badge.py не менять.
Вопрос: чинить порт до копии, переносить форму с расхождением «сложной» или отложить форму 31.
Следующая сессия: человек (AskQuestion), затем Implementer, если чинить порт, или Site ops, если переносить как есть.

## Найдено вне scope

- time_hours формы 31 на mode=0 стабильно на 0.01 ч выше раннера: PrintSheetCalculator даёт 0.08 ч, calcPrintSheet — 0.07. Цена и time_ready в допуске. print_sheet.py не из файлов задачи.
- На mode=2 time_hours порта 5.05 против 5.07 у раннера; time_ready 31.6 против 31.62 (rel ≤ 0.001).
- dpdMetallBlank виден на форме, но материала MetalBlank в dpdMaterial нет (условное скрытие размеров на option id 30 мёртвое). Ветки isMetalBlank и isEpoxySticker со страницы не вызываются. Поле только в URL.
- Вес ответа API выше веса JS (в порт входит вес второй резки). Так уже записано у REF_PARAMS лида; в сверку формы не входил.

## Результат

- Ветка, PR или коммит: task/form-poly-badge
- Период: 29.11.2026
- Часы человека:
- Работа агентов: Implementer, Grok 4.7
- Было / стало: при печати лазер брал сложность формы в периметр (сложность 1.3: 17588 ₽). Теперь при is_print лазер режет с difficulty 1, сложность остаётся у смолы (17251 ₽ при JS 17250). Без печати поведение лида 64 прежнее.
- Сделано: порт ветки is_print в badge.py и эталон EXPECTED_FORM31_DIFFICULTY. Тест test_form31_difficulty_complex без правки падает (проверено откатом строки). Дефолт формы 31, матрица опций и эталоны лида 64 на месте. JS формы 31 без изменений в этом проходе.
- Чем проверено: раннер 29.11.2026, сложность 1.3, args `[100,[50,50],1.3,"AcrylWhite3",{"isEpoxy":"","isPrint":"","isCutLaser":""},0]` → cost 9383, price 17250, time_hours 4.03, time_ready 63.21. Порт после правки: cost 9381.92, price 17251, time_hours 4.03, time_ready 63.21. Без печати difficulty 1.3 дороже difficulty 1 (13155 против 12913) — периметр лида по-прежнему зависит от сложности. `python -m pytest calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_wp_plugin_forms.py -q` → 57 passed. `python scripts/dev.py check` → 950 passed и 81 passed, код 0.
- Не сделано и почему: боевой API всё ещё отдаёт старую цену 17588, пока правка не выкачана с main. Копию формы не создавать до выкатки. Плагин не выкладывался. docs/site/forms.md, docs/js-runner-cases.md, пакет и STATUS не правились.
- Для Reviewer: правка только в ветке is_print. Лид 64 шлёт is_print=false. Чтение numGraveW/numGraveH у лида — get_value_from(2604/2605), фактор полей пустой. Цена лида в эталонах не менялась.
- URL-only формы 31: dpdMetallBlank (индекс в URL, в calcApi не уходит).
- Строка для будущего пакета (не в пакет этой задачей): форма 31 CalcPolyBadge, slug badge, боевая страница остаётся на calcBadge, копия ещё не создана.
- Дописка раннера (в docs/js-runner-cases.md не писалась): `node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1.3,"AcrylWhite3",{"isEpoxy":"","isPrint":"","isCutLaser":""},0]'`. Дефолт mode 0/1/2 — третий аргумент 1.
- GET для шага 10 Site ops после выкатки API: `--live 31 --get numN --get numW --get numH --get dpdMaterial:index --get dpdDifficulty:index --get dpdMetallBlank:index --get chkPocket:index --get chkPacking:index --get dpdAttachment:index --get rdoModeProduction:value`
- Требуется решение: нет. Дальше Reviewer. Копия и выкатка API после приёмки git.

## Ревью 1

**Итог:** `принято` (git: `badge.py`, `test_badge.py`, `wp-plugin/forms/badge.js`). Критерии приёмки с копией, POST на странице и `curl` боевой витрины в этом проходе не проверялись — копия не создана, API на проде старый; после merge → deploy API → Site ops.

### Сверка diff с критериями (git)

| Критерий | Вердикт |
| --- | --- |
| `badge.py`: при `is_print` вторая резка с `difficulty` 1, смола держит сложность формы; без печати (лид 64) — `difficulty` в периметре | OK — `cut_difficulty = 1.0 if is_print else difficulty`, комментарии по-русски |
| Эталон `EXPECTED_FORM31_DIFFICULTY` (# JS, 29.11.2026): cost 9383, price 17250, time_ready 63.21; порт price 17251 в допуске | OK |
| `test_form31_difficulty_complex` падает без правки | OK — при `git checkout` `badge.py` с main: FAIL cost 9565 vs 9383 |
| Эталоны лида 64 (строки до form31-блока) не сдвинуты | OK — diff только дописка с ~443 строки |
| `badge.js`: блоки `/* form 31 */` / `/* form 64 */`, развилка `dpdMetallBlank`, `calcApi`/`syncUrl`/`showResult`, id 64 на месте, `{{numGraveW}}` убраны из ветки 64 | OK — `test_form31_js_keeps_form64_ids` |
| `REF_FORM31_DEFAULT`, матрица опций, `REF_FORM_DEFAULT` для контракта wp_plugin | OK — `test_form_js_has_form_default_reference` |
| Инварианты AGENTS: цены не в Python, scope, обязательные поля ответа | OK — правка только ветки лазера, без хардкода цен |
| `make check` | OK — Reviewer: 950 + 81 passed, код 0; pytest badge+wp_plugin: 57 passed |

### Опции формы 31 (полнота, без браузера)

Поля `syncUrl`: numN/W/H, dpdMaterial, dpdDifficulty, dpdMetallBlank, chkPocket, chkPacking, dpdAttachment, rdoModeProduction — совпадают с JS. В `calcApi` не уходит только `dpdMetallBlank` (URL-only, задокументировано в задаче и комментарии JS). Матрица `REF_FORM31_OPTIONS`: 8 креплений, карман, упаковка, Plywood3, комбинация; режимы 0–2; сложность 1.3 отдельным тестом. Сдвиг цены лида 64 при той же развилке — нет (`is_print: false` в ветке 64).

### Замечания

- `желательно` — все правки в рабочей копии **без коммита**; перед merge человеку зафиксировать один осмысленный коммит (не блокирует приёмку git-diff).
- `вне scope` — расхождения `time_hours` print_sheet на mode 0/2 уже в «Найдено вне scope»; не трогать в этой задаче.

### Блокеры

Нет (для git-части).

### После приёмки (не Reviewer)

1. Коммит + merge в `main`, CI зелёный.
2. `deploy-api` — иначе копия сверит «сложную» с 17588 ₽ на проде.
3. Site ops: копия формы 31, критерии черновика/дефолта/GET URL, smoke `curl` боевой страницы (`calcBadge`, без `calcApi`).
