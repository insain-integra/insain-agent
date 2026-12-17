# forms-batch-switch-2

Статус: закрытие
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

- [x] `python -m pytest -q calc_service/tests/test_ezfc_swap.py` — зелёный, включая проверку пакета 2 (10 форм, нет пересечений с пакетом 1).
- [x] `python scripts/ezfc_swap.py check --batch 2` — код выхода `0` (`CHECK OK`, `drift = 0`), вывод таблицы записан в «Результат».
- [x] `python scripts/ezfc_swap.py apply --batch 2` — код выхода `0` (`APPLY OK`, 20 записей `ezfc_form_id`), путь бэкапа `/tmp/ezfc-swap-batch-2-….json` записан в «Результат».
- [x] `python scripts/ezfc_swap.py smoke --batch 2` — `10/10 OK` (все 10 боевых URL возвращают `200`, содержат `ezfc-form-<copy>` и `calcApi('<slug>'`). Оговорка: из-за нестабильной сети клиент → VDS штатный `smoke` за один прогон дал 9/10…6/10 (все FAIL — `WinError 10060`, обрыв TCP, разные страницы в каждом прогоне); те же проверки через `curl --retry` — `10/10` в одном прогоне, см. «Результат».
- [x] Черновики со старыми формами недоступны гостям (`HTTP 404` для 2–3 контрольных черновиков без cookies).
- [x] Браузерный smoke 3 контрольных боевых страниц (`print_sheet`, `sticker`, `notebook`): `POST /api/v1/calc/<slug>` → `200`, ошибок `insaincalc`/`ezfc` в консоли нет, цены записаны в «Результат».
- [x] `python scripts/dev.py check` — код выхода `0`.

## Проверки

- [x] `python scripts/dev.py check` — код выхода 0
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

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
- 17.12.2026 — Implementer, Grok 4.7 — `BATCH_2_PAIRS` и тест пакета 2 в git, `check` зелёный, прод не трогал — дальше Reviewer
- 17.12.2026 — Reviewer, Auto — git-часть `принято`: 10 пар сверены с таблицей, тесты и `check --auto` зелёные — дальше Site ops
- 17.12.2026 — Site ops, Opus 5.5 — пакет 2 переключён на прод: `check` OK (drift 0), `apply` OK (20 записей, бэкап `/tmp/ezfc-swap-batch-2-20261216-195106.json`), smoke 10/10 (через `curl --retry`; штатный `smoke` 9/10 из-за сети клиента), черновики 404, браузер 3/3 OK — дальше человек
- 17.12.2026 — человек — принято — закрытие

## Ревью 1

**Вердикт:** `принято` (только git-часть Implementer; критерии прода открыты — зона Site ops).

**Diff:** `scripts/ezfc_swap.py`, `calc_service/tests/test_ezfc_swap.py`, `todo/forms-batch-switch-2.md`, `docs/dashboard.md`. Scope соблюдён, инварианты AGENTS.md не нарушены (цен/секретов нет).

**Сверка 10 пар с таблицей задачи**

| live_form | copy_form | slug | url | draft_product | OK |
| --- | --- | --- | --- | --- | --- |
| 19 | 107 | `print_sheet` | `/catalog/vizitki/` | 2586903 | ✓ |
| 83 | 109 | `print_offset` | `/catalog/vizitki-po-akczii/` | 2586905 | ✓ |
| 29 | 108 | `sticker` | `/catalog/stikerpak/` | 2586904 | ✓ |
| 30 | 106 | `poly_sticker` | `/catalog/naklejki-s-polimernoj-zalivkoj/` | 2586902 | ✓ |
| 70 | 112 | `poly_sticker_pack` | `/catalog/stikerpaki-s-polimernoj-zalivkoj/` | 2586908 | ✓ |
| 45 | 102 | `notebook` | `/catalog/kalkulyator-bloknotov/` | 2586897 | ✓ |
| 35 | 111 | `milling` | `/catalog/frezerovka-listovyh-materialov/` | 2586907 | ✓ |
| 38 | 110 | `pad_print` | `/catalog/tampopechat/` | 2586906 | ✓ |
| 40 | 105 | `heat_press` | `/catalog/kalkulyator-naneseniya-na-odezhdu/` | 2586901 | ✓ |
| 80 | 103 | `canvas` | `/catalog/canvas/` | 2586898 | ✓ |

**Git-критерии scope**

- [x] `BATCH_2_PAIRS` + ключ `"2": {"batch": "batch-2", ...}` в `BATCHES`.
- [x] 10 пар; уникальность `live_form`, `copy_form`, `draft_product` внутри пакета 2; `live_form` ∩ `copy_form` = ∅.
- [x] Непересечение id форм и черновиков с пакетом 1 (покрыто тестом).
- [x] Все URL с префиксом `/catalog/`; все `draft_product > 0`.
- [x] Повтор slug с пакетом 1 (`print_sheet`, `sticker`, `print_offset`) — другие live/copy/draft/URL; пересечения id с пакетом 1 нет.
- [x] `test_batch_2_manifest_valid_and_has_10_forms` — по смыслу scope.
- [x] `python -m pytest -q calc_service/tests/test_ezfc_swap.py` — Reviewer: **5 passed** (0.11s).
- [x] `python scripts/dev.py check --auto` — exit **0** (1155 passed, 2 skipped; 82 bot tests).

**Не в этом diff (не блокер):** `check`/`apply`/`smoke` на проде, браузер, дописка `docs/site/forms.md` и эпика — после слияния/закрытия; подтверждение человека на `apply` при `drift == 0` уже в журнале 17.12.2026.

**Замечания:** нет.

**Дальше:** Site ops (`Opus 5.5`), папка worktree `D:\Projects\insain-agent-forms-batch-switch-2`, ветка `task/forms-batch-switch-2`, под `lock prod`.

## Найдено вне scope

- `check`: `fopts_diff = 1` у `sticker` (29→108) и `pad_print` (38→110) — отличается одна настройка уровня формы (`ezfc_forms_options`), не опции элементов; скрипт это не считает дрейфом, браузерный smoke `sticker` в норме.
- 17.12.2026 сеть клиент → VDS нестабильна: обрывы TCP на 443 и 22 (в том числе главная и SSH-баннер), главная грузится 17–19 с; началось до `apply`.

## Результат

- Ветка, PR или коммит: `task/forms-batch-switch-2`
- Период: 2026-12-17 — 2026-12-17
- Часы человека: 0 ч факт (сессия агента)
- Работа агентов: 1 сессия Implementer, Grok 4.7; 1 сессия Reviewer, Auto; 1 сессия Site ops, Opus 5.5
- Было / стало: на API в бою было 15 из 45 форм эпика (`79 puzzle` + пакет 1), 10 форм пакета 2 считали старым JS. Стало: в `scripts/ezfc_swap.py` добавлен `--batch 2` с тестом, все 10 боевых товаров пакета 2 (хвост slug + пачка 4) переключены через swap `ezfc_form_id` на принятые копии API (`102, 103, 105–112`), на API в бою 25 из 45 форм эпика; нетронутые старые формы (`19, 83, 29, 30, 70, 45, 35, 38, 40, 80`) переехали на скрытые черновики (`2586897, 2586898, 2586901..2586908`) для сравнения и мгновенного отката.
- Сделано (git): `BATCH_2_PAIRS` и ключ `"2"` в `BATCHES` — 10 пар из таблицы задачи (19→107, 83→109, 29→108, 30→106, 70→112, 45→102, 35→111, 38→110, 40→105, 80→103). Тест `test_batch_2_manifest_valid_and_has_10_forms`: 10 пар, уникальные `live_form` / `copy_form` / `draft_product`, без пересечения этих id с пакетом 1, URL с `/catalog/`, `draft_product > 0`. Одинаковые slug с пакетом 1 (`print_sheet`, `sticker`, `print_offset`) — разные товары и формы, так в таблице.
- Чем проверено: `python -m pytest -q calc_service/tests/test_ezfc_swap.py` — `5 passed`. `python scripts/dev.py check` — код выхода 0 (прогон после этой правки).
- Не сделано и почему: шаги прода (`check`/`apply`/`smoke`/`restore`, браузер, дописка `docs/site/forms.md` и эпика) — зона Site ops, на прод не ходил. Общие файлы не правил.
- Требуется решение: нет. Reviewer 17.12.2026: git-часть `принято`; прод — Site ops.
- Как откатить: git-часть не закоммичена — снять незакоммиченные правки `scripts/ezfc_swap.py`, `calc_service/tests/test_ezfc_swap.py`, `todo/forms-batch-switch-2.md`, `docs/dashboard.md`. Прод не менялся.

### Site ops, Opus 5.5 — прод 17.12.2026 (под `lock prod` Orchestrator)

**1. `python scripts/ezfc_swap.py check --batch 2`** — код 0 (первая попытка упала `scp: Connection closed`, код 255 — сеть; повтор после восстановления SSH):

```
slug	live→copy	publish_posts	draft_post	api	disc_cwh	gets	drift	fopts_diff
print_sheet	19→107	5594	2586903	1	1	12	0	0
print_offset	83→109	5630	2586905	1	1	2	0	0
sticker	29→108	2195337	2586904	1	1	4	0	1
poly_sticker	30→106	2195343	2586902	1	1	7	0	0
poly_sticker_pack	70→112	2586765	2586908	1	1	7	0	0
notebook	45→102	2586681	2586897	1	1	15	0	0
milling	35→111	2195356	2586907	1	1	10	0	0
pad_print	38→110	2253730	2586906	1	1	8	0	1
heat_press	40→105	2586662	2586901	1	1	14	0	0
canvas	80→103	7804	2586898	1	1	6	0	0
CHECK OK: ошибок нет, дрейф=0 пар. Запись не выполнялась.
```

**2. `python scripts/ezfc_swap.py apply --batch 2`** — код 0: `APPLY OK: обновлено записей 20, wp_cache_flush выполнен.` Бэкап: **`/tmp/ezfc-swap-batch-2-20261216-195106.json`**. Боевые товары `5594, 5630, 2195337, 2195343, 2586765, 2586681, 2195356, 2253730, 2586662, 7804` получили копии `107, 109, 108, 106, 112, 102, 111, 110, 105, 103`; черновики `2586903, 2586905, 2586904, 2586902, 2586908, 2586897, 2586907, 2586906, 2586901, 2586898` — старые формы `19, 83, 29, 30, 70, 45, 35, 38, 40, 80`.

**3. HTTP-smoke 10 страниц.** Штатный `python scripts/ezfc_swap.py smoke --batch 2`, 5 прогонов: 9/10, 8/10, 6/10, 7/10, 9/10 — все FAIL только `urlopen error [WinError 10060]` (обрыв TCP), в каждом прогоне разные страницы; каждая из 10 страниц хотя бы в одном прогоне прошла с `200`, `ezfc-form-<copy>` и `calcApi('<slug>'`. Той же сетью главная (не из пакета) не подключалась в 2 из 4 попыток. Те же три проверки через `curl.exe --retry 5 --retry-all-errors` в одном прогоне:

```
OK   print_sheet (form 107): 200 form=True calcApi=True — /catalog/vizitki/
OK   print_offset (form 109): 200 form=True calcApi=True — /catalog/vizitki-po-akczii/
OK   sticker (form 108): 200 form=True calcApi=True — /catalog/stikerpak/
OK   poly_sticker (form 106): 200 form=True calcApi=True — /catalog/naklejki-s-polimernoj-zalivkoj/
OK   poly_sticker_pack (form 112): 200 form=True calcApi=True — /catalog/stikerpaki-s-polimernoj-zalivkoj/
OK   notebook (form 102): 200 form=True calcApi=True — /catalog/kalkulyator-bloknotov/
OK   milling (form 111): 200 form=True calcApi=True — /catalog/frezerovka-listovyh-materialov/
OK   pad_print (form 110): 200 form=True calcApi=True — /catalog/tampopechat/
OK   heat_press (form 105): 200 form=True calcApi=True — /catalog/kalkulyator-naneseniya-na-odezhdu/
OK   canvas (form 103): 200 form=True calcApi=True — /catalog/canvas/
Итого: 10/10
```

**4. Черновики гостем без cookies** (`curl.exe "https://insain.ru/?post_type=product&p=<id>"`): `2586903:404`, `2586904:404`, `2586897:404`.

**5. Браузер (Browser MCP), 3 контрольные страницы.** На каждой: обёртка `ezfc-form-<copy>`, `calcApi('<slug>'`, при загрузке 4 × `POST /api/v1/calc/<slug>` → 200; после смены тиража 2 × `POST` → 200, `console.error`/uncaught — пусто, цена и срок пересчитаны.

| Страница | Форма | Slug | Загрузка (дефолт) | После смены тиража |
| --- | --- | --- | --- | --- |
| `/catalog/vizitki/` | 107 | `print_sheet` | 100 шт: 1 100 руб., 11 руб./шт, 1 день, 0,14 кг | 200 шт: 1 260 руб., 6,30 руб./шт, 1 день, 0,27 кг |
| `/catalog/stikerpak/` | 108 | `sticker` | 10 шт: 1 500 руб., 150 руб./шт, 2 дня, 0,09 кг | 20 шт: 2 640 руб., 132 руб./шт, 2 дня, 0,17 кг |
| `/catalog/kalkulyator-bloknotov/` | 102 | `notebook` | 100 шт: 16 100 руб., 161 руб./шт, 3 дня, 15 кг | 50 шт: 8 550 руб., 171 руб./шт, 2 дня, 7,50 кг |

Ограничение: ошибки консоли ловились перехватчиком после загрузки страницы (ранний перехват `Page.addScriptToEvaluateOnNewDocument` запрещён политикой браузера); `insaincalc` инициализирован (`calcApi`, `showResult` на месте), расчёт при загрузке отработал.

**Дописка в `docs/site/forms.md`** (при закрытии в `main`) — заменить 10 строк:

| Страница | Было (колонки 2–4) | Стало (колонки 2–4) |
| --- | --- | --- |
| `/catalog/vizitki/` | `19 CalcCards \| — \| старый JS insaincalc.calcPrintSheet` | `107 CalcCards duplicate \| print_sheet \| API через insaincalc.calcApi (резерв JS: форма 19, черновик 2586903)` |
| `/catalog/vizitki-po-akczii/` | `83 CalcCardPromo \| — \| старый JS …calcPrintOffsetPromo` | `109 CalcCardPromo duplicate \| print_offset \| API … (резерв JS: форма 83, черновик 2586905)` |
| `/catalog/stikerpak/` | `29 CalcStickerPack \| — \| старый JS …calcSticker` | `108 CalcStickerPack duplicate \| sticker \| API … (резерв JS: форма 29, черновик 2586904)` |
| `/catalog/naklejki-s-polimernoj-zalivkoj/` | `30 CalcPolySticker \| — \| …` | `106 CalcPolySticker duplicate \| poly_sticker \| API … (резерв JS: форма 30, черновик 2586902)` |
| `/catalog/stikerpaki-s-polimernoj-zalivkoj/` | `70 CalcPolyStickerPack \| — \| …` | `112 CalcPolyStickerPack duplicate \| poly_sticker_pack \| API … (резерв JS: форма 70, черновик 2586908)` |
| `/catalog/kalkulyator-bloknotov/` | `45 CalcNotebook \| — \| …` | `102 CalcNotebook duplicate \| notebook \| API … (резерв JS: форма 45, черновик 2586897)` |
| `/catalog/frezerovka-listovyh-materialov/` | `35 CalcMilling \| — \| …` | `111 CalcMilling duplicate \| milling \| API … (резерв JS: форма 35, черновик 2586907)` |
| `/catalog/tampopechat/` | `38 CalcPadPrint \| — \| …` | `110 CalcPadPrint duplicate \| pad_print \| API … (резерв JS: форма 38, черновик 2586906)` |
| `/catalog/kalkulyator-naneseniya-na-odezhdu/` | `40 CalcHeatPress \| — \| …` | `105 CalcHeatPress duplicate \| heat_press \| API … (резерв JS: форма 40, черновик 2586901)` |
| `/catalog/canvas/` | `80 CalcCanvas \| — \| …` | `103 CalcCanvas duplicate \| canvas \| API … (резерв JS: форма 80, черновик 2586898)` |

Название копии `<Имя> duplicate` — по образцу пакета 1; точное имя в `wp_insain_ezfc_forms` не сверялось (переименование форм — не-scope).

**Дописка в `todo/EPIC-forms-to-api.md`:**

- Шапка и «Пачки»: на API в бою **25 из 45** (`79 puzzle` + пакет 1 + пакет 2: **107 print_sheet, 109 print_offset, 108 sticker, 106 poly_sticker, 112 poly_sticker_pack, 102 notebook, 111 milling, 110 pad_print, 105 heat_press, 103 canvas**; старые формы пакета 2 на черновиках `2586897, 2586898, 2586901..2586908`). Осталось переключить **20 форм** (пачки 5–7).
- Таблица «Пачки»: строки «Хвост slug» и «4 копии» — статус `закрыто 17.12.2026: переключены на API через swap ezfc_form_id (forms-batch-switch-2), резерв JS на черновиках`; формы `19→107, 83→109, 29→108, 30→106, 70→112, 45→102, 35→111, 38→110, 40→105, 80→103`.
- Строку «Очередь» `todo/forms-batch-switch-2.md` перенести в закрытые: `forms-batch-switch-2` (закрыто 2026-12-17, `docs/history/log.md`) — пакет 2 (10 форм).

**Откат прода (одна команда, с `wp cache flush`):**

```
python scripts/ezfc_swap.py restore --backup /tmp/ezfc-swap-batch-2-20261216-195106.json --apply
```

Без `--apply` — dry-run. Бэкап лежит в `/tmp` на VDS: при перезагрузке сервера пропадёт, при необходимости скопировать.

- Не сделано и почему: штатный `smoke` не дал `10/10` за один прогон из-за сети клиент → VDS (см. выше); эквивалентная проверка с повторами — 10/10. Общие файлы не правил, не коммитил, `lock prod` не освобождал (держит Orchestrator).
- Требуется решение: принять пакет 2; при желании — повторить штатный `smoke --batch 2` со стабильной сети для чистого 10/10 в одном прогоне.
