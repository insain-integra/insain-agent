# forms-batch-switch-3

Статус: выкатка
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

- [x] `python -m pytest -q calc_service/tests/test_ezfc_swap.py` — зелёный, включая проверку пакета 3 (7 форм, 10 URL, нет пересечений с пакетами 1 и 2).
- [ ] `python scripts/ezfc_swap.py check --batch 3` — код выхода `0` (`CHECK OK`, `drift = 0`), в `publish_posts` ровно 10 товаров (`4927,4928` для 64 и `4918,4922,4926` для 61), вывод таблицы записан в «Результат».
- [ ] `python scripts/ezfc_swap.py apply --batch 3` — код выхода `0` (`APPLY OK`, 17 записей `ezfc_form_id`), путь бэкапа `/tmp/ezfc-swap-batch-3-….json` записан в «Результат».
- [ ] `python scripts/ezfc_swap.py smoke --batch 3` — `10/10 OK` (все 10 боевых URL возвращают `200`, содержат `ezfc-form-<copy>` и `calcApi('<slug>'`).
- [ ] Черновики со старыми формами недоступны гостям (`HTTP 404` для 2–3 контрольных черновиков без cookies).
- [ ] Браузерный smoke 3 контрольных боевых страниц (`button_pins`, `badge` 114, `badge` 125): `POST /api/v1/calc/<slug>` → `200`, ошибок `insaincalc`/`ezfc` в консоли нет, цены записаны в «Результат».
- [x] `python scripts/dev.py check` — код выхода `0`.

## Проверки

- [x] `python scripts/dev.py check` — код выхода 0
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)
- [x] Reviewer — ревью 1: `принято` по diff git-части (`check --auto` и `test_ezfc_swap.py` повторно зелёные)

## Риски

- Прод: переключение `ezfc_form_id` сразу меняет калькулятор на 10 боевых страницах (в том числе 2 товара на форме 64 и 3 товара на форме 61). Старые формы не изменяются и переезжают на черновики.
- Откат: одна команда `python scripts/ezfc_swap.py restore --backup /tmp/ezfc-swap-batch-3-<UTC>.json --apply` за секунды возвращает все 17 записей `ezfc_form_id` (10 боевых товаров + 7 черновиков).
- Дрейф: если после создания копии в боевой форме менялись опции, `check` остановит `apply` до решения человека.

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату [docs/agents/workflow.md](../docs/agents/workflow.md).

- 17.12.2026 — человек — подготовлена задача пакета 3 (пачка 5: 7 форм, 10 опубликованных страниц) под новый чат Orchestrator — дальше Implementer
- 01.01.2027 — Analyst, Grok 4.7 — ждёт `ezfc-materials-table` (закрыто 2027-01-01, `docs/history/log.md`): общий `scripts/ezfc_swap.py`, сначала ворота проверки таблицы материалов — дальше человек
- 01.01.2027 — Implementer, Grok 4.7 — git-часть пакета 3: `BATCH_3_PAIRS`, `extra_urls`, тест 7 форм / 10 URL; `make check` зелёный; прод не трогал — дальше Reviewer
- 01.01.2027 — Reviewer, Auto — **принято** по diff git-части (7 пар, `extra_urls`, smoke 10 URL, 14 тестов, `check --auto` зелёный); прод-критерии не входили в круг — дальше человек (слияние / `выкатка`)
- 01.01.2027 — человек — принято (git-часть), слияние в `main` и запуск Site ops (Opus 5.6) — дальше Site ops

## Ревью 1

**Итог:** принято

**Diff:** `scripts/ezfc_swap.py`, `calc_service/tests/test_ezfc_swap.py`, `todo/forms-batch-switch-3.md`, `docs/dashboard.md` (против `main`, в ветке пока без коммита).

**Сверка scope и критериев (только git):**

| Проверка | Результат |
| --- | --- |
| `BATCH_3_PAIRS` = 7 пар из таблицы задачи (формы 12→101 … 84→126, черновики 2586896…2586931, slug/url) | совпадает |
| `extra_urls` у пары 64 (лазерная гравировка) и 61 (УФ + деревянные) | как в задаче |
| Ключ `"3"` / `batch-3` в `BATCHES`, `load_manifest("3")` | есть |
| `extra_urls` опционально; пакеты 1 и 2 без поля; `validate_manifest` нормализует список | `test_extra_urls_optional_and_batches_1_2_unchanged` |
| `smoke` обходит все URL пары (`pair_smoke_urls` → 10 целей для пакета 3) | `test_batch_3_manifest_valid_and_has_7_forms_10_urls`, `test_smoke_checks_extra_urls` |
| Нет пересечений live/copy/draft/url с пакетами 1 и 2 | в тесте пакета 3 |
| Инварианты AGENTS.md (цены, scope, русские сообщения ошибок) | нарушений в diff нет |

**Проверено Reviewer (независимо):**

- `python -m pytest -q calc_service/tests/test_ezfc_swap.py` → `14 passed in 0.16s`
- `python scripts/dev.py check --auto` → `1164 passed, 2 skipped`; `82 passed`; код выхода `0`

**Замечания:** нет (`блокер` / `желательно` / `вне scope`).

**Не в этом круге (ожидаемо):** `check`/`apply`/`smoke --batch 3` на проде, 404 черновиков, браузерный smoke — критерии приёмки для Site ops после слияния в `main` и `lock prod`.

## Найдено вне scope

- (заполняется по ходу работы)

## Результат

- Ветка, PR или коммит: `task/forms-batch-switch-3`, незакоммичено (коммит — по просьбе человека / при слиянии)
- Период: 01.01.2027
- Часы человека: —
- Работа агентов: Implementer — Grok 4.7
- Было / стало: в `scripts/ezfc_swap.py` были пакеты 1 и 2, smoke проверял один URL на пару. Стало: пакет 3 (`--batch 3`, 7 пар), опциональное `extra_urls`, smoke пакета 3 обходит 10 URL. Прод не менялся.
- Сделано:
  1. Добавлены `BATCH_3_PAIRS` (7 пар из таблицы задачи) и ключ `"3"` в `BATCHES`.
  2. Поддержано опциональное `extra_urls` у пары (пакеты 1 и 2 без поля); `smoke` проверяет основной URL и все `extra_urls`.
  3. Тест `test_batch_3_manifest_valid_and_has_7_forms_10_urls` плюс проверки обратной совместимости и smoke по `extra_urls`.
  4. Прод (`check`/`apply`/`smoke`, черновики, браузер) не выполнялся: это Site ops после ревью, слияния и `выкатка`.
- Чем проверено:
  - `python -m pytest -q calc_service/tests/test_ezfc_swap.py` → `14 passed in 0.46s`
  - `python scripts/dev.py check` → `1164 passed, 2 skipped in 591.98s`; `82 passed in 8.84s`; код выхода `0`
  - `load_manifest("3")` → `batch-3`, 7 пар, 10 URL
- Не сделано и почему: все прод-критерии (`check --batch 3`, `apply`, HTTP-smoke 10 URL, 404 черновиков, браузерный smoke) — зона Site ops после слияния в `main`. Общие файлы `docs/site/forms.md` и `todo/EPIC-forms-to-api.md` не правились.
- Требуется решение: нет на этом шаге. После ревью и слияния Site ops: `check --batch 3` без записи; при `drift > 0` или ошибках — стоп человеку; `apply --batch 3` только после подтверждения человека в журнале.
- Как откатить: git — не коммитить / откатить незакоммиченные правки в worktree. Прод не менялся.

### Дописка для общих файлов (вносить в `main` после успешного swap на проде)

`docs/site/forms.md` — 10 строк опубликованных страниц пакета 3 (имена копий уточнить по БД после swap; шаблон как у пакетов 1–2):

| Страница (URL) | Форма ezFC | slug API | Статус |
|---|---|---|---|
| https://insain.ru/catalog/znachki-zakatnye-kruglye/ (Значки закатные круглые) | 101 … duplicate | button_pins | API через `insaincalc.calcApi` (резерв JS: форма 12, черновик 2586896) |
| https://insain.ru/catalog/znachki-metallicheskie-s-emalyami/ (Значки металлические с эмалями) | 113 … duplicate | metal_pins | API через `insaincalc.calcApi` (резерв JS: форма 34, черновик 2586909) |
| https://insain.ru/catalog/bejdzhi-s-uf-pechatyu/ (Бейджи с УФ-печатью) | 114 … duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 64, черновик 2586910) |
| https://insain.ru/catalog/bejdzhi-s-lazernoj-gravirovkoj/ (Бейджи с лазерной гравировкой) | 114 … duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 64, черновик 2586910) |
| https://insain.ru/catalog/bejdzhi-s-polimernoj-zalivkoj/ (Бейджи с полимерной заливкой) | 123 … duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 31, черновик 2586920) |
| https://insain.ru/catalog/znachki-polimernye/ (Значки полимерные) | 124 … duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 60, черновик 2586929) |
| https://insain.ru/catalog/znachki-plastikovye-s-gravirovkoj/ (Значки пластиковые с гравировкой) | 125 … duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 61, черновик 2586930) |
| https://insain.ru/catalog/znachki-plastikovye-s-uf-pechatyu/ (Значки пластиковые с УФ-печатью) | 125 … duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 61, черновик 2586930) |
| https://insain.ru/catalog/znachki-derevyannye/ (Значки деревянные) | 125 … duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 61, черновик 2586930) |
| https://insain.ru/catalog/bejdzhi-laminirovannye/ (Бейджи ламинированные) | 126 … duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 84, черновик 2586931) |

Итог реестра после пакета 3: на API **33 из 46** опубликованных форм реестра (было 26; +7 форм пакета 3; страниц API 26→36). Старый JS на опубликованных: 13 форм / 13 страниц. Непереведённых форм: 14 (включая `_ExternalTest`).

`todo/EPIC-forms-to-api.md`: на API станет **32 из 45** форм эпика (`79 puzzle` + пакет 1 из 14 + пакет 2 из 10 + пакет 3 из 7). Останется переключить **13 форм** (пачки 6–7: `tablets`, `calendar`, `magnet_laminated`, `cards`, `keychain`, `magnet_acrylic`). Форма 134 `acrylic_medals` по-прежнему вне исходных 45.
