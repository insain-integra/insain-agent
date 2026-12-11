# acrylic-medals-top-layer

Статус: черновик
Сложность: средняя
Implementer: Gemini 4 Hydrogen High
Reviewer: Grok 4.7
Site ops: Grok 4.7
Почему: два контура (расчётное ядро `acrylic_medals` + пересборка боевой формы на товаре 2586937), все прод-шаги идут по готовым skills.

## Цель

У калькулятора и формы **«Акриловые медали»** (`acrylic_medals`, товар 2586937):
1. Нанесение на **основе** (`decor` / `dpdDecor`) и на **накладке** (`top_decor` / `dpdTopDecor`) выбирается и считается независимо — включение накладки (`two_layers=True`) **всегда добавляет** к цене и не снимает нанесение с основы (устранён баг, из-за которого при `uv_both`/`grave` на тиражах 50–100 шт. двухслойная медаль выходила дешевле однослойной).
2. В выбор материала накладки добавлены два ходовых двухслойных пластика из `hardsheet.json` (`ZENOMARKLASER` 1.5 мм и `ROWMARKLASERMAX` 1.6 мм) с аккуратными короткими `title`.
3. Форма пересобрана из спеки, привязана к товару `2586937`, проверена в браузере, снят актуальный снимок `site/forms/<new_id>.json`.

## Контекст и ссылки

- `calc_service/calculators/acrylic_medals.py` — текущий расчёт `two_layers` (строки 435–461 переносят `decor` с основы на накладку вместо раздельного нанесения).
- `calc_service/common/acrylic_layers.py` — общий модуль слоёв (`calc_acrylic_layers` поддерживает отдельные `options` на каждом слое; сам модуль не менять).
- `calc_service/data/materials/hardsheet.json` (секция `DoublePlastic`, строки 488–531) — `ZENOMARKLASER` (1.5 мм, 3200 ₽) и `ROWMARKLASERMAX` (1.6 мм, 7600 ₽), обрезанные `title`.
- `calc_service/tests/test_calculators/test_acrylic_medals.py` — текущие эталоны и Node-тесты `wp-plugin/forms/acrylic_medals.js`.
- `wp-plugin/forms/acrylic_medals.js` и `site/forms/specs/acrylic_medals.json` — JS и спека конструктора (форма 133 на товаре 2586937, манифест отката 133: `/tmp/ezfc-build-133-20261209-181001.json`).
- `.cursor/skills/create-calc-with-form/form.md`, `deploy-api`, `deploy-wp-plugin`, `.cursor/skills/ezfc-form-to-api/live.md` (шаги 21–23: снимок формы и пересчёт `docs/site/forms.md`).
- Остальное не открывать.

## Решения владельца (12.12.2026)

- **Основа (`dpdDecor` / `decor`):** `none` («Без нанесения»), `uv_front` («УФ-печать с лица», по умолчанию), `uv_back` («УФ-печать с оборота»), `uv_both` («УФ-печать с двух сторон»), `grave` («Лазерная гравировка»). Применяется к основе независимо от `two_layers`.
- **Накладка (`dpdTopDecor` / `top_decor`, показывается при `ckbTwoLayers`):** `none` («Без нанесения»), `uv_front` («УФ-печать с лица», по умолчанию), `grave` («Лазерная гравировка»). При `two_layers=True` основа считается со своим `decor` (если ≠ `none`), а накладка — с резкой `isCutLaser`, своим `top_decor` (если ≠ `none`) и УФ-склейкой (`isTop: True`).
- **Материалы накладки (`dpdMaterialTop` / `top_material_id`):** 4 акрила (`AcrylTrans3`, `AcrylTrans5`, `AcrylWhite3` по умолчанию, `AcrylColor3`) + `ZENOMARKLASER` и `ROWMARKLASERMAX`. В `hardsheet.json` исправить только обрезанные `title` этих двух позиций (`"Двухслойный пластик ZENOMARK 1.5мм"`, `"Двухслойный пластик ROWMARK 1.6мм"`), не трогая `description`, `cost` и размеры.
- **Материалы основы (`dpdMaterial` / `material_id`):** без изменений (`AcrylTrans3`, `AcrylTrans5`, `AcrylWhite3`, `AcrylColor3`).
- **Дефолт формы и обратная совместимость:** дефолт формы остаётся 1 слой (`two_layers=False`, `decor="uv_front"`, `AcrylTrans3`, круг 70 мм, `RibbonV2WBLR`, `mode=1`) — эталон 10 шт (`2879 ₽`) не меняется.

## Scope

- **В git (Implementer):**
  1. `calc_service/data/materials/hardsheet.json` — обновить только `title` у `ZENOMARKLASER` и `ROWMARKLASERMAX` (короткие читаемые названия для dropdown, без изменения цен/описаний).
  2. `calc_service/calculators/acrylic_medals.py`:
     - добавить `ALLOWED_TOP_MATERIALS = ALLOWED_MATERIALS + ("ZENOMARKLASER", "ROWMARKLASERMAX")`;
     - расширить `ALLOWED_DECORS` вариантом `"none"` («Без нанесения»); добавить `ALLOWED_TOP_DECORS = ("none", "uv_front", "grave")` и параметр `top_decor` (по умолчанию `"uv_front"`) в `get_param_schema`, `get_options`, `get_tool_schema` и `calculate()`;
     - перевести `calculate()` при `two_layers=True` на раздельное нанесение: у `base_layer` добавлять `_decor_opts(decor, width_mm, height_mm)` (если `decor != "none"`), у `top_layer` — `_decor_opts(top_decor, top_width_mm, top_height_mm)` (если `top_decor != "none"`), `isTop: True` (склейка `calc_uv_gluing`);
     - валидация с русскими сообщениями: неизвестный `top_decor`, недопустимый `top_material_id` (не из `ALLOWED_TOP_MATERIALS`).
  3. `calc_service/tests/test_calculators/test_acrylic_medals.py`:
     - сохранить эталоны 1 слоя без изменений;
     - добавить проверки: для тиражей 10, 50, 100 и всех `decor` (`none`, `uv_front`, `uv_both`, `grave`) и `top_decor` (`none`, `uv_front`, `grave`) строго выполняется `price(two_layers=True) > price(two_layers=False)` и `cost(two_layers=True) > cost(two_layers=False)`;
     - проверки комбинации «основа акрил с УФ + накладка `ZENOMARKLASER`/`ROWMARKLASERMAX` с гравировкой» (в `materials` присутствуют оба материала и лента, внутренние `code` не утекают в UI-названия);
     - негативные тесты на неизвестный `top_decor` и на `ZENOMARKLASER` в качестве `material_id` основы;
     - обновить Node-тест веток `wp-plugin/forms/acrylic_medals.js` (передача `top_decor` и `dpdTopDecor` в `syncUrl` при `two_layers=True` и пропуск при `two_layers=False`).
  4. `site/forms/specs/acrylic_medals.json`:
     - в `dpdDecor` добавить опцию `{"value": "none", "text": "Без нанесения"}` (подпись поля уточнить до «Нанесение на основе», `preselect` на `uv_front`);
     - в `dpdMaterialTop` расширить `include` на `ZENOMARKLASER`, `ROWMARKLASERMAX`;
     - добавить поле `dpdTopDecor` (`dropdown`, «Нанесение на накладке», опции `none` / `uv_front` (default) / `grave`, `get: true`, `get_check: "index"`) и добавить показ `dpdTopDecor` в `conditional` элемента `ckbTwoLayers` (`"operator": "selected", "value": "1"`).
  5. `wp-plugin/forms/acrylic_medals.js` — читать `dpdTopDecor` (`topDecor`, `topDecorIdx` через `optionIndex`), передавать `params.top_decor` и `dpdTopDecor` в `syncUrl` только при `twoLayers === true`.
- **На проде (Site ops, после слияния в `main` и зелёного CI):**
  1. Деплой API (`deploy-api`) и плагина (`deploy-wp-plugin`).
  2. Проверка боевого `POST https://insain.ru/api/v1/calc/acrylic_medals`: дефолт 10 шт = `2879 ₽`; при `two_layers=True` + `top_decor="grave"` + `ROWMARKLASERMAX` — HTTP 200, цена строго выше 1-слойной; проверка `acrylic_prizes` (форма 91) без сдвига.
  3. Пересборка формы по обновлённой спеке (`ezfc_build_form.py` → `ezfc_build_apply.php` dry-run → apply новой формы → перепривязать `ezfc_form_id` на товаре `2586937` → удалить старую форму 133 через `restore /tmp/ezfc-build-133-20261209-181001.json` → `wp cache flush`).
  4. Проверка на странице товара `2586937` в браузере (Chrome): при включении «Два слоя» показываются `dpdMaterialTop` (с `ZENOMARK` и `ROWMARK`), `dpdTopDecor`, `numTopWidth`, `numTopHeight`; цена растёт на каждом варианте нанесения; GET-ссылка восстанавливает `dpdTopDecor` и `dpdMaterialTop`; в консоли нет ошибок `insaincalc`/`ezfc`.
  5. Снять снимок новой формы в `site/forms/<new_id>.json` (шаги 21–22 `ezfc-form-to-api/live.md`), дописать актуальный `<new_id>` в «Результат» для `docs/site/forms.md` и передать владельцу на приёмку через `AskQuestion`.

## Файлы

- `calc_service/calculators/acrylic_medals.py`
- `calc_service/data/materials/hardsheet.json`
- `calc_service/tests/test_calculators/test_acrylic_medals.py`
- `wp-plugin/forms/acrylic_medals.js`
- `site/forms/specs/acrylic_medals.json`

## Не-scope

- Изменение `calc_service/common/acrylic_layers.py`, `acrylic_prizes.py` (форма 91), `laser.py`, `uv_print.py`, `process_tools.py`.
- Добавление `SHENGWEI` и `ROWMARKLASERMAX3` в накладку; добавление двухслойного пластика в материал основы.
- Альтернативные способы склейки (двусторонний скотч вместо `calc_uv_gluing`).
- Смена кириллического slug, добавление категорий `product_cat`, SEO-меты и текстов карточки товара `2586937`.

## Критерии приёмки

- [ ] `python -m pytest calc_service/tests/test_calculators/test_acrylic_medals.py calc_service/tests/test_calculators/test_acrylic_prizes.py calc_service/tests/test_wp_plugin_forms.py calc_service/tests/test_badge.py -q` — `passed`, `failed` нет.
- [ ] Тест в `test_acrylic_medals.py` подтверждает `price(two_layers=True) > price(two_layers=False)` на тиражах `10`, `50`, `100` для `uv_front`, `uv_both`, `grave` и при `top_decor="none"` (а также расчёт накладки `ZENOMARKLASER` и `ROWMARKLASERMAX` с гравировкой).
- [ ] `python scripts/ezfc_build_form.py site/forms/specs/acrylic_medals.json --out $env:TEMP\acrylic-medals-pkg.json` — код 0, в пакете есть `dpdTopDecor` в `conditional` у `ckbTwoLayers` (`operator: selected`, `value: 1`) и 6 материалов в `dpdMaterialTop` (4 акрила + `ZENOMARKLASER` + `ROWMARKLASERMAX`).
- [ ] Боевой API после деплоя: `POST https://insain.ru/api/v1/calc/acrylic_medals` на дефолте формы = `2879 ₽`; на `qty=50, decor="uv_both", two_layers=True, top_material_id="ZENOMARKLASER", top_decor="grave"` — HTTP 200, цена строго выше 1-слойной (`13059 ₽`).
- [ ] На странице товара `2586937` (`curl.exe` гостем = `200`, в браузере): включение `ckbTwoLayers` показывает `dpdMaterialTop` (с `ZENOMARK` и `ROWMARK`), `dpdTopDecor`, `numTopWidth`, `numTopHeight` и **повышает** цену; GET-ссылка восстанавливает выбранные `dpdMaterialTop` и `dpdTopDecor`; старая форма 133 удалена из БД, снят `site/forms/<new_id>.json`.
- [ ] Владелец принял обновлённую форму через `AskQuestion`.

## Проверки

- [ ] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: товар `2586937` уже опубликован (`publish`), поэтому при пересборке формы сначала делаем `apply` новой формы и `wp post meta update 2586937 ezfc_form_id <new_id>`, и только затем `restore` старой 133 — без окна с битой формой.
- Цены: `cost` и `description` в `hardsheet.json` не меняются (правим только `title` двух позиций `DoublePlastic`); цены 1-слойной медали и боевого `acrylic_prizes` не сдвигаются.
- Формы: при откате новой формы (`restore /tmp/ezfc-build-<new_id>-….json`) старую 133 уже удалили — для отката формы пересобрать пакет из коммита `c6460a6` (или не удалять 133 до завершения браузерной проверки).

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату
[docs/agents/workflow.md](../docs/agents/workflow.md). Замечания ревью — ниже, в «Ревью N».

- 2026-12-12 — Analyst, Gemini 4 Neon — оформлена задача по замечаниям владельца: раздельное нанесение основы (`decor`) и накладки (`top_decor`), 2 двухслойных пластика (`ZENOMARKLASER`, `ROWMARKLASERMAX`) в накладке, пересборка формы товара 2586937 — дальше Implementer.

## Найдено вне scope

- У `SHENGWEI` и `ROWMARKLASERMAX3` в `hardsheet.json` тоже обрезанные `title` — поправить при добавлении в формы.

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
