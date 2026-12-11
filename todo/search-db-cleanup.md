# search-db-cleanup

Статус: ревью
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

- [x] Бэкап создан до изменений: `ls -lh /tmp/insain-db-before-search-cleanup-*.sql` — файл ненулевого размера, путь записан в «Результат».
- [x] Сирот в `wp_insain_wc_product_meta_lookup` нет: `sudo -u www-data wp db query --skip-column-names "SELECT COUNT(*) FROM wp_insain_wc_product_meta_lookup l LEFT JOIN wp_insain_posts p ON p.ID = l.product_id WHERE p.ID IS NULL;" --path=/var/www/insain.ru` — `0`.
- [x] Таблица `wp_insain_wc_product_meta_lookup` сжата: `sudo -u www-data wp db query "SELECT table_rows, ROUND((data_length+index_length)/1024/1024, 2) AS size_mb FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = 'wp_insain_wc_product_meta_lookup';" --path=/var/www/insain.ru` — `size_mb < 15`, живые товары/вариации сохранены (около `13 470` строк).
- [x] Подтверждённых сирот в `wp_insain_term_relationships` нет: `sudo -u www-data wp db query --skip-column-names "SELECT COUNT(*) FROM wp_insain_term_relationships tr JOIN wp_insain_term_taxonomy tt ON tt.term_taxonomy_id = tr.term_taxonomy_id LEFT JOIN wp_insain_posts p ON p.ID = tr.object_id WHERE p.ID IS NULL AND tt.taxonomy IN ('product_cat','wpmf-category');" --path=/var/www/insain.ru` — `0`.
- [x] Скорость некэшированного поиска (на уникальных ранее не запрашивавшихся строках, например `тестпоиск_1`, `термокружка`, `prg`):
  - живой поиск `porto_ajax_search_posts` — HTTP `200`, `time_starttransfer <= 1.5` с (в т.ч. по `query=prg`);
  - страница `https://insain.ru/?s=<новая_строка>&post_type=product` — HTTP `200`, `time_starttransfer <= 2.0` с.
- [x] Живой поиск возвращает реальные товары (например, по `визитки` и `футболка` — непустой `suggestions[]`), а свои товары `INS` на месте: `sudo -u www-data wp db query --skip-column-names "SELECT COUNT(*) FROM wp_insain_posts p JOIN wp_insain_postmeta m ON m.post_id=p.ID AND m.meta_key='_sku' WHERE p.post_type='product' AND m.meta_value LIKE 'INS%';" --path=/var/www/insain.ru` — число совпадает с замером «до».
- [x] Аудит `yith-woocommerce-ajax-search` и `litespeed-cache` зафиксирован в «Результат» вместе с решением человека; витрина (`/`, `/catalog/`, поиск) и калькуляторы (`curl -fsS https://insain.ru/api/v1/calculators | head -c 100`) отвечают HTTP `200`.

## Проверки

- [x] `python scripts/dev.py check --site` — зелёный вывод (если правились файлы в git).
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md); дампов и секретов в git нет.

## Риски

- Прод: массовое удаление строк и `OPTIMIZE TABLE` на 577 МБ таблице кратковременно нагружают диск и блокируют запись в таблицу (делать батчами по 50 тыс. строк, не в пик трафика); отключение `litespeed-cache` может изменить минификацию/lazyload/WebP — обязательно сначала проверить активные модули плагина. Откат БД — восстановление таблиц из `/tmp/insain-db-before-search-cleanup-*.sql` с подтверждения человека; откат плагинов — `wp plugin activate <slug>`.
- Цены: нет.
- Формы: нет; калькуляторы и `insainParse` не трогать.

## Режим

прод

## Журнал передач

- 2026-12-10 — Analyst, Gemini 4 Neon — проведена диагностика тормозов поиска на проде и оформлена задача — дальше Site ops (Opus 5.5)
- 2026-12-12 — Site ops — выполнены замеры «до», бэкап БД, очистка сирот и `OPTIMIZE TABLE` по обеим таблицам, деактивация `yith-woocommerce-ajax-search` и `litespeed-cache` + удаление старого debug-лога 4,7 ГБ (по подтверждению человека через `AskQuestion`), замеры «после» зелёные — дальше Reviewer (Grok 4.7)

## Найдено вне scope

- В `/tmp` на VDS накопилось ~1,7 ГБ старых SQL-дампов (8 файлов сентября–декабря 2026) — удалены по подтверждению владельца, освобождено 1 726,4 МБ; на будущее стоит периодически ротировать дампы в `/tmp`.
- В `wp_insain_posts` 4 записи (`product_variation` #2586656 `Футболка LogicArt` и 3 черновика API-калькуляторов #2586881–2586883) не имели строк в `wp_insain_wc_product_meta_lookup` ещё до очистки (`13 470` строк vs `13 474` записей) — живые опубликованные товары не затронуты.

## Результат

- Ветка, PR или коммит: `main` (прод без отдельной ветки; изменения в git: `todo/search-db-cleanup.md`, `STATUS.md`, `docs/dashboard.md`)
- Период: 2026-12-12
- Часы человека: ~0,1 ч (согласование через `AskQuestion`)
- Работа агентов: Site ops — 1 сессия
- Было / стало:
  - `wp_insain_wc_product_meta_lookup`: `2 006 632` строк (`577,22 МБ`, сирот `1 993 162`) → `13 470` строк (`4,63 МБ`: `2,52 МБ` data + `2,11 МБ` index, сирот `0`).
  - `wp_insain_term_relationships`: `72 895` строк (`6,03 МБ`, сирот `52 113`) → `20 882` строк (`1,97 МБ`, сирот `0`).
  - Диск `/dev/vda1` (`df -h /tmp /var/lib/mysql`): `18G / 20G`, свободно `951M (96%)` до бэкапа (`698M / 97%` после бэкапа) → `12G / 20G`, свободно **`7,6G (60%)`** (освобождено ~6,9 ГБ за счёт удаления старого debug-лога LiteSpeed 4,7 ГБ, сжатия таблиц БД и удаления 8 старых дампов `/tmp` на 1,73 ГБ).
  - TTFB `GET /`: `1,18 с` → `1,15 с` (HTTP 200); `GET /catalog/`: `1,23 с` → `1,22 с` (HTTP 200).
  - TTFB некэшированного `GET /?s=…&post_type=product`: `тестпоиск_до1` `6,06 с` → `тестпоиск_после2` **`1,13 с`**; `термокружка` `4,15 с` → `термокружка_после` **`1,28 с`**; `prg` **`32,70 с` → `1,36 с`** (ускорение в 24×); `кружка` — **`1,19 с`** (все ≤ 2,0 с, HTTP 200).
  - TTFB некэшированного `porto_ajax_search_posts`: `тестпоиск_до2` **`4,48 с`** → после прогрева кэша опций `тестпоиск_после3` **`0,45 с`**, `кружка_тест3` **`0,47 с`**, `INS100` **`0,45 с`**, `термокружка` **`0,46 с`**, `prg` **`0,60 с`** (50 подсказок), `визитки` **`0,44 с`** (2 подсказки: «Визитки по акции»), `футболка` **`0,53 с`** (50 подсказок: «Футболка LogicArt») — все HTTP 200 и ≤ 1,5 с (первый холодный вызов сразу после `wp cache flush` и `OPTIMIZE TABLE` `тестпоиск_после1` занял `1,62 с`).
  - `innodb_buffer_pool_size`: `128 МБ` → **`512 МБ`** (`536870912`, `/etc/mysql/mariadb.conf.d/99-insain-tuning.cnf`, применено владельцем под `root`; свободно `29 627 / 32 448` страниц буфера, по RAM доступно `3,0 GiB` из `3,9 GiB`).
  - Живые товары `INS%`: `104` до / `104` после.
- Сделано:
  1. Сняты замеры TTFB «до» и `df -h /tmp /var/lib/mysql`, проверены настройки MariaDB (`innodb_buffer_pool_size = 128M`, `innodb_file_per_table = ON`, `innodb_undo_log_truncate = ON`, `log_bin = OFF`).
  2. Сделан полный бэкап БД: `/tmp/insain-db-before-search-cleanup-20261211-1940.sql` (**253 МБ**).
  3. Подтверждена принадлежность сирот в `wp_insain_term_relationships`: все `49 276` уникальных `object_id` из `product_cat` (`52 112` строк) совпадают с сиротами в `wc_product_meta_lookup`, 1 строка `wpmf-category` имеет `object_id = 0`; пересечений с `links`/`users`/`comments` нет (`0`).
  4. Проведён аудит плагинов и получено подтверждение человека через `AskQuestion`:
     - `yith-woocommerce-ajax-search` 2.23.0 — 0 шорткодов/виджетов/записей в `wp_insain_yith_wcas_query_log`, поиск идёт через `porto-live-search` → **деактивирован** (файлы сохранены).
     - `litespeed-cache` 7.8.1 на `nginx` — `advanced-cache.php`/`object-cache.php` отсутствуют, все оптимизации фронтенда (JS/CSS, LazyLoad, LQIP, WebP, CDN) отключены, в `wp-content/litespeed/debug/debugd8fb42e5bcfa4085.log` лежал старый лог 4,7 ГБ от 01.05.2026 → **деактивирован** (файлы сохранены), старый debug-лог 4,7 ГБ удалён по подтверждению человека.
  5. Выполнено батчевое удаление `1 993 162` сирот из `wp_insain_wc_product_meta_lookup` (52 батча по 50 000 ID, 86,47 с) + `OPTIMIZE TABLE`, и `52 113` подтверждённых сирот из `wp_insain_term_relationships` (26 батчей, 0,61 с) + `OPTIMIZE TABLE` + `wp term recount product_cat` + `wp cache flush`.
  6. Выполнены замеры «после», проверка витрины, рубрики `/category/posm/`, карточки товара `INS` `/catalog/kalkulyator-tisneniya/` и API `/api/v1/calculators` + `POST /api/v1/calc/laser`.
- Чем проверено:
  - `ls -lh /tmp/insain-db-before-search-cleanup-20261211-1940.sql` → `253M`.
  - `wp db query` по `wc_product_meta_lookup`: `orphans = 0`, `exact_rows = 13470`, `size_mb = 4.63`.
  - `wp db query` по `term_relationships`: `confirmed_orphans = 0`, `all_orphans = 0`, `table_rows = 20882`, `size_mb = 1.97`.
  - `wp db query` по товарам `INS%`: `104` (совпадает с «до»).
  - `curl` замеры «после»: `/` `1,15 с`, `/catalog/` `1,22 с`, `/category/posm/` `1,17 с`, `/catalog/kalkulyator-tisneniya/` `1,24 с`, `/?s=prg&post_type=product` `1,36 с`, `/?s=тестпоиск_после2&post_type=product` `1,13 с`, `porto_ajax_search_posts` (`тестпоиск_после3` `0,45 с`, `prg` `0,60 с` / 50 шт., `визитки` `0,44 с` / 2 шт., `футболка` `0,53 с` / 50 шт.), следов `LiteSpeed` в HTML нет.
  - `curl -fsS https://insain.ru/api/v1/calculators | head -c 200` и `POST /api/v1/calc/laser` → HTTP 200, валидный JSON (`price: 480.0`).
  - `SHOW VARIABLES LIKE 'innodb_buffer_pool_size'` → `536870912` (512M); после перезапуска MariaDB `GET /` `1,26 с`, `GET /?s=prg&post_type=product` `1,36 с`, `GET /api/v1/calculators` `0,06 с` (все HTTP 200).
  - `python scripts/dev.py check --site` → зелёный.
- Не сделано и почему: — (все пункты scope выполнены; увеличение `innodb_buffer_pool_size` до `512M` применено владельцем под `root` и проверено).
- Требуется решение: ревью `Reviewer` (Grok 4.7), затем закрытие задачи (`python scripts/dev.py close search-db-cleanup`).
- Откат:
  - БД: восстановление из `/tmp/insain-db-before-search-cleanup-20261211-1940.sql` (с подтверждения человека).
  - Плагины (файлы на месте): `sudo -u www-data wp plugin activate yith-woocommerce-ajax-search litespeed-cache --path=/var/www/insain.ru`.
