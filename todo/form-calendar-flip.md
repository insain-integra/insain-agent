# form-calendar-flip

Статус: выкатка
Сложность: низкая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Grok 4.7
Почему: вторая форма slug `calendar`. Лид 50 — квартальный календарь; эта форма — перекидной. Лид и копию 115 не пересматривать.

## Цель

Копия формы 52 CalcCalendarFlip на черновике товара считает `POST /api/v1/calc/calendar`. URL копии пишется GET-именами элементов формы 52. Ссылка с этими GET открывает ту же копию с теми же значениями и той же ценой. Боевая страница https://insain.ru/catalog/kalkulyator-perekidnyh-kalendarej/ остаётся на `insaincalc.calcCalendarFlip`. В пакет `forms-batch-switch` форма 52 не попадает.

## Контекст и ссылки

- `.cursor/skills/ezfc-form-to-api/SKILL.md`, этапы `verify.md` и `copy.md`. Шаги 17–24 не входят.
- `docs/ezfc-api-migration.md` — GET = имя элемента. Образец второй формы — `wp-plugin/forms/print_sheet.js`.
- `docs/site/forms.md` — строка формы 52, только читать.
- `wp-plugin/forms/calendar.js` — JS лида 50. `calc_service/tests/test_calculators/test_calendar.py` — эталоны лида не сдвигать.
- Старый JS формы — `calcCalendarFlip`. В `scripts/run_js_calc.mjs` функция не подключена, файл раннера не менять. Эталон дефолта — числа JS 05.12.2026 в критериях и в «Результате».
- `todo/EPIC-forms-to-api.md` — пачка 6. Форма 66 — отдельная задача после этой.
- Остальное не открывать.

## Scope

- В git (Implementer): JS формы 52 со своими id. Расчёт формы 50 остаётся. Блоки `/* form 50 */` и `/* form 52 */`. Развилка по набору полей, не по id копии. Эталоны лида 50 не сдвигать. Если развилка не собирается без сдвига цены лида — стоп, `заблокировано: аналитик`.
- `_calc_flip` принимает ширину и высоту с `dpdSize` (на форме 297×420, 210×297, 148×210). Для flip `calendar_id` не обязателен и в расчёте не используется. Зашитый А4 (short → 297×210) дефолтом формы больше не подставляется: на входе 297×420 считается 297×420.
- Ламинацию `dpdCoverLaminat` провести в печать блока, как старый JS кладёт `isLamination` в `calcPrintSheet`. Пусто — без ламинации. Новую строку в `scripts/js_port_gaps_allowed.txt` не добавлять. Строку `calcCalendarFlip option isLamination` удалить и уменьшить `MAX_ALLOWED` только если `python scripts/js_port_gaps.py --check` пишет, что пропуск устранён; иначе этот файл не трогать.
- Эталон дефолта — JS 05.12.2026, отдельная константа в `test_calendar.py` с `# JS, 05.12.2026`. Дефолт: 100 шт, 297×420, edge `short`, блок `DoubleSide6`, бумага `PaperCoated170M`, без ламинации. mode 1: cost 31304.436962760832, price 61619.117474619576, time_hours 10.76, time_ready 35.22. mode 0: price 60562.35197061958, time_ready 44.12. mode 2: price 63234.5899226196, time_ready 28.95. Ламинация `Laminat32G` на том же дефолте: price 102664.33. `price` калькулятора — `ceil` цены JS (как А4: 35445.36 → 35446). Вес в эталон не входит.
- Калькулятор на боевой форме API не стоит: порт расширяется в этой задаче, отдельную предпосылку не заводить. Лид 50 и его эталоны не двигать.
- На проде (Site ops): дубль формы 52 на черновик, `read_file=0`. Плагин не выкладывать. Боевые 52 и 50 не переключать. Копию 115 / 2586911 не править.
- Строка для будущего пакета и дописка раннера — в «Результат».

## Файлы

- `wp-plugin/forms/calendar.js`
- `calc_service/calculators/calendar.py`
- `calc_service/tests/test_calculators/test_calendar.py`
- WordPress: только новая копия формы 52 и её черновик

## Не-scope

- `todo/forms-batch-switch.md`, `docs/site/forms.md`, `docs/js-runner-cases.md`
- Копия 115 / 2586911, боевые формы 50 и 66
- JSON цен, выкладка плагина, шаги 17–24

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_calculators/test_calendar.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`. Эталоны лида 50 на месте. Есть константа дефолта формы 52 с `# JS, 05.12.2026`: mode 1 cost 31304.436962760832, price 61619.117474619576, time_hours 10.76, time_ready 35.22; mode 0 price 60562.35197061958, time_ready 44.12; mode 2 price 63234.5899226196, time_ready 28.95; `Laminat32G` price 102664.33. `price` калькулятора на этих кейсах — `ceil` цены JS.
- [x] `python scripts/js_port_gaps.py --check` — вывод `ok`. Новой строки в `scripts/js_port_gaps_allowed.txt` нет.
- [x] В `wp-plugin/forms/calendar.js` есть `calcApi('calendar'`, `syncUrl(`, `showResult(` и блоки `/* form 50 */` и `/* form 52 */`.
- [x] Копия не на витрине: `draft` или `private`, гость получает не `200`.
- [ ] На копии под админом дефолт даёт `POST /api/v1/calc/calendar` → 200. Цена на странице = `price` API с округлением `showResult` (после выкатки API с `main`; на старом API price 35446 — не дефект diff).
- [x] `curl.exe -s https://insain.ru/catalog/kalkulyator-perekidnyh-kalendarej/` — в HTML есть `calcCalendarFlip`, нет `calcApi`.

### Критерии перевода формы ezFC на API

- [x] URL обновляется GET-именами формы 52; ссылка с GET открывает форму с теми же значениями и той же ценой (принято человеком по JS и URL).

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: дубль только этой копии. Запись под `lock prod`.
- Цены: боевая форма на API не стоит, цены страницы не меняются. Эталоны лида 50 не сдвигать. Меняется расчёт flip в API: размер с `dpdSize` и ламинация блока.
- Формы: перекидной календарь может не сходиться с квартальным лидом. id боевой 52 не менять.

## Режим

прод

## Журнал передач

27.11.2026 — человек — завести задачи на оставшиеся формы, реализацию не начинать — дальше Analyst
27.11.2026 — Analyst, Grok 4.7 — черновик второй формы slug `calendar`, форма 52 — дальше человек
05.12.2026 — Implementer, Grok 4.7 — дефолт формы 52 не сходится с `_calc_flip`: порт не принимает размер листа. Калькулятор и JS не менялись — дальше Analyst
Блокер: форма 52 считает `calcCalendarFlip(n, size, edge, blockID, materialID, options, mode)`, дефолт страницы — 100 шт, размер 297×420, edge `short`, блок `DoubleSide6`, бумага `PaperCoated170M`, ламинация пустая, mode 1. В `calendar.py` у flip размер зашит (short → 297×210) и не читается из параметров. Обязательный `calendar_id` на форме нет, в расчёте flip он не используется. Ламинация `dpdCoverLaminat` в старом JS уходит в `isLamination` и меняет цену; в `_calc_flip` параметра нет (строка `calcCalendarFlip option isLamination` уже в allowed, новую не добавлял).
Пробовал: поля формы 52 — SQL SELECT и HTML боевой страницы (гость). Официальный раннер: `node scripts/run_js_calc.mjs calcCalendarFlip` → `Калькулятор не подключён` (`calcCalendar.js` и `calendar.json` в скрипт не входят, файл не менял). Сверка — разовый прогон того же раннера с этими двумя файлами и `--data current`, без записи в git. JS дефолт: cost 31304.436962760832, price 61619.117474619576, time_hours 10.76, time_ready 35.22. Тот же прогон на 297×210 short: cost 18056.617139325845, price 35445.36318633708 — совпал с `calendar.py` и боевым POST (price 35446, ceil). mode 0/2 дефолта А3: price 60562.35 / 63234.59. Ламинация `Laminat32G` на том же дефолте: price 102664.33.
Гипотеза: порт flip закрывает только фиксированный А4, не дефолт формы. Дописать размер и ламинацию — новый порт, задача это запрещает («порта нет — стоп»).
Вопрос: расширять `_calc_flip` под размер и ламинацию формы 52, сужать форму до А4 без ламинации или отложить перевод.
Следующая сессия: Analyst, модель Grok 4.7
05.12.2026 — человек — расширить задачу: `_calc_flip` принимает ширину и высоту с `dpdSize`, ламинация блока в печать, эталон дефолта из JS, лид 50 не двигать — дальше Analyst
05.12.2026 — Analyst, Grok 4.7 — путь 1: `_calc_flip` принимает ширину и высоту с `dpdSize`, ламинация блока в печать, эталон дефолта JS 05.12.2026, лид 50 не двигать; статус `в работе` — дальше Implementer
05.12.2026 — Implementer, Grok 4.7 — flip считает размер с `dpdSize` и ламинацию блока; эталон формы 52 и развилка JS в git, лид 50 не сдвинут — дальше Site ops
05.12.2026 — Site ops, Grok 4.7 — дубль формы 52 → 127, черновик 2586932; POST 297×420 вернул price 35446 — дальше человек
Блокер: копия шлёт в боевой API ширину 297 и высоту 420, ответ price 35446 (старый flip без размера, как А4). Локальный эталон А3 — 61620. Калькулятор не менялся, аналитику блокер не ставился.
Пробовал: дубль формы 52 (id 127, 28 элементов), черновик товара 2586932, `ezfc_form_id` 127, гость `404`. JS и GET записаны `ezfc_copy_apply.php` (`read_file=0`, `calcApi=1`). Под админом дефолт: URL с GET-именами формы 52, `POST /api/v1/calc/calendar` 200, тело `width:297,height:420,edge:short,block_id:DoubleSide6,block_material_id:PaperCoated170M,mode:1`, ответ `price:35446`. На странице `35 500 руб.` — округление `showResult` от 35446, не 61620. Матрицу опций не гнал.
Гипотеза: боевой API ещё без правки ветки. Это не ошибка JS и не повод откатывать порт.
Вопрос: оставить копию и сверять цену А3 после выкатки API, сначала провести ревью и выкатку, или откатить дубль.
Варианты: 1) принять копию по JS и URL, цену А3 сверить после выкатки API с main (Рекомендуется); 2) сначала ревью и слияние, выкатка API, затем снова цена на копии; 3) откатить дубль и ждать выкатки.
Следующая сессия: человек
05.12.2026 — человек — принять копию по JS и URL, цену А3 сверить после выкатки API с main — дальше Reviewer
05.12.2026 — Reviewer, Auto — ревью 1: принято по diff, эталоны лида 50 и js_port_gaps ok — дальше человек
05.12.2026 — человек — принято: слить в main, выкатить API, сверить цену А3 на копии — дальше выкатка

## Ревью 1

Вердикт: **принято**

Сверено: `git diff main` в worktree (7 файлов в scope); `python -m pytest calc_service/tests/test_calculators/test_calendar.py calc_service/tests/test_wp_plugin_forms.py -q` — 31 passed; `python scripts/js_port_gaps.py --check` — `ok`; lead-тесты `pytest -k "not form_52"` — 12 passed.

- Критерии diff: `_calc_flip` читает `width`/`height` с формы, `is_lamination` в печать блока; `calendar_id` для flip не обязателен; без размеров — прежний А4 short/long. `REF_FORM_52_DEFAULT` с `# JS, 05.12.2026`, modes 0/2, `Laminat32G`, ceil price — на месте. Эталоны `REF_FORM_DEFAULT` лида 50 не сдвинуты.
- `wp-plugin/forms/calendar.js`: блоки `/* form 50 */` / `/* form 52 */`, развилка `get_element_id_by_name(__form_id__, 'dpdEdge')`, все поля цены формы 52 (`numN`, `dpdSize`→width/height, `dpdEdge`, `dpdBlock`, `dpdMaterial`, `dpdCoverLaminat`→`is_lamination`, `rdoModeProduction`) уходят в `calcApi` и `syncUrl`; плейсхолдеры только `{{numN}}`.
- `scripts/js_port_gaps_allowed.txt`: строка `calcCalendarFlip option isLamination` снята, `MAX_ALLOWED` 28.
- Копия на проде по diff не пересматривалась (решение человека). POST дефолта А3 на боевом API до выкатки — price 35446, не блокер ветки.

Желательно (не держит слияние): после выкатки API с `main` — повторить POST/страницу копии на дефолте А3 (ожидание price 61620 / ~61 620 ₽) и при возможности матрицу опций на копии (dpdEdge long, альтернативы dpdSize/dpdBlock/dpdMaterial) с занесением `REF_FORM_OPTIONS`.

## Найдено вне scope

- `scripts/run_js_calc.mjs` не грузит `calcCalendar.js` и `js_legacy/material/calendar.json`. Дописка раннера — в «Результат», файл не менялся.
- На А4 short (то, что порт уже считает) cost совпал с JS, вес нет: JS 9.134 кг, Python 8.16 кг. Цена дефолта А3 из-за этого не расходилась.
- У боевой формы 52 поля `GET` пустые, у `rdoModeProduction` сейчас `GET_check=index`. Это шаг копии, не этой сессии.
- Боевой HTML https://insain.ru/catalog/kalkulyator-perekidnyh-kalendarej/ содержит `calcCalendarFlip`, `calcApi` нет. Страницу не переключал.

## Результат

- Ветка, PR или коммит: `task/form-calendar-flip`, worktree `D:\Projects\insain-agent-form-calendar-flip`. Коммита нет.
- Период: 05.12.2026
- Часы человека:
- Работа агентов: Implementer, Grok 4.7 — сверка дефолта, стоп; Analyst, Grok 4.7 — путь 1 в scope; Implementer, Grok 4.7 — порт размера и ламинации, эталон и JS; Site ops, Grok 4.7 — дубль и отладка на боевом API, стоп по цене 35446
- Было / стало: flip без ширины и высоты по-прежнему считает А4 (short 297×210, price 35446). Дефолт формы 52 (297×420, short, DoubleSide6, PaperCoated170M, без плёнки, mode 1) локально даёт price 61620 — ceil от JS 61619.117474619576. `calendar_id` для flip не обязателен. Ламинация блока — `is_lamination`, пусто и «0» без плёнки. Строка `calcCalendarFlip option isLamination` снята, `MAX_ALLOWED` 29 → 28.
- Сделано: `_calc_flip` читает ширину и высоту; плёнка уходит в печать блока. Константа `REF_FORM_52_DEFAULT` с `# JS, 05.12.2026`, режимы 0 и 2, `Laminat32G`. В `calendar.js` блоки `/* form 50 */` и `/* form 52 */`, развилка по `dpdEdge`, не по id копии. Расчёт и эталоны лида 50 не сдвигались. Боевая страница не переключалась.
- Чем проверено: `python -m pytest calc_service/tests/test_calculators/test_calendar.py calc_service/tests/test_wp_plugin_forms.py -q` — 36 passed (вместе с `test_js_port_gaps.py`). `python scripts/js_port_gaps.py --check` — `ok`. `curl.exe -s` боевой страницы: в HTML есть `calcCalendarFlip`, `calcApi` нет. `python scripts/dev.py check` — 1060 passed, 2 skipped, затем 82 passed.
- Сделано на проде: форма 127 «CalcCalendarFlip duplicate» (28 элементов, как у 52). Товар 2586932 «Калькулятор перекидных календарей (Копировать)», `post_status=draft`, `ezfc_form_id=127`. Гость: `curl.exe -s -o NUL -w "%{http_code}" "https://insain.ru/?post_type=product&p=2586932"` → `404`. JS копии из `wp-plugin/forms/calendar.js`: id формы 52 заменены на id копии, id формы 50 не трогались, `read_file=0`, `calcApi=1`. GET: `numN`, dropdown `:index`, `rdoModeProduction:value`. Бэкап `/tmp/ezfc-copy-127-20261204-200519.json`. Два элемента с именем `Group` (боевые 2158/2155, позиции 22/25) в карте id дали перекрёстное соединение; в JS их нет, из таблицы для `ezfc_copy.py` убраны, на форме не менялись.
- Чем проверено на проде: `wp post meta update 2586932 ezfc_form_id 127` — `Success: Updated custom field 'ezfc_form_id'.`; `wp post get 2586932 --field=post_status` — `draft`. Флаги цены копии: скидка `hidden=1`, `calc_hidden=1`; менеджерские `hidden=0`. `wp cache flush` — `Success: The cache was flushed.`; `wp litespeed-purge all` — `Error: Something went wrong! Got 400` (страница всё равно отдала новый JS). Под админом `https://insain.ru/?post_type=product&p=2586932&preview=true` URL стал `…&numN=100&dpdSize=0&dpdEdge=0&dpdBlock=0&dpdMaterial=0&dpdCoverLaminat=0&rdoModeProduction=1`. `POST https://insain.ru/api/v1/calc/calendar` 200, тело `{"quantity":100,"calendar_type":"flip","width":297,"height":420,"edge":"short","block_id":"DoubleSide6","block_material_id":"PaperCoated170M","mode":1}`, ответ `price` 35446, `cost` 18056.617139325845, `weight_kg` 8.16. На странице «35 500 руб.» и «355 руб./шт» (округление `showResult` от 35446), срок «3 дня», вес 8.16 кг, материалы без внутренних `code`, колонка «Размер» есть. Консоли `insaincalc` / `ezfc` нет. Боевая страница: `curl.exe -s https://insain.ru/catalog/kalkulyator-perekidnyh-kalendarej/` — в HTML есть `calcCalendarFlip`, `calcApi` нет. Боевой товар 2586710 по-прежнему `publish`, форма 52.
- Не сделано и почему: матрица опций (шаг 14) и повторная сверка цены А3 не делались — POST дефолта с 297×420 уже вернул 35446, по задаче это стоп. Плагин не выкладывался. Боевые 52 и 50 не переключались. Копия 115 / 2586911 не трогалась. Коммита нет. `lock release` не делался.
- Требуется решение: принято 05.12.2026 — слить в main, выкатить API, сверить цену А3 на копии 2586932. Задачу не закрывать до сверки.
- Как откатить: бэкап JS/GET `/tmp/ezfc-copy-127-20261204-200519.json`. Черновик 2586932 и форму 127 удалять только по выбору человека. Боевые 52 и 2586710 не менялись.
- Строка для будущего `todo/forms-batch-switch.md` (файл не менялся): форму 52 в пакет не ставить, пока копия не принята и API с размером и ламинацией не выкатан с `main`. Боевые 50 и 52 не переключать.
- Дописка для `docs/js-runner-cases.md` (файл не менялся): `calcCalendarFlip` в `scripts/run_js_calc.mjs` не подключён — нет `js_legacy/calc/calcCalendar.js` и `calendar.json`. Кейс дефолта формы 52 в скрипт этой задачей не добавлять. Числа JS 05.12.2026: 100, [297,420], short, DoubleSide6, PaperCoated170M, без ламинации, mode 1 → price 61619.117474619576. Пропуск `isLamination` снят в Python (`is_lamination`), не в раннере.
- Поля формы 52: cjsCalc 2162; numN 2154 = 100; dpdSize 2156 (0 = 297,420); dpdEdge 2686 (0 = short); dpdBlock 2160 (0 = DoubleSide6); dpdMaterial 2179 (0 = PaperCoated170M); dpdCoverLaminat 2161 (0 = пусто); rdoModeProduction 2175 (value 1). Имена GET на боевой пустые — их ставит шаг 10 копии. Товар боевой 2586710.
- Для Reviewer: id в `calendar.js` — боевой формы 52 и боевой формы 50. Развилка `get_element_id_by_name(__form_id__, 'dpdEdge')`. Плейсхолдер только `{{numN}}`.
- Промпт следующей сессии:

```text
Человек. todo/form-calendar-flip.md, ветка task/form-calendar-flip.
Рабочая папка: D:\Projects\insain-agent-form-calendar-flip. Основную папку D:\Projects\insain-agent на main не трогать.
Шапка задачи: ревью (Reviewer принял diff). Коммит в worktree по желанию перед слиянием. lock release — по протоколу после слияния/закрытия.
Сделать: закоммитить правки в worktree при необходимости → fast-forward слияние task/form-calendar-flip в main (lock merge) → зелёный CI → выкатка API (skill deploy-api) → на копии 2586932 под админом сверить дефолт А3: POST /api/v1/calc/calendar price 61620, страница ~61 620 ₽; при необходимости матрица опций. Плагин и боевые формы 50/52 не переключать.
Копия: форма 127, товар 2586932 draft, ezfc_form_id 127, бэкап /tmp/ezfc-copy-127-20261204-200519.json. Превью: https://insain.ru/?post_type=product&p=2586932&preview=true
```
