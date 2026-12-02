# site-content-speedup

Статус: черновик
Сложность: высокая
Implementer: Gemini 4 Hydrogen High
Reviewer: Grok 4.7
Site ops: Grok 4.7
Почему: полный трек, правка правил для агентов (AGENTS.md, роли, skills), новый пакетный инструмент контента, каркас skill `site-woo-product` и фикс утечки сети в `bot_service/wiki_parser.py`; на проде только read-only dry-run и замеры.

## Цель

Ускорить цикл правки контента https://insain.ru в 5–10 раз и подготовить контур G2 к массовой работе с ~63 карточками `INS…`, рубриками и регулярными статьями:
- `bot_service/tests` не ходит в Yandex Wiki API при `token=""` (полный `make check` падает с ~4 мин до ~1 мин);
- локальные проверки разделены по контурам (`dev.py check --site` ~3 с, `check --auto` по `git diff`, полный `make check` в CI и для общих изменений);
- живые HTTP-чекеры `scripts/check_*.py` работают с `gzip`, параллельно и поддерживают `--only` (≤ 30 с целиком, ~3–4 с на 1 страницу);
- выкладка 1 страницы, точечной замены (в т. ч. WPBakery/Porto) или пачки объектов (`page`, `product`, `product_cat`, Yoast-мета) идёт за 1 SSH-вызов через `scripts/wp_content_sync.py` с `dry-run`, автобэкапом и `restore`;
- регламент контента убирает лишние круги Reviewer / Opus / Browser MCP при текстовых правках и добавляет каркас skill `site-woo-product` для карточек `INS…`.

## Контекст и ссылки

- `bot_service/wiki_parser.py` (строки 115–131) — баг `(token or WIKI_TOKEN)` тянет реальный `.env` при `token=""` в тестах `bot_service/tests/test_knowledge_base.py` и `test_agent.py`.
- `scripts/dev.py` — `cmd_check()` для добавления `--site` и `--auto`.
- `scripts/check_faq_and_facts.py`, `scripts/check_org_schema.py`, `scripts/check_rekvizity.py` — живые чекеры сайта.
- `scripts/ezfc_build_form.py`, `scripts/ezfc_build_apply.php` — образец пары «локальный CLI + PHP-применятель через wp-cli с `dry-run`, бэкапом и `restore`».
- `.cursor/skills/site-page-seo/SKILL.md`, `docs/site/access-tools.md`, `docs/site/content-inventory.md`, `.cursor/rules/insain-site-autonomous.mdc` — регламент контента и структура товаров `INS…` / `prg…`.
- `AGENTS.md` (131 строка, лимит 150), `docs/agents/roles/analyst.md`, `docs/agents/workflow.md` — треки, модели и проверки.
- `todo/EPIC-site-content.md`, `todo/EPIC-ai-seo.md` — цели G2 и ближайшая задача `ai-seo-ins-products`.
- Остальное не открывать.

## Scope

Смешанная задача — два подпункта:

- В git (Implementer):
  1. **Фикс офлайн-инициализации `bot_service/wiki_parser.py`:**
     - Заменить `(token or WIKI_TOKEN)` / `(org_id or WIKI_ORG_ID)` на явную проверку `is None` (`WIKI_TOKEN if token is None else token`), чтобы `YandexWikiParser(token="", org_id="")` в юнит-тестах никогда не тянул реальный `.env` и не делал сетевые запросы в Yandex Wiki API.
     - Добавить тест в `bot_service/tests/test_wiki_parser.py` (при непустых `WIKI_TOKEN`/`WIKI_ORG_ID` явный `token="", org_id=""` даёт `is_available() == False`).
  2. **Разделение локальных проверок в `scripts/dev.py` (`check --site` / `check --auto`):**
     - `python scripts/dev.py check` — без изменений (пересборка `docs/dashboard.md` + полный `calc_service/tests` и `bot_service/tests`; используется в CI).
     - `python scripts/dev.py check --site` — пересборка `docs/dashboard.md` + только тесты сайта/контента/harness (`test_todo_files.py`, `test_dashboard.py`, `test_site_http.py`, `test_wp_content_sync.py`, `test_dev_check.py`, `test_check_*.py`, `test_mu_*.py`).
     - `python scripts/dev.py check --auto` — по изменённым файлам (`git status --porcelain` + `git diff --name-only main...HEAD`, если ветка ≠ `main`) выбирает нужные группы: всегда `dashboard` + `test_todo_files.py` + `test_dashboard.py`; при правках `site/`, `wp-mu-plugins/`, `scripts/check_*.py`, `scripts/wp_content_*`, `scripts/site_http.py`, `.cursor/skills/site-*` → сайт-группа; при правках `wp-plugin/` → `test_wp_plugin_forms.py` + `test_ezfc_*.py`; при правках `calc_service/` → полный `calc_service/tests`; при правках `bot_service/` → `bot_service/tests`; при правках `scripts/dev.py` или нераспознанных/общих файлов → полный `check`. Печатает, какие контуры выбраны.
     - Покрыть логику выбора контуров юнит-тестами в `calc_service/tests/test_dev_check.py`.
  3. **Ускорение HTTP-чекеров (`scripts/site_http.py` + `scripts/check_*.py`):**
     - Общий модуль `scripts/site_http.py`: `Accept-Encoding: gzip, deflate` с распаковкой, ретраи (3 попытки, timeout 30 с), без редиректов, параллельный обход `fetch_many(..., max_workers=4)` с сохранением исходного порядка.
     - Перевести `scripts/check_faq_and_facts.py`, `scripts/check_org_schema.py`, `scripts/check_rekvizity.py` на `site_http.py` и добавить флаг `--only <фильтр>` (повторяемый или через запятую — подстрока метки/URL/города) для быстрой проверки одного изменённого объекта. Формат вывода по умолчанию и коды возврата сохранить.
     - Покрыть юнит-тестами в `calc_service/tests/test_site_http.py` (gzip, порядок при параллельном обходе, ретраи/HTTP-ошибки, фильтрация `--only`).
  4. **Универсальный пакетный инструмент контента (`scripts/wp_content_sync.py` + `scripts/wp_content_apply.php`):**
     - Один SSH-вызов на всю операцию (передача PHP-скрипта и JSON-манифеста через stdin/`/tmp` без 10–15 отдельных `ssh`).
     - Режимы:
       - `push --post-id <id> [--file <html_path>] [--excerpt-file <path>] [--title …] [--metadesc …] [--focuskw …]` — обновление `post_content` / `post_excerpt` (`wp_update_post` с `wp_slash`) и/или Yoast-меты;
       - `replace --post-id <id> --pair old::new [...]` — точечные текстовые замены в существующем `post_content` (в т. ч. WPBakery / `porto_builder`) с жёсткими предохранителями: ровно 1 вхождение каждого `old`, проверка неизменности баланса открывающих/закрывающих шорткодов `[vc_…]` / `[/vc_…]` и `[porto_…]`;
       - `term --taxonomy product_cat --term-id <id> --file <html_path>` — обновление `description` рубрики с корректным снятием `wp_filter_kses` (как в `site-page-seo` п. 2.3);
       - `batch --manifest <json_path>` — пакетное применение списка операций (`push`, `replace`, `term`) за 1 SSH-вызов;
       - `restore --backup <путь-на-сервере>` — откат всех объектов из JSON-бэкапа + `wp cache flush`.
     - По умолчанию — **только `dry-run`** (показывает diff, число замен, проверку шорткодов, мета до/после; ничего не пишет).
     - С флагом `--apply`: сохраняет JSON-бэкап всех затрагиваемых объектов в `/tmp/wp-content-<тег>-<ГГГГММДД-ЧЧММ>.json`, применяет правки, сверяет записанное байт-в-байт (`match=yes`), запускает `wp yoast index` **только если менялась мета Yoast**, и один раз делает `wp cache flush`. Защита от случайной правки `prg…` товаров (отказ, если у `product` SKU начинается с `prg`/`dbp` без явного `--allow-supplier`).
     - Покрыть юнит-тестами в `calc_service/tests/test_wp_content_sync.py` (баланс шорткодов `[vc_…]`, 0/>1 совпадений в `replace`, запрет сломать шорткод, валидация `batch`-манифеста, сборка пакетов `dry-run` / `apply` / `restore`).
  5. **Актуализация регламента контента и матрицы проверок:**
     - `AGENTS.md` (соблюсти лимит ≤ 150 строк!): добавить `python scripts/dev.py check --auto` / `check --site` в таблицу команд и уточнить правило проверок по контурам (полный `make check` обязателен в CI и при правках ядра; для чисто контентных правок достаточно `check --site`).
     - `.cursor/skills/site-page-seo/SKILL.md`, `docs/site/access-tools.md`, `.cursor/rules/insain-site-autonomous.mdc`:
       - убрать мёртвый `wp litespeed-purge all` (на nginx стабильно `Got 400`);
       - добавить `--compressed` в команды `curl.exe`;
       - описать `wp_content_sync.py` как основной пакетный канал (1 SSH-вызов);
       - разрешить `wp_content_sync.py replace` (с `dry-run` и проверкой баланса `[vc_…]`) для точечных текстовых замен на WPBakery / `porto_builder` (структурные правки строк/колонок остаются через Browser MCP);
       - `wp yoast index` — только при CLI-правке меты Yoast; полный дамп БД `wp db export` — перед массовой (>3 объектов) или структурной правкой (меню/термы/опции), для 1–3 страниц хватает пообъектного бэкапа скрипта + ревизий WP; повторный Browser MCP/скриншот при чисто текстовой правке без смены разметки не обязателен.
     - `docs/agents/roles/analyst.md`, `docs/agents/workflow.md`:
       - закрепить облегчённый контентный цикл: согласование черновика текста с человеком *до* первой выкладки; повторная редактура текста уже принятой страницы/карточки без изменения кода и вёрстки — быстрый трек (`Reviewer: не нужен`, `dev.py check --site`, `Site ops: Grok 4.7` через `wp_content_sync.py`, проверка флагом `--only`);
       - правило разделения проверок: тесты/чекеры проверяют структурные инварианты (HTTP, `h1`, JSON-LD, реквизиты из `facts.md`, запреты), а не точные формулировки редакционного текста.
  6. **Каркас skill `.cursor/skills/site-woo-product/SKILL.md` (для G2 и предстоящей `ai-seo-ins-products`):**
     - Чёткий рецепт работы с ~63 карточками своей продукции `INS…` (`product_type=simple`, никогда не трогать `prg…`/`dbp…` и не трогать поля/формы ezFC `ezfc_form_id`):
       - чтение карточки и инвентаризация (`wp wc product` / `wp post`);
       - источники фактов: ориентир цены «от» — только из `calc_service` (`data/*.json` / API), факты — из `docs/site/facts.md` или владельца;
       - заголовки внутри описания — не выше `<h2>` (`<h1>` печатает Porto);
       - пакетная подготовка JSON-манифеста → согласование текстов с человеком до выкладки → `wp_content_sync.py batch` (`dry-run` → `--apply` с автобэкапом + `wp yoast index` + `wp cache flush`);
       - проверка после: `--compressed` (один `<h1>`, JSON-LD `Product`/`Offer`, title/description, отсутствие сырых шорткодов, smoke калькулятора на странице, если на карточке есть ezFC), откат через `wp_content_sync.py restore`.
     - Пометить статус каркаса: «подлежит обкатке на первой задаче `ai-seo-ins-products`».

- На проде (Site ops, `Grok 4.7`, только чтение / `dry-run` под `lock prod site-content-speedup`):
  - Проверить `php8.2 -l` для `scripts/wp_content_apply.php` на VDS (в `/tmp`, затем удалить).
  - Прогнать `scripts/wp_content_sync.py` в режиме `dry-run` (без `--apply`) на:
    - `push --post-id 2586923 --file site/pages/faq.html` (diff пустой);
    - `replace --post-id 5502 --pair "18 лет::18 лет"` (проверка баланса `[vc_…]` без записи);
    - `batch` с 1 карточкой `INS` и 1 рубрикой `product_cat` (только `dry-run`, убедиться, что `post_modified` в БД не изменился и защита `prg` срабатывает на тестовом `prg`-ID).
  - Замерить время выполнения `scripts/check_faq_and_facts.py` (целиком и `--only faq`), `scripts/check_org_schema.py` и `scripts/check_rekvizity.py` на живом https://insain.ru и зафиксировать до/после в «Результат».

## Файлы

- `bot_service/wiki_parser.py`
- `bot_service/tests/test_wiki_parser.py`
- `scripts/dev.py`
- `scripts/site_http.py`
- `scripts/check_faq_and_facts.py`
- `scripts/check_org_schema.py`
- `scripts/check_rekvizity.py`
- `scripts/wp_content_sync.py`
- `scripts/wp_content_apply.php`
- `calc_service/tests/test_dev_check.py`
- `calc_service/tests/test_site_http.py`
- `calc_service/tests/test_wp_content_sync.py`
- `AGENTS.md`
- `docs/agents/roles/analyst.md`
- `docs/agents/workflow.md`
- `docs/site/access-tools.md`
- `.cursor/rules/insain-site-autonomous.mdc`
- `.cursor/skills/site-page-seo/SKILL.md`
- `.cursor/skills/site-woo-product/SKILL.md`
- `todo/site-content-speedup.md`
- Общий файл (править на `main` при закрытии): `todo/EPIC-site-content.md`.

## Не-scope

- Серверный страничный кэш nginx (`fastcgi_cache`, `T13` / `ai-seo-perf-assets`) и оптимизация скриптов/CSS WordPress.
- Skills `site-menu-terms-theme` и `site-media` (заводятся перед Волной 2 `EPIC-ai-seo`, чтобы не писать инструкции в вакууме).
- Правка `docs/vision.md` (файл меняет только владелец; обновление счётчика G2 `0 из 4` записать в «Найдено вне scope»).
- Изменение боевых страниц, товаров, меню, рубрик и форм ezFC (в этой задаче прод только на чтение / `dry-run`).
- Настройка локального `~/.ssh/config` (`ControlMaster` в Windows OpenSSH не поддерживается).
- Изменение `.github/workflows/check.yml` (в CI остаётся полный `make check`).

## Критерии приёмки

- [ ] `python -m pytest bot_service/tests -q --tb=short --disable-warnings` — код 0, 82+ passed, выполняется за < 15 с (без сетевых походов в Yandex Wiki API при `token=""`).
- [ ] `python scripts/dev.py check --site` — код 0, выполняется за < 15 с, пересобирает `docs/dashboard.md`.
- [ ] `python scripts/dev.py check --auto` — код 0, печатает выбранные контуры и покрыт тестами в `calc_service/tests/test_dev_check.py`.
- [ ] `python -m pytest calc_service/tests/test_dev_check.py calc_service/tests/test_site_http.py calc_service/tests/test_wp_content_sync.py calc_service/tests/test_check_faq_and_facts.py calc_service/tests/test_check_rekvizity.py calc_service/tests/test_mu_org_schema.py -q --tb=short` — код 0, все тесты зелёные.
- [ ] `(Get-Content AGENTS.md).Count` — не больше 150 строк.
- [ ] `Select-String -Path .cursor\skills\site-page-seo\SKILL.md,.cursor\rules\insain-site-autonomous.mdc -Pattern "litespeed-purge"` — 0 совпадений.
- [ ] `Test-Path .cursor\skills\site-woo-product\SKILL.md` — `True`, содержит шаги `dry-run`, `batch`, `restore`, запрет на `prg…` и на касание `ezfc_form_id`, правило `<h2>` и источник цен из `calc_service`.
- [ ] (Site ops, `dry-run`) `php8.2 -l` на VDS — `No syntax errors detected`; `wp_content_sync.py` в `dry-run` на `2586923` (`/faq/`), `5502`, 1 карточке `INS` и 1 рубрике `product_cat` — код 0, `post_modified` в БД не изменился; попытка на `prg`-товаре без `--allow-supplier` возвращает отказ.
- [ ] (Site ops, живой замер) `python scripts/check_faq_and_facts.py`, `python scripts/check_faq_and_facts.py --only faq`, `python scripts/check_org_schema.py`, `python scripts/check_rekvizity.py` — код 0 у всех, время каждого прогона зафиксировано в «Результат» (полный чекер ≤ 30 с, `--only faq` ≤ 10 с).

## Проверки

- [ ] `make check` (или `python scripts/dev.py check`) — зелёный вывод (ожидается ~1–1.5 мин вместо ~4 мин)
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: только чтение и `dry-run` в сессии Site ops (запись в БД не выполняется); будущие риски пакетной записи и `replace` на WPBakery закрываются `dry-run` по умолчанию, проверкой ровно 1 вхождения и баланса `[vc_…]`, защитой SKU `prg`/`dbp`, автобэкапом в `/tmp/` и командой `restore`.
- Цены: нет.
- Формы: нет (ezFC не затрагиваются; в `site-woo-product` явный запрет трогать `ezfc_form_id`).

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату
[docs/agents/workflow.md](../docs/agents/workflow.md). Замечания ревью — ниже, в «Ревью N».

2026-12-03 — Analyst, Gemini 4 Neon — поставлена задача по результатам глубокого анализа скорости контента и тестов (`bot_service/wiki_parser.py`, `check --site/--auto`, `site_http.py`, пакетный `wp_content_sync`, регламент и каркас `site-woo-product`), пересечений `## Файлы` с активными задачами нет — дальше Implementer (через Orchestrator)

## Найдено вне scope

- В `docs/vision.md` счётчик G2 всё ещё «0 из 4», хотя skill `site-page-seo` уже обкатан на 3 задачах (`ai-seo-h1-structure`, `ai-seo-rekvizity-geo`, `ai-seo-faq-and-facts`); обновить при ревизии `vision.md` владельцем.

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
