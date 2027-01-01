# forms-batch-switch-3

Статус: заблокировано: ждёт todo/ezfc-materials-table.md
Сложность: средняя
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Opus 5.5
Почему: пакетный swap `ezfc_form_id` пакета 3 (пачка 5: 7 форм / 10 боевых товаров — `button_pins`, `metal_pins`, `badge`) на принятые копии API (`scripts/ezfc_swap.py` + `scripts/ezfc_swap_apply.php`) с автобэкапом, проверкой дрейфа и откатом за 1 команду; формы 64 и 61 привязаны к 2 и 3 товарам соответственно.

## Цель

10 боевых товаров пакета 3 (7 форм пачки 5) переключены с форм старого JS на уже принятые формы-копии API через swap `ezfc_form_id` (`publish` товары получают форму-копию API, 7 черновиков получают старые формы JS для сравнения и оперативного отката). Прямая правка и перестройка структуры 7 боевых форм в админке ezFC не выполняется.

## Состав пакета (пакет 3, пачка 5: 7 форм, 10 опубликованных товаров)

Все 7 копий приняты и сверены в БД прода 17.12.2026 (`calcApi('<slug>'`, черновики в статусе `draft`, опубликованные товары — `publish`).

| Старая форма (JS) | Новая форма (API) | Slug API | Опубликованные товары и страницы | Черновик для swap |
| --- | --- | --- | --- | --- |
| 12 CalcButtonPins | 101 | `button_pins` | `4818`: `/catalog/znachki-zakatnye-kruglye/` | 2586896 |
| 34 CalcMetalPins | 113 | `metal_pins` | `3141`: `/catalog/znachki-metallicheskie-s-emalyami/` | 2586909 |
| 64 CalcBadge | 114 | `badge` | `4927`: `/catalog/bejdzhi-s-uf-pechatyu/`; `4928`: `/catalog/bejdzhi-s-lazernoj-gravirovkoj/` | 2586910 |
| 31 CalcPolyBadge | 123 | `badge` | `4931`: `/catalog/bejdzhi-s-polimernoj-zalivkoj/` | 2586920 |
| 60 CalcPolyPin | 124 | `badge` | `3462`: `/catalog/znachki-polimernye/` | 2586929 |
| 61 CalcPins | 125 | `badge` | `4918`: `/catalog/znachki-plastikovye-s-gravirovkoj/`; `4922`: `/catalog/znachki-plastikovye-s-uf-pechatyu/`; `4926`: `/catalog/znachki-derevyannye/` | 2586930 |
| 84 CalcBadgeLamination | 126 | `badge` | `4929`: `/catalog/bejdzhi-laminirovannye/` | 2586931 |

## Контекст и ссылки

- Скрипт swap и проверки: `scripts/ezfc_swap.py`, `scripts/ezfc_swap_apply.php`, тесты `calc_service/tests/test_ezfc_swap.py`.
- Правила прода — `.cursor/rules/insain-site-autonomous.mdc`; каналы доступа к WP — `docs/site/access-tools.md`.
- Реестр форм — `docs/site/forms.md`; эпик — `todo/EPIC-forms-to-api.md`.
- Особенность пакета 3: `ezfc_swap_apply.php` уже переключает все опубликованные товары одной формы (`publish_posts`: 2 товара для формы 64 и 3 товара для формы 61; всего 10 `publish` + 7 `draft` = 17 записей `postmeta`).
- Остальное не открывать.

## Scope

- В git (Implementer):
  1. Добавить `BATCH_3_PAIRS` (7 пар из таблицы выше) и ключ `"3": {"batch": "batch-3", "pairs": BATCH_3_PAIRS}` в `BATCHES` в `scripts/ezfc_swap.py`.
  2. Поддержать опциональное поле `extra_urls: list[str]` у пары в `scripts/ezfc_swap.py` (обратно совместимо с пакетами 1 и 2), чтобы `smoke --batch 3` проверял все **10 опубликованных URL** (включая 2-ю страницу формы 64 и 2–3-ю страницы формы 61).
  3. Добавить unit-тест `test_batch_3_manifest_valid_and_has_7_forms_10_urls` в `calc_service/tests/test_ezfc_swap.py` (7 пар, 10 уникальных URL `/catalog/...`, уникальность `live_form`/`copy_form`/`draft_product` и отсутствие пересечений с пакетами 1 и 2).
  4. Прогнать `python scripts/dev.py check`.
- На проде (Site ops, под `lock prod`):
  1. **Автоматический check и дрейф (без записи):** запустить `python scripts/ezfc_swap.py check --batch 3`. Проверить, что в `publish_posts` нашлись все 10 товаров (`4818`, `3141`, `4927,4928`, `4931`, `3462`, `4918,4922,4926`, `4929`). При ошибках проверки или `drift > 0` остановиться с `заблокировано: человек` и отчётом diff до `apply`.
  2. **Подтверждение и swap пакета 3 (`apply`):** если в журнале ещё нет подтверждения человека на `apply --batch 3` — остановиться с `заблокировано: человек` (вывод `check`, варианты: выполнить `apply`, откатить/отменить). После подтверждения выполнить `python scripts/ezfc_swap.py apply --batch 3` (17 записей `postmeta`: 10 `publish` + 7 `draft`, бэкап `/tmp/ezfc-swap-batch-3-<UTC>.json`, сброс кэша).
  3. **HTTP-smoke всех 10 боевых страниц:** `python scripts/ezfc_swap.py smoke --batch 3` — проверить `HTTP 200`, `ezfc-form-<copy>` и `calcApi('<slug>'` на всех 10 страницах (`10/10 OK`).
  4. **Проверка черновиков гостем:** убедиться, что 2–3 контрольных черновика (`2586896`, `2586910`, `2586930`) без cookies возвращают `HTTP 404`.
  5. **Точечный браузерный smoke (3 контрольные страницы):** через Browser MCP открыть 3 боевые страницы — `/catalog/znachki-zakatnye-kruglye/` (`button_pins`, форма 101), `/catalog/bejdzhi-s-uf-pechatyu/` (`badge`, форма 114), `/catalog/znachki-derevyannye/` (`badge`, форма 125 — одна из 3 страниц формы 61) — убедиться, что `POST /api/v1/calc/<slug>` → `200`, ошибок `insaincalc`/`ezfc` в консоли нет, цена отображается и пересчитывается при смене тиража. При любой проблеме — немедленный откат `python scripts/ezfc_swap.py restore --backup <файл> --apply`.
  6. **Дописка для общих файлов:** подготовить в разделе «Результат» задачи точную сводку для обновления `docs/site/forms.md` (10 строк) и `todo/EPIC-forms-to-api.md` (на API станет 32 из 45, останется 13 форм — пачки 6–7).

## Файлы

- `scripts/ezfc_swap.py`, `calc_service/tests/test_ezfc_swap.py`
- `todo/forms-batch-switch-3.md`
- WordPress: только `postmeta` (`ezfc_form_id`) 10 боевых товаров и 7 черновиков пакета 3 через `update_post_meta`

## Не-scope

- Оставшиеся 13 форм (пачки 6 и 7: `tablets`, `calendar`, `magnet_laminated`, `cards`, `keychain`, `magnet_acrylic`).
- Перевод переключённых копий на `read_file = 1` и синхронизация ID в `wp-plugin/forms/<slug>.js` — отдельная задача.
- Снимки `site/forms/<id>.json`, переименование форм в `wp_insain_ezfc_forms`, удаление старых форм или черновиков.
- Правка цен, `calc_service/data/`, калькуляторов, плагина `insain-calc-bridge`.

## Критерии приёмки

- [ ] `python -m pytest -q calc_service/tests/test_ezfc_swap.py` — зелёный, включая проверку пакета 3 (7 форм, 10 URL, нет пересечений с пакетами 1 и 2).
- [ ] `python scripts/ezfc_swap.py check --batch 3` — код выхода `0` (`CHECK OK`, `drift = 0`), в `publish_posts` ровно 10 товаров (`4927,4928` для 64 и `4918,4922,4926` для 61), вывод таблицы записан в «Результат».
- [ ] `python scripts/ezfc_swap.py apply --batch 3` — код выхода `0` (`APPLY OK`, 17 записей `ezfc_form_id`), путь бэкапа `/tmp/ezfc-swap-batch-3-….json` записан в «Результат».
- [ ] `python scripts/ezfc_swap.py smoke --batch 3` — `10/10 OK` (все 10 боевых URL возвращают `200`, содержат `ezfc-form-<copy>` и `calcApi('<slug>'`).
- [ ] Черновики со старыми формами недоступны гостям (`HTTP 404` для 2–3 контрольных черновиков без cookies).
- [ ] Браузерный smoke 3 контрольных боевых страниц (`button_pins`, `badge` 114, `badge` 125): `POST /api/v1/calc/<slug>` → `200`, ошибок `insaincalc`/`ezfc` в консоли нет, цены записаны в «Результат».
- [ ] `python scripts/dev.py check` — код выхода `0`.

## Проверки

- [ ] `python scripts/dev.py check` — код выхода 0
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: переключение `ezfc_form_id` сразу меняет калькулятор на 10 боевых страницах (в том числе 2 товара на форме 64 и 3 товара на форме 61). Старые формы не изменяются и переезжают на черновики.
- Откат: одна команда `python scripts/ezfc_swap.py restore --backup /tmp/ezfc-swap-batch-3-<UTC>.json --apply` за секунды возвращает все 17 записей `ezfc_form_id` (10 боевых товаров + 7 черновиков).
- Дрейф: если после создания копии в боевой форме менялись опции, `check` остановит `apply` до решения человека.

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату [docs/agents/workflow.md](../docs/agents/workflow.md).

- 17.12.2026 — человек — подготовлена задача пакета 3 (пачка 5: 7 форм, 10 опубликованных страниц) под новый чат Orchestrator — дальше Implementer
- 01.01.2027 — Analyst, Grok 4.7 — ждёт `todo/ezfc-materials-table.md`: общий `scripts/ezfc_swap.py`, сначала ворота проверки таблицы материалов — дальше человек

## Найдено вне scope

- (заполняется по ходу работы)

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
- Как откатить:
