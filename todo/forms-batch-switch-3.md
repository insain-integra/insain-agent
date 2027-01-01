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
- [x] `python scripts/ezfc_swap.py check --batch 3` — код выхода `0` (`CHECK OK`, `drift = 0`), в `publish_posts` ровно 10 товаров (`4927,4928` для 64 и `4918,4922,4926` для 61), вывод таблицы записан в «Результат».
- [ ] `python scripts/ezfc_swap.py apply --batch 3` — код выхода `0` (`APPLY OK`, 17 записей `ezfc_form_id`), путь бэкапа `/tmp/ezfc-swap-batch-3-….json` записан в «Результат».
- [ ] `python scripts/ezfc_swap.py smoke --batch 3` — `10/10 OK` (все 10 боевых URL возвращают `200`, содержат `ezfc-form-<copy>` и `calcApi('<slug>'`).
- [ ] Черновики со старыми формами недоступны гостям (`HTTP 404` для 2–3 контрольных черновиков без cookies).
- [ ] Браузерный smoke 3 контрольных боевых страниц (`button_pins`, `badge` 114, `badge` 125): `POST /api/v1/calc/<slug>` → `200`, ошибок `insaincalc`/`ezfc` в консоли нет, цены записаны в «Результат».
- [x] `python scripts/dev.py check` — код выхода `0`.

## Проверки

- [x] `python scripts/dev.py check` — код выхода 0
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)
- [x] Reviewer — ревью 1: `принято` по diff git-части (`check --auto` и `test_ezfc_swap.py` повторно зелёные)
- [x] Reviewer — ревью 2: `принято` по diff smoke (`22 passed`, `check --auto` зелёный)
- [x] Reviewer — ревью 3: `принято` по diff фикса `<?php` в PHP-шаблонах smoke (`29 passed`)
- [x] `python -m pytest -q calc_service/tests/test_ezfc_swap.py calc_service/tests/test_todo_files.py` — код выхода 0 (фикс `<?php`)
- [x] `python scripts/dev.py check --auto` — код выхода 0 (фикс `<?php`)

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
- 01.01.2027 — Site ops, Opus 5.6 — прод-шаг 1: `check --batch 3` → `CHECK OK`, код выхода 0, 10 товаров, drift 0; записи на прод не было; `apply` ждёт подтверждения — дальше человек

```text
Блокер: нет подтверждения человека на apply --batch 3 (переключение 10 боевых страниц). Дополнительно: smoke --batch 3 сейчас не пройдёт — на этой машине не заданы INSAIN_SMOKE_USER и INSAIN_SMOKE_PASSWORD.
Пробовал: python scripts/ezfc_swap.py check --batch 3 → CHECK OK, дрейф=0, код выхода 0; load_smoke_credentials() → None (окружение и локальный .env). apply и smoke не запускались.
Гипотеза: apply по регламенту требует решения человека; учётные данные стали обязательны для smoke после ezfc-materials-table, локально их ещё не завели.
Вопрос: что делать с apply --batch 3?
  1. Задать INSAIN_SMOKE_USER и INSAIN_SMOKE_PASSWORD в локальном .env (пользователь с правом read_material), затем apply и полный smoke (Рекомендуется).
  2. Выполнить apply сейчас; вместо smoke скрипта проверить 10 страниц гостем через curl (200, ezfc-form-<copy>, calcApi) и 3 страницы в браузере; критерий smoke 10/10 останется открытым до появления учётных данных.
  3. Не выполнять apply, отложить пакет 3; прод остаётся как есть, откатывать нечего.
Следующая сессия: Site ops, модель Opus 5.6
```
- 01.01.2027 — человек — подтверждён `apply --batch 3` и полный smoke + браузер (учётка `INSAIN_SMOKE_*` добавлена в `.env`) — дальше Site ops
- 01.01.2027 — Site ops, Opus 5.6 — повторный `check --batch 3` → `CHECK OK`, drift 0, 10 товаров; `INSAIN_SMOKE_*` на машине не найдены, поэтому `apply` не запускался, записи на прод не было — дальше человек

```text
Блокер: INSAIN_SMOKE_USER и INSAIN_SMOKE_PASSWORD не заданы, smoke --batch 3 не пройдёт. apply --batch 3 человеком подтверждён, но без учётных данных не выполняется.
Пробовал: load_smoke_credentials() is not None → False; в D:\Projects\insain-agent\.env нет строк с этими ключами, файл не менялся с 25.10.2026 11:56; в переменных окружения процесса, пользователя и системы их тоже нет.
Гипотеза: правка .env не сохранена в редакторе или внесена в другой файл.
Вопрос: как продолжить пакет 3?
  1. Добавить и сохранить обе строки в D:\Projects\insain-agent\.env (пользователь с правом read_material), затем повторить Site ops: check, apply, smoke, 404, браузер (Рекомендуется).
  2. Выполнить apply без учётных данных: 10 страниц проверить гостем через curl (200, ezfc-form-<copy>, calcApi), 3 страницы в браузере; критерий smoke 10/10 останется открытым.
  3. Отложить пакет 3; прод остаётся как есть, откатывать нечего.
Следующая сессия: Site ops, модель Opus 5.6
```
- 01.01.2027 — человек — добавил и сохранил `INSAIN_SMOKE_*` в `.env`, подтвердил запуск `apply --batch 3` + полный smoke + браузер — дальше Site ops
- 01.01.2027 — Site ops, Opus 5.6 — `check --batch 3` → `CHECK OK`, drift 0, 10 товаров; пробный вход smoke-пользователя до записи → HTTP 403 (reCAPTCHA на `wp-login.php`), поэтому `apply` не запускался, записи на прод не было — дальше человек

```text
Блокер: smoke --batch 3 не может войти на сайт: форма wp-login.php защищена плагином simple-google-recaptcha 3.9, скрипт без браузера токен reCAPTCHA не получает. После apply smoke упал бы, и по условиям задачи пришлось бы откатывать 10 боевых страниц.
Пробовал: login_smoke_user() → HTTP 403; повтор с чтением ответа → «reCAPTCHA Error: Google reCAPTCHA verification failed». Учётные данные загружаются, пользователь на сайте есть, право read_material у него есть. До проверки пароля дело не дошло, его правильность не подтверждена.
Гипотеза: login_smoke_user() в scripts/ezfc_swap.py не учитывает reCAPTCHA; дело не в .env и не в пакете 3.
Вопрос: как продолжить пакет 3?
  1. Доработать scripts/ezfc_swap.py: короткую сессию smoke-пользователя выпускать через wp-cli по SSH, без формы входа; reCAPTCHA остаётся включённой. Затем check, apply, smoke 10/10, 404, браузер (Рекомендуется).
  2. Выполнить apply сейчас без smoke скрипта: 10 страниц проверить гостем (200, ezfc-form-<copy>, calcApi), таблицу материалов на них — в Chrome под админом, расчёт — на 3 страницах; критерий smoke 10/10 останется открытым.
  3. Отложить пакет 3; прод остаётся как есть, откатывать нечего.
Следующая сессия: вариант 1 — Implementer, модель Grok 4.7, затем Site ops, модель Opus 5.6; вариант 2 — Site ops, модель Opus 5.6
```
- 01.01.2027 — человек — выбран вариант 1: доработать `scripts/ezfc_swap.py` для выпуска короткой WP-сессии smoke-пользователя через `wp-cli` по SSH (без формы входа, reCAPTCHA не трогать), затем `apply` + `smoke` + браузер — дальше Implementer
- 01.01.2027 — Implementer, Grok 4.7 — smoke без `wp-login.php`: короткая WP-сессия через wp-cli/SSH, cookie `LOGGED_IN_COOKIE`, отзыв токена в `finally`; `test_ezfc_swap.py` 22 passed, `dev.py check` код 0; прод и `apply` не трогал — дальше Reviewer
- 01.01.2027 — Reviewer, Auto — **принято** по diff доработки smoke (wp-cli/SSH, без `wp-login.php`; 22 теста, `check --auto` зелёный); живой `smoke`/`apply` не в круге — дальше человек (коммит/слияние) и Site ops
- 01.01.2027 — человек — принято (Ревью 2: доработка smoke через wp-cli/SSH), коммит в `main`, push и запуск Site ops (Opus 5.6) — дальше Site ops
- 01.01.2027 — Site ops, Opus 5.6 — сухая проверка сессии до `apply` упала: PHP-шаблоны в `scripts/ezfc_swap.py` без `<?php`; `check` и `apply` не запускались, `ezfc_form_id` на проде не менялись — дальше человек

```text
Блокер: issue_smoke_session() на проде падает («не удалось выполнить wp-cli по SSH»), smoke --batch 3 не пройдёт. По условию задачи apply не запускался.
Пробовал: безвредный PHP через wp eval-file - : без <?php код выводится текстом (rc 0), с <?php выполняется. С тегом, добавленным в памяти (файл не менялся), выпуск, cookie и отзыв сессии → OK, код выхода 0.
Гипотеза: причина подтверждена: в _PHP_SMOKE_SESSION_CREATE и _PHP_SMOKE_SESSION_DESTROY нет открывающего <?php; тесты подменяют SSH и этого не видят.
Вопрос: как продолжить пакет 3?
  1. Добавить <?php в оба шаблона и проверку тега в тест, короткое ревью, коммит; затем Site ops с начала: сессия, check, apply, smoke 10/10, 404, браузер (Рекомендуется).
  2. Выполнить apply сейчас, smoke запустить с тегом, добавленным в памяти, без правки файла; исправление в git сделать после.
  3. Отложить пакет 3; прод остаётся как есть, откатывать нечего.
Следующая сессия: вариант 1 — Implementer, модель Grok 4.7, затем Site ops, модель Opus 5.6; вариант 2 — Site ops, модель Opus 5.6
```
- 01.01.2027 — человек — выбран вариант 1: добавить `<?php` в оба PHP-шаблона `scripts/ezfc_swap.py` (+ тест), проверить, закоммитить/запушить в `main` и сразу выполнить Site ops (`apply` + `smoke 10/10` + 404 + браузер) — дальше Implementer
- 01.01.2027 — Implementer, Grok 4.7 — в `_PHP_SMOKE_SESSION_CREATE` и `_PHP_SMOKE_SESSION_DESTROY` добавлен `<?php`; тест проверяет, что шаблоны и stdin `wp eval-file -` начинаются с `<?php\n`; `test_ezfc_swap.py` + `test_todo_files.py` 29 passed, `check --auto` код 0; прод не трогал — дальше Reviewer
- 01.01.2027 — Reviewer, Auto — **принято** по diff фикса `<?php` в шаблонах smoke (только префикс в двух константах + тесты; `29 passed`); `apply`/живой `smoke` не в круге — дальше человек (коммит/push) и Site ops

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

## Ревью 2

**Итог:** принято

**Diff (круг smoke, незакоммичено против `main`):** `scripts/ezfc_swap.py`, `calc_service/tests/test_ezfc_swap.py`, `todo/forms-batch-switch-3.md`, `docs/dashboard.md` (статус задачи → `ревью`).

**Сверка критериев круга:**

| Критерий | Результат |
| --- | --- |
| `smoke` не вызывает `wp-login.php`; сессия через `wp eval-file -` по SSH | `login_smoke_user` удалён; в скрипте нет `/wp-login.php`; PHP: `get_user_by`, `user_can(…, read_material)`, `WP_Session_Tokens::create`, `wp_generate_auth_cookie(…, logged_in, $token)`, `LOGGED_IN_COOKIE`; TTL `SMOKE_SESSION_TTL=600` |
| `run_smoke()`: Cookie и `finally` → `destroy` | `smoke_cookie_header` → `_fetch_page(…, cookie=…)`; в `finally` — `destroy_smoke_session`; ошибки — русский `RuntimeError` без cookie/token в тексте |
| Безопасность PHP/SSH | Логин/token/id только JSON→base64 в плейсхолдер `__PAYLOAD_B64__`; `_B64_RE`; тест с `smoke-user';phpinfo();//` — сырой логин не в PHP |
| `INSAIN_SMOKE_USER` обязателен; пароль для SSH-сессии не обязателен | `load_smoke_credentials()` возвращает `(user, password)` при непустом user; `password` может быть `""`; `test_load_smoke_credentials_requires_user_not_password` |
| Unit-тесты (моки SSH/HTTP) | 22 теста: выпуск, Cookie, destroy при успехе и при исключении в `_smoke_one`, отказ без user / без `read_material`, секреты не в stdout |
| Регресс пакетов 1–2 / git-часть пакета 3 | `BATCHES`, `extra_urls`, манифест пакета 3 — без изменений в этом diff |

**Проверено Reviewer (независимо):**

- `python -m pytest -q calc_service/tests/test_ezfc_swap.py` → `22 passed in 0.28s`
- `python scripts/dev.py check --auto` → `1172 passed, 2 skipped`; `82 passed`; код выхода `0`

**Замечания:** нет (`блокер` / `желательно` / `вне scope`).

**Не в этом круге (ожидаемо):** `apply --batch 3`, живой `smoke --batch 3` (10/10), HTTP 404 черновиков, браузерный smoke на проде — Site ops после коммита/слияния diff smoke в `main` и `lock prod`.

## Ревью 3

**Итог:** принято

**Diff (круг фикса `<?php`, незакоммичено против `main`):** `scripts/ezfc_swap.py`, `calc_service/tests/test_ezfc_swap.py`, `todo/forms-batch-switch-3.md`, `docs/dashboard.md`.

**Сверка критериев круга:**

| Критерий | Результат |
| --- | --- |
| `_PHP_SMOKE_SESSION_CREATE` и `_PHP_SMOKE_SESSION_DESTROY` начинаются с `<?php\n` | в diff только добавление `<?php` в открывающую строку обоих raw-шаблонов; остальное тело PHP без изменений |
| Тест ловит отсутствие тега: шаблоны, `_php_with_payload`, stdin `wp eval-file -` | `test_php_session_templates_start_with_php_open_tag`; доп. `assert php.startswith("<?php\n")` в `test_issue_smoke_session_sends_base64_payload_over_ssh` и `test_destroy_smoke_session_sends_token_as_base64` — без `<?php` в константах эти проверки упали бы |
| Регресс логики smoke (base64 payload, Cookie, destroy в `finally`) | в `scripts/ezfc_swap.py` кроме двух префиксов `<?php` изменений нет; `issue_smoke_session` / `destroy_smoke_session` / `run_smoke` не тронуты |

**Проверено Reviewer (независимо):**

- `python -m pytest -q calc_service/tests/test_ezfc_swap.py calc_service/tests/test_todo_files.py` → `29 passed in 0.38s`

**Замечания:** нет (`блокер` / `желательно` / `вне scope`).

**Не в этом круге (ожидаемо):** `apply --batch 3`, живой `smoke --batch 3` (10/10), HTTP 404 черновиков, браузерный smoke на проде — Site ops после коммита/push в `main` и `lock prod`.

## Найдено вне scope

- (заполняется по ходу работы)

## Результат

- Ветка, PR или коммит: `main`, незакоммичено (коммит — по просьбе человека / при слиянии)
- Период: 01.01.2027
- Часы человека: —
- Работа агентов: Implementer — Grok 4.7
- Было / стало: PHP-шаблоны smoke (`_PHP_SMOKE_SESSION_CREATE`, `_PHP_SMOKE_SESSION_DESTROY`) уходили в `wp eval-file -` без `<?php`, и wp-cli печатал код текстом. Стало: оба шаблона и stdin `wp eval-file -` начинаются с `<?php\n`. Прод этой сессией не трогался.
- Сделано:
  1. В начало `_PHP_SMOKE_SESSION_CREATE` и `_PHP_SMOKE_SESSION_DESTROY` добавлен открывающий тег `<?php`.
  2. Тест `test_php_session_templates_start_with_php_open_tag`: оба шаблона, отрендеренный скрипт и stdin `wp eval-file -` начинаются с `<?php\n`. Та же проверка добавлена в тесты выпуска и отзыва сессии.
- Чем проверено:
  - `python -m pytest -q calc_service/tests/test_ezfc_swap.py calc_service/tests/test_todo_files.py` → `29 passed in 0.37s`
  - `python scripts/dev.py check --auto` → `1173 passed, 2 skipped in 189.05s`; `82 passed in 2.74s`; код выхода `0`
- Не сделано и почему: живой `smoke --batch 3`, `apply`, 404 черновиков и браузерный smoke — зона Site ops после ревью и коммита. Общие файлы `docs/site/forms.md` и `todo/EPIC-forms-to-api.md` не правились. `site/ux/` не трогался.
- Требуется решение: нет на этом шаге. После ревью: коммит/push в `main`, затем Site ops (`check --batch 3`, `apply` — подтверждение человека уже есть в журнале, `smoke --batch 3`).
- Как откатить: git — не коммитить / откатить незакоммиченные правки в `scripts/ezfc_swap.py` и `calc_service/tests/test_ezfc_swap.py`. Прод этой сессией не менялся.

### Implementer, доработка smoke без wp-login.php (ранее)

- Сделано: короткая WP-сессия через wp-cli/SSH, cookie `LOGGED_IN_COOKIE`, отзыв токена в `finally`. Reviewer 2 принял. Слито в `main`.
- Чем проверено тогда: `test_ezfc_swap.py` → `22 passed`; `dev.py check` → код `0`.

### Implementer, git-часть пакета 3 (ранее, до слияния)

- Сделано: `BATCH_3_PAIRS`, `extra_urls`, тест 7 форм / 10 URL. Reviewer 1 принял. Слито в `main` (`6ff1026`).
- Чем проверено тогда: `test_ezfc_swap.py` → `14 passed`; `dev.py check` → код `0`.

### Site ops, шаг 1: `check --batch 3` (01.01.2027, без записи на прод)

Команда: `python scripts/ezfc_swap.py check --batch 3`, код выхода `0`.

```text
пакет batch-3, пар: 7, режим: CHECK (dry-run)
slug	live→copy	publish_posts	draft_post	api	disc_cwh	gets	mat	drift	fopts_diff
button_pins	12→101	4818	2586896	1	1	4	1	0	0
metal_pins	34→113	3141	2586909	1	1	24	1	0	0
badge	64→114	4927,4928	2586910	1	1	15	1	0	0
badge	31→123	4931	2586920	1	1	10	1	0	0
badge	60→124	3462	2586929	1	1	10	1	0	0
badge	61→125	4918,4922,4926	2586930	1	1	15	1	0	0
badge	84→126	4929	2586931	1	1	9	1	0	0

CHECK OK: ошибок нет, дрейф=0 пар. Запись не выполнялась.
```

- Сверка: в `publish_posts` ровно 10 товаров, состав совпадает с задачей; `drift = 0` и `fopts_diff = 0` у всех 7 пар.
- Не сделано: `apply`, `smoke`, 404 черновиков, браузерный smoke — ждут подтверждения человека (блокер в журнале).
- Требуется решение: вариант из блокера. Для `smoke` нужны `INSAIN_SMOKE_USER` и `INSAIN_SMOKE_PASSWORD`, сейчас не заданы.
- Как откатить: нечего, `ezfc_form_id` не менялись. На VDS остались только служебные `/tmp/ezfc_swap_apply.php` и `/tmp/ezfc-swap-pkg-batch-3.json`.

### Site ops, повторный запуск (01.01.2027, без записи на прод)

- Сделано: `python scripts/ezfc_swap.py check --batch 3` → `CHECK OK: ошибок нет, дрейф=0 пар`, код выхода `0`; таблица совпала с шагом 1 (7 пар, 10 товаров в `publish_posts`).
- Не сделано: `apply`, `smoke`, 404 черновиков, браузерный smoke. Причина: `load_smoke_credentials() is not None` → `False`, подробности в последнем блокере журнала.
- Требуется решение: вариант из последнего блокера.
- Как откатить: нечего, `ezfc_form_id` не менялись, бэкап не создавался.

### Site ops, третий запуск (01.01.2027, без записи на прод)

- Сделано: `python scripts/ezfc_swap.py check --batch 3` → `CHECK OK: ошибок нет, дрейф=0 пар`, код выхода `0`; таблица совпала с шагом 1. Первый запуск оборвался на `scp: Connection closed` (код `255`), повтор прошёл.
- Проверено до записи: вход smoke-пользователя → HTTP 403, `reCAPTCHA Error`; пользователь найден, `read_material` есть. Chrome через Browser MCP работает, сессия на сайте активна.
- Имена 7 копий взяты из БД (только чтение) и внесены в дописку ниже.
- Не сделано: `apply`, `smoke`, 404 черновиков, браузерный smoke. Причина — последний блокер журнала.
- Требуется решение: вариант из последнего блокера.
- Как откатить: нечего, `ezfc_form_id` не менялись, бэкап не создавался.

### Site ops, четвёртый запуск (01.01.2027, `ezfc_form_id` не менялись)

- Сделано: сухая проверка `issue_smoke_session` + `destroy_smoke_session` → ошибка «не удалось выполнить wp-cli по SSH», код `1`. Причина найдена: в PHP-шаблонах нет `<?php`, wp-cli выводит код текстом.
- Проверено: с `<?php`, добавленным в памяти, одна сессия на 60 с выпущена и сразу отозвана (`issue OK`, `cookie header OK`, `destroy OK`, код `0`). Файл скрипта не менялся. Загрузка страниц с этой cookie не проверялась.
- Не сделано: `check`, `apply`, `smoke`, 404 черновиков, браузерный smoke. Причина — последний блокер журнала.
- Требуется решение: вариант из последнего блокера.
- Как откатить: нечего, бэкап не создавался.

### Дописка для общих файлов (вносить в `main` после успешного swap на проде)

`docs/site/forms.md` — 10 строк опубликованных страниц пакета 3 (имена копий сверены с `wp_insain_ezfc_forms` 01.01.2027; шаблон как у пакетов 1–2):

| Страница (URL) | Форма ezFC | slug API | Статус |
|---|---|---|---|
| https://insain.ru/catalog/znachki-zakatnye-kruglye/ (Значки закатные круглые) | 101 CalcButtonPins duplicate | button_pins | API через `insaincalc.calcApi` (резерв JS: форма 12, черновик 2586896) |
| https://insain.ru/catalog/znachki-metallicheskie-s-emalyami/ (Значки металлические с эмалями) | 113 CalcMetalPins duplicate | metal_pins | API через `insaincalc.calcApi` (резерв JS: форма 34, черновик 2586909) |
| https://insain.ru/catalog/bejdzhi-s-uf-pechatyu/ (Бейджи с УФ-печатью) | 114 CalcBadge duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 64, черновик 2586910) |
| https://insain.ru/catalog/bejdzhi-s-lazernoj-gravirovkoj/ (Бейджи с лазерной гравировкой) | 114 CalcBadge duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 64, черновик 2586910) |
| https://insain.ru/catalog/bejdzhi-s-polimernoj-zalivkoj/ (Бейджи с полимерной заливкой) | 123 CalcPolyBadge duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 31, черновик 2586920) |
| https://insain.ru/catalog/znachki-polimernye/ (Значки полимерные) | 124 CalcPolyPin duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 60, черновик 2586929) |
| https://insain.ru/catalog/znachki-plastikovye-s-gravirovkoj/ (Значки пластиковые с гравировкой) | 125 CalcPins duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 61, черновик 2586930) |
| https://insain.ru/catalog/znachki-plastikovye-s-uf-pechatyu/ (Значки пластиковые с УФ-печатью) | 125 CalcPins duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 61, черновик 2586930) |
| https://insain.ru/catalog/znachki-derevyannye/ (Значки деревянные) | 125 CalcPins duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 61, черновик 2586930) |
| https://insain.ru/catalog/bejdzhi-laminirovannye/ (Бейджи ламинированные) | 126 CalcBadgeLamination duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 84, черновик 2586931) |

Итог реестра после пакета 3: на API **33 из 46** опубликованных форм реестра (было 26; +7 форм пакета 3; страниц API 26→36). Старый JS на опубликованных: 13 форм / 13 страниц. Непереведённых форм: 14 (включая `_ExternalTest`).

`todo/EPIC-forms-to-api.md`: на API станет **32 из 45** форм эпика (`79 puzzle` + пакет 1 из 14 + пакет 2 из 10 + пакет 3 из 7). Останется переключить **13 форм** (пачки 6–7: `tablets`, `calendar`, `magnet_laminated`, `cards`, `keychain`, `magnet_acrylic`). Форма 134 `acrylic_medals` по-прежнему вне исходных 45.
