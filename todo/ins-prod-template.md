# ins-prod-template

Статус: заблокировано: ждёт todo/ins-price-matrix.md
Сложность: высокая
Implementer: Gemini 4 Hydrogen High
Reviewer: Grok 4.7
Site ops: Opus 5.5
Почему: новый визуальный шаблон карточек впервые на проде и правка skill site-woo-product (правила для агентов)

## Цель

Вкладка «Описание» у трёх карточек `INS…` — пазлы `2586792`, закатные значки `4818` (с калькулятором и блоком матрицы из `ins-price-matrix`) и шоколад 5 г `5610` (без калькулятора) — оформлена в едином стиле `.ins-prod-*` и написана целиком для человека: сетка характеристик 2×3, короткое живое описание, аккордеон FAQ, компактный блок скидок/оплаты/доставки. В видимом тексте нет дат расчёта, упоминаний API/ИИ и голых таблиц; машиночитаемый слой невидим. Skill `site-woo-product` и `check_ins_products.py` переведены на новый шаблон, чтобы массовая волна шла по нему.

## Контекст и ссылки

- `BACKLOG.md`, «Решение владельца» → 04.12.2026, пункт 3 — каркас вкладки «Описание» (ориентир сетки — `gprint.ru`); там же причина отката пилота `ai-seo-ins-products`.
- `.cursor/skills/site-woo-product/SKILL.md` — текущий шаблон карточки (шаг 1), манифест `batch`, проверки и `restore`.
- `scripts/check_ins_products.py` и `calc_service/tests/test_check_ins_products.py` — текущие структурные проверки (требование `<table>`).
- `site/products/ins-pilot-audit.json` — исходное состояние пилотных карточек (`ezfc_form_id`, `[porto_block name="getprice"]`, вкладки `custom_tab_*`).
- `wp-mu-plugins/insain-product-schema.php` — `Offer`/`AggregateOffer`; для `5610` — `Offer` по `_insain_price_from` из подтверждённой `_price`.
- `docs/site/facts.md` — скидки, оплата, доставка, самовывоз (только подтверждённое).
- `docs/site/access-tools.md`, «mu-plugins» — выкладка mu-plugin.
- Остальное не открывать.

## Scope

- В git (Implementer):
  1. `wp-mu-plugins/insain-product-layout.php` — только стили `.ins-prod-*`, без JS, подключаются инлайн только на single product со SKU `INS…`:
     - `.ins-prod-specs` — 6 карточек характеристик сеткой 2×3 (≤ 768 px — одна колонка): иконка/заголовок + значение (материал, размеры/формат, нанесение, тираж, срок, упаковка/доставка — по изделию);
     - `.ins-prod-about` — описание 2–3 абзаца;
     - `.ins-prod-faq` — аккордеон на `<details>/<summary>`, 4–6 вопросов;
     - `.ins-prod-order` — компактный блок скидок, оплаты (`/payment/`) и доставки (`/shipment/`);
     - визуально согласован с блоком `.ins-pm-*` из `ins-price-matrix` (шрифты, отступы, цвета темы Porto).
  2. `site/products/templates/ins-prod.html` — эталонный каркас HTML двух вариантов (с калькулятором — без таблицы цен в тексте, цены показывает блок матрицы; без калькулятора — с кнопкой `getprice` в отрывке, без цены в тексте, если `_price` не подтверждена) с плейсхолдерами и комментарием, какие поля откуда.
  3. `scripts/check_ins_products.py` + `calc_service/tests/test_check_ins_products.py`:
     - снять требование `<table>`; требовать `.ins-prod-specs` ровно с 6 элементами, 4–6 `<details>` в `.ins-prod-faq`, ссылки `/payment/` и `/shipment/`;
     - запреты в видимом тексте описания (без JSON-LD и `<script>`): `API`, `/api/v1`, `ИИ`, «нейросет», «агент», даты `дд.мм.гггг`, «дата расчёта», `<table>` внутри `.ins-prod-*`;
     - для карточек с `calc_slug` — блок `ins-pm` на странице выше `woocommerce-tabs` (режим проверки прода);
     - тест падает на старом пилотном формате (фикстура с таблицей, датой и текстом про API).
  4. `.cursor/skills/site-woo-product/SKILL.md` — шаг 1 переписан под каркас `ins-prod.html`: убрать таблицу характеристик/цен, дату расчёта, подсказку про API для ИИ-агентов; для калькуляторных карточек цены — только блок матрицы и `AggregateOffer` из неё (`_insain_calc_slug`), для не-калькуляторных — `Offer` из подтверждённой `_price` или только `getprice` без цены в schema; согласование текста с человеком до выкладки — без изменений.
  5. `docs/site/access-tools.md` — новый mu-plugin в списке.
- На проде (Site ops, под `python scripts/dev.py lock acquire prod ins-prod-template`):
  1. Черновики HTML трёх карточек по каркасу (факты — из карточки, `docs/site/facts.md` и `calc_service`; FAQ — реальные вопросы клиентов) — согласовать текст с человеком через `AskQuestion` **до** выкладки.
  2. Выкладка `insain-product-layout.php` по `docs/site/access-tools.md`, `php8.2 -l` до и после.
  3. `wp_content_sync.py batch` по манифесту трёх карточек: dry-run → `--apply`; путь бэкапа `/tmp/wp-content-….json` — в отчёт. `[porto_block name="getprice"]` в отрывке `5610` сохраняется; для `5610` — `_insain_price_from` только из подтверждённой `_price`, иначе без цены.
  4. Скриншоты трёх карточек на 1440 и 390 px (вкладка «Описание» раскрыта, один пункт FAQ раскрыт) — приёмка человеком.

## Файлы

- `wp-mu-plugins/insain-product-layout.php`
- `site/products/templates/ins-prod.html`
- `scripts/check_ins_products.py`
- `calc_service/tests/test_check_ins_products.py`
- `.cursor/skills/site-woo-product/SKILL.md`
- `docs/site/access-tools.md`

## Не-scope

- Блок матрицы цен, эндпоинт и `deploy.sh` — `todo/ins-price-matrix.md`.
- Массовая волна (~58 карточек `INS…`), карточка `3141` (металлические значки) — в волне по обновлённому skill.
- `FAQPage` на карточках, `/llms.txt`.
- Калькулятор магнитов ПВХ (`4887`), дубли SKU `INS…`.
- Формы ezFC, `ezfc_form_id`, `_price`, вкладки «Требования к макету» (`custom_tab_*`) — сохраняются как есть.

## Критерии приёмки

Каждый пункт — команда и ожидаемый результат.
Скрипт через `@'…'@ | python -` в PowerShell 5.1 — первой строкой `$OutputEncoding = New-Object System.Text.UTF8Encoding $false`, иначе кириллица в нём станет `?`.

- [ ] `python -m pytest calc_service/tests/test_check_ins_products.py -q` — все `passed`, в том числе тест, падающий на старом пилотном формате.
- [ ] `python scripts/check_ins_products.py --manifest <manifest.json> --check-draft` — три черновика проходят.
- [ ] `python scripts/check_ins_products.py --manifest <manifest.json>` (по проду) — три карточки `OK`: HTTP 200, один `<h1>`, `.ins-prod-specs` из 6, 4–6 `<details>`, нет запрещённых слов и дат, у `2586792`/`4818` блок `ins-pm` выше `woocommerce-tabs`.
- [ ] `python scripts/check_org_schema.py` — без регрессий; JSON-LD `5610` — `Offer` по подтверждённой цене или без `Product`, без фейковой цены.
- [ ] `sudo -u www-data wp post meta get <id> ezfc_form_id` для `2586792`/`4818` — `79`/`12`; smoke расчёта формы проходит; у `5610` в `post_excerpt` есть `[porto_block name="getprice"]`.
- [ ] Скриншоты трёх карточек на 1440 и 390 px — принято человеком через `AskQuestion`.

## Проверки

- [ ] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: контент трёх карточек и новые стили на страницах `INS…`. Откат: `wp_content_sync.py restore --backup <путь> --apply`; mu-plugin — `rename` в `.disabled`.
- Цены: нет; цифры в тексте не пишутся (калькуляторные — блок матрицы).
- Формы: нет; форма ezFC в summary и `ezfc_form_id` не трогаются.

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату
[docs/agents/workflow.md](../docs/agents/workflow.md). Замечания ревью — ниже, в «Ревью N».

- 2026-12-04 — Analyst, Opus 5.5 — задача оформлена по решению владельца 04.12.2026; приёмка на `2586792`, `4818`, `5610`; ждёт `ins-price-matrix` — дальше Implementer после `close ins-price-matrix`

## Найдено вне scope

-

## Результат

- Ветка, PR или коммит:
- Период: <ГГГГ-ММ-ДД — ГГГГ-ММ-ДД>
- Часы человека: <оценка 3 ч — 1 ч на коммит задачи | N ч факт>
- Работа агентов: <N сессий; модели>
- Было / стало: <одна строка с числами — для docs/history/log.md>
- Сделано:
- Чем проверено:
- Не сделано и почему:
- Требуется решение:
