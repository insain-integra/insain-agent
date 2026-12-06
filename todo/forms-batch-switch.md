# forms-batch-switch

Статус: закрытие
Сложность: средняя
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Opus 5.5
Почему: пакетный swap `ezfc_form_id` 14 боевых товаров на проверенные копии API (`scripts/ezfc_swap.py` + `scripts/ezfc_swap_apply.php`) с автобэкапом, проверкой дрейфа и откатом за 1 команду; старые формы остаются нетронутыми на черновиках для сравнения и резервного отката.
Чат: человек открывает новый чат с моделью из поля Implementer.

## Цель

14 боевых товаров пакета 1 переключены с форм старого JS на уже принятые формы-копии API через swap `ezfc_form_id` (`publish` товар получает форму-копию API, черновик товара получает старую форму JS для сравнения и оперативного отката). Прямая правка и перестройка структуры 14 боевых форм в админке ezFC не выполняется.

## Состав пакета (пакет 1, 14 форм)

Все 14 копий уже приняты, содержат `calcApi(`, прописанные `GET` и настроенный блок результата (`sbtPriceTotalDiscount`/`sbtPriceDiscount` с `calculate_when_hidden = 1`).

| Старая форма (JS) | Новая форма (API) | Slug API | Страница | Черновик для swap |
| --- | --- | --- | --- | --- |
| 69 CalcPlaque | 86 | `plaque` | `/catalog/kalkulyator-nagradnyh-plaketok/` | 2586879 |
| 26 CalcUVPrint | 87 | `uv_print` | `/catalog/uf-pechat-na-suveniry/` | 2586881 |
| 41 CalcMug | 88 | `mug` | `/catalog/kalkulyator-sublimaczionnoj-pechati-na-kruzhki/` | 2586882 |
| 85 CalcEmbossing | 89 | `embossing` | `/catalog/kalkulyator-tisneniya/` | 2586883 |
| 78 CalcAcrilycPrizes | 91 | `acrylic_prizes` | `/catalog/kalkulyator-akrilovyh-prizov/` | 2586884 |
| 46 CalcPresswall | 92 | `presswall` | `/catalog/kalkulyator-pressvolov/` | 2586885 |
| 49 CalcRollup | 93 | `rollup` | `/catalog/kalkulyator-rollapov/` | 2586886 |
| 73 CalcPennantPaper | 94 | `pennant` | `/catalog/kalkulyator-vympelov-bumazhnyh/` | 2586887 |
| 55 CalcFlagPaper | 95 | `flag` | `/catalog/kalkulyator-flazhkov-bumazhnyh/` | 2586888 |
| 6 CalcPrint | 96 | `print_sheet` | `/catalog/listovki-pod-zakaz/` | 2586890 |
| 22 CalcSticker | 97 | `sticker` | `/catalog/plotternaya-rezka/` | 2586891 |
| 28 CalcLaser | 98 | `laser` | `/catalog/lazernaya-gravirovka-i-rezka/` | 2586892 |
| 23 CalcPrintWide | 99 | `print_roll` | `/catalog/shirokoformatnaya-pechat-na-zakaz/` | 2586893 |
| 82 CalcPrintPromo | 100 | `print_offset` | `/catalog/listovki-po-akczii/` | 2586895 |

## Контекст и ссылки

- Скрипт swap и проверки: `scripts/ezfc_swap.py`, `scripts/ezfc_swap_apply.php`, тесты `calc_service/tests/test_ezfc_swap.py`.
- Правила прода — `.cursor/rules/insain-site-autonomous.mdc`; каналы доступа к WP — `docs/site/access-tools.md`.
- Реестр форм — `docs/site/forms.md`.
- Проверка БД от 06.12.2026: на всех 14 копиях `api = 1`, `sbtPriceTotalDiscount`/`sbtPriceDiscount` `calculate_when_hidden = 1`, `GET > 0`; шорткодов `[ezfc ...]` на боевых страницах нет; хардкода ID форм в теме и `mu-plugins` нет; у копии 99 (`CalcPrintWide`) отсутствует `htmMaterial`, как и на боевой 23 (не регрессия).
- Остальное не открывать.

## Scope

Повторный прогон полных матриц опций на копиях в браузере и ручная переделка 14 боевых форм в админке ezFC **убраны** по решению человека 06.12.2026.

1. **Автоматический check и дрейф (без записи):** запустить `python scripts/ezfc_swap.py check --batch 1`. Скрипт за 1 SSH-вызов проверяет пары, готовность всех 14 копий, отсутствие опубликованных копий, дрейф списков `options` и расхождения `forms_options` между каждой боевой формой и копией. При обнаружении дрейфа опций — разобрать diff и вынести решение человеку через `AskQuestion` до `apply`.
2. **Swap пакета 1 (`apply`):** при зелёном `check` (подтверждение человека на пакет 1 дано 06.12.2026) запустить `python scripts/ezfc_swap.py apply --batch 1`. Скрипт сохраняет JSON-бэкап в `/tmp/ezfc-swap-batch-1-<UTC>.json`, меняет `ezfc_form_id` у 14 боевых товаров (`live → copy`) и у 14 черновиков (`copy → live`) через `update_post_meta`, сбрасывает `wp cache flush` и `wp litespeed-purge all`.
3. **Быстрый HTTP-smoke всех 14 страниц:** `python scripts/ezfc_swap.py smoke --batch 1` — проверяет `HTTP 200`, наличие `ezfc-form-<copy>` и `calcApi('<slug>'` на каждой из 14 боевых страниц.
4. **Точечный браузерный smoke (3 страницы, без полного обхода 14 форм):** через Browser MCP открыть 3 контрольные боевые страницы — `69→86` (`plaque`), `78→91` (`acrylic_prizes`, вложенная форма 77) и `46→92` (`presswall`) — убедиться, что `POST /api/v1/calc/<slug>` → `200`, ошибок консоли нет, цена отображается. При любом расхождении — немедленный откат `python scripts/ezfc_swap.py restore --backup <файл> --apply`.
5. **Обновление документации в git:**
   - `docs/site/forms.md`: обновить строки 14 форм пакета 1 на активные ID (`86..100`) со статусом «API через `insaincalc.calcApi`» и пометкой `(резерв JS: форма <old>, черновик <draft>)`, пересчитать раздел «Итог».
   - `wp-plugin/AGENTS.md`: одна строка про `forms/<slug>.js`.

## Файлы

- `scripts/ezfc_swap.py`, `scripts/ezfc_swap_apply.php`, `calc_service/tests/test_ezfc_swap.py`
- `docs/site/forms.md`, `wp-plugin/AGENTS.md`
- `todo/forms-batch-switch.md`
- WordPress: только `postmeta` (`ezfc_form_id`) 14 боевых товаров и 14 черновиков пакета 1 через `update_post_meta`

## Не-scope

- Переключение оставшихся 30 форм (после приёмки пакета 1 — следующим пакетом тем же скриптом `scripts/ezfc_swap.py`).
- Синхронизация ID в `wp-plugin/forms/<slug>.js` под новые боевые формы и включение `read_file = 1` — отдельная короткая задача одним автоскриптом после переключения форм.
- Снимки `site/forms/<id>.json`, переименование форм в `wp_insain_ezfc_forms`, удаление старых форм или черновиков.
- Правка цен, `calc_service/data/`, калькуляторов, плагина `insain-calc-bridge`.

## Критерии приёмки

- [x] Синтаксис PHP-скрипта на VDS чистый (`php8.2 -l /tmp/ezfc_swap_apply.php` → `No syntax errors detected`).
- [x] `python scripts/ezfc_swap.py check --batch 1` — код выхода `0` (`CHECK OK`), вывод таблицы и статус дрейфа записаны в «Результат».
- [x] `python scripts/ezfc_swap.py apply --batch 1` — код выхода `0` (`APPLY OK`), путь бэкапа `/tmp/ezfc-swap-batch-1-….json` записан в «Результат».
- [x] `python scripts/ezfc_swap.py smoke --batch 1` — `14/14 OK` (все 14 боевых URL возвращают `200`, содержат `ezfc-form-<copy>` и `calcApi('<slug>'`).
- [x] Точечный браузерный smoke 3 контрольных боевых страниц (`plaque`, `acrylic_prizes`, `presswall`): `POST /api/v1/calc/<slug>` → `200`, ошибок `insaincalc`/`ezfc` в консоли нет, цены в «Результат».
- [x] Черновики с резервными старыми формами недоступны гостям (HTTP `404` для пары контрольных черновиков, например `2586879` и `2586884`).
- [x] `docs/site/forms.md` обновлён и пересчитан по факту (15 форм на API, 30 на старом JS на опубликованных страницах); в `wp-plugin/AGENTS.md` есть строка про `forms/<slug>.js`.

## Проверки

- [x] `python scripts/dev.py check` — код выхода 0
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: переключение `ezfc_form_id` сразу меняет калькулятор на 14 боевых страницах. Старые формы не изменяются и переезжают на черновики.
- Откат: одна команда `python scripts/ezfc_swap.py restore --backup /tmp/ezfc-swap-batch-1-<UTC>.json --apply` (с автоматическим `wp cache flush` и `wp litespeed-purge all`) за секунды возвращает все 14 товаров на старые формы JS.
- Дрейф: если после создания копии в боевой форме менялись списки материалов/опций, `check` остановит `apply` до решения человека.
- JS в БД vs git: до отдельной задачи по переводу на `read_file = 1` переключённые копии исполняют свой проверенный JS из БД (не из `wp-plugin/forms/<slug>.js`).

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату [docs/agents/workflow.md](../docs/agents/workflow.md).

- 06.12.2026 — человек — старт пакета 1 (14 форм). Старый JS в элементах боевых форм не удалять: откат и сравнение. Состав пакета не расширять. — дальше Site ops
- 06.12.2026 — человек — прервал старую схему (слишком долгая), утвердил схему swap `ezfc_form_id` + упрощённый smoke; скрипт `scripts/ezfc_swap.py` / `scripts/ezfc_swap_apply.php` и тесты подготовлены в `task/forms-batch-switch`. — дальше Site ops
- 06.12.2026 — Site ops — выполнен swap пакета 1 (`apply --batch 1`, 28 записей, бэкап `/tmp/ezfc-swap-batch-1-20261206-074044.json`), `smoke --batch 1` 14/14 OK, браузерный smoke 3 контрольных страниц (`plaque` 6620, `acrylic_prizes` 9000, `presswall` 7100 — все `POST → 200`), обновлены `docs/site/forms.md` и `wp-plugin/AGENTS.md`. — дальше человек
- 06.12.2026 — человек — принято — закрытие

## Найдено вне scope

- Отдельная задача после переключения форм: автоскрипт для переписывания ID в `wp-plugin/forms/<slug>.js` под новые боевые формы (86..131) и включения `read_file = 1`.
- Форма 86 (`plaque`): дефолтный пункт `dpdMaterial` — «не задан материал», при открытии без GET-параметров API возвращает 400 «material_id обязателен» (как и задумано без выбранного материала); при выборе материала расчёт 200 (6620 ₽).

## Результат

- Ветка, PR или коммит: `task/forms-batch-switch`
- Было / стало: на API в бою была 1 форма (`79 puzzle`), 14 форм пакета 1 считали старым JS. Стало: все 14 боевых товаров пакета 1 переключены через swap `ezfc_form_id` на принятые формы API (`86–89`, `91–100`), на API в бою 15 форм; нетронутые старые формы (`69, 26, 41, 85, 78, 46, 49, 73, 55, 6, 22, 28, 23, 82`) переехали на скрытые черновики (`2586879..2586895`) для сравнения и мгновенного отката.
- Сделано:
  - Написан и протестирован инструмент пакетного swap: `scripts/ezfc_swap.py`, `scripts/ezfc_swap_apply.php`, `calc_service/tests/test_ezfc_swap.py`.
  - Выполнен `python scripts/ezfc_swap.py check --batch 1` (`CHECK OK`, дрейф `0` пар; `fopts_diff = 1` на `sticker`/`laser` — только пробел в `css_custom_styling`).
  - Выполнен `python scripts/ezfc_swap.py apply --batch 1` — обновлено 28 записей `ezfc_form_id` (14 `publish` + 14 `draft`), сброшен кэш (`wp_cache_flush`). Бэкап: `/tmp/ezfc-swap-batch-1-20261206-074044.json`.
  - Обновлены `docs/site/forms.md` (15 форм на API, 30 на старом JS на опубликованных страницах, 15 привязанных slug), `wp-plugin/AGENTS.md` и `docs/dashboard.md`.
- Чем проверено:
  - `ssh insain-prod "php8.2 -l /tmp/ezfc_swap_apply.php"` → `No syntax errors detected`.
  - `python scripts/ezfc_swap.py smoke --batch 1` → `14/14 OK` (все 14 боевых URL `200`, содержат `ezfc-form-<copy>` и `calcApi('<slug>'`).
  - Черновики без cookies: `2586879:404`, `2586884:404`.
  - Браузерный smoke 3 боевых страниц:
    - `plaque` (форма 86, `?numN=2&dpdFormat=0&dpdMaterial=1&dpdApplication=1&rdoModeProduction=1`): `POST /api/v1/calc/plaque → 200`, `price: 6620`, `discount: 3753`, `weight: 1.37`, `Срок 4 дня`.
    - `acrylic_prizes` (форма 91, со вложенной формой 77): `POST /api/v1/calc/acrylic_prizes → 200`, `price: 9000`, `discount: 7280`, `weight: 0.29`, `Срок 4 дня`.
    - `presswall` (форма 92): `POST /api/v1/calc/presswall → 200`, `price: 7100`, `discount: 5551`, `weight: 7.38`, `Срок 2 дня`.
  - `python scripts/dev.py check` — зелёный.
- Не сделано и почему: оставшиеся 30 форм и перевод копий на `read_file = 1` — вне scope пакета 1.
- Требуется решение: приёмка и закрытие `forms-batch-switch` (`finish-task`), затем запуск следующего пакета (оставшиеся 30 форм).
- Как откатить: `python scripts/ezfc_swap.py restore --backup /tmp/ezfc-swap-batch-1-20261206-074044.json --apply` (мгновенный возврат всех 28 записей `ezfc_form_id` + сброс кэша).
