---
name: site-woo-product
description: Пакетное обновление описаний, характеристик, ориентиров цен «от» и SEO-меты Yoast для карточек своей продукции WooCommerce SKU INS… на insain.ru через wp_content_sync.py batch с dry-run, автобэкапом и restore. Применять для карточек INS… (product_type=simple). Никогда не трогать товары поставщиков prg…/dbp… и формы/поля ezFC (ezfc_form_id).
---

# Карточки WooCommerce своей продукции (`INS…`) и SEO-мета

Рабочий skill (обкатан на пилоте `ai-seo-ins-products`, готов к массовой волне на `Grok 4.7`).
Кто выполняет шаг — роль из `docs/agents/roles/`. Общие правила безопасности контента — `docs/site/access-tools.md`, инвентарь товаров — `docs/site/content-inventory.md`. Прод-шаги — `Site ops` под `python scripts/dev.py lock acquire prod <задача>` / `release prod <задача>`.

## Жёсткие запреты

1. **Никогда не трогать каталог поставщиков `prg…` и `dbp…`, а также черновик-шаблон ID 4893 (`INS5159`).** Обрабатываются только опубликованные простые карточки своей продукции (`product_type=simple`, SKU `INS…`). Скрипт `scripts/wp_content_sync.py` блокирует запись в `product` с SKU `prg`/`dbp` без явного `--allow-supplier`.
2. **Никогда не трогать формы ezFC, `ezfc_form_id` и `_price` WooCommerce на калькуляторных карточках.** Привязка и настройки калькулятора меняются только по skill `ezfc-form-to-api`. На странице с калькулятором форма ezFC выводится в summary между `<h1>` и ценой (на месте short description), поэтому `post_excerpt` у калькуляторных карточек оставлять пустым, если не согласовано иное.
3. **Сохранять `[porto_block name="getprice"]` в `post_excerpt`.** У части не-калькуляторных карточек `post_excerpt` содержит `[porto_block name="getprice"]` (кнопка-попап «Узнать стоимость»): при обновлении нельзя затирать этот шорткод, иначе пропадёт CTA.
4. **Не выше `<h2>` внутри описания и никаких масок `{region_*}`.** Тема Porto всегда выводит один `<h1 class="page-title">` с названием товара; в `post_content` и `post_excerpt` допустимы только `<h2>`/`<h3>`. Маски `{region_name_prepositional}` и другие `{region_*}` в Yoast `title`/`metadesc` и текстах запрещены.
5. **Не выдумывать цены, сроки и факты.**
   - Для калькуляторных карточек ориентир «от … ₽» и ценовая сетка считаются только через `calc_service` (Python-калькуляторы или `POST /api/v1/calc/{slug}`) с фиксацией параметров и даты.
   - Для не-калькуляторных карточек: если `_price` WooCommerce задан и подтверждён — берётся он; если цены нет — обязательна остановка `заблокировано: человек` (`AskQuestion`) с запросом ориентира у владельца.
   - Факты компании, адреса самовывоза, скидки и ссылки `/payment/`, `/shipment/` — только из `docs/site/facts.md` (неподтверждённые пороги доставки из старого аудита не подставлять).

## Разметка `Product`/`Offer` (`wp-mu-plugins/insain-product-schema.php`)

- Yoast SEO 27.5 (без платного аддона WooCommerce SEO) не выводит `Product`, а штатный WooCommerce выводит отдельный блок `Product` только при непустом `_price` (причём со старыми заглушками `_price=1`, `InStock`, `seller` без `@id` и без `brand`).
- Для устранения конфликтов и заглушек на прод выложен `wp-content/mu-plugins/insain-product-schema.php`:
  1. Для всех товаров со SKU `INS…` отключает штатный блок `Product` WooCommerce (`woocommerce_structured_data_product` → `[]`), не затрагивая `prg…`/`dbp…`.
  2. Добавляет узел `Product` (`@id <url>#product`, `mainEntityOfPage` → `WebPage`, `sku`, `brand: Инсайн`, `image` из `#primaryimage`) в граф Yoast (`wpseo_schema_graph`, приоритет `25`) **только когда задано положительное мета-поле `_insain_price_from`** (чтобы не отдавать невалидный `Product` без `offers` на ещё не заполненных карточках).
  3. Формирует:
     - **`AggregateOffer`** — для калькуляторных карточек с вилкой цен за 1 шт.: `lowPrice = _insain_price_from` (цена за 1 шт. на крупном актуальном тираже, например 100 / 1 000 / 2 500 шт.) и `highPrice = _insain_price_to` (цена за 1 шт. на минимальном тираже, например 1 или 50 шт.), плюс короткое `description` о зависимости цены от тиража и наличии онлайн-калькулятора (и опциональный `_insain_offer_count`).
     - **`Offer`** — для не-калькуляторных карточек с единой ценой «от» (`price = _insain_price_from`, без `_insain_price_to`).
     В обоих вариантах: `priceCurrency: "RUB"`, `availability: "https://schema.org/PreOrder"` и `seller: {"@id": "https://insain.ru/#organization"}`.
- Перед массовой волной убедиться, что `wp-content/mu-plugins/insain-product-schema.php` уже активен на проде (проверяется через `php8.2 -l` и `check_ins_products.py`).

## 0. Инвентаризация и чтение карточки

Команды wp-cli на VDS (`ssh insain-prod "sudo -u www-data wp … --path=/var/www/insain.ru 2>/dev/null"`):

```bash
wp wc product list --user=1 --status=publish --fields=id,sku,name,type --format=json
wp post get <id> --fields=ID,post_title,post_name,post_status,post_content,post_excerpt --format=json
wp post meta list <id> --keys=_sku,_price,_regular_price,_insain_price_from,_insain_price_to,ezfc_form_id,_yoast_wpseo_title,_yoast_wpseo_metadesc,_yoast_wpseo_focuskw --format=json
```

Убедиться по результатам:
- `type=simple`, `_sku` начинается с `INS` (проверить, нет ли дубля SKU — для дублей `INS2932`, `INS2941`, `INS8859`, `INS8915` уточнить разделение до волны);
- наличие `ezfc_form_id` зафиксировано (для smoke калькулятора в шаге 4);
- наличие `[porto_block name="getprice"]` в `post_excerpt` зафиксировано и сохранено;
- полезные внутренние ссылки и вкладки (`custom_tab_title1` / `custom_tab_content1`) сохраняются.

## 1. Подготовка HTML-контента, манифеста и согласование

1. **Проверенная структура `post_content`:**
   - **Первый абзац (`<p>`):** что это за изделие, материал/технология, минимальный тираж, срок изготовления, подтверждённый ориентир цены «от … ₽» (для калькуляторных — цена за 1 шт. на крупном тираже, совпадающая с `price_from`/`lowPrice`, и ориентир за минимальный тираж, совпадающий с `price_to`/`highPrice`, с датой расчёта), доставка по России и самовывоз в Екатеринбурге и Снежинске.
   - **`<h2>Характеристики и ориентировочные цены</h2>` + `<table>`:** минимум 2 столбца (`Параметр` / `Значение`) и строки с материалом, размерами/форматами, способом нанесения, тиражом, сроком и сеткой тиражей/цен (для калькуляторных — минимум минимальный, средний и крупный тираж, чтобы значения `lowPrice` и `highPrice` из `AggregateOffer` прямо присутствовали в таблице и первом абзаце).
   - **Тематические блоки `<h2>`:** преимущества, технологии/материалы, требования к макету (с сохранением существующих рабочих ссылок и вкладок).
   - **Блок заказа (`<h2>`):**
     - скидки из `docs/site/facts.md` (постоянным заказчикам от 5%, агентствам 10–25%), ссылки `<a href="/payment/">оплата</a>` и `<a href="/shipment/">доставка и самовывоз</a>`;
     - **для калькуляторных карточек (где есть `calc_slug` в `calc_service`)** — обязательная подсказка для клиентов и ИИ-агентов: точная стоимость под любой тираж и параметры рассчитывается в онлайн-калькуляторе на этой странице, а для автоматического расчёта (ИИ-агентами и интеграциями) доступен API `POST https://insain.ru/api/v1/calc/<slug>` (описание параметров: `GET https://insain.ru/api/v1/param_schema/<slug>` и `GET https://insain.ru/api/v1/tool_schema/<slug>`).
   - **Yoast-мета:** статичный `title` (без `{region_*}`, с `от <price_from> ₽`), информативный `metadesc` с ценой «от» и сроком, `focuskw`.

2. **Сформировать JSON-манифест для `scripts/wp_content_sync.py batch`** (добавить `sku`, `url` и для калькуляторных карточек `calc_slug` и `price_to` — их проверяет `check_ins_products.py`):

   ```json
   {
     "schema_version": 1,
     "tag": "ins-products-wave",
     "operations": [
       {
         "op": "push",
         "post_id": 2586792,
         "sku": "INS7277",
         "url": "https://insain.ru/catalog/kalkulyator-pazlov/",
         "calc_slug": "puzzle",
         "file": "2586792-puzzle.html",
         "title": "...",
         "metadesc": "...",
         "focuskw": "...",
         "price_from": "276",
         "price_to": "448"
       }
     ]
   }
   ```

   Для карточек с `[porto_block name="getprice"]` в `post_excerpt` не менять отрывок или явно указать `"excerpt": "[porto_block name=\"getprice\"]"` и `"expect_getprice": true`.

3. **Локальная валидация черновиков до согласования / выкладки:**

   ```powershell
   python scripts/check_ins_products.py --manifest <manifest.json> --check-draft
   ```

4. **До выкладки на прод** согласовать черновики текстов, таблицы и ориентиры цен (включая подтверждение цен не-калькуляторных позиций) с человеком через `AskQuestion`.
5. **Массовая правка (`>3` товаров):** до применения `--apply` сделать полный дамп БД на VDS и записать путь в отчёт:

   ```bash
   ssh insain-prod "sudo -u www-data wp db export /tmp/insain-db-<задача>-<ГГГГММДД-ЧЧММ>.sql --path=/var/www/insain.ru"
   ```

## 2. Замер до (`curl.exe --compressed`)

```powershell
curl.exe --compressed --retry 3 --retry-all-errors --connect-timeout 30 -fsS "<product_url>" -o $env:TEMP\prod-<id>-before.html
```

Зафиксировать `<title>`, число `<h1>` (строго 1), `description`, JSON-LD (`Product`/`Offer`), а на калькуляторных карточках — текущее значение `ezfc_form_id`.

## 3. Выкладка через `wp_content_sync.py batch` (`dry-run` → `--apply`)

1. **Сначала `dry-run` (без записи):**

   ```powershell
   python scripts/wp_content_sync.py batch --manifest <manifest.json>
   ```

   Проверить по выводу: только ожидаемые `post_id` с `sku=INS…`, корректные `post_content`, `post_excerpt`, Yoast-мета и `_insain_price_from`.
2. **Применение с `--apply` (1 SSH-вызов):**

   ```powershell
   python scripts/wp_content_sync.py batch --manifest <manifest.json> --apply
   ```

   Скрипт автоматически:
   - сохранит JSON-бэкап затронутых карточек (контент + отрывок + мета Yoast + `_insain_price_*`) в `/tmp/wp-content-<tag>-<ГГГГММДД-ЧЧММ>.json`;
   - обновит поля и мету через `wp_update_post(wp_slash(...))` и `update_post_meta`;
   - проверит байт-в-байт (`match=yes`);
   - запустит `wp yoast index` (если менялась мета Yoast) и `wp cache flush`.
3. Путь к `/tmp/wp-content-….json` обязательно записать в отчёт задачи.

## 4. Проверка после

1. **Структурный чекер карточек `INS…`:**

   ```powershell
   python scripts/check_ins_products.py --manifest <manifest.json>
   ```

   (Для точечной проверки — `--only <id|sku|slug>`.) Проверяет HTTP 200, ровно один `<h1>`, непустые `<title>` и `<meta name="description">`, наличие `<table>`, отсутствие `{region_*}` и сырых `[vc_…]`/`[porto_…]`, а также ровно один JSON-LD `Product` с `sku=INS…`, `brand="Инсайн"`, `mainEntityOfPage` и `Offer`/`AggregateOffer` (`RUB`, `PreOrder`, `seller → #organization`).
2. **Проверка отсутствия регрессии графа `Organization`/`LocalBusiness`:**

   ```powershell
   python scripts/check_org_schema.py
   ```

3. **Проверка калькуляторов:** для каждой карточки с `ezfc_form_id` убедиться, что `ezfc_form_id` не изменился, и выполнить smoke расчёта на странице карточки.
4. **Локальная проверка:** `python scripts/dev.py check --site` (или `python scripts/dev.py check`, если менялись правила/скрипты).

## 5. Откат (`restore`)

Вернуть все карточки из пачки к исходному состоянию (контент, отрывок, мета Yoast и `_insain_price_*`, переиндексация Yoast и сброс кэша за 1 SSH-вызов):

```powershell
python scripts/wp_content_sync.py restore --backup /tmp/wp-content-<tag>-<ГГГГММДД-ЧЧММ>.json --apply
```

Проверить `restored match=yes` в выводе команды. При необходимости отключить `mu-plugin` без удаления: переименовать `insain-product-schema.php` в `insain-product-schema.php.disabled` по `docs/site/access-tools.md`.
