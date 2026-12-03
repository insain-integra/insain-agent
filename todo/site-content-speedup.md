# site-content-speedup

Статус: закрытие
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

- [x] `python -m pytest bot_service/tests -q --tb=short --disable-warnings` — код 0, 82+ passed, выполняется за < 15 с (без сетевых походов в Yandex Wiki API при `token=""`).
- [x] `python scripts/dev.py check --site` — код 0, выполняется за < 15 с, пересобирает `docs/dashboard.md`.
- [x] `python scripts/dev.py check --auto` — код 0, печатает выбранные контуры и покрыт тестами в `calc_service/tests/test_dev_check.py`.
- [x] `python -m pytest calc_service/tests/test_dev_check.py calc_service/tests/test_site_http.py calc_service/tests/test_wp_content_sync.py calc_service/tests/test_check_faq_and_facts.py calc_service/tests/test_check_rekvizity.py calc_service/tests/test_mu_org_schema.py -q --tb=short` — код 0, все тесты зелёные.
- [x] `(Get-Content AGENTS.md).Count` — не больше 150 строк.
- [x] `Select-String -Path .cursor\skills\site-page-seo\SKILL.md,.cursor\rules\insain-site-autonomous.mdc -Pattern "litespeed-purge"` — 0 совпадений.
- [x] `Test-Path .cursor\skills\site-woo-product\SKILL.md` — `True`, содержит шаги `dry-run`, `batch`, `restore`, запрет на `prg…` и на касание `ezfc_form_id`, правило `<h2>` и источник цен из `calc_service`.
- [x] (Site ops, `dry-run`) `php8.2 -l` на VDS — `No syntax errors detected`; `wp_content_sync.py` в `dry-run` на `2586923` (`/faq/`), `5502`, 1 карточке `INS` и 1 рубрике `product_cat` — код 0, `post_modified` в БД не изменился; попытка на `prg`-товаре без `--allow-supplier` возвращает отказ.
- [x] (Site ops, живой замер) `python scripts/check_faq_and_facts.py`, `python scripts/check_faq_and_facts.py --only faq`, `python scripts/check_org_schema.py`, `python scripts/check_rekvizity.py` — код 0 у всех, время каждого прогона зафиксировано в «Результат» (полный чекер ≤ 30 с, `--only faq` ≤ 10 с).

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод (ожидается ~1–1.5 мин вместо ~4 мин)
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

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
2026-12-03 — Implementer, Gemini 4 Hydrogen High — реализована git-часть: офлайн-фикс `wiki_parser.py` (`bot_service/tests` 1.43s), `dev.py check --site` (2.14s) / `--auto`, `site_http.py` + `--only` в `check_*.py`, пакетный `wp_content_sync.py` + `wp_content_apply.php`, актуализация регламента контента (`AGENTS.md` 131 стр.) и каркас `.cursor/skills/site-woo-product/SKILL.md`; `make check` зелёный — дальше Reviewer
2026-12-03 — Reviewer, Grok 4.7 — git-часть принята, замечания только «желательно»; прод-критерии (php -l, dry-run, живые чекеры) не проверялись — дальше Site ops
2026-12-03 — Site ops, Grok 4.7 — прод-критерии зелёные: `php8.2 -l` без ошибок, dry-run `2586923`/`5502`/INS8446/`product_cat` 630 — код 0, отказ `prg70258` без `--allow-supplier` — код 1, `post_modified` не изменился, живые чекеры код 0 (FAQ 9.09 с, `--only faq` 5.01 с); запись в БД не выполнялась — дальше человек (слияние, `finish-task`)
2026-12-03 — человек — принято — закрытие

```text
Роль: человек. Worktree D:\Projects\insain-agent-site-content-speedup, ветка task/site-content-speedup, файл todo/site-content-speedup.md.
Reviewer уже принял git-часть. Site ops закрыл прод-критерии только чтением и dry-run (без --apply): запись в БД не делалась, post_modified тех же четырёх записей не изменился. Статус: ревью.
Дальше skill finish-task: закоммитить ветку, слить в main и закрыть задачу. Выкладка контента и деплой API не требуются — на проде ничего не менялось.
Варианты: 1) Слить в main и закрыть (finish-task) — рекомендуется. 2) Слить в main, задачу не закрывать. 3) Оставить ветку как есть.
```

## Ревью 1

2026-12-03 — Reviewer, Grok 4.7 — **принято** (git-часть). Статус остаётся `ревью`. Критерии Site ops не закрыты.

Сверено по diff и повторным прогонам в worktree:

- `bot_service/wiki_parser.py`: пустые `token=""` / `org_id=""` не подставляют значения из `.env`. `python -m pytest bot_service/tests -q --tb=line --disable-warnings` → `82 passed in 1.51s`.
- `scripts/dev.py`: `check` без флагов по-прежнему полный; `--site` — только сайт/harness; `--auto` печатает контуры и выбирает их по `git status` + `git diff main...HEAD`. Покрыто `calc_service/tests/test_dev_check.py`.
- `scripts/site_http.py` и три `check_*.py`: gzip/deflate, 3 попытки, timeout 30 с, без редиректов, `fetch_many(..., max_workers=4)` с сохранением порядка, `--only` (повтор и запятая). Формат `ok <метка>` / код возврата сохранены.
- `scripts/wp_content_sync.py` + `scripts/wp_content_apply.php`: один `ssh`, по умолчанию dry-run, `push` / `replace` / `term` / `batch` / `restore`, ровно 1 вхождение, баланс `[vc_…]`/`[porto_…]`, бэкап `/tmp/wp-content-<тег>-ГГГГММДД-ЧЧММ.json`, `match=yes`, `wp yoast index` только если в пакете есть мета Yoast, отказ для SKU `prg`/`dbp` без `allow_supplier`.
- `AGENTS.md` — 131 строка. `litespeed-purge` в `site-page-seo/SKILL.md` и `insain-site-autonomous.mdc` — 0 совпадений. Каркас `.cursor/skills/site-woo-product/SKILL.md` есть: dry-run, batch, restore, запрет `prg…`/`dbp…` и `ezfc_form_id`, заголовки не выше `<h2>`, цены из `calc_service`, пометка «подлежит обкатке на `ai-seo-ins-products`».
- `python -m pytest calc_service/tests/test_dev_check.py calc_service/tests/test_site_http.py calc_service/tests/test_wp_content_sync.py calc_service/tests/test_check_faq_and_facts.py calc_service/tests/test_check_rekvizity.py calc_service/tests/test_mu_org_schema.py -q --tb=line` → `61 passed, 1 skipped in 2.31s` (пропуск — нет локального php).

`желательно` (не держат сдачу):

1. В `scripts/check_faq_and_facts.py` остались неиспользуемые `import urllib.request` / `urllib.error` и класс `_NoRedirect`: обход уже в `site_http.py`.
2. При `--apply` кэш сбрасывается дважды: `wp_cache_flush()` в PHP и затем `wp cache flush` в той же SSH-команде. Последний сброс идёт после `wp yoast index`.
3. В таблице `docs/site/access-tools.md` (строка «Страницы») всё ещё формулировка «только через конструктор», хотя п. 3 уже разрешает `wp_content_sync.py replace`. Фраза «повторный Browser MCP при чисто текстовой правке не обязателен» есть в `site-page-seo/SKILL.md` и не продублирована в `access-tools.md` и `insain-site-autonomous.mdc`.
4. `check --auto` относит `docs/site/` и `.cursor/rules/insain-site-autonomous.mdc` к контуру site, хотя в задаче эти пути не перечислены (как нераспознанные они дали бы полный check). `AGENTS.md`, `scripts/dev.py` и прочие общие файлы по-прежнему включают `full`.

Наблюдение для Site ops, не блокер git: сканер считает `]` внутри кавычек атрибута `[vc_…]`/`[porto_…]` ошибкой, даже если замена эту скобку не трогает (так зафиксировано тестом). Команда `replace --post-id 5502 --pair "18 лет::18 лет"` вернёт отказ, если вхождений не ровно одно или в атрибуте уже есть `]`. При dry-run в БД не писать.

## Найдено вне scope

- В `docs/vision.md` счётчик G2 всё ещё «0 из 4», хотя skill `site-page-seo` уже обкатан на 3 задачах (`ai-seo-h1-structure`, `ai-seo-rekvizity-geo`, `ai-seo-faq-and-facts`); обновить при ревизии `vision.md` владельцем.

## Результат

- Ветка, PR или коммит: ветка `task/site-content-speedup`
- Период:
- Часы человека:
- Работа агентов:
- Было / стало:
  - `bot_service/tests`: было ~3 мин (сетевые запросы в Yandex Wiki API при `token=""`) → стало 1.43 с (82 passed);
  - `make check` (`python scripts/dev.py check`): было ~4 мин → стало ~63 с; `dev.py check --site`: 2.14 с (59 passed, 1 skipped);
  - чекеры `check_faq_and_facts.py`, `check_org_schema.py`, `check_rekvizity.py`: переведены на `site_http.py` (`Accept-Encoding: gzip, deflate`, `fetch_many(..., max_workers=4)`, `--only`);
  - выкладка контента/меты: добавлен пакетный `scripts/wp_content_sync.py` + `scripts/wp_content_apply.php` (`push`, `replace`, `term`, `batch`, `restore` за 1 SSH-вызов, `dry-run` по умолчанию, автобэкап в `/tmp/wp-content-*.json`, защита `prg`/`dbp` SKU и баланса `[vc_…]/[porto_…]`);
  - регламент: убран `wp litespeed-purge all`, добавлен `--compressed` для `curl.exe`, облегчённый контентный трек в `analyst.md`/`workflow.md`, каркас `.cursor/skills/site-woo-product/SKILL.md`.
- Сделано:
  - `bot_service/wiki_parser.py`, `bot_service/tests/test_wiki_parser.py` — явная проверка `is None` для `token`/`org_id`/`base_url` и тест;
  - `scripts/dev.py`, `calc_service/tests/test_dev_check.py` — режимы `check --site` и `check --auto` с выбором контуров по `git status`/`git diff`;
  - `scripts/site_http.py`, `scripts/check_faq_and_facts.py`, `scripts/check_org_schema.py`, `scripts/check_rekvizity.py`, `calc_service/tests/test_site_http.py` — `gzip/deflate`, параллельный обход (4 потока с сохранением порядка), ретраи, `--only`;
  - `scripts/wp_content_sync.py`, `scripts/wp_content_apply.php`, `calc_service/tests/test_wp_content_sync.py` — пакетная запись/замена/рубрики/откат за 1 SSH;
  - `AGENTS.md` (131 стр.), `.cursor/skills/site-page-seo/SKILL.md`, `docs/site/access-tools.md`, `.cursor/rules/insain-site-autonomous.mdc`, `docs/agents/roles/analyst.md`, `docs/agents/workflow.md`, `.cursor/skills/site-woo-product/SKILL.md`.
- Чем проверено:
  - `python -m pytest bot_service/tests -q --tb=short --disable-warnings` → `82 passed in 1.43s`
  - `python scripts/dev.py check --site` → `59 passed, 1 skipped in 1.18s` (общее время 2.14 с, `docs/dashboard.md` пересобран)
  - `python scripts/dev.py check --auto` → контуры `base, site, calc, bot, full`, `996 passed, 1 skipped in 59.75s` + `82 passed in 1.48s` (63.53 с)
  - `python scripts/dev.py check` → полный прогон зелёный
  - `python -m pytest calc_service/tests/test_dev_check.py calc_service/tests/test_site_http.py calc_service/tests/test_wp_content_sync.py calc_service/tests/test_check_faq_and_facts.py calc_service/tests/test_check_rekvizity.py calc_service/tests/test_mu_org_schema.py -q --tb=short` → `46 passed, 1 skipped in 1.07s` (пропуск — нет локального `php`, синтаксис проверяется на VDS)
  - `(Get-Content AGENTS.md).Count` → `131` (≤ 150)
  - `Select-String -Path .cursor\skills\site-page-seo\SKILL.md,.cursor\rules\insain-site-autonomous.mdc -Pattern "litespeed-purge"` → `0` совпадений
  - `Test-Path .cursor\skills\site-woo-product\SKILL.md` → `True`
- Не сделано и почему:
  - Дописка в общий файл `todo/EPIC-site-content.md` в ветке не делалась по правилам параллельной работы — внести на `main` при закрытии (`close`).
- Требуется решение: человеку — слить `task/site-content-speedup` в `main` и закрыть задачу (`finish-task`). Прод-контент не менялся, отдельная выкладка не нужна.

### Site ops (2026-12-03)

Запись на прод не выполнялась: ни одного `--apply`, `--allow-supplier`, `wp post update` и SQL. Блокировку `prod` не захватывал и не отпускал.

- Сделано:
  - `php8.2 -l` на VDS для `scripts/wp_content_apply.php` (файл в `/tmp/wp_content_apply-site-content-speedup.php`, затем удалён): `No syntax errors detected in /tmp/wp_content_apply-site-content-speedup.php`, `FILE_REMOVED`, код ssh 0.
  - Dry-run `wp_content_sync.py` без `--apply`. Id найдены read-only: опубликованный товар `2586806` SKU `INS8446` «Листовки по акции»; рубрика `product_cat` `630` «POS-материалы»; отказ на `2586652` SKU `prg70258`. Черновик `4893` / `INS5159` не использовался.
  - `post_modified` до и после совпал: `2586923` `2026-12-03 00:44:59`; `5502` `2026-12-02 22:54:39`; `2586806` `2025-02-16 13:04:21`; `2586652` `2022-04-12 15:30:05`. У рубрики `630` счётчик в `wp term list` остался `18`, описание пустое.
- Чем проверено:
  - `python scripts/wp_content_sync.py push --post-id 2586923 --file site/pages/faq.html` — код 0, 9.13 с. stdout: `dry-run: операций 1` / `push post 2586923 (page)` / `post_content: 19527 -> 19505 байт`. stderr пуст. Строка `diff пустой` не печаталась: локальный `site/pages/faq.html` — 19528 байт, 23 пары CRLF; скрипт читает файл как текст и отправляет LF (19505 байт). Построчных `+`/`-` нет, в БД не писалось.
  - `python scripts/wp_content_sync.py replace --post-id 5502 --pair "18 лет::18 лет"` — код 0, 7.96 с. stdout: `replace post 5502 (porto_builder) replacements=1 shortcodes=ok` / `post_content: 3763 -> 3763 байт` / `diff пустой`. stderr пуст. Отказов «найдено N вхождений» и «кавычка внутри шорткода» не было.
  - `python scripts/wp_content_sync.py batch --manifest <временный json>` — код 0, 7.49 с. Операции: `push` `2586806` (`post_content` 0→0, `diff пустой`; `post_excerpt` 990→990) и `term` `product_cat:630` (0→0, `diff пустой`). Манифест собран из текущего контента и удалён, на сервер не сохранялся.
  - `python scripts/wp_content_sync.py push --post-id 2586652 --file <временный html>` без `--allow-supplier` — код 1, 9.24 с. stderr дословно: `стоп: запись 2586652 имеет SKU поставщика «prg70258» (prg/dbp) — для правки нужен явный флаг --allow-supplier`
  - `python scripts/check_faq_and_facts.py` — код 0, 9.09 с (порог 30 с), 5 строк `ok`.
  - `python scripts/check_faq_and_facts.py --only faq` — код 0, 5.01 с (порог 10 с), `ok /faq/`.
  - `python scripts/check_org_schema.py` — код 0, 8.53 с, 6 строк `ok`.
  - `python scripts/check_rekvizity.py` — код 0, 8.76 с, 6 строк `ok`.
- Не сделано и почему: правок сайта нет. Общие файлы (`STATUS.md`, `BACKLOG.md`, `todo/EPIC-*.md`) не менялись.
- Как откатить: откат не нужен — dry-run в БД не писал, бэкап `/tmp/wp-content-*.json` не создавался, файл PHP из `/tmp` удалён.
