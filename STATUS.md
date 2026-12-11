# STATUS — снимок прода insain.ru

Календарная дата снимка: **25.10.2026**. Команды ниже выполнены по SSH на хосте `insain-prod` (пользователь `agent`) и ничего на сервере не меняли. Точные метки времени — UTC, как их вернул `date -u` в начале соответствующей команды. Окно снимка: **2026-10-25T07:10:26Z – 2026-10-25T07:18:48Z**. Значения секретов в этот файл не записывались.

Версия плагина `insain-calc-bridge` перепроверена отдельно **2026-11-04T04:28:40Z**: **0.2.6**, Active. Остальной снимок — 25.10.2026.

## Хост и адреса

Проверено `hostname`, `hostname -I` в **2026-10-25T07:17:22Z**.

| Факт | Значение |
| --- | --- |
| Имя хоста | `vm-52541a6a` |
| Публичный IPv4 | `5.181.252.133` |
| Репозиторий на VDS | `/opt/insain-agent` |
| Корень WordPress | `/var/www/insain.ru` |
| `siteurl` и `home` | `https://insain.ru` |

`siteurl` и `home`: `sudo -u www-data wp option get siteurl --path=/var/www/insain.ru` и та же команда с `home`, **2026-10-25T07:17:22Z**. Оба ответа: `https://insain.ru`.

Публичная проверка, `curl -sS -o /dev/null -w "%{http_code}"`, **2026-10-25T07:17:22Z**:

| URL | Код |
| --- | --- |
| `https://insain.ru/` | 200 |
| `https://insain.ru/api/v1/calculators` | 200 |
| `http://127.0.0.1:8002/api/v1/calculators` | 200 |

`SITE_URL` работающего контейнера `insain-calc-api` (из `Config.Env` взято только это поле): `https://insain.ru`. Команда — `docker inspect insain-calc-api` с печатью одного имени, сразу после снимка **2026-10-25T07:18:48Z**, та же календарная дата.

Nginx, активный файл `/etc/nginx/sites-enabled/insain.ru` (`ls -l`: обычный файл, не симлинк, `root:root`, дата файла May 27). Разбор `grep -n` по `server_name`, `listen`, `root`, `proxy_pass`, `ssl_certificate` — **2026-10-25T07:17:22Z**; строки `location` — сразу после **2026-10-25T07:18:48Z**.

- `server_name insain.ru www.insain.ru`, `root /var/www/insain.ru`.
- `location ^~ /api/` → `proxy_pass http://127.0.0.1:8002`.
- `listen 5.181.252.133:443 ssl http2`, сертификат `/etc/letsencrypt/live/insain.ru/fullchain.pem`.
- В том же файле отдельный server для `test.insain.ru` с тем же `location ^~ /api/` и `proxy_pass http://127.0.0.1:8002`.
- `listen 5.181.252.133:80`, `server_name insain.ru www.insain.ru test.insain.ru`.

Канонический адрес сайта по WordPress — `https://insain.ru`. Отдельный `curl` на `www.insain.ru` и `test.insain.ru` не делался.

Файл `/etc/nginx/sites-available/vm-52541a6a.na4u.ru.conf` при обходе `/etc/nginx` не прочитан (`PermissionError`).

## Git

Репозиторий `/opt/insain-agent`. Префикс команд: `git -c safe.directory=/opt/insain-agent -C /opt/insain-agent`. Время **2026-10-28T17:39:32Z**, после деплоя переноса плакеток.

| Факт | Значение | Команда |
| --- | --- | --- |
| Ветка | `main` | `rev-parse --abbrev-ref HEAD` |
| HEAD | `e52e94724c92881c1de8bbfb833b8890932d0875` | `rev-parse HEAD` |
| `origin/main` | тот же хеш | `rev-parse origin/main` |
| Дата коммита | 2026-10-29 01:26:49 +0800 | `log -1 --format=%ci` |
| Тема | Close the plaque port fix task. | `log -1 --format=%s` |
| Рабочее дерево | чистое, нет ahead/behind | `status -sb` → `## main...origin/main` |
| origin | `https://github.com/insain-integra/insain-agent.git` | `remote get-url origin` (в URL нет учётных данных) |

## Контейнеры и порты

Рабочий контейнер создан файлом `/opt/insain-agent/docker-compose.calc-only.yml`.

`docker inspect insain-calc-api`, **2026-10-25T07:17:22Z**:

| Поле | Значение |
| --- | --- |
| Имя | `insain-calc-api` |
| Сервис compose | `calc-api` |
| `com.docker.compose.project.working_dir` | `/opt/insain-agent` |
| `com.docker.compose.project.config_files` | `/opt/insain-agent/docker-compose.calc-only.yml` |
| Образ | `insain-agent-calc-api` |
| Image ID | `sha256:fe480dff338d4104221779bf2649be308e43302aa54c06c7f8890c6adb5b6ec9` (на 2026-10-25T18:32:37Z) |
| Состояние | `running`, health `healthy` |
| Создан | 2026-10-25T18:28:58Z |
| Restart | `always` |
| Команда | `uvicorn main:app --host 0.0.0.0 --port 8001` |
| WorkingDir | `/app/calc_service` |
| Публикация порта | `127.0.0.1:8002` → `8001/tcp` |
| Bind | `/opt/insain-agent/calc_service/data` → `/app/calc_service/data:rw` |

`docker compose -f /opt/insain-agent/docker-compose.calc-only.yml ps -a`, **2026-10-25T07:18:48Z**: один сервис `calc-api`, контейнер `insain-calc-api`, статус `Up … (healthy)`, порты `127.0.0.1:8002->8001/tcp`.

`docker ps -a`, **2026-10-25T07:12:02Z** и снова **2026-10-25T07:17:22Z**: на хосте один контейнер, `insain-calc-api`.

Объявление порта в самом `docker-compose.calc-only.yml` (разбор ключей файла, **2026-10-25T07:18:48Z**): `"127.0.0.1:8002:8001"`. Комментарий в строке 1 этого файла: «VDS: только calc-api. Рабочий контейнер insain-calc-api создан этим файлом».

`/opt/insain-agent/docker-compose.yml` описывает локальный запуск `calc-api` и `tg-bot` (комментарий строки 1, **2026-10-25T07:18:48Z**). У `calc-api` в этом файле порт объявлен как `"8001:8001"`. Label работающего контейнера указывает на `docker-compose.calc-only.yml`.

Слушающие сокеты хоста, `ss -tln`, **2026-10-25T07:17:22Z**:

| Адрес | Порт | К снимку проекта |
| --- | --- | --- |
| `5.181.252.133` | 80, 443 | HTTP/HTTPS nginx |
| `127.0.0.1` | 8002 | API калькуляторов |
| `127.0.0.1` | 3306 | локальный MySQL (имена доступа — в `wp-config.php`) |
| `127.0.0.1` | 25, 9090 | прочие локальные сокеты, процесс по `ss -tln` не виден |
| `0.0.0.0` и `[::]` | 21, 22 | FTP и SSH |
| `*` | 9191 | прочий сокет, процесс не виден |
| `127.0.0.53`, `127.0.0.54` | 53 | локальный DNS |

Внутри контейнера процесс слушает `8001` (`ps -eo pid,cmd`, **2026-10-25T07:17:22Z**): `uvicorn main:app --host 0.0.0.0 --port 8001`.

## Образы

`docker images insain-agent-calc-api` и `docker inspect insain-calc-api`, **2026-10-25T18:32:37Z**.

| Тег | ID | Создан | Кто использует |
| --- | --- | --- | --- |
| `insain-agent-calc-api:latest` | `fe480dff338d` | 2026-10-25 21:28:21 +0300 | работающий `insain-calc-api` |
| `insain-agent-calc-api:rollback` | `fe480dff338d` | 2026-10-25 21:28:21 +0300 | тот же образ: `infra/deploy.sh` тегирует `latest` перед каждой сборкой |
| `insain-agent-calc-api:deploy-2026-10-25` | `e8efca23463a` | 2026-10-25 09:49:02 +0300 | образ задачи 0.5, не запущен |

Полный ID `latest`: `sha256:fe480dff338d4104221779bf2649be308e43302aa54c06c7f8890c6adb5b6ec9`. Контейнер пересоздан
2026-10-25T18:28:58Z при проверке автоотката (`SMOKE_EXTRA_PATH=/api/v1/nonexistent`), health `healthy`.

## WordPress

| Факт | Значение | Команда | Время |
| --- | --- | --- | --- |
| Версия ядра | 6.9.5 | `sudo -u www-data wp core version --path=/var/www/insain.ru` | 2026-10-25T07:12:02Z и 2026-10-25T07:17:22Z |
| PHP, которым выполняется wp-cli | 8.2.30 | `sudo -u www-data wp eval 'echo PHP_VERSION;' --path=/var/www/insain.ru` | 2026-10-25T07:17:22Z |

### insain-calc-bridge

`sudo -u www-data wp plugin get insain-calc-bridge --field=version --path=/var/www/insain.ru` — **0.2.6** (**2026-11-04T04:28:40Z**).

`sudo -u www-data wp plugin status insain-calc-bridge --path=/var/www/insain.ru`, **2026-11-04T04:28:40Z**: имя Insain Calc Bridge, статус Active, версия 0.2.6, автор Insain. Описание: мост ez Form Calculator и Python calc_service (методы `insaincalc.calcApi`, `showResult`, `showError`, `syncUrl`).

Снимок **2026-10-25T07:12:02Z** и **2026-10-25T07:17:22Z**: `wp plugin get` вернул **0.2.3**; `wp plugin status` — Active, версия 0.2.3.

### Активные плагины

`sudo -u www-data wp plugin list --path=/var/www/insain.ru --status=active --fields=name,status,version,update`, **2026-10-25T07:12:02Z**. 29 активных. Колонка `update` — как её вернул wp-cli. Строка `insain-calc-bridge` в таблице — версия на дату этого списка (**0.2.3**); на **2026-11-04T04:28:40Z** версия **0.2.6** (см. выше).

| name | version | update |
| --- | --- | --- |
| advanced-custom-fields | 6.8.0 | available |
| akismet | 5.7 | available |
| cookie-notice | 3.0.2 | available |
| contact-form-7 | 6.1.5 | unavailable |
| cyr2lat | 6.7.0 | available |
| easy-woocommerce-auto-sku-generator | 1.3.1 | available |
| ez-form-calculator-premium | 2.14.0.2 | none |
| imagerecycle-pdf-image-compression | 3.1.18 | none |
| insain-calc-bridge | 0.2.3 | none |
| insainParse | (пусто) | none |
| jetpack | 15.7.1 | unavailable |
| litespeed-cache | 7.8.1 | available |
| mihdan-disable-aggressive-updates-master | 1.0 | none |
| porto-functionality | 3.8.5 | none |
| simple-google-recaptcha | 3.9 | none |
| user-role-editor | 4.64.6 | available |
| woocommerce | 10.7.0 | unavailable |
| wc-dynamic-pricing-and-discounts | 2.5 | none |
| js_composer | 8.7.2 | available |
| wp-media-folder | 6.2.2 | available |
| wp-media-folder-addon | 4.1.5 | available |
| wp-media-folder-gallery-addon | 2.6.13 | available |
| wt_geotargeting_pro | 1.18.1 | none |
| counter-yandex-metrica | 1.4.3 | none |
| yith-woocommerce-ajax-navigation | 5.19.0 | available |
| yith-woocommerce-ajax-search | 2.23.0 | available |
| duplicate-post | 4.6 | unavailable |
| wordpress-seo | 27.5 | available |
| tinkoff-woocommerce | 2.2.0 | none |

После обновления `wt_geotargeting_pro` до 1.18.1 (21.11.2026) PHP warning `Wt::__wakeup()` в `/var/www/insain.ru/wp-content/plugins/wt_geotargeting_pro/includes/WtKit.php` пропал из вывода `wp plugin list`.

21.11.2026 (`ai-seo-geo-yoast`): `wp-content/mu-plugins/insain-geo-yoast-fix.php` подставляет маски `{region_*}` в Yoast OG/Twitter/JSON-LD и отсекает ботов и запросы без публичного IPv4 от DaData. Таблица кэша `wp_insain_wt_gt_geolocation_cache` (6 месяцев, cron `wt_geotargeting_pro_geolocation_delete_old_cache`). Модалка города: `wp-content/themes/insain/modal/region-selection-generate.php`, первый клик без гонки `href`.

29.11.2026 (`ai-seo-org-schema`): mu-plugins на проде — `insain-geo-yoast-fix.php` (только на сервере) и `insain-org-schema.php` (из git `wp-mu-plugins/`, `Organization` и `LocalBusiness` в JSON-LD по записям `region` WT).

12.12.2026 (`search-db-cleanup`): деактивированы `yith-woocommerce-ajax-search` 2.23.0 и `litespeed-cache` 7.8.1 (файлы сохранены), удалён старый debug-лог LiteSpeed 4,7 ГБ; очищены сироты и сжаты таблицы `wp_insain_wc_product_meta_lookup` (577 → 4,6 МБ) и `wp_insain_term_relationships` (6 → 2 МБ); `innodb_buffer_pool_size` увеличен с 128M до 512M (`/etc/mysql/mariadb.conf.d/99-insain-tuning.cnf`).

## Бот

Бот на VDS не запущен: на проде поднят только calc-api. Снимок 25–26.10.2026 это фиксирует.

07.11.2026: продуктовая пауза снята (`docs/vision.md` G5). Возврат на VDS — задача эпика G5, не этот снимок. Локально: `make bot-up`. Тесты `bot_service/tests` в `make check`.

Статус на **26.10.2026**: на VDS бот не деплоился. `bot_service/AGENTS.md` тогда ещё не было.

Повторная проверка VDS, **2026-10-25T09:17:59Z**, только чтение, файлы на сервере не менялись:

| Команда | Результат |
| --- | --- |
| `docker inspect -f '{{json .Config.Labels}}' insain-calc-api` | `com.docker.compose.project.config_files` = `/opt/insain-agent/docker-compose.calc-only.yml`, сервис `calc-api`, `working_dir` = `/opt/insain-agent` |
| `docker ps -a` | один контейнер, `insain-calc-api`, статус `Up 2 hours (healthy)` |
| `docker ps -a --filter name=insain-tg-bot` | пусто |

В локальном `docker-compose.yml` сервис `tg-bot` стоит за `profiles: [bot]`. Без `--profile bot` compose его не поднимает. Этот файл на VDS не выкладывался. `docker-compose.calc-only.yml` и `infra/deploy.sh` бота не содержат и в этой задаче не менялись.

Проверено **2026-10-25T07:17:22Z**:

| Команда | Результат |
| --- | --- |
| `docker ps -a` | контейнера бота нет, есть только `insain-calc-api` |
| `docker ps -a --filter name=insain-tg-bot` | пусто |
| `ps -eo pid,cmd` (фильтр `bot.py`, `aiogram`, `insain-tg`, `uvicorn`, `telegram`) | единственное совпадение — uvicorn калькулятора |
| `systemctl list-units --all --type=service` (фильтр `insain`, `telegram`, `tg-bot`) | совпадений нет |
| `docker images` | образа бота нет |

`docker-compose.calc-only.yml` содержит один сервис, `calc-api` (разбор файла, **2026-10-25T07:18:48Z**). Комментарий строки 1: «VDS: только calc-api».

`docker-compose.yml` описывает сервис `tg-bot`: `container_name insain-tg-bot`, сборка `./bot_service`, `env_file: .env`, переменная `CALC_API_URL` задана в файле литералом (значение не копировалось), volume `./logs`, `restart always`. Этот compose работающий контейнер не создавал. С **25.10.2026** в локальном файле у `tg-bot` есть `profiles: [bot]`; снимок VDS выше снят до выкладки этой правки.

Слова «консервация» в комментариях обоих compose-файлов нет (`grep -n '^#'`, **2026-10-25**, сразу после 07:18:48Z).

## Секреты

Только расположение и имена. Значения не снимались и сюда не входят.

### WordPress

Файл `/var/www/insain.ru/wp-config.php`, `ls -l`: `-rw-r--r-- www-data www-data`, дата файла May 1 18:31. Имена констант, `grep -oE "define\(\s*'[A-Z0-9_]+'"`, **2026-10-25T07:17:22Z**:

`WP_CACHE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_CHARSET`, `DB_COLLATE`, `AUTH_KEY`, `SECURE_AUTH_KEY`, `LOGGED_IN_KEY`, `NONCE_KEY`, `AUTH_SALT`, `SECURE_AUTH_SALT`, `LOGGED_IN_SALT`, `NONCE_SALT`, `WP_DEBUG`, `WP_DEBUG_LOG`, `WP_DEBUG_DISPLAY`, `FS_METHOD`, `WP_MEMORY_LIMIT`, `ABSPATH`.

Вариант с двойными кавычками в `define` не найден (тот же `grep`, код возврата 1).

### TLS

Пути из `/etc/nginx/sites-enabled/insain.ru`, **2026-10-25T07:17:22Z**:

| Что | Путь |
| --- | --- |
| Сертификат insain.ru | `/etc/letsencrypt/live/insain.ru/fullchain.pem` |
| Ключ insain.ru | `/etc/letsencrypt/live/insain.ru/privkey.pem` |
| Сертификат test.insain.ru | `/etc/letsencrypt/live/test.insain.ru/fullchain.pem` |
| Ключ test.insain.ru | `/etc/letsencrypt/live/test.insain.ru/privkey.pem` |

### Бот и `.env`

`ls -l /opt/insain-agent/.env`, **2026-10-25T07:11:50Z**: файла нет. Каталог `/opt/insain-agent` в **2026-10-25T07:17:22Z** содержит `.env.example` и не содержит `.env`.

Обход `/opt/insain-agent` и `/home/agent` (глубина до 3, имена `.env`, `.env.*`, `*.env`, `credentials.json`, `wp-config.php`), **2026-10-25T07:17:22Z**: найден только `/opt/insain-agent/.env.example`.

Имена переменных в примере, `grep -oE '^[A-Za-z_][A-Za-z0-9_]*' /opt/insain-agent/.env.example`, **2026-10-25T07:18:48Z**: одно имя, `TELEGRAM_TOKEN`.

В `docker-compose.yml` у сервиса `tg-bot` указан `env_file: .env` (разбор ключей, **2026-10-25T07:17:22Z**). Комментарий этого файла: для бота нужен `.env` в корне репозитория.

### Окружение контейнера API

`docker inspect insain-calc-api`, из `Config.Env` записаны только имена, **2026-10-25T07:17:22Z**.

Имя проекта: `SITE_URL`. В `docker-compose.calc-only.yml` оно задано литералом у сервиса `calc-api` (значение в файл не копировалось; отдельно проверенное значение в контейнере — публичный адрес `https://insain.ru`, см. раздел адресов).

Остальные имена пришли из базового образа Python и в `docker image inspect insain-agent-calc-api:latest` совпадают (**2026-10-25T07:18:48Z**): `PATH`, `LANG`, `GPG_KEY`, `PYTHON_VERSION`, `PYTHON_SHA256`, `PYTHONDONTWRITEBYTECODE`, `PYTHONUNBUFFERED`. `SITE_URL` в env образа нет, оно задаётся при запуске.

## Известный хвост: `stash@{0}`

`git -c safe.directory=/opt/insain-agent -C /opt/insain-agent stash list`, **2026-10-25T07:17:22Z**:

`stash@{0}: On feature/agent-logic: task-0.5-prod-tree-before-main`

| Факт | Значение | Команда |
| --- | --- | --- |
| Хеш | `fdbe29f4ee6e775b5bc17fd55b13fb31b7f9b7dd` | `rev-parse stash@{0}` |
| Дата | 2026-10-25 09:48:25 +0300 | `log -1 --format=%ci stash@{0}` |

`stash show --stat stash@{0}`, то же время. Строка удалённого файла из `infra/` из цитаты убрана:

```
 calc_service/data/materials/puzzle.json | 14 ++++++-------
 docker-compose.calc-only.yml            | 36 +++++++++++++++++++++++++++++++++
 infra/deploy.sh                         | 20 +++++++++---------
```

Stash не применялся. `status -sb` в тот же момент показывает чистый `main`, совпадающий с `origin/main`.
