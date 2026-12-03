---
name: site-woo-product
description: Пакетное обновление описаний, характеристик, ориентиров цен «от» и SEO-меты Yoast для карточек своей продукции WooCommerce SKU INS… на insain.ru через wp_content_sync.py batch с dry-run, автобэкапом и restore. Применять для карточек INS… (product_type=simple). Никогда не трогать товары поставщиков prg…/dbp… и формы/поля ezFC (ezfc_form_id).
---

# Карточки WooCommerce своей продукции (`INS…`) и SEO-мета

> **Статус каркаса:** подлежит обкатке на первой задаче `ai-seo-ins-products`.

Кто выполняет шаг — роль из `docs/agents/roles/`. Общие правила безопасности контента — `docs/site/access-tools.md`, инвентарь товаров — `docs/site/content-inventory.md`. Прод-шаги — `Site ops` под `python scripts/dev.py lock acquire prod <задача>` / `release prod <задача>`.

## Жёсткие запреты

1. **Никогда не трогать каталог поставщиков `prg…` и `dbp…`.** Обрабатываются только простые карточки своей продукции (`product_type=simple`, SKU `INS…`). Скрипт `scripts/wp_content_sync.py` дополнительно блокирует запись в `product` с SKU `prg`/`dbp` без явного `--allow-supplier`.
2. **Никогда не трогать формы ezFC и мету `ezfc_form_id`.** Привязка и настройки калькулятора на карточке меняются только по skill `ezfc-form-to-api`.
3. **Не выше `<h2>` внутри описания.** Тема Porto всегда выводит `<h1 class="page-title">` с названием товара, поэтому в `post_content` и `post_excerpt` используются только `<h2>` / `<h3>` (второй `<h1>` на карточке запрещён).
4. **Не выдумывать цены, сроки и факты.** Ориентир цены «от … ₽» для калькуляторных и расчётных позиций берётся только из `calc_service` (`calc_service/data/*.json` или ответ API `/api/v1/calc/{slug}`); факты о компании и доставке/оплате — только из `docs/site/facts.md` или подтверждения владельца.

## 0. Инвентаризация и чтение карточки

Команды wp-cli на VDS (`ssh insain-prod "sudo -u www-data wp … --path=/var/www/insain.ru 2>/dev/null"`):

```bash
wp wc product list --user=1 --status=publish --fields=id,sku,name,type --format=json
wp post get <id> --fields=ID,post_title,post_name,post_status,post_content,post_excerpt --format=json
wp post meta list <id> --keys=_sku,_price,_regular_price,ezfc_form_id,_yoast_wpseo_title,_yoast_wpseo_metadesc,_yoast_wpseo_focuskw --format=json
```

Убедиться по результатам:
- `type=simple`, `_sku` начинается с `INS`;
- наличие `ezfc_form_id` зафиксировано в инвентаризации (чтобы в шаге 4 прогнать smoke калькулятора, не меняя саму форму).

## 1. Подготовка пакетного манифеста и согласование с человеком

1. Сформировать черновики текстов (описание, таблица характеристик, при наличии источника — ориентир цены «от» из `calc_service`, Yoast `title`, `metadesc`, `focuskw`) в JSON-манифест для `scripts/wp_content_sync.py batch`:

   ```json
   {
     "schema_version": 1,
     "tag": "ins-products-wave1",
     "operations": [
       {
         "op": "push",
         "post_id": 12345,
         "content": "<h2>Описание и характеристики</h2>...",
         "excerpt": "<p>Короткое описание…</p>",
         "title": "...",
         "metadesc": "...",
         "focuskw": "..."
       }
     ]
   }
   ```

2. **До выкладки на прод** согласовать подготовленные тексты/структуру карточки с человеком (через `AskQuestion`).
3. Массовая правка (`>3` товаров): до применения сделать дополнительный дамп БД `wp db export /tmp/insain-db-<задача>-<ГГГГММДД-ЧЧММ>.sql` (и сохранить путь в отчёт).

## 2. Замер до (`curl.exe --compressed`)

```powershell
curl.exe --compressed --retry 3 --retry-all-errors --connect-timeout 30 -fsS "<product_url>" -o $env:TEMP\prod-<id>-before.html
```

Зафиксировать: `<title>`, число `<h1>` (строго 1), `description`, JSON-LD (`Product` / `Offer`).

## 3. Выкладка через `wp_content_sync.py batch` (`dry-run` → `--apply`)

1. **Сначала `dry-run` (по умолчанию, без записи):**

   ```powershell
   python scripts/wp_content_sync.py batch --manifest <manifest.json>
   ```

   Проверить по выводу: в пакете только ожидаемые `post_id` с `sku=INS…`, diff `post_content` / `post_excerpt` и мета Yoast корректны.
2. **Применение с `--apply` (1 SSH-вызов):**

   ```powershell
   python scripts/wp_content_sync.py batch --manifest <manifest.json> --apply
   ```

   Скрипт автоматически:
   - сохранит JSON-бэкап всех затронутых карточек (контент + отрывок + мета Yoast) в `/tmp/wp-content-<tag>-<ГГГГММДД-ЧЧММ>.json`;
   - обновит поля через `wp_update_post(wp_slash(...))` и `update_post_meta`;
   - проверит байт-в-байт (`match=yes`);
   - запустит `wp yoast index` (если менялась мета Yoast) и `wp cache flush`.
3. Путь к `/tmp/wp-content-….json` обязательно записать в отчёт задачи.

## 4. Проверка после

1. Снять HTML через `curl.exe --compressed --retry 3 --retry-all-errors --connect-timeout 30 -fsS "<product_url>"`:
   - ровно **один** `<h1>` (`<h1 class="page-title">`);
   - обновлены `<title>` и `<meta name="description">`;
   - в `<script type="application/ld+json">` присутствует валидная разметка `Product` / `Offer`;
   - нет сырых шорткодов `[vc_…]` / `[porto_…]`, пустых тегов и масок `{region_*}`.
2. Если у карточки есть `ezfc_form_id` — убедиться в рабочем smoke калькулятора на странице (`POST /api/v1/calc/{slug}` или ответ расчёта на странице карточки).
3. Локально прогнать `python scripts/dev.py check --site`.

## 5. Откат (`restore`)

Вернуть все карточки из пачки к исходному состоянию (контент, отрывок, мета Yoast, переиндексация Yoast и сброс кэша за 1 SSH-вызов):

```powershell
python scripts/wp_content_sync.py restore --backup /tmp/wp-content-<tag>-<ГГГГММДД-ЧЧММ>.json --apply
```

Проверить `restored match=yes` в выводе команды.
