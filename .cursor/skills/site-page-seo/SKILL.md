---
name: site-page-seo
description: Правка страницы на insain.ru (в том числе WPBakery/Porto и шаблонов porto_builder), описания рубрики product_cat и SEO-меты Yoast — заголовок, h1, description, focus keyword, текст страницы. Порядок — бэкап, замер curl до, правка через wp_content_sync.py (или Browser MCP для разметки WPBakery), при правке меты Yoast — wp yoast index, сброс кэша, замер после (h1, title, description, JSON-LD), откат. Применять, когда задача из todo/ меняет одну или несколько опубликованных страниц или их SEO-мету. Не для товаров WooCommerce (skill site-woo-product), меню, медиа, темы и форм ezFC (skill ezfc-form-to-api).
---

# Правка страницы и SEO-меты Yoast

Кто выполняет шаг — роль из docs/agents/roles/. Skill описывает действия, не подменяет роль и не выбирает модель.

Прод-шаги — Site ops, под `python scripts/dev.py lock acquire prod <задача>` / `release prod <задача>`. Правила, которые здесь не повторяются, — `docs/site/access-tools.md`, раздел «Правила правки редакционного контента»; карта страниц и признак WPBakery — `docs/site/content-inventory.md`. Правка опубликованной страницы, не названной в scope задачи, — через подтверждение человека (`.cursor/rules/insain-site-autonomous.mdc`).

Обозначения: `<id>` — id страницы, `<url>` — её адрес на https://insain.ru, `<задача>` — имя задачи. Команды wp-cli ниже выполняются как `ssh insain-prod "sudo -u www-data wp … --path=/var/www/insain.ru 2>/dev/null"`; в примерах сокращено до `wp …`.

## 0. До правки

1. В задаче есть: список `<id>`, что меняется (текст, `title`, `description`, focus keyword), источник новых фактов и **согласованный с человеком черновик текста** (для новой/существенно переписанной страницы — до первой выкладки). Цифры, цены, сроки, реквизиты без источника владельца или `calc_service` не писать — вопрос в отчёт.
2. Канал правки:
   - Основной пакетный канал (1 SSH-вызов, `dry-run` по умолчанию, автобэкап в `/tmp/wp-content-*.json`, сверка `match=yes` и `restore`) — `python scripts/wp_content_sync.py`:
     - `push` — обычные страницы (без `_wpb_vc_js_status=true`), Yoast-мета (`_yoast_wpseo_title`, `_yoast_wpseo_metadesc`, `_yoast_wpseo_focuskw`);
     - `replace` — точечные текстовые замены на любой странице, **включая WPBakery и `porto_builder`** (проверка ровно 1 вхождения и баланса шорткодов `[vc_…]` / `[porto_…]`);
     - `term` — `description` рубрики `product_cat` (со снятием `wp_filter_kses`);
     - `batch` — пачка операций (`push`, `replace`, `term`) за 1 SSH-вызов.
   - Конструктор WPBakery через Browser MCP — только для **структурной правки** (добавление/удаление строк `vc_row`, колонок `vc_column`, перестройка блоков).
   - SEO рубрик (`wpseo_taxonomy_meta`) — только админка Yoast, не wp-cli и не SQL.
3. Массовая (`>3` объектов) или структурная правка (меню, термы, опции) — полный дамп БД: `wp db export /tmp/insain-db-<задача>-<ГГГГММДД-ЧЧММ>.sql`. Для 1–3 страниц достаточно пообъектного JSON-бэкапа `wp_content_sync.py` в `/tmp/wp-content-*.json` и ревизий WP. Путь бэкапа — в отчёт.

## 1. Замер до

С локальной машины (в PowerShell именно `curl.exe`, с `--compressed`, не алиас):

```powershell
curl.exe --compressed --retry 3 --retry-all-errors --connect-timeout 30 -fsS "<url>" -o $env:TEMP\page-<id>-before.html
Select-String -Path $env:TEMP\page-<id>-before.html -Pattern '<title>','<h1','name="description"','application/ld\+json' | Select-Object -First 10
curl.exe --compressed --retry 3 --retry-all-errors --connect-timeout 30 -fsS "https://insain.ru/wp-json/yoast/v1/get_head?url=<url>" -o $env:TEMP\head-<id>-before.json
```

Записать в отчёт: `<title>`, число и текст `<h1>` (на странице ровно один), `description`, наличие JSON-LD (`application/ld+json`). Переменная `{region_name_prepositional}` в заголовках — от геоплагина, не раскрывать и не удалять. Число `<h1>` считать по `curl.exe --compressed -A "GPTBot/1.0"` разбором Python (`re.findall(r"<h1\b[^>]*>(.*?)</h1>", body, re.S)`), а не `Select-String`: тег и текст бывают на разных строках.

## 2. Правка

1. Сначала прогнать `wp_content_sync.py` в режиме `dry-run` (без `--apply`), убедиться в diff, числе замен, балансе `[vc_…]` и мета до/после.
2. Применить с `--apply`: скрипт сам сохранит бэкап в `/tmp/wp-content-<тег>-<ГГГГММДД-ЧЧММ>.json`, запишет поля, проверит байт-в-байт (`match=yes`), при правке меты Yoast запустит `wp yoast index`, и один раз сделает `wp cache flush`.
3. Сохранить путь к `/tmp/wp-content-….json` в отчёт.

### 2.1. Структурная правка WPBakery через Browser MCP (когда `replace` недостаточен)

1. Открыть `https://insain.ru/wp-admin/post.php?post=<id>&action=edit`. Конструктор грузится 20–60 с: ждать, пока `eval "() => typeof vc === 'object' && vc.shortcodes.length"` не вернёт число, иначе правки теряются.
2. Строки верхнего уровня — `vc.shortcodes.where({parent_id: false})` с полем `order`. Новый блок первой строкой — `vc.shortcodes.create({shortcode: 'vc_row', params: {wrap_container: 'yes'}, order: -1, parent_id: false, root_id: false})`, внутри `vc_column` (`width: '1/1'`) и `vc_column_text` (`params.content` — HTML). Тема подставляет в новый `vc_column_text` мусорный `css: "35px"` — удалить из `params` до сохранения.
3. До сохранения сверить разметку: `vc.shortcodes.createShortcodeString(<модель строки>)`. Сохранять `#publish` («Обновить»), затем проверить `post_content` и `_wpb_vc_js_status=true` через wp-cli.
4. Точка отката — последняя ревизия до правки: `wp post list --post_type=revision --post_parent=<id> --orderby=ID --order=DESC`, записать id в отчёт.

### 2.2. Город в тексте (WTGeotargeting)

- Маски `{region_*}` работают только в `title`/`description` Yoast и `the_title`, в `post_content` и описаниях рубрик — нет. В тексте — шорткод `[wt_contacts get="region_name_prepositional"]` (падежи: `nominative`, `genitive`, `dative`, `accusative`, `instrumental`, `prepositional`) внутри `vc_column_text`; в атрибуте `text` у `vc_custom_heading` шорткоды не раскрываются.
- Проверка: `wp eval 'echo do_shortcode("[wt_contacts get=\"region_name_prepositional\"]");'` и `curl.exe --compressed -A "GPTBot/1.0" -b "wt_geolocation_data=<urlencoded JSON {\"city\":\"Пермь\",\"region\":\"\",\"district\":\"\",\"country\":\"RU\"}>"` по каждому из 5 городов; без cookie — Екатеринбург.

### 2.3. Описание рубрики `product_cat` и Porto Page Title

- Porto на рубриках, карточках и страницах всегда печатает `<h1 class="page-title">` (скрыт при пустом `porto_settings.show-pagetitle`), на главной — не печатает. В описаниях рубрик и текстах карточек заголовки — не выше `<h2>`, а `<h1>` главной — в её контенте.
- `description` рубрики обновляется через `python scripts/wp_content_sync.py term --taxonomy product_cat --term-id <id> --file <html_path> [--apply]` (скрипт сам снимает `wp_filter_kses`, делает бэкап, проверяет `match=yes` и сбрасывает кэш).

## 3. Переиндексация и кэш

- `wp yoast index` — **только если менялась мета Yoast через CLI** (`wp_content_sync.py` запускает автоматически при `--apply` с метой `_yoast_wpseo_*`).
- `wp cache flush` — выполняется в конце правки (после правок в админке WPBakery/Yoast запустить вручную, если менялось через Browser MCP).

## 4. Замер после

1. Повторить команды шага 1 с `--compressed` в файлы `…-after` и прогнать профильный чекер с `--only <метка>` (например, `python scripts/check_faq_and_facts.py --only faq`). Сравнить: `<title>` и `description` — новые, `<h1>` один и ожидаемый, JSON-LD на месте, `get_head` отвечает 200, нет сырых `[vc_…]`.
2. **Browser MCP / скриншот** — только если менялась вёрстка/структура (новый блок, шаблон, WPBakery-разметка). Для чисто текстовых правок без смены разметки повторный заход в Browser MCP не обязателен.
3. В отчёт: до/после по каждому полю, путь бэкапа, вывод чекера / `curl`.

## 5. Откат

- Для любых правок через `wp_content_sync.py` (`push`, `replace`, `term`, `batch`):
  ```powershell
  python scripts/wp_content_sync.py restore --backup /tmp/wp-content-<тег>-<ГГГГММДД-ЧЧММ>.json --apply
  ```
  Скрипт вернёт `post_content`, `post_excerpt`, `post_title`, удалит/восстановит мету Yoast, вернёт `description` рубрик, проверит `match=yes` и при необходимости выполнит `wp yoast index` + `wp cache flush`.
- Структурная правка через WPBakery (Browser MCP): «Редакции» записи в админке — вернуть ревизию до правки; затем `wp cache flush`.
- Массовая правка или сломана разметка нескольких страниц — импорт дампа только с подтверждением человека (`wp db import` перетирает всю БД, включая заказы после дампа): блокер `заблокировано: человек` с вариантами «точечно откатить через restore/ревизии» / «импорт дампа».

## Роли и цепочка

- Analyst — задача со списком страниц, согласованными с человеком текстами/метой и источником фактов. Для чисто текстовой правки уже принятой страницы — быстрый трек (`Reviewer: не нужен`, `dev.py check --site`, `Site ops: Grok 4.7`).
- Site ops — шаги 0–5 на проде, отчёт с до/после в «Результат» задачи.
- Человек — согласование текста до выкладки; при изменении вёрстки — приёмка вида через `AskQuestion`, затем `finish-task`.
