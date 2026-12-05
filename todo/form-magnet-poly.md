# form-magnet-poly

Статус: закрытие
Сложность: низкая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Grok 4.7
Почему: вторая форма slug `magnet_laminated`. Лид 54 и копию 119 не пересматривать.

## Цель

Копия формы 57 CalcMagnetPoly на черновике товара считает `POST /api/v1/calc/magnet_laminated`. URL копии пишется GET-именами элементов формы 57. Ссылка с этими GET открывает ту же копию с теми же значениями и той же ценой. Боевая страница https://insain.ru/catalog/magnity-polimernye/ остаётся на `insaincalc.calcMagnetLamination`. В пакет `forms-batch-switch` форма 57 не попадает.

## Контекст и ссылки

- `.cursor/skills/ezfc-form-to-api/SKILL.md`, этапы `verify.md` и `copy.md`. Шаги 17–24 не входят.
- `docs/ezfc-api-migration.md` — GET = имя элемента. Образец второй формы — `wp-plugin/forms/print_sheet.js`.
- `docs/site/forms.md` — строка формы 57, только читать.
- `wp-plugin/forms/magnet_laminated.js` — JS лида 54. `calc_service/tests/test_calculators/test_magnets.py` — эталоны лида не сдвигать.
- Старый JS формы — `calcMagnetLamination`, тот же вызов, что у формы 54.
- `todo/EPIC-forms-to-api.md` — пачка 7.
- Остальное не открывать.

## Scope

- В git (Implementer): JS формы 57 со своими id. Расчёт формы 54 остаётся. Блоки `/* form 54 */` и `/* form 57 */`. Развилка по набору полей, не по id копии. Если развилка не собирается без сдвига цены лида — стоп, `заблокировано: аналитик`.
- Дефолт формы 57 сверить с раннером. Сошёлся — `MagnetLaminatedCalculator` не менять. Не сошёлся — только ветки этого дефолта через уже существующий порт. Порта нет — стоп, `заблокировано: аналитик`. Новые строки в allowed не добавлять.
- Кейс дефолта — отдельная константа в `test_magnets.py` с `# JS, ДД.ММ.ГГГГ`. Эталоны акрилового магнита не сдвигать.
- На проде (Site ops): дубль формы 57 на черновик, `read_file=0`. Плагин не выкладывать. Боевые 57 и 54 не переключать. Копию 119 / 2586915 не править.
- Строка для будущего пакета и дописка раннера — в «Результат».

## Файлы

- `wp-plugin/forms/magnet_laminated.js`
- `calc_service/calculators/magnets.py`
- `calc_service/tests/test_calculators/test_magnets.py`
- WordPress: только новая копия формы 57 и её черновик

## Не-scope

- `todo/forms-batch-switch.md`, `docs/site/forms.md`, `docs/js-runner-cases.md`
- Копия 119 / 2586915, боевая форма 54, форма 75 и `magnet_acrylic`
- JSON цен, выкладка плагина, шаги 17–24

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_calculators/test_magnets.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`. Эталоны лида 54 и акрилового магнита на месте. Есть константа дефолта формы 57 с `# JS,`.
- [x] В `wp-plugin/forms/magnet_laminated.js` есть `calcApi('magnet_laminated'`, `syncUrl(`, `showResult(` и блоки `/* form 54 */` и `/* form 57 */`.
- [x] Копия не на витрине: `draft` или `private`, гость получает не `200`.
- [x] На копии под админом дефолт даёт `POST /api/v1/calc/magnet_laminated` → 200. Цена на странице = `price` API с округлением `showResult`.
- [x] `curl.exe -s https://insain.ru/catalog/magnity-polimernye/` — в HTML есть `calcMagnetLamination`, нет `calcApi`.

### Критерии перевода формы ezFC на API

- [x] URL обновляется GET-именами формы 57; ссылка с GET открывает форму с теми же значениями и той же ценой.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: дубль только этой копии. Запись под `lock prod`.
- Цены: нет. Эталоны лида и акрила не сдвигать.
- Формы: `magnets.py` общий с акриловым магнитом. id боевой 57 не менять.

## Режим

прод

## Ревью 1

**Вердикт:** принято

**Diff:** `wp-plugin/forms/magnet_laminated.js`, `calc_service/calculators/magnets.py` (только `is_epoxy` → `calc_epoxy` с `isLayout`), `calc_service/tests/test_calculators/test_magnets.py` (добавлен `REF_FORM_DEFAULT_MAGNET_POLY` и тесты mode=0), `calc_service/tests/test_wp_plugin_forms.py` (ветка по `dpdLaminat`, harness пустого radio).

**Критерии:**
- Развилка `get_element_id_by_name(__form_id__, 'dpdLaminat')`; блоки `/* form 54 */` / `/* form 57 */`; код формы 54 внутри `if (isVinylForm)` без сдвига эталонов `REF_FORM_DEFAULT_LAMINATED` / акрила.
- Форма 57: `is_epoxy: true`, без `lamination_id`; скаляр `0` / `"0"` → `mode` 1, `syncUrl.rdoModeProduction` 1, отметка `ezfc_element-{id}-0` по имени `rdoModeProduction`; `[0]` → `mode` 0 без `checked`; `[1]`/`[2]` без переотметки.
- Порт `isLayout` в Python согласован с эталоном дефолта 57 (12628.15 JS); дефолт 54 (`is_epoxy: false`) не затронут.
- `python -m pytest calc_service/tests/test_calculators/test_magnets.py calc_service/tests/test_wp_plugin_forms.py -q` — 62 passed (локально 52 в подмножестве magnet + radio). `python scripts/dev.py check --auto` — 1069 passed, 2 skipped.

**Замечания:** `желательно` — правки в worktree без коммита (`Результат`: «коммита нет»); перед слиянием закоммитить осмысленным сообщением.

Копия на проде и матрица опций — по отчёту Site ops в «Результат»; повторно не сверял (копия уже принята человеком).

## Журнал передач

05.12.2026 — человек — принято — закрытие
05.12.2026 — Reviewer, Auto — принято по diff: форма 57, пустой radio, isLayout в is_epoxy — дальше человек
27.11.2026 — человек — завести задачи на оставшиеся формы, реализацию не начинать — дальше Analyst
27.11.2026 — Analyst, Grok 4.7 — черновик второй формы slug `magnet_laminated`, форма 57 — дальше человек
05.12.2026 — Implementer, Grok 4.7 — JS формы 57, эталон дефолта, isLayout в ветке is_epoxy — дальше Site ops
05.12.2026 — Site ops, Grok 4.7 — копия 129, черновик 2586934, дефолт 12 300 — дальше Reviewer

## Найдено вне scope

- Сложность на форме 57: 1 / 1.5 / 2. В API enum 1 / 1.3 / 1.7. Дефолт 1 совпал. На прямоугольнике заливка в Python считает difficulty=1; JS при 1.5 и 2 берёт другую скорость calcEpoxy.
- mode=2 того же входа: JS time_hours 3.56, time_ready 30.11, price 14970.7; Python 3.57, 30.12, 14973. Срок вне rel 0.001. Дефолт mode=1 дальше не трогал.
- EpoxyPoly в ответе API без size_mm (в JS размер 0).

## Результат

- Ветка, PR или коммит: `task/form-magnet-poly`
- Период: 05.12.2026
- Часы человека:
- Работа агентов: Implementer, Grok 4.7; Site ops, Grok 4.7; Reviewer, Auto
- Было / стало: форма 57 на сайте считает старым `calcMagnetLamination`. В git расчёт формы 57 готовится в `magnet_laminated.js` (ветка по `dpdLaminat`) и шлёт `is_epoxy`. Ветка `is_epoxy` передаёт в `calc_epoxy` уже существующий `isLayout`.
- Сделано: JS форм 54 и 57, константа `REF_FORM_DEFAULT_MAGNET_POLY` (`# JS, 05.12.2026`). Цена лида 54 и акрила не сдвигалась. Порт `isLamination` в allowed не дополнялся.
- Чем проверено: `python -m pytest calc_service/tests/test_calculators/test_magnets.py calc_service/tests/test_wp_plugin_forms.py -q` — 62 passed. `python scripts/dev.py check` — 1068 passed, 2 skipped; bot 82 passed. Раннер (vm, `calcMagnets.js`, `--data current`): mode 1 cost 6782, price 12628.15, time_hours 2.97, time_ready 45.14. Локальный Python: price 12629.3 (rel < 0.001), срок тот же. Боевой `POST /api/v1/calc/magnet_laminated` с этим телом — 200, price 12214.15, time_ready 44.84 (ещё без isLayout). `curl` страницы `/catalog/magnity-polimernye/`: в HTML есть `calcMagnetLamination`, нет `calcApi`.
- Не сделано и почему: шаги 17–24 не делались. Плагин и API не выкатывались. Боевые 57 и 54 не переключались. Копия 119 / 2586915 не менялась. Форма 57 в `forms-batch-switch` не добавлялась.
- Копия: форма 129 `CalcMagnetPoly duplicate`, товар 2586934 «Магниты полимерные (Копировать)», `post_status=draft`, `ezfc_form_id=129`. Гость: `curl` `https://insain.ru/?post_type=product&p=2586934` → `404`. Боевой товар 5553 остался `publish` и `ezfc_form_id=57`. Товар 2586915 остался на форме 119. `read_file=0`. Бэкап исходного JS копии: `/tmp/ezfc-copy-129-20261205-075757.json`. Бэкап перед правкой пустого radio: `/tmp/ezfc-copy-129-20261205-080750.json`. Откат копии — строки этих бэкапов; боевую форму они не затрагивают. Черновик и форму 129 не удалял.
- Админ: `https://insain.ru/?post_type=product&p=2586934&preview=true`. Дефолт сам открывается как 100 шт, 50×50, прямоугольник, MagnetVinil04, галочки сняты, «стандарт». `POST /api/v1/calc/magnet_laminated` → 200, тело `mode=1`, `is_epoxy=true`, `price` 12214.15. На странице `insaincalc.round` → **12 300** руб. Пустой radio (скаляр 0, не массив) раньше уходил как mode 0 и давал 11 400; в ветке формы 57 скаляр 0 считается «ничего не выбрано»: mode 1 и отмечается пункт «стандарт» по имени поля. Выбранный `[0]` по-прежнему не схлопывается.
- Флаги цены копии: `sbtPriceTotalDiscount` и `sbtPriceDiscount` — `hidden=1`, `calc_hidden=1`; менеджерские — `hidden=0`. Цена и «со скидкой» в одной строке, режим под «Срок …», подсказка дат на месте. Таблица материалов без внутренних `code`, колонка «Размер» есть. У EpoxyPoly размер пустой — это уже в «Найдено вне scope», JS копии не менялся.
- `wp litespeed-purge all` вернул `Got 400`. `wp cache flush` — `Success`. Черновик после записи отдаёт новый расчёт.
- Матрица копии против текущего боевого API (`insaincalc.round(price, 100)`). Срок — текст на странице, в скобках `time_ready`.

| Опция | Параметр в POST | Цена API | Цена на копии | Срок |
| --- | --- | --- | --- | --- |
| дефолт | mode=1, shape=rectangular, difficulty=1, MagnetVinil04, галочки сняты | 12214.15 | 12 300 | 6 дней (44.84) |
| сложность 1.5 | difficulty=1.5 | 12214.15 | 12 300 | 6 дней (44.84) |
| сложность 2 | difficulty=2 | 12214.15 | 12 300 | 6 дней (44.84) |
| нумерация | is_number=true, URL `ckbNumber=0` | 12352.15 | 12 400 | 6 дней (44.89) |
| штрихкод | is_barcode=true, URL `ckbBarcode=0` | 12490.15 | 12 500 | 6 дней (44.94) |
| переменные | is_variables=true, URL `ckbVariables=0` | 12904.15 | 13 000 | 6 дней (44.94) |
| скругление | shape=rectangular_rounded, URL `ckbRounding=0` | 12848.95 | 12 900 | 6 дней (45.06) |
| форма из каталога | shape=standart, URL `dpdShape=1` | 13074.35 | 13 100 | 6 дней (45.12) |
| форма нестандарт | shape=nonstandart, URL `dpdShape=2` | 15868.85 | 15 900 | 8 дней (67.1) |
| толщина 0.7 | magnet_id=MagnetVinil07, URL `dpdMaterial=1` | 12486.70 | 12 500 | 6 дней (44.84) |
| быстрее | mode=2, URL `rdoModeProduction=2` | 14526.8 | 14 600 | 4 дня (29.8) |

- Перезагрузка `rdoModeProduction=2` оставляет «быстрее», 14 600 и «4 дня». Перезагрузка `ckbRounding=0` оставляет скругление, «стандарт» и 12 900. На прямоугольнике сложность 1.5 и 2 уходит в POST, цена API не меняется — это уже записанное поведение порта, Implementer не возвращался. Боевая страница: `curl` `/catalog/magnity-polimernye/` → 200, в HTML один `calcMagnetLamination`, `calcApi` нет.
- Чем проверено дополнительно: `python scripts/dev.py check --auto` — 1069 passed, 2 skipped. Консоль копии без ошибок `insaincalc` и `ezfc`.
- Требуется решение: нет. Копия сверяется с текущим боевым API (showResult от 12214.15 даёт 12 300). Эталон JS 12 700 на странице будет только после выкатки этой ветки.
- Для Reviewer: развилка `get_element_id_by_name(__form_id__, 'dpdLaminat')`, не по id копии. Форма 57 всегда `is_epoxy: true`, поля ламинации нет. Пустой radio (скаляр 0) в ветке формы 57 даёт mode 1 и отмечает «стандарт» по имени `rdoModeProduction`; выбранный массив, включая `[0]`, не переотмечается. URL-only полей ввода нет: numN, numW, numH, dpdShape, dpdDifficulty, dpdMaterial, ckbNumber, ckbBarcode, ckbVariables, ckbRounding (в shape), rdoModeProduction уходят в расчёт.
- В пакет `forms-batch-switch` форму 57 не добавлять. Строка не для таблицы: 57 CalcMagnetPoly, `magnet_laminated`, `/catalog/magnity-polimernye/`, копия 129, товар 2586934, задача `form-magnet-poly`. Боевая остаётся на `calcMagnetLamination`.
- Дописка `docs/js-runner-cases.md` (файл не менялся): `calcMagnetLamination` в `run_js_calc.mjs` не подключён (`calcMagnets.js` не в списке). Дефолт формы 57, 05.12.2026, прайс `calc_service/data`: `calcMagnetLamination(100,[50,50],"rectangular",1,"MagnetVinil04", Map{isEpoxy: Map{materialPrintID:"RaflatacMW", isLayout:"true"}}, mode)`. mode 1 price 12628.15; mode 0 price 11763.35; mode 2 price 14970.7.
