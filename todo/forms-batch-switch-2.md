# forms-batch-switch-2

Статус: черновик
Сложность: средняя
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Opus 5.5
Почему: пакетный swap `ezfc_form_id` 10 боевых товаров пакета 2 (хвост slug + пачка 4) на принятые копии API (`scripts/ezfc_swap.py` + `scripts/ezfc_swap_apply.php`) с автобэкапом, проверкой дрейфа и откатом за 1 команду; старые формы остаются нетронутыми на черновиках для сравнения и резервного отката.

## Цель

10 боевых товаров пакета 2 переключены с форм старого JS на уже принятые формы-копии API через swap `ezfc_form_id` (`publish` товар получает форму-копию API, черновик товара получает старую форму JS для сравнения и оперативного отката). Прямая правка и перестройка структуры 10 боевых форм в админке ezFC не выполняется.

## Состав пакета (пакет 2, 10 форм: хвост slug + пачка 4)

Все 10 копий приняты и сверены в БД прода 17.12.2026 (`calcApi('<slug>'`, черновики в статусе `draft`, опубликованные товары — `publish`).

| Старая форма (JS) | Новая форма (API) | Slug API | Страница | Черновик для swap |
| --- | --- | --- | --- | --- |
| 19 CalcCards | 107 | `print_sheet` | `/catalog/vizitki/` | 2586903 |
| 83 CalcCardPromo | 109 | `print_offset` | `/catalog/vizitki-po-akczii/` | 2586905 |
| 29 CalcStickerPack | 108 | `sticker` | `/catalog/stikerpak/` | 2586904 |
| 30 CalcPolySticker | 106 | `poly_sticker` | `/catalog/naklejki-s-polimernoj-zalivkoj/` | 2586902 |
| 70 CalcPolyStickerPack | 112 | `poly_sticker_pack` | `/catalog/stikerpaki-s-polimernoj-zalivkoj/` | 2586908 |
| 45 CalcNotebook | 102 | `notebook` | `/catalog/kalkulyator-bloknotov/` | 2586897 |
| 35 CalcMilling | 111 | `milling` | `/catalog/frezerovka-listovyh-materialov/` | 2586907 |
| 38 CalcPadPrint | 110 | `pad_print` | `/catalog/tampopechat/` | 2586906 |
| 40 CalcHeatPress | 105 | `heat_press` | `/catalog/kalkulyator-naneseniya-na-odezhdu/` | 2586901 |
| 80 CalcCanvas | 103 | `canvas` | `/catalog/canvas/` | 2586898 |

## Контекст и ссылки

- Скрипт swap и проверки: `scripts/ezfc_swap.py`, `scripts/ezfc_swap_apply.php`, тесты `calc_service/tests/test_ezfc_swap.py`.
- Правила прода — `.cursor/rules/insain-site-autonomous.mdc`; каналы доступа к WP — `docs/site/access-tools.md`.
- Реестр форм — `docs/site/forms.md`; эпик — `todo/EPIC-forms-to-api.md`.
- Остальное не открывать.

## Scope

- В git (Implementer):
  1. Добавить `BATCH_2_PAIRS` (10 пар из таблицы выше) и ключ `"2": {"batch": "batch-2", "pairs": BATCH_2_PAIRS}` в `BATCHES` в `scripts/ezfc_swap.py`.
  2. Добавить unit-тест `test_batch_2_manifest_valid_and_has_10_forms` в `calc_service/tests/test_ezfc_swap.py` (10 пар, уникальность и непересечение `live_form`/`copy_form` как внутри пакета 2, так и с пакетом 1, валидные URL и `draft_product > 0`).
  3. Прогнать `python scripts/dev.py check`.
- На проде (Site ops, под `lock prod`):
  1. **Автоматический check и дрейф (без записи):** запустить `python scripts/ezfc_swap.py check --batch 2`. Если обнаружен дрейф опций (`drift > 0`) или ошибки проверки — остановиться с блокером `заблокировано: человек` и отчётом diff до `apply`.
  2. **Swap пакета 2 (`apply`):** при зелёном `check` и `drift == 0` (подтверждение человека получено 17.12.2026) запустить `python scripts/ezfc_swap.py apply --batch 2`. Скрипт сохранит JSON-бэкап в `/tmp/ezfc-swap-batch-2-<UTC>.json`, переключит `ezfc_form_id` у 10 боевых товаров (`live → copy`) и 10 черновиков (`copy → live`), сбросит кэш.
  3. **Быстрый HTTP-smoke всех 10 страниц:** `python scripts/ezfc_swap.py smoke --batch 2` — проверить `HTTP 200`, `ezfc-form-<copy>` и `calcApi('<slug>'` на каждой из 10 страниц (`10/10 OK`).
  4. **Проверка черновиков гостем:** убедиться, что 2–3 контрольных черновика со старыми формами (например `2586903`, `2586904`, `2586897`) без cookies возвращают `HTTP 404`.
  5. **Точечный браузерный smoke (3 контрольные страницы):** через Browser MCP открыть 3 боевые страницы — например `19→107` (`print_sheet`, `/catalog/vizitki/`), `29→108` (`sticker`, `/catalog/stikerpak/`), `45→102` (`notebook`, `/catalog/kalkulyator-bloknotov/`) — убедиться, что `POST /api/v1/calc/<slug>` → `200`, ошибок `insaincalc`/`ezfc` в консоли нет, цена отображается. При любой проблеме — немедленный откат `python scripts/ezfc_swap.py restore --backup <файл> --apply`.
  6. **Дописка для общих файлов:** подготовить в разделе «Результат» задачи точную сводку для обновления `docs/site/forms.md` и `todo/EPIC-forms-to-api.md` (вносится в `main` при слиянии / закрытии).

## Файлы

- `scripts/ezfc_swap.py`, `calc_service/tests/test_ezfc_swap.py`
- `todo/forms-batch-switch-2.md`
- WordPress: только `postmeta` (`ezfc_form_id`) 10 боевых товаров и 10 черновиков пакета 2 через `update_post_meta`

## Не-scope

- Оставшиеся 20 форм (пачки 5, 6, 7 — следующие пакеты после приёмки пакета 2).
- Перевод переключённых копий на `read_file = 1` и синхронизация ID в `wp-plugin/forms/<slug>.js` — отдельная задача.
- Снимки `site/forms/<id>.json`, переименование форм в `wp_insain_ezfc_forms`, удаление старых форм или черновиков.
- Правка цен, `calc_service/data/`, калькуляторов, плагина `insain-calc-bridge`.

## Критерии приёмки

- [ ] `python -m pytest -q calc_service/tests/test_ezfc_swap.py` — зелёный, включая проверку пакета 2 (10 форм, нет пересечений с пакетом 1).
- [ ] `python scripts/ezfc_swap.py check --batch 2` — код выхода `0` (`CHECK OK`, `drift = 0`), вывод таблицы записан в «Результат».
- [ ] `python scripts/ezfc_swap.py apply --batch 2` — код выхода `0` (`APPLY OK`, 20 записей `ezfc_form_id`), путь бэкапа `/tmp/ezfc-swap-batch-2-….json` записан в «Результат».
- [ ] `python scripts/ezfc_swap.py smoke --batch 2` — `10/10 OK` (все 10 боевых URL возвращают `200`, содержат `ezfc-form-<copy>` и `calcApi('<slug>'`).
- [ ] Черновики со старыми формами недоступны гостям (`HTTP 404` для 2–3 контрольных черновиков без cookies).
- [ ] Браузерный smoke 3 контрольных боевых страниц (`print_sheet`, `sticker`, `notebook`): `POST /api/v1/calc/<slug>` → `200`, ошибок `insaincalc`/`ezfc` в консоли нет, цены записаны в «Результат».
- [ ] `python scripts/dev.py check` — код выхода `0`.

## Проверки

- [ ] `python scripts/dev.py check` — код выхода 0
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: переключение `ezfc_form_id` сразу меняет калькулятор на 10 боевых страницах. Старые формы не изменяются и переезжают на черновики.
- Откат: одна команда `python scripts/ezfc_swap.py restore --backup /tmp/ezfc-swap-batch-2-<UTC>.json --apply` (с автоматическим `wp cache flush`) за секунды возвращает все 10 товаров на старые формы JS.
- Дрейф: если после создания копии в боевой форме менялись списки материалов/опций, `check` остановит `apply` до решения человека.
- JS в БД vs git: до отдельной задачи по переводу на `read_file = 1` переключённые копии исполняют свой проверенный JS из БД.

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату [docs/agents/workflow.md](../docs/agents/workflow.md).

- 17.12.2026 — человек — утверждён состав пакета 2 (10 форм: 19, 83, 29, 30, 70, 45, 35, 38, 40, 80) и режим `check → apply → smoke` при `drift == 0` — дальше Implementer

## Найдено вне scope

- (заполняется по ходу работы)

## Результат

- Ветка, PR или коммит:
- Период: 2026-12-17 — 2026-12-17
- Часы человека:
- Работа агентов:
- Было / стало:
- Сделано:
- Чем проверено:
- Не сделано и почему:
- Требуется решение:
- Как откатить:
