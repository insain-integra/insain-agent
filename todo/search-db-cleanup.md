# search-db-cleanup

Статус: черновик
Сложность: высокая
Implementer: не нужен
Reviewer: Grok 4.7
Site ops: Opus 5.5
Почему: прод, массовое удаление строк-сирот в таблицах БД WordPress/WooCommerce без готового skill и аудит/деактивация плагинов.
Чат: новый чат Site ops с моделью Opus 5.5 в основной папке на `main` (режим «прод без git»); каждый шаг удаления из БД и деактивации плагинов — с подтверждения человека через `AskQuestion`.

## Цель

Поиск на https://insain.ru (живой поиск `porto_ajax_search_posts` и страница поиска товаров `/?s=…&post_type=product`) работает без 4–13-секундных зависаний: некэшированный живой поиск отвечает ≤ 1,5 с, страница поиска товаров — ≤ 2,0 с. Таблица `wp_insain_wc_product_meta_lookup` очищена от 1,99 млн строк-сирот и сжата с ~577 МБ до < 15 МБ; `wp_insain_term_relationships` очищена от подтверждённых 52 тыс. строк-сирот. Проведён аудит `yith-woocommerce-ajax-search` и `litespeed-cache`, по решению человека неиспользуемые плагины отключены. Живые товары (`INS…`, `prg…`), вариации, формы ezFC и калькуляторы не затронуты.

## Контекст и ссылки

Факты диагностики 09–10.12.2026 (только чтение на проде):

- `wp_insain_wc_product_meta_lookup`: 2 006 632 строки (577,2 МБ: 233,8 МБ данных + 343,4 МБ индексов), из них **1 993 162 (99,33%) — сироты** (нет `ID` в `wp_insain_posts`; SKU `oss3*`, `prg*`, `hpg*` от старых выгрузок поставщиков), живых — **13 470**.
- В теме Porto включены `search-live = 1` и `search-by = ["sku", "product_tag"]`. `Porto_Live_Search::search_query_by_sku()` (`wp-content/themes/porto/inc/lib/live-search/live-search.php`) на каждый некэшированный live-поиск и `/?s=…&post_type=product` выполняет `SELECT product_id FROM wp_insain_wc_product_meta_lookup WHERE sku LIKE '%…%' OR global_unique_id LIKE '%…%'` → full table scan (`type=ALL`) 577 МБ при `innodb_buffer_pool_size = 128 МБ` → **7,06 с из 7,23 с** (97,7% времени; `q=prg` — **13,05 с**; `WP_Query` без этого запроса — **0,023 с**).
- `wp_insain_term_relationships`: 72 719 строк, из них **52 113 сирот** без `wp_insain_posts.ID` (`product_cat` — 52 112, `wpmf-category` — 1).
- Активны `yith-woocommerce-ajax-search` 2.23.0 (поиск в шапке идёт через встроенный `porto-live-search`, в `wp_insain_yith_wcas_query_log` 0 записей) и `litespeed-cache` 7.8.1 на `nginx` (`advanced-cache.php` и `object-cache.php` отсутствуют).
- `.cursor/rules/insain-site-autonomous.mdc` — целиком до первого действия на сервере; прямой SQL и удаление данных — только с подтверждения человека ([AGENTS.md](../AGENTS.md), «Запреты»).
- `docs/site/access-tools.md` — wp-cli; префикс таблиц БД — `wp_insain_`.
- Связанные задачи (не пересекаются по живым товарам): `todo/supplier-old-cleanup.md`, `todo/supplier-parser.md`.
- Остальное не открывать.

## Scope

На проде (`Site ops` на `main`):

1. **Замер «до» и проверка места на диске:** зафиксировать в «Результат» TTFB некэшированного live-поиска (`porto_ajax_search_posts`), `/?s=…&post_type=product`, `/` и `/catalog/`, а также `df -h /tmp /var/lib/mysql`.
2. **Полный бэкап БД:** `sudo -u www-data wp db export /tmp/insain-db-before-search-cleanup-<ГГГГММДД-ЧЧММ>.sql --path=/var/www/insain.ru` (проверить ненулевой размер; в git не класть; путь записать в «Результат»).
3. **Очистка `wp_insain_wc_product_meta_lookup` (после подтверждения человека через `AskQuestion`):**
   - удалить только строки-сироты (`product_id` нет в `wp_insain_posts`) батчами (например, по 50 000 строк) или через пересоздание таблицы из живых строк — без длительной блокировки живой витрины;
   - выполнить `OPTIMIZE TABLE wp_insain_wc_product_meta_lookup` (освободить ~570 МБ и пересобрать индексы);
   - проверить совпадение числа живых товаров/вариаций с таблицей (`13 470` или актуальное число `product` + `product_variation`) и при расхождении пересинхронизировать lookup через штатный инструмент WooCommerce.
4. **Проверка и очистка `wp_insain_term_relationships` (после подтверждения человека через `AskQuestion`):**
   - до удаления убедиться, что 52 113 `object_id` не принадлежат `wp_insain_links`, пользователям или кастомным таблицам плагинов (подтвердить, что это удалённые записи `product_cat` / `wpmf-category`);
   - удалить подтверждённые сироты батчами + `OPTIMIZE TABLE wp_insain_term_relationships` + пересчёт счётчиков термов (`wp term recount product_cat`).
5. **Аудит плагинов `yith-woocommerce-ajax-search` и `litespeed-cache` (чтение → `AskQuestion` → действие по выбору человека):**
   - проверить наличие шорткодов `[yith_woocommerce_ajax_search]`, виджетов и блоков `porto_builder`, использующих YITH Ajax Search;
   - проверить настройки и фактическое использование `litespeed-cache` (оптимизация JS/CSS, WebP/lazyload, LQIP, CDN) — на `nginx` page cache не работает, но оптимизации фронтенда могут быть включены;
   - деактивировать только те плагины, по которым человек дал явное подтверждение (удалять файлы плагинов не нужно — для простого отката).
6. **Проверка `innodb_buffer_pool_size`:** проверить, есть ли у пользователя `agent` права на правку конфига MariaDB (ожидаемо нет — sudoers только `wp` + `nginx`); если прав нет — записать точную рекомендацию для владельца в «Найдено вне scope» / «Результат».
7. **Сброс кэша и замеры «после»:** `wp cache flush`, контрольные замеры TTFB на новых (ранее не кэшировавшихся) поисковых строках, проверка витрины, каталога, фильтров, живых товаров `INS` и калькуляторов API.

В git — только этот файл задачи (и строка в `STATUS.md` при закрытии, если изменился список активных плагинов).

## Файлы

- WordPress БД (прод): таблицы `wp_insain_wc_product_meta_lookup` и `wp_insain_term_relationships` (только строки-сироты)
- WordPress плагины (прод): аудит и (по подтверждению) деактивация `yith-woocommerce-ajax-search`, `litespeed-cache`
- VDS: дамп `/tmp/insain-db-before-search-cleanup-*.sql` (в git не коммитить)

## Не-scope

- Удаление живых товаров (`prg…`, `dbp…`, `INS…`), вариаций, рубрик и 301-редиректы — `todo/supplier-old-cleanup.md`.
- Выключение или правка плагина `insainParse` (деактивация удаляет его таблицы — см. `todo/supplier-parser.md`).
- Правка PHP-кода темы Porto (`live-search.php`).
- Настройка Redis / Nginx FastCGI cache / замена поискового движка.
- `wp search-replace`, `docker compose down -v`.

## Критерии приёмки

Команды на VDS через `ssh insain-prod`; таблицы с префиксом `wp_insain_`.

- [ ] Бэкап создан до изменений: `ls -lh /tmp/insain-db-before-search-cleanup-*.sql` — файл ненулевого размера, путь записан в «Результат».
- [ ] Сирот в `wp_insain_wc_product_meta_lookup` нет: `sudo -u www-data wp db query --skip-column-names "SELECT COUNT(*) FROM wp_insain_wc_product_meta_lookup l LEFT JOIN wp_insain_posts p ON p.ID = l.product_id WHERE p.ID IS NULL;" --path=/var/www/insain.ru` — `0`.
- [ ] Таблица `wp_insain_wc_product_meta_lookup` сжата: `sudo -u www-data wp db query "SELECT table_rows, ROUND((data_length+index_length)/1024/1024, 2) AS size_mb FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = 'wp_insain_wc_product_meta_lookup';" --path=/var/www/insain.ru` — `size_mb < 15`, живые товары/вариации сохранены (около `13 470` строк).
- [ ] Подтверждённых сирот в `wp_insain_term_relationships` нет: `sudo -u www-data wp db query --skip-column-names "SELECT COUNT(*) FROM wp_insain_term_relationships tr JOIN wp_insain_term_taxonomy tt ON tt.term_taxonomy_id = tr.term_taxonomy_id LEFT JOIN wp_insain_posts p ON p.ID = tr.object_id WHERE p.ID IS NULL AND tt.taxonomy IN ('product_cat','wpmf-category');" --path=/var/www/insain.ru` — `0`.
- [ ] Скорость некэшированного поиска (на уникальных ранее не запрашивавшихся строках, например `тестпоиск_1`, `термокружка`, `prg`):
  - живой поиск `porto_ajax_search_posts` — HTTP `200`, `time_starttransfer <= 1.5` с (в т.ч. по `query=prg`);
  - страница `https://insain.ru/?s=<новая_строка>&post_type=product` — HTTP `200`, `time_starttransfer <= 2.0` с.
- [ ] Живой поиск возвращает реальные товары (например, по `визитки` и `футболка` — непустой `suggestions[]`), а свои товары `INS` на месте: `sudo -u www-data wp db query --skip-column-names "SELECT COUNT(*) FROM wp_insain_posts p JOIN wp_insain_postmeta m ON m.post_id=p.ID AND m.meta_key='_sku' WHERE p.post_type='product' AND m.meta_value LIKE 'INS%';" --path=/var/www/insain.ru` — число совпадает с замером «до».
- [ ] Аудит `yith-woocommerce-ajax-search` и `litespeed-cache` зафиксирован в «Результат» вместе с решением человека; витрина (`/`, `/catalog/`, поиск) и калькуляторы (`curl -fsS https://insain.ru/api/v1/calculators | head -c 100`) отвечают HTTP `200`.

## Проверки

- [ ] `python scripts/dev.py check --site` — зелёный вывод (если правились файлы в git).
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md); дампов и секретов в git нет.

## Риски

- Прод: массовое удаление строк и `OPTIMIZE TABLE` на 577 МБ таблице кратковременно нагружают диск и блокируют запись в таблицу (делать батчами по 50 тыс. строк, не в пик трафика); отключение `litespeed-cache` может изменить минификацию/lazyload/WebP — обязательно сначала проверить активные модули плагина. Откат БД — восстановление таблиц из `/tmp/insain-db-before-search-cleanup-*.sql` с подтверждения человека; откат плагинов — `wp plugin activate <slug>`.
- Цены: нет.
- Формы: нет; калькуляторы и `insainParse` не трогать.

## Режим

прод

## Журнал передач

- 2026-12-10 — Analyst, Gemini 4 Neon — проведена диагностика тормозов поиска на проде и оформлена задача — дальше Site ops (Opus 5.5)

## Найдено вне scope

- —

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
- Откат:
