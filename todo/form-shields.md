# form-shields

Статус: закрытие
Сложность: низкая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Grok 4.7
Почему: форма 68 CalcShild вызывает `calcTablets` и идёт через slug `tablets`, не `shild`. Дефолт 06.12.2026: AluminiumSU055, сублимация, раскрой mtxCut → гильотина.

## Цель

Копия формы 68 CalcShild на черновике товара считает `POST /api/v1/calc/tablets`. URL копии пишется GET-именами элементов формы 68. Ссылка с этими GET открывает ту же копию с теми же значениями и той же ценой. Боевая страница https://insain.ru/catalog/kalkulyator-shildov/ остаётся на `insaincalc.calcTablets`. В пакет `forms-batch-switch` форма 68 не попадает.

## Контекст и ссылки

- `.cursor/skills/ezfc-form-to-api/SKILL.md`, этапы `verify.md` и `copy.md`. Шаги 17–24 не входят.
- `docs/ezfc-api-migration.md` — GET = имя элемента. Образец второй формы — `wp-plugin/forms/print_sheet.js`.
- `docs/site/forms.md` — строка формы 68, только читать.
- `wp-plugin/forms/tablets.js` и `test_tablets.py` — блоки и эталоны уже принятых форм не сдвигать.
- `js_legacy/calc/calcTablets.js` — эталон. Форма вызывает `calcTablets`, не `calcShild`. Решение человека 22.11.2026: slug `tablets`.
- `todo/EPIC-forms-to-api.md` — пачка 6.
- Остальное не открывать.

## Scope

- В git (Implementer): JS формы 68 со своими id, блок `/* form 68 */` в `forms/tablets.js`. Блоки и эталоны уже принятых форм не менять. `shild.py` не трогать. Развилка по набору полей, не по id копии.
- Дефолт формы 68 сверить с раннером. Пустой материал, на котором раннер падает, не подменять молча: если боевой дефолт без материала не считается, стоп, `заблокировано: аналитик`, с вариантами. Сошёлся — `tablets.py` не менять. Не сошёлся — только ветки этого дефолта через уже существующий порт. Порта нет — стоп, `заблокировано: аналитик`.
- Кейс дефолта — отдельная константа в `test_tablets.py` с `# JS, ДД.ММ.ГГГГ`.
- На проде (Site ops): дубль формы 68 на черновик, `read_file=0`. Плагин не выкладывать. Боевую 68 не переключать. Чужие копии slug не править.
- Строка для будущего пакета и дописка раннера — в «Результат».

## Файлы

- `wp-plugin/forms/tablets.js`
- `calc_service/calculators/tablets.py`
- `calc_service/tests/test_calculators/test_tablets.py`
- WordPress: только новая копия формы 68 и её черновик

## Не-scope

- `todo/forms-batch-switch.md`, `docs/site/forms.md`, `docs/js-runner-cases.md`
- `calc_service/calculators/shild.py` и строки `calcShild` в allowed
- Копия 120 / 2586916, боевые 36, 48, 51, 76 и их копии
- JSON цен, выкладка плагина, шаги 17–24

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`. Эталоны уже принятых форм на месте. Есть константа дефолта формы 68 с `# JS,`.
- [x] В `wp-plugin/forms/tablets.js` есть `calcApi('tablets'`, `syncUrl(`, `showResult(` и блок `/* form 68 */`. Вызова `calcShild` нет.
- [x] Копия не на витрине: `draft` или `private`, гость получает не `200`.
- [x] На копии под админом дефолт даёт `POST /api/v1/calc/tablets` → 200. Цена на странице = `price` API с округлением `showResult`.
- [x] `curl.exe -s https://insain.ru/catalog/kalkulyator-shildov/` — в HTML есть `calcTablets`, нет `calcApi`.

### Критерии перевода формы ezFC на API

- [x] URL обновляется GET-именами формы 68; ссылка с GET открывает форму с теми же значениями и той же ценой.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: дубль только этой копии. Запись под `lock prod`.
- Цены: нет.
- Формы: пустой материал дефолта. id боевой 68 не менять. Калькулятор `shild` не использовать.

## Режим

прод

## Ревью 1

**Итог:** принято  
**Статус:** `ревью` (дальше человек: коммит, слияние в `main`; плагин и боевая 68 не трогать)

### Diff (все изменения только в `task/form-shields`, незакоммичено)

- `wp-plugin/forms/tablets.js` — ветка `isShields` по полю `mtxCut`, блок `/* form 68 */`: `calcApi('tablets'`, `syncUrl`, `showResult`; id 2722–2724, 2728, 2731, 2751, 2766; без `calcShild`; клеевой слой и `fluAtrwork` не в POST; гравировка только с лазером. Блоки 36/48/51/76 не менялись.
- `calc_service/tests/test_calculators/test_tablets.py` — `REF_FORM68_DEFAULT` (`# JS, 06.12.2026`), режимы `mode` 0/1/2, `REF_FORM68_OPTIONS` (5 строк), `test_tablets_js_form68_posts_default`.
- `todo/form-shields.md`, `docs/dashboard.md` — статус и журнал (dashboard по правилу CI).

`tablets.py`, `shild.py`, общие доки из «Не-scope» — в diff нет.

### Сверка опций (шаги 5/5б verify.md)

| Поле / опция | JS 68 | calcApi | Эталон / матрица |
| --- | --- | --- | --- |
| numN, numW, numH (2721–2723) | да | quantity, width, height | дефолт + GET |
| dpdMaterial (2724) | да | material_id | дефолт + акрил в матрице |
| dpdCut (2728) | да | manual metal / laser | гильотина + лазер (акрил) |
| dpdApplication (2731) | да | sublimation / UV / grave+laser / нет | REF_FORM68_* + строка «гравировка на гильотине» (как noapp) |
| rdoModeProduction (2766) | да | mode 1/2 (+0 в тесте) | mode-2 в OPTIONS; на копии проверен mode 2 |
| chkAdhesiveLayer (2751) | syncUrl | только URL | `SYNC_URL_ONLY_CHECKBOXES`, строка матрицы Site ops |
| fluAtrwork (2752) | нет | нет | «Найдено вне scope» |
| mtxCut (2726) | развилка формы | не читается | `isShields`, не по id 68 |

Строки матрицы Site ops ↔ `REF_FORM68_DEFAULT` / `REF_FORM68_OPTIONS` и harness `test_tablets_js_form68_posts_default` сходятся по ценам из отчёта. Лазер на алюминии и пустой материал — вне scope, как в задаче.

### Критерии и проверки

- `python -m pytest calc_service/tests/test_calculators/test_tablets.py calc_service/tests/test_wp_plugin_forms.py -q` — **116 passed** (Reviewer, 06.12.2026).
- Критерии копии на проде закрыты отчётом Site ops; повторно не гонялось.
- Инварианты: цены из эталонов JS, не хардкод в Python; internal `code` в harness/тестах материалов — title/name; scope соблюдён.

### Замечания

- `желательно` — в git всё ещё нет коммита на ветке; перед слиянием нужен коммит из worktree `insain-agent-form-shields`.
- `желательно` — строка матрицы «гравировка на гильотине» не отдельный кейс в `REF_FORM68_OPTIONS` (цена = `NOAPP`); поведение зафиксировано в `test_tablets_js_form68_posts_default` (`is_grave` не уходит при manual metal) и в прогоне Site ops.

## Журнал передач

06.12.2026 — Reviewer, Auto — ревью 1: принято по diff и сверке опций; pytest 116 passed; дальше человек
06.12.2026 — человек — принято — закрытие
27.11.2026 — человек — завести задачи на оставшиеся формы, реализацию не начинать — дальше Analyst
27.11.2026 — Analyst, Grok 4.7 — задача формы 68 через slug `tablets`, ждёт `form-tabs-9may` — дальше человек
06.12.2026 — Implementer, Grok 4.7 — дефолт формы 68 без материала: раннер падает на весе, в `tablets.py` этой ветки нет — дальше Analyst
06.12.2026 — человек — не подменять материал и не дублировать форму 68, пока в ezFC не предвыбран конкретный материал; клеевой слой не портировать — дальше человек
06.12.2026 — человек — на боевой форме 68 предвыбрать материал AluminiumSU055 и нанесение isSublimation; клеевой слой не портировать — дальше Site ops
06.12.2026 — Site ops, Grok 4.7 — дефолт боевой 68 не записан: в skill нет шага смены selected у dropdown, SQL этой сессии запрещён — дальше Site ops, Opus 5.5
06.12.2026 — Site ops, Opus 5.5 — на боевой 68 записан дефолт: `preselect` 2724 → `AluminiumSU055`, 2731 → `isSublimation`; гость видит оба `selected`, `calcTablets` на месте, `calcApi` нет — дальше Implementer
06.12.2026 — Implementer, Grok 4.7 — дефолт формы 68 (гильотина AccusheadPro12 + сублимация, 100 шт 50×50, mode=1) сошёлся с раннером и TabletsCalculator, `tablets.py` не менялся; `REF_FORM68_DEFAULT` и блок `/* form 68 */` — дальше Site ops
06.12.2026 — Site ops, Grok 4.7 — копия формы 131, черновик товара 2586936, дефолт POST `/api/v1/calc/tablets` 5571.19 и на странице 5600; боевая 68 осталась на `calcTablets` — дальше Reviewer

## Найдено вне scope

- Раннер `scripts/run_js_calc.mjs`: дефолт формы 68 с `materialID=""` падает `Поле weight_kg не число (NaN)` (`calcLaser` → `calcWeight` при пустом материале). Файл раннера не менялся. Дописка — в «Результат», не в `docs/js-runner-cases.md`.
- `fluAtrwork` (2752) — файл для печати. В `calcApi` не входит, в URL не пишется (файлы в share-URL не кладём).
- Раннер на `AluminiumSU055` + `isCutLaser` падает `Cannot read properties of undefined (reading '0')` в `calcLaser`. Матрица формы как раз ставит гильотину. Файл раннера не менялся.
- Гравировка в `calcTablets` считается только внутри `calcLaser`. На гильотине старая цена совпадает с «без нанесения» (2928.45). `tablets.py` при `is_grave` без лазера добавляет лазер (цена 34280). В JS формы 68 `is_grave` уходит в API только вместе с лазером, `tablets.py` не менялся.

## Результат

- Ветка, PR или коммит: `task/form-shields`
- Период: 2026-12-06
- Часы человека:
- Работа агентов: Implementer, Grok 4.7 — сверка нового дефолта, константа и JS формы 68; Site ops, Opus 5.5 — дефолт боевой 68 записан; Site ops, Grok 4.7 — дубль формы 68 и прогон копии
- Было / стало: боевая 68 на `insaincalc.calcTablets` (не менялось). Дефолт: материал `AluminiumSU055` (индекс 4), нанесение `isSublimation` (индекс 3), раскрой по `mtxCut` для selected_id 4 — опция `isCutManualMetal` (резак `AccusheadPro12`). В git блок `/* form 68 */` и `REF_FORM68_DEFAULT`. Копия: форма 131 `CalcShild duplicate`, товар 2586936 `draft`, `ezfc_form_id` 131, `read_file` 0. `tablets.py` не менялся.
- Сделано (Site ops, Opus 5.5, 06.12.2026, под `lock prod` Orchestrator): выбранный пункт dropdown в ezFC хранится в ключе `preselect` (индекс опции) JSON `data` элемента. Точечная замена подстроки в `wp_insain_ezfc_forms_elements.data` через `$wpdb->update` (`wp eval-file /tmp/ezfc68_preselect.php apply`): 2724 — вставлен `"preselect":"4"` перед `"description"` (ключа не было); 2731 — `"preselect":"1"` → `"preselect":"3"`. Скрипт до записи проверял: строка формы 68, имя элемента, подстрока ровно одна, JSON разбирается, все ключи кроме `preselect` (в т. ч. `options`, `conditional`) совпадают, `options[preselect].value` = нужный код. Dry-run прошёл, затем apply: по 1 строке на элемент. Id элементов, списки опций, `mtxCut`, JS формы, плагин — не менялись. `wp cache flush` — Success (`wp litespeed-purge all` дополнительно вернул 400, не требовался; гостевой HTML и так свежий).
- Бэкапы на VDS: `/tmp/ezfc-68-preselect-backup-20261205-193426.json` (`{id: data}` до записи для 2724 и 2731, 6865 байт); `/tmp/ezfc-68-el-before.tsv` (2724, 2728, 2731, `SELECT … --raw`, sha256 `d4615ab8…`); `/tmp/ezfc-68-form-before.tsv` (все 30 элементов формы 68, sha256 `2fcfe88c…`).
- Чем проверено: `curl.exe -sS https://insain.ru/catalog/kalkulyator-shildov/` — HTML 323271 байт; `calcTablets` 2, `calcApi` 0; `<select … ezfc_element[2724] data-initvalue='4'>`, `<option value='4' data-value='AluminiumSU055' data-index='4' … selected='selected'>`; `<select … ezfc_element[2731] data-initvalue='3'>`, `<option value='3' data-value='isSublimation' data-index='3' … selected='selected'>`; `isUVPrint` без `selected`; 2728 `required`, без `data-initvalue`, `isCutLaser`/`isCutManualMetal` без `selected`. `wp db query` после записи: 2724 `"preselect":"4"`, 2731 `"preselect":"3"`. `curl.exe -fsS https://insain.ru/api/v1/calculators` — JSON со списком калькуляторов. Ранее Implementer: `python scripts/js_port_gaps.py calcTablets` (пропуск только `isAdhesiveLayer`); раннер на пустом материале — `Поле weight_kg не число (NaN)`; `python scripts/dev.py check --auto` — 13 passed.
- Сделано (Implementer, Grok 4.7, 06.12.2026): шаги 0–5б по новому дефолту. Порт `calcTablets` полон, кроме уже разрешённого `isAdhesiveLayer` (клеевой слой не портировать). Раннер дефолта: `node scripts/run_js_calc.mjs calcTablets --data current --args '[100,[50,50],"AluminiumSU055",{"isCutManualMetal":"AccusheadPro12","isSublimation":true,"Material":"isMaterial"},1]'` → price `5571.193442463571`, time_ready `20.938055555555554`. Совпало с `TabletsCalculator` и с `POST https://insain.ru/api/v1/calc/tablets` (mode 0/1/2 тоже). Константа `REF_FORM68_DEFAULT` с `# JS, 06.12.2026`, режимы и матрица (без нанесения, УФ, акрил+лазер, гравировка с лазером). Блок `/* form 68 */` в `wp-plugin/forms/tablets.js`: развилка по полю `mtxCut`, не по id копии. GET: `numN`, `numW`, `numH`, `dpdMaterial:index`, `dpdCut:index`, `dpdApplication:index`, `chkAdhesiveLayer:index`, `rdoModeProduction:value`. Id боевой: 2721, 2722, 2723, 2724, 2728, 2731, 2751, 2766. `fluAtrwork` (2752) в URL и в API нет. Клеевой слой только в `syncUrl`. `showResult` на дефолте округляет цену до 5600 (56 руб./шт). `docs/site/forms.md`, `docs/js-runner-cases.md`, `STATUS.md` не менялись.
- Сделано (Site ops, Grok 4.7, 06.12.2026, шаги 6–16, `lock prod` уже был у form-shields, release не делался): одна новая форма 131 `CalcShild duplicate` (до клика максимум был 130). Товар боевой 2586756 скопирован в черновик 2586936 «Калькулятор шильдов (Копировать)», `post_status` `draft`, `ezfc_form_id` 131. Боевой товар остался `publish` и `ezfc_form_id` 68. `read_file` копии = 0. JS блока `/* form 68 */` записан в элемент 4732 через `ezfc_copy.py` + `ezfc_copy_apply.php` (dry-run, затем apply): `calcApi=1`. GET: `numN`, `numW`, `numH`, `dpdMaterial:index`, `dpdCut:index`, `dpdApplication:index`, `chkAdhesiveLayer:index`, `rdoModeProduction:value` (у радио `index` → `value`). `fluAtrwork` в GET нет. Клеевой слой в `calcApi` не уходит. Плагин не выкладывался. Чужие копии не правились. `wp litespeed-purge all` — 400; `wp cache flush` — Success.
- Копия: https://insain.ru/?post_type=product&p=2586936&preview=true — форма 131, товар 2586936. Гость: `curl.exe -s -o NUL -w "%{http_code}" "https://insain.ru/?post_type=product&p=2586936"` → `404`.
- Дефолт копии под админом: `POST /api/v1/calc/tablets` 200, тело `{"quantity":100,"width":50,"height":50,"material_id":"AluminiumSU055","material_mode":"isMaterial","mode":1,"is_cut_manual_metal":"AccusheadPro12","is_sublimation":true}`, `price` `5571.193442463571`, `time_ready` `20.938055555555554`. На странице `5 600 руб.` / `56 руб./шт`, «Срок 3 дня», вес `0.50 кг`. Подсказка срока с датами. Менеджерская цена и «со скидкой» в одной строке (`4 487 руб.`). В таблице материалов названия и размеры, внутренних `code` нет. Флаги шага 13а: скидка `hidden=1`, `calc_hidden=1`; менеджерские `hidden=0`.
- Прогон матрицы (цена страницы — `insaincalc.round`):

  | Опция | Параметр в POST | Цена JS/API | Цена на копии | Срок |
  | --- | --- | --- | --- | --- |
  | дефолт, сублимация, гильотина, mode 1 | `is_sublimation`, `is_cut_manual_metal=AccusheadPro12` | 5571.193442463571 | 5 600 | 20.938 ч / «3 дня» |
  | без нанесения | нанесения нет | 2928.453868852459 | 3 000 | 0.7 ч / «1 час» |
  | УФ | `is_uv_print` RimalSuvUV, plain, 4+1 | 8240.453868852459 | 8 300 | 37.38 ч / «5 дней» |
  | гравировка на гильотине | `is_grave` нет, цена как без нанесения | 2928.453868852459 | 3 000 | 0.7 ч / «1 час» |
  | акрил AcrylWhite3, лазер, без нанесения | `is_cut_laser` size_item 50 | 2596 | 2 600 | 17.34 ч / «2 дня» |
  | акрил + гравировка + лазер | `is_grave=2`, `is_grave_fill=[50,50]`, `is_cut_laser` | 33309 | 33 400 | 61.1 ч / «8 дней» |
  | mode 2 «быстрее» | `mode=2`, сублимация, гильотина | 6648.498524408014 | 6 700 | 8.298 ч / «1 день» |
  | `chkAdhesiveLayer` (только URL) | ключа клеевого слоя в POST нет, цена не меняется | 6648.498524408014 | 6 700 | без изменений |

- Смена dropdown меняет цену и материалы (сублимационная бумага пропадает без нанесения; акрил меняет строку материала). Лазер на `AluminiumSU055` матрица `mtxCut` сразу возвращает на гильотину (`dpdCut` остаётся 1) — отдельной цены нет, раннер на этой паре по-прежнему вне эталона. Сублимация на акриле скрыта. `chkAdhesiveLayer` включённый пишет в URL `chkAdhesiveLayer=0` и в POST не входит. `fluAtrwork` в URL нет.
- Перезагрузка `https://insain.ru/?post_type=product&p=2586936&preview=true&numN=100&numW=50&numH=50&dpdMaterial=4&dpdCut=1&dpdApplication=3&rdoModeProduction=2&chkAdhesiveLayer=0`: материал 4, раскрой 1, нанесение 3, радио `data-value` 2 отмечено, клеевой слой включён, цена `6 700`, срок «1 день».
- Боевая страница: `curl.exe -sS -o … -w` → `code=200 bytes=335258`, в HTML `calcTablets=2`, `calcApi=0`. Элемент расчёта боевой 2753: `calcApi` нет (`LOCATE` 0), `calcTablets` на месте. Элемент копии 4732: `calcApi` есть. Консоли `insaincalc` / `ezfc` на копии нет.
- Не сделано и почему: шаги 17–24 (боевая форма) не в этой сессии. Плагин не выкладывался. `tablets.py` и `shild.py` не менялись. Общие файлы (`docs/site/forms.md`, `todo/forms-batch-switch.md`, `docs/js-runner-cases.md`, `STATUS.md`, `BACKLOG.md`) не менялись. Коммита нет. `lock prod` не отпускался. Лазер на алюминии в эталон не входил: матрица не оставляет этот раскрой. Временный скрипт `/tmp/ezfc68_preselect.php` на VDS по-прежнему не удалялся.
- Откат дефолта боевой 68: на VDS `sudo -u www-data wp eval 'global $wpdb; foreach (json_decode(file_get_contents("/tmp/ezfc-68-preselect-backup-20261205-193426.json"), true) as $id => $d) { $wpdb->update($wpdb->prefix."ezfc_forms_elements", ["data" => $d], ["id" => (int)$id]); }' --path=/var/www/insain.ru`, затем `wp cache flush`. Откат JS и GET копии 131: строки из `/tmp/ezfc-copy-131-20261205-200535.json` обратно в `wp_insain_ezfc_forms_elements.data` по `id` и `f_id=131`, затем `wp cache flush`. Черновик 2586936 гостю и так отдаёт 404; удаление формы 131 и товара — только с «да» человека. Боевые форма 68 и товар 2586756 этой сессией не менялись.
- Требуется решение: нет. Строка пакета: форма 68 в `forms-batch-switch` не входит и к переключению не готова, боевая остаётся на `insaincalc.calcTablets`. Дописка раннера: на `calcTablets` с `materialID=""` вес NaN; на `AluminiumSU055` + `isCutLaser` раннер падает `Cannot read properties of undefined (reading '0')`. Чинить раннер в этой задаче нельзя. Команда дефолта — в «Сделано» Implementer, не в `docs/js-runner-cases.md`.
- Промпт следующей сессии: Reviewer. `todo/form-shields.md`, ветка `task/form-shields`, рабочая папка `D:\Projects\insain-agent-form-shields`. Модель: Auto. Прочитать роль Reviewer и diff ветки (блок `/* form 68 */` в `wp-plugin/forms/tablets.js`, `REF_FORM68_DEFAULT`). Боевую форму 68 не переключать, плагин не выкладывать, `shild.py` не трогать, общие файлы не править, не коммитить. Копия: форма 131, товар 2586936 draft, URL превью выше. Критерии приёмки в шапке задачи отмечены. `lock prod` держит form-shields, release не делать.

