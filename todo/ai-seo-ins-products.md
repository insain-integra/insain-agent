# ai-seo-ins-products

Статус: черновик
Сложность: высокая
Implementer: Gemini 4 Hydrogen High
Reviewer: Grok 4.7
Site ops: Opus 5.5
Почему: первая обкатка каркаса skill `site-woo-product` на боевых карточках `INS…`, реализация разметки `Product`/`Offer` без поломки ezFC и доводка skill под массовую волну на `Grok 4.7`.

## Цель

На https://insain.ru обкатан шаблон и процесс наполнения карточек своей продукции WooCommerce (`SKU INS…`, `product_type=simple`) на пилотной группе из 3–5 опубликованных карточек (2–3 калькуляторные с `ezfc_form_id` и 1–2 не-калькуляторные без формы): каждая пилотная карточка содержит структурированное описание (заголовки не выше `<h2>`), таблицу характеристик, подтверждённый ориентир цены «от», заполненные Yoast `title`/`description`/`focuskw` и валидную JSON-LD разметку `Product`/`Offer`, без изменений в формах ezFC (`ezfc_form_id`) и без касания каталога поставщиков `prg…`/`dbp…`. По итогам пилота каркас `.cursor/skills/site-woo-product/SKILL.md` доведён до рабочего skill для последующей массовой задачи на оставшиеся ~57–59 карточек `INS…`.

## Контекст и ссылки

- `todo/EPIC-ai-seo.md` — Волна 1, пункт `ai-seo-ins-products` (`T06`).
- `todo/EPIC-site-content.md` — обкатка каркаса skill `site-woo-product`.
- `.cursor/skills/site-woo-product/SKILL.md` — пошаговый порядок инвентаризации, `wp_content_sync.py batch`, проверок и отката.
- `docs/site/content-inventory.md` — раздел «WooCommerce → 1. Своя продукция, SKU `INS`» (62 опубликованные + 1 черновик-шаблон ID 4893 `INS5159`).
- `docs/site/forms.md` — соответствие URL карточек, форм ezFC и slug API.
- `docs/site/facts.md` — подтверждённые факты компании (доставка, оплата, офисы, скидки, мин. тираж); цифры и адреса брать только отсюда.
- `docs/site/access-tools.md` — правила безопасности контента и выкладки `wp-mu-plugins/`.
- `insain-ru-ai-audit.md` — раздел T06 и шаблон карточки / `Product` + `Offer` (как структурный ориентир; цифры и адреса из аудита не брать).
- `wp-mu-plugins/insain-org-schema.php` и `scripts/check_org_schema.py` — образец дописывания JSON-LD в граф Yoast и структурного чекера.
- `scripts/wp_content_sync.py` и `scripts/wp_content_apply.php` — пакетная запись и откат.
- Остальное не открывать.

## Scope

- **Шаг 0 — Инвентаризация (Site ops, только чтение, под `lock prod`):**
  - Снять с прода список всех опубликованных `product` с SKU `INS…` (исключая черновик ID 4893 `INS5159`): `ID`, `SKU`, `post_title`, `permalink`, `ezfc_form_id`, `_price`/`_regular_price`, наличие описания/отрывка и Yoast-меты.
  - Снять `curl.exe --compressed` 2–3 карточек (с `ezfc_form_id` и без), чтобы зафиксировать текущий JSON-LD (`Product`/`Offer`) от WooCommerce/Yoast.
  - По результатам инвентаризации отобрать 3–5 пилотных карточек: 2–3 калькуляторные (включая минимум 1 на боевом API, например пазлы `kalkulyator-pazlov`, и 1–2 с портом в `calc_service`) + 1–2 не-калькуляторные (в т. ч. карточку без `_price`, например «Магниты ПВХ»).

- **В git (Implementer):**
  - Зафиксировать структуру карточки `INS…` (первый абзац с сутью, материалом, тиражом, сроком и ориентиром «от»; таблица характеристик `<table>`; блок заказа/доставки со ссылками на `/payment/` и `/shipment/`; заголовки не выше `<h2>`; Yoast `title`, `metadesc`, `focuskw`).
  - Подготовить HTML-контент и манифест `site/products/ins-pilot-manifest.json` для 3–5 пилотных карточек. Источники цен «от»:
    - калькуляторные карточки — расчёт через `calc_service` (зафиксировать входные параметры и дату расчёта);
    - не-калькуляторные карточки — из `_price` WooCommerce, если цена задана и актуальна; если цены нет — остановиться с `заблокировано: человек` (`AskQuestion`) и запросить ориентир у владельца (выдумывать цены запрещено).
  - Согласовать черновики текстов, таблицы и ориентиры цен пилотных карточек с человеком через `AskQuestion` **до** выкладки на прод.
  - Если WooCommerce/Yoast не отдают валидный `Product` + `Offer`/`AggregateOffer` (`priceCurrency: RUB`, цена «от», `availability: https://schema.org/PreOrder`, `seller: @id #organization`, `sku`, `brand: Инсайн`) без изменения `_price` у калькуляторных товаров:
    - добавить `wp-mu-plugins/insain-product-schema.php` (по образцу `insain-org-schema.php`), который дописывает/дополняет `Product` и `Offer`/`AggregateOffer` только для `INS…` из отдельного мета-поля ориентира (не трогая `_price` WooCommerce и формы ezFC);
    - при необходимости расширить `scripts/wp_content_sync.py` (и тесты) для поддержки этого мета-поля в `batch` с автобэкапом и `restore`.
  - Добавить структурный чекер `scripts/check_ins_products.py` (через `scripts/site_http.py`, поддержка `--only`, без привязки к точным формулировкам редакционного текста) и юнит-тесты `calc_service/tests/test_check_ins_products.py`.
  - Доработать `.cursor/skills/site-woo-product/SKILL.md`: снять статус «каркас», зафиксировать проверенный шаблон, работу с `Product`/`Offer`, порядок `check_ins_products.py` и требования для массовой волны на `Grok 4.7`.

- **На проде (Site ops, под `lock prod`, после слияния в `main`):**
  - При наличии `wp-mu-plugins/insain-product-schema.php` — выложить по `docs/site/access-tools.md` (`scp` → `php8.2 -l` → `copy` в `mu-plugins/` → `php8.2 -l` → `curl` 200).
  - Снять замер до (`curl.exe --compressed`) по пилотным URL; при правке `>3` карточек дополнительно сделать дамп БД `/tmp/insain-db-ai-seo-ins-products-<ГГГГММДД-ЧЧММ>.sql`.
  - Применить `site/products/ins-pilot-manifest.json` через `python scripts/wp_content_sync.py batch` (`dry-run` → `--apply`), сохранить путь автобэкапа `/tmp/wp-content-*.json` в отчёт.
  - Прогнать `python scripts/check_ins_products.py`, проверить smoke калькулятора на каждой пилотной карточке с `ezfc_form_id`, убедиться, что `ezfc_form_id` не изменился.

## Файлы

- `site/products/ins-pilot-manifest.json` и `site/products/*.html` (пилотные карточки и инвентаризационная сводка `site/products/ins-inventory.json`, если сохраняется в git)
- `wp-mu-plugins/insain-product-schema.php` (если требуется для `Product`/`Offer`)
- `scripts/wp_content_sync.py` и `calc_service/tests/test_wp_content_sync.py` (только если добавляется мета-поле ориентира цены для schema)
- `scripts/check_ins_products.py`
- `calc_service/tests/test_check_ins_products.py`
- `.cursor/skills/site-woo-product/SKILL.md`
- WordPress (только в сессии Site ops под `lock prod`): 3–5 выбранных опубликованных карточек `product` с SKU `INS…` (контент, отрывок, мета Yoast и при необходимости мета ориентира цены для schema) + `wp-content/mu-plugins/insain-product-schema.php`
- Общие файлы (править только в `main` при закрытии): `docs/site/content-inventory.md`, `todo/EPIC-ai-seo.md`, `todo/EPIC-site-content.md`

## Не-scope

- Оставшиеся ~57–59 опубликованных карточек `INS…` — выносятся в отдельную задачу после закрытия пилота и обкатки `site-woo-product`.
- Черновик-шаблон ID 4893 (`INS5159`, `magnity-pvh-kopirovat`) — не публиковать и не править.
- Товары поставщиков `prg…` (694 + 12 670 вариаций) и `dbprg4594/18` (`dbp…`) — запрещено трогать.
- Формы ezFC, мета `ezfc_form_id`, JS форм `wp-plugin/forms/*.js`, перевод форм на API (`EPIC-forms-to-api`).
- Изменение цен, наценок или логики расчёта в `calc_service/data/*.json` и калькуляторах.
- Меню, пустые рубрики (`T07`), 301/410-редиректы (`T09`), `llms.txt` (`T12`), отзывы/`AggregateRating`.

## Критерии приёмки

- [ ] `python scripts/dev.py check` — зелёный вывод (включая тесты нового чекера и `wp_content_sync.py`).
- [ ] `python scripts/wp_content_sync.py batch --manifest site/products/ins-pilot-manifest.json` — `dry-run` показывает только 3–5 пилотных карточек с `sku=INS…`, без `prg`/`dbp` и без ошибок.
- [ ] `python scripts/wp_content_sync.py batch --manifest site/products/ins-pilot-manifest.json --apply` — `match=yes` по каждой карточке, путь автобэкапа `/tmp/wp-content-*.json` записан в отчёт, `wp yoast index` и `wp cache flush` отработали без ошибок.
- [ ] `python scripts/check_ins_products.py` — код выхода `0`, по всем пилотным URL выведено `ok`: HTTP 200, ровно один `<h1>`, непустые `<title>` и `<meta name="description">`, есть таблица характеристик `<table>`, валидный JSON-LD `Product` с `Offer`/`AggregateOffer` (`RUB`, `PreOrder`, `seller` → `#organization`, `sku` вида `INS…`), нет масок `{region_*}` и сырых шорткодов `[vc_…]`/`[porto_…]`.
- [ ] `ssh insain-prod "sudo -u www-data wp post meta get <id> ezfc_form_id --path=/var/www/insain.ru"` — значение `ezfc_form_id` на каждой пилотной калькуляторной карточке совпадает с замером до; smoke расчёта на странице карточки работает.
- [ ] При добавлении `wp-mu-plugins/insain-product-schema.php` — `ssh insain-prod "php8.2 -l /var/www/insain.ru/wp-content/mu-plugins/insain-product-schema.php"` выводит `No syntax errors detected`, а на случайной карточке `prg…` и на главной странице HTTP 200 без регрессий (проверено `python scripts/check_org_schema.py`).
- [ ] В `.cursor/skills/site-woo-product/SKILL.md` снята пометка «Статус каркаса», зафиксированы проверенные шаги пилота и критерии проверки для массовой волны.

## Проверки

- [ ] `python scripts/dev.py check` — зелёный вывод
- [ ] `python scripts/check_ins_products.py` — все пилотные карточки `ok`
- [ ] `python scripts/check_org_schema.py` — зелёный вывод (нет регрессии `Organization`/`LocalBusiness` от `mu-plugin`)
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: правка опубликованных карточек и добавление `mu-plugin` на боевом WordPress. Меры: `dry-run`, автобэкап `wp_content_sync.py` (`/tmp/wp-content-*.json`, откат командой `restore --backup … --apply`), при `>3` карточках — полный дамп БД `/tmp/insain-db-ai-seo-ins-products-*.sql`; отключение `mu-plugin` без удаления — `rename` в `insain-product-schema.php.disabled`.
- Цены: расхождение ориентира «от» с реальным расчётом или выдуманная цена. Меры: для калькуляторных — только вывод `calc_service` с фиксацией параметров; для не-калькуляторных без `_price` — только подтверждённый ответ владельца; в `calc_service/data/*.json` ничего не меняется.
- Формы: случайное влияние на ezFC при записи `_price` WooCommerce или правке контента. Меры: `ezfc_form_id` и `_price` на калькуляторных карточках не трогаем, в `wp_content_sync.py` блокировка `prg`/`dbp`, после выкладки обязательный smoke калькулятора на каждой пилотной карточке с формой.

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату
[docs/agents/workflow.md](../docs/agents/workflow.md). Замечания ревью — ниже, в «Ревью N».

- 2026-12-03 — Analyst, Gemini 4 Neon — оформлена пилотная задача `todo/ai-seo-ins-products.md` (3–5 карточек `INS…`, обкатка `site-woo-product` и `Product`/`Offer`), `todo/EPIC-ai-seo.md` переведён в `в работе` — дальше Site ops (инвентаризация) / Implementer через Orchestrator.

## Найдено вне scope

- <что, где, почему важно — разбирает человек при закрытии>

## Результат

- Ветка, PR или коммит:
- Период: <ГГГГ-ММ-ДД — ГГГГ-ММ-ДД>
- Часы человека: <оценка N ч — 1 ч на коммит задачи | N ч факт>
- Работа агентов: <N сессий; модели>
- Было / стало: <одна строка с числами — для docs/history/log.md>
- Сделано:
- Чем проверено:
- Не сделано и почему:
- Требуется решение:
