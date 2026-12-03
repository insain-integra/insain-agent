# form-poly-pin

Статус: закрытие
Сложность: низкая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Grok 4.7
Почему: вторая форма slug `badge`, полимерные значки. Ждёт `form-poly-badge`, те же файлы.

## Цель

Копия формы 60 CalcPolyPin на черновике товара считает `POST /api/v1/calc/badge`. URL копии пишется GET-именами элементов формы 60. Ссылка с этими GET открывает ту же копию с теми же значениями и той же ценой. Боевая страница https://insain.ru/catalog/znachki-polimernye/ остаётся на `insaincalc.calcBadge`. В пакет `forms-batch-switch` форма 60 не попадает.

## Контекст и ссылки

- `.cursor/skills/ezfc-form-to-api/SKILL.md`, этапы `verify.md` и `copy.md`. Шаги 17–24 не входят.
- `docs/ezfc-api-migration.md` — GET = имя элемента. Образец второй формы — `wp-plugin/forms/print_sheet.js`.
- `docs/site/forms.md` — строка формы 60, только читать.
- `wp-plugin/forms/badge.js` и `test_badge.py` — блоки и эталоны уже принятых форм не сдвигать.
- `js_legacy/calc/calcBadge.js` — эталон.
- `todo/EPIC-forms-to-api.md` — пачка 5.
- Остальное не открывать.

## Scope

- В git (Implementer): JS формы 60 со своими id, блок `/* form 60 */` в `forms/badge.js`. Блоки и эталоны уже принятых форм не менять. Развилка по набору полей, не по id копии.
- Дефолт формы 60 сверить с раннером. Сошёлся — `badge.py` не менять. Не сошёлся — только ветки этого дефолта через уже существующий порт. Порта нет — стоп, `заблокировано: аналитик`. Новые строки в allowed не добавлять.
- Кейс дефолта — отдельная константа в `test_badge.py` с `# JS, ДД.ММ.ГГГГ`.
- На проде (Site ops): дубль формы 60 на черновик, `read_file=0`. Плагин не выкладывать. Боевую 60 не переключать. Чужие копии slug не править.
- Строка для будущего пакета и дописка раннера — в «Результат».

## Файлы

- `wp-plugin/forms/badge.js`
- `calc_service/calculators/badge.py`
- `calc_service/tests/test_calculators/test_badge.py`
- WordPress: только новая копия формы 60 и её черновик

## Не-scope

- `todo/forms-batch-switch.md`, `docs/site/forms.md`, `docs/js-runner-cases.md`
- Копия 114 / 2586910, боевые 64, 31, 61, 84 и их копии
- `uv_badge.py`, JSON цен, выкладка плагина, шаги 17–24

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_wp_plugin_forms.py -q` — `passed`. Эталоны уже принятых форм на месте. Есть константа дефолта формы 60 с `# JS,`.
- [x] В `wp-plugin/forms/badge.js` есть `calcApi('badge'`, `syncUrl(`, `showResult(` и блок `/* form 60 */`.
- [x] Копия не на витрине: `draft` или `private`, гость получает не `200`.
- [x] На копии под админом дефолт даёт `POST /api/v1/calc/badge` → 200. Цена на странице = `price` API с округлением `showResult`.
- [x] `curl.exe -s https://insain.ru/catalog/znachki-polimernye/` — в HTML есть `calcBadge`, нет `calcApi`.

### Критерии перевода формы ezFC на API

- [x] URL обновляется GET-именами формы 60; ссылка с GET открывает форму с теми же значениями и той же ценой.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Ревью 1

**Вердикт:** `принято` (статус остаётся `ревью`, дальше человек: коммит, слияние).

### Сверка diff

| Область | Результат |
| --- | --- |
| `badge.py`: `metal_blank_id`, `is_epoxy_sticker` | Соответствует `calcBadge.js`: заготовка из `pins.json` × n с `MARGIN_MATERIAL`; стикер — `PolyStickerCalculator` + `calc_set_sticker`; при стикере обычная `is_epoxy` не считается; без печати/лазера при `metal_blank_id`. Сложность стикера — `_metal_blank_difficulty` из `pins.json`. Цены не захардкожены. |
| `scripts/js_port_gaps_allowed.txt` | Удалены 4 строки (`isMetalBlank`, `isEpoxySticker`, `calcPolySticker`, `calcSetSticker`); новых нет. `python scripts/js_port_gaps.py --check` → `ok`. |
| `wp-plugin/forms/badge.js` | Развилка `formHasMetalBlank` / `isPolyPin`, не по id копии; блок `/* form 60 */` с `syncUrl`, `metal_blank_id`, `is_epoxy_sticker`; `calcApi`/`showResult` общие. Блоки 31/64 в diff не менялись (только `if` → `if/else if`). |
| `test_badge.py` | `REF_FORM60_DEFAULT` и металл-эталоны с `# JS, 04.12.2026`; тесты металла падают без порта; эталоны 31/64 — только дописаны в конец, не сдвинуты. |
| Копия (отчёт Site ops) | Критерии копии закрыты приёмкой человека; повторно не гонялся. |
| Боевая страница | `curl`: `calcBadge` — 2 вхождения, `calcApi` — 0. |

### Команды

```
python -m pytest calc_service/tests/test_calculators/test_badge.py calc_service/tests/test_wp_plugin_forms.py -q
→ 66 passed in 8.98s

python scripts/dev.py check
→ 1012 passed, 2 skipped in 97.65s; 82 passed in 2.47s
```

### Self-review (AGENTS.md)

Diff в scope; соседние формы 31/64 не затронуты; обязательные поля ответа через `execute`; тесты осмысленны; комментарии по-русски.

### Замечания

Нет `блокер`. На копии «Металлическая заготовка» даёт 404 на боевом API до выкатки порта — ожидаемо (матрица Site ops), не баг копии и не повод к деплою в этой задаче.

### `вне scope`

—

## Риски

- Прод: дубль только этой копии. Запись под `lock prod`.
- Цены: нет.
- Формы: id боевой 60 не менять.

## Режим

прод

## Журнал передач

27.11.2026 — человек — завести задачи на оставшиеся формы, реализацию не начинать — дальше Analyst
27.11.2026 — Analyst, Grok 4.7 — задача формы 60, ждёт `form-poly-badge` — дальше человек
04.12.2026 — Implementer, Grok 4.7 — дефолт формы 60 сходится с портом, ветка MetalBlank не портирована — дальше человек
04.12.2026 — человек — вариант 1: портировать isMetalBlank и isEpoxySticker в badge.py в этой задаче, затем блок form 60 — дальше Implementer
04.12.2026 — Implementer, Grok 4.7 — порт заготовки и стикера, блок form 60, эталон дефолта, make check зелёный — дальше Site ops
04.12.2026 — Site ops, Grok 4.7 — копия 124 на черновике 2586929, дефолт POST 200 price 19017, на странице 19100 после showResult, боевая на calcBadge — дальше Reviewer
04.12.2026 — Reviewer, Auto — принято: порт MetalBlank/isEpoxySticker, блок form 60, pytest 66 и make check зелёный — дальше человек
04.12.2026 — человек — принято — закрытие

Блокер: на форме 60 в списке `dpdMaterial` есть видимая опция `MetalBlank` («Металлическая заготовка»). Старый `cjsCalc` при ней ставит `isMetalBlank` и `isEpoxySticker`. Эти опции в `scripts/js_port_gaps_allowed.txt`, в `badge.py` не вызываются. Skill `ezfc-form-to-api`, шаг 0: опцию, которая видна и меняет цену, нельзя оставлять с аргументом «на дефолте не нужна».
Пробовал: SQL элементов `f_id=60` и `f_id=31`; HTML https://insain.ru/catalog/znachki-polimernye/; раннер и `BadgeCalculator` на дефолте страницы. Имена элементов 60 и 31 совпадают. Отличие набора — option value `MetalBlank` только у формы 60. Дефолт страницы: 100 шт, 50×50, сложность 1, `PET07`, крепление `Magnet4513`, упаковка включена, карман скрыт и выключен, режим 0. Раннер / порт: mode 0 price 19015.25 / 19017, time_ready 61.26 / 61.27; mode 1 price 21820.1 / 21821, time_hours 4.07 / 4.07; mode 2 price 27157.25 / 27159, time_ready 32.08 / 32.07. rel цены и time_ready ≤ 0.001. time_hours mode 0 и 2 отличается на 0.01, как у формы 31. Для дефолта `badge.py` менять не нужно.
Гипотеза: дефолт переносится текущим портом (печать, смола, крепление, упаковка). Металлическая заготовка — отдельное решение: данные `pins.json` и `calc_set_sticker` уже есть, в `badge.py` ветка не подключена.
Вопрос: портировать ветку, перенести форму без неё или отложить форму 60.
Следующая сессия: человек

Варианты:
1. Портировать `isMetalBlank` и `isEpoxySticker` в `badge.py` в этой задаче (калькулятор не на боевой форме API: живые 31/60/64 на старом JS). Эталон с раннера, соседние эталоны форм 31 и 64 не сдвигать. Затем блок `/* form 60 */`. (Рекомендуется)
2. Перенести форму без ветки MetalBlank: JS и константа дефолта, `dpdMetallBlank` только в URL. На копии «Металлическая заготовка» не совпадёт со старым JS. Боевая страница остаётся на `calcBadge`.
3. Отложить форму 60, цепочку `form-pins` не двигать.

## Найдено вне scope

- `chkPocket` (2441) на боевой странице с классом `ezfc-hidden`, в дефолте выключен. На цену дефолта не влияет, в порт кармана уже есть.

## Результат

- Ветка, PR или коммит: `task/form-poly-pin`, fast-forward в `main`
- Период: 04.12.2026
- Часы человека:
- Работа агентов: Implementer (порт и JS), Site ops (копия 124)
- Было / стало: боевая форма 60 и страница `/catalog/znachki-polimernye/` на `calcBadge`. Копия формы 124 `CalcPolyPin duplicate` на черновике товара 2586929 считает `POST /api/v1/calc/badge`. `read_file=0`.
- Сделано: дубль формы 60 → 124 (одна новая строка). Товар 3462 «Копировать» → черновик 2586929, `ezfc_form_id` 124, `post_status` draft. JS блока `/* form 60 */` записан в элемент копии `cjsCalc` 4528 через `ezfc_copy_apply.php`, id боевой формы в этой ветке заменены на id копии. GET проставлены. Плагин не выкладывался. Боевая 60 не переключалась. Чужие копии не менялись.
- Чем проверено:
  - Гость: `curl.exe -s -o NUL -w "%{http_code}" "https://insain.ru/?post_type=product&p=2586929"` → `404`. Товар `draft`, мета `124`. Боевой товар 3462 `publish`, мета `60`.
  - Боевая страница: `curl.exe -s https://insain.ru/catalog/znachki-polimernye/` → `calcBadge` 2, `calcApi` 0.
  - Боевой элемент 2447: `calcApi` не найден, `read_file` 0. Элемент копии 4528: `calcApi` есть, `read_file` 0.
  - Прямой POST дефолта → `200`, `price` 19017, `time_ready` 61.27, `time_hours` 3.14.
  - Черновик под админом: тот же POST `200`, тело `material_id=PET07`, `attachment_id=Magnet4513`, `is_packing=true`, `mode=0`. На странице `19 100` / `191 руб./шт` — `showResult` (`insaincalc.round`: 190.17 → 191 × 100). Срок «8 дней» = round(61.27/8). Скидка `13 214`. Вес 2.47. Подсказка срока с датами. В таблице материалов имена и размеры, внутренних `code` нет. Режим под текстом «Срок».
  - Повторное открытие GET-ссылки вернуло ПЭТ 0.7, режим 0, упаковку, цену `19 100`.
  - `wp cache flush` — Success. `wp litespeed-purge all` — `Error: Something went wrong! Got 400`; превью всё равно пошло в `calcApi`, старый JS копии не отдавался.
  - Консоль успеха: ошибок `insaincalc` / `ezfc` нет. Есть TypeError `insainParse/scrtp.js` — не эта форма.
- Матрица на копии (боевой API, округление `showResult`):

  | Опция | Параметр в POST | Цена API | Цена на копии | Срок |
  | --- | --- | --- | --- | --- |
  | дефолт: 100, 50×50, PET07, сложность 1, Magnet4513, упаковка, режим 0 | `mode=0`, `is_packing=true`, `material_id=PET07`, `attachment_id=Magnet4513` | 19017 | 19100 | 8 дней (61.27) |
  | режим 1 | `mode=1` | 21821 | 21900 | 6 дней (46.24) |
  | упаковка выключена | `is_packing=false` | 18231 | 18300 | 8 дней (61.02) |
  | сложность «сложная» | `difficulty=1.3`, в URL `dpdDifficulty=1` | 21945 | 22000 | 8 дней (63.38) |
  | материал ПЭТ 1.0 | `material_id=PET10` | 19202 | 19300 | 61.27 |
  | без крепления (на PET10) | `attachment_id` нет в теле | 12785 | 12800 | 61.02 |
  | «Металлическая заготовка», круг 13 мм | `material_id=MetalBlank`, `metal_blank_id=MetalPins13`, `is_epoxy_sticker=true` | 404, «Неизвестный код материала: MetalBlank» | ошибка `showError`, цену не переписала | — |

- `chkPocket` на копии с классом `ezfc-hidden`, выключен, в URL дефолта нет. На цену дефолта не влияет. Это URL-only, пока поле скрыто.
- `dpdMetallBlank` в URL дефолта нет (поле скрыто). При металле в URL `dpdMetallBlank=0`.
- Не сделано и почему: плагин не выкладывался и боевая 60 не переключалась — так в задаче, шаги 17–24 не входят. Порт металлической заготовки на боевой API не выкатывался: 404 ожидаем, это не баг копии. `pytest` и `make check` в этой сессии не перезапускались: Implementer записал `python scripts/dev.py check` — 1012 passed, 2 skipped и 82 passed.
- Как откатить: боевые форма 60 и товар 3462 не менялись. Копия — черновик 2586929 и форма 124; гость получает 404. Бэкап элементов до записи JS: `/tmp/ezfc-copy-124-20261203-193842.json`. Удаление черновика и формы 124 не делалось (нужно подтверждение человека). `lock prod` не снимался.
- Требуется решение: нет.
- Дописка `docs/js-runner-cases.md` при слиянии: `node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"PET07",{"isAttachment":"Magnet4513","isPacking":"","isEpoxy":"","isPrint":"","isCutLaser":""},0]'` → cost 10165, price 19015.25, time_hours 3.13, time_ready 61.26. Металл: `args '[100,[50,50],1,"MetalBlank",{"isMetalBlank":"MetalPins13","isEpoxySticker":{"size":[50,50],"difficulty":1,"materialID":"RaflatacMW"},"isAttachment":"Magnet4513","isPacking":""},0]'` → cost 11412, price 22965.5, time_hours 2.94, time_ready 61.13.
- Пакет `forms-batch-switch`: форма 60 в пакет не входит. Строку в файл не писать.
- GET копии: `numN`, `numW`, `numH`, `dpdMaterial:index`, `dpdDifficulty:index`, `dpdMetallBlank:index`, `chkPocket:index`, `chkPacking:index`, `dpdAttachment:index`, `rdoModeProduction:value`.
- Дефолт копии: 100 шт, 50×50, PET07, сложность 1, Magnet4513, упаковка включена, режим 0. Цена API 19017, на странице 19100. `time_hours` порта 3.14 при раннере 3.13.
- Копия: форма `<copy>` 124, товар `<product>` 2586929, `post_status` draft, код шага 8 — 404.
