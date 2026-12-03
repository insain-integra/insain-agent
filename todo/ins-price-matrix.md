# ins-price-matrix

Статус: черновик
Сложность: высокая
Implementer: Gemini 4 Hydrogen High
Reviewer: Grok 4.7
Site ops: Opus 5.5
Почему: новый модуль сразу в трёх контурах (calc_service, mu-plugin WP, infra/deploy.sh), шаг на проде без skill

## Цель

На карточках `INS…` с калькулятором (пилот: пазлы `2586792` → `puzzle`, металлические значки `3141` → `metal_pins`, закатные значки `4818` → `button_pins`) над вкладками «Описание / Требования к макету» выводится серверный (SSR) блок таблицы цен «варианты × тиражи» с переключателем `[ Стандарт ] / [ Эконом — выгоднее ]`. Цифры блока и `AggregateOffer` в JSON-LD берутся из `calc_service` по конфигу в git; после смены цены в JSON и `bash infra/deploy.sh` калькулятор, таблица и `AggregateOffer` обновляются без ручной правки мета.

## Контекст и ссылки

- `BACKLOG.md`, «Решение владельца» → 04.12.2026, пункты 1–2 — согласованная архитектура (ориентиры `coral-print.ru`, `gprint.ru`).
- `calc_service/main.py` — существующие эндпоинты `/api/v1/*`; `calc_service/calculators/base.py` — `BaseCalculator.execute()`, `ProductionMode` (0 — эконом, 1 — стандарт).
- `calc_service/calculators/puzzle.py`, `metal_pins.py`, `button_pins.py` — параметры и дефолты для строк матриц (все три принимают `mode` 0/1/2).
- `wp-mu-plugins/insain-product-schema.php` — текущий `Product`/`AggregateOffer` по мета `_insain_price_from`/`_insain_price_to`; `calc_service/tests/test_mu_product_schema.py` — образец теста mu-plugin.
- `scripts/wp_content_sync.py`, `scripts/wp_content_apply.php` (`PRODUCT_PRICE_META_KEYS`, список мета на строке ~167) — запись мета карточек с бэкапом и `restore`.
- `infra/deploy.sh` — ворота, smoke, откат.
- `docs/site/access-tools.md`, раздел «mu-plugins» — порядок выкладки mu-plugin на прод.
- Skill `deploy-api` — выкатка API.
- Остальное не открывать.

## Scope

- В git (Implementer):
  1. `calc_service/data/price_matrices.json` (json5 с комментариями): по ключу матрицы (`slug`) — `calc_slug`, базовые параметры расчёта, `rows` (подпись варианта + переопределения параметров), `quantities` (колонки-тиражи), режимы `[1, 0]`. Пилот — три матрицы `puzzle`, `metal_pins`, `button_pins`; варианты и тиражи — из дефолтов и типовых опций форм 79/34/12. Цен, наценок и сроков в файле нет — только параметры расчёта.
  2. `calc_service/price_matrix.py` — сборка матрицы: каждая ячейка = `get_calculator(calc_slug).execute(params)`. Ответ: `slug`, `calc_slug`, `quantities`, `rows` (подписи), `modes.standard` и `modes.economy` — ячейки `{price, unit_price, time_ready}`, плюс `low_price`, `high_price`, `offer_count`. `low_price`/`high_price` — минимум и максимум `unit_price` **только по режиму Стандарт** (решение человека 04.12.2026); `offer_count` — число ячеек Стандарта. Внутренние `code` материалов в ответ не уходят.
  3. `calc_service/main.py` — `GET /api/v1/price_matrix/{slug}`; неизвестный slug — 404, ошибка расчёта ячейки — 400 с текстом по-русски.
  4. `calc_service/tests/test_price_matrix.py` — конфиг валиден (все `calc_slug` зарегистрированы, каждая ячейка считается); ячейка совпадает с `POST /api/v1/calc/{calc_slug}` на тех же параметрах (`price`, `unit_price`); эконом не дороже стандарта в каждой ячейке; `low_price`/`high_price`/`offer_count` по Стандарту; 404 на неизвестный slug; в ответе нет ключа `code`.
  5. `wp-mu-plugins/insain-price-matrix.php`:
     - хук `woocommerce_after_single_product_summary`, приоритет `5` (до вкладок, приоритет `10`); только single product со SKU `INS…` и непустой мета `_insain_calc_slug`;
     - серверный `wp_remote_get` на `http://127.0.0.1:8002/api/v1/price_matrix/{slug}` (базовый адрес через фильтр `insain_price_matrix_api_base`), таймаут ≤ 3 с;
     - кэш: transient на 24 ч + последний удачный ответ в option (`last_good`, отключается фильтром `insain_price_matrix_use_last_good` для проверки); API недоступен — выводится `last_good`; нет и его — блок не выводится, страница не ломается;
     - вёрстка: переключатель `[ Стандарт ] / [ Эконом — выгоднее ]`, по умолчанию открыт Стандарт; в ячейке сумма крупно, `₽/шт` мелко; стили `.ins-pm-*` инлайн только на таких страницах; переключение — CSS (радио) или минимальный инлайн-JS без внешних зависимостей; без подстановки в ezFC;
     - функция-геттер данных матрицы для текущей карточки (её использует `insain-product-schema.php`);
     - WP-CLI-команда `wp insain-price-matrix flush` — сбрасывает transients матриц (option `last_good` не удаляет, перезаписывается при следующем удачном ответе).
  6. `wp-mu-plugins/insain-product-schema.php` — при `_insain_calc_slug` и доступных данных матрицы `AggregateOffer` берёт `lowPrice`, `highPrice`, `offerCount` из матрицы (приоритет над `_insain_price_from`/`_insain_price_to`); без матрицы — поведение как сейчас.
  7. `calc_service/tests/test_mu_price_matrix.py` (+ правка `test_mu_product_schema.py`) — хуки, приоритет `< 10`, мета `_insain_calc_slug`, команда `flush`, отсутствие захардкоженных цен; `php -l`, если `php` есть в PATH.
  8. `scripts/wp_content_sync.py`, `scripts/wp_content_apply.php`, `calc_service/tests/test_wp_content_sync.py` — мета `_insain_calc_slug` разрешена к записи, попадает в бэкап и `restore`.
  9. `infra/deploy.sh` — после успешного smoke: доп. проверка `GET /api/v1/price_matrix/puzzle` = 200; затем шаг `sudo -u www-data wp insain-price-matrix flush --path="$INSAIN_WP_PATH"` (`INSAIN_WP_PATH` по умолчанию `/var/www/insain.ru`). Неудача сброса — предупреждение в выводе, не откат API. Шапку-комментарий скрипта дополнить.
  10. Доки: `docs/data-formats.md` (формат `price_matrices.json` и ответа эндпоинта), `docs/site/access-tools.md` (новый mu-plugin и команда `flush`), `docs/site/content-inventory.md` (источник `AggregateOffer` для карточек с матрицей).
- На проде (Site ops, под `python scripts/dev.py lock acquire prod ins-price-matrix`):
  1. Выкатка API с `main` по skill `deploy-api`; в выводе `deploy.sh` — 200 на `price_matrix/puzzle` и строка о сбросе кэша (до выкладки mu-plugin команда `flush` ещё не существует — ожидаемое предупреждение, зафиксировать в журнале).
  2. Выкладка `insain-price-matrix.php` и обновлённого `insain-product-schema.php` по `docs/site/access-tools.md` («mu-plugins»), `php8.2 -l` до и после.
  3. Мета `_insain_calc_slug` на `2586792`, `3141`, `4818` через `wp_content_sync.py batch` (dry-run → `--apply`); путь бэкапа `/tmp/wp-content-….json` — в отчёт.
  4. `sudo -u www-data wp insain-price-matrix flush --path=/var/www/insain.ru` и проверки из критериев.
  5. Скриншоты блока на трёх карточках (ширина 1440 и 390 px) для приёмки человеком.

## Файлы

- `calc_service/data/price_matrices.json`
- `calc_service/price_matrix.py`
- `calc_service/main.py`
- `calc_service/tests/test_price_matrix.py`
- `calc_service/tests/test_mu_price_matrix.py`
- `calc_service/tests/test_mu_product_schema.py`
- `calc_service/tests/test_wp_content_sync.py`
- `wp-mu-plugins/insain-price-matrix.php`
- `wp-mu-plugins/insain-product-schema.php`
- `scripts/wp_content_sync.py`
- `scripts/wp_content_apply.php`
- `infra/deploy.sh`
- `docs/data-formats.md`
- `docs/site/access-tools.md`
- `docs/site/content-inventory.md`

## Не-scope

- Вкладка «Описание» и стиль `.ins-prod-*` — задача `todo/ins-prod-template.md`.
- Клик по ячейке с подстановкой параметров в ezFC.
- Матрицы для остальных калькуляторных карточек и массовая волна `INS…`.
- Карточки без калькулятора (шоколад `5610` и др.), `FAQPage`, `/llms.txt`.
- Формы ezFC, `ezfc_form_id`, `_price`; страничный кэш (`ai-seo-perf-assets`).
- Изменение цен, наценок и сроков в `data/`.

## Критерии приёмки

Каждый пункт — команда и ожидаемый результат.
Скрипт через `@'…'@ | python -` в PowerShell 5.1 — первой строкой `$OutputEncoding = New-Object System.Text.UTF8Encoding $false`, иначе кириллица в нём станет `?`.

- [ ] `python -m pytest calc_service/tests/test_price_matrix.py calc_service/tests/test_mu_price_matrix.py calc_service/tests/test_mu_product_schema.py calc_service/tests/test_wp_content_sync.py -q` — все `passed`.
- [ ] `make calc-up`, затем `curl.exe -s http://127.0.0.1:8001/api/v1/price_matrix/puzzle` — JSON с `modes.standard` и `modes.economy`, `low_price < high_price`, нет ключа `code`; `curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:8001/api/v1/price_matrix/nope` — `404`.
- [ ] `ssh insain-prod "curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8002/api/v1/price_matrix/puzzle"` — `200` (так же для `metal_pins`, `button_pins`).
- [ ] `curl.exe --compressed -fsS https://insain.ru/catalog/kalkulyator-pazlov/` — ровно один блок `ins-pm`, он стоит в HTML раньше `woocommerce-tabs`; есть подписи «Стандарт» и «Эконом — выгоднее»; так же на `3141` и `4818`.
- [ ] JSON-LD тех же страниц: один `Product` с `AggregateOffer`, `lowPrice`/`highPrice` равны `low_price`/`high_price` ответа API на проде; `python scripts/check_org_schema.py` — без регрессий.
- [ ] Вывод `bash infra/deploy.sh` на VDS после выкладки mu-plugin содержит `GET /api/v1/price_matrix/puzzle → 200` и строку об успешном сбросе кэша матриц.
- [ ] Отказ API: `ssh insain-prod "sudo -u www-data wp eval '<сброс transient матрицы puzzle; фильтр insain_price_matrix_api_base → http://127.0.0.1:1; вывод рендера блока для 2586792>' --path=/var/www/insain.ru"` — блок выводится из `last_good`; тот же вызов с фильтром `insain_price_matrix_use_last_good` → `false` — пустая строка без PHP-ошибок.
- [ ] `sudo -u www-data wp post meta get <id> ezfc_form_id` для `2586792`/`3141`/`4818` — `79`/`34`/`12`; smoke расчёта формы на каждой странице проходит.
- [ ] Скриншоты блока на 1440 и 390 px на трёх карточках — принято человеком через `AskQuestion`.

## Проверки

- [ ] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: новый вывод на трёх карточках и серверный запрос WP → API на каждом промахе кэша. Откат: `rename` mu-plugin в `.disabled` (`docs/site/access-tools.md`), мета — `wp_content_sync.py restore --backup <путь> --apply`, API — автооткат `deploy.sh` или выкатка прежнего коммита.
- Цены: JSON цен не меняются; `price_matrices.json` — только параметры расчёта.
- Формы: нет; ezFC и `ezfc_form_id` не трогаются.

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату
[docs/agents/workflow.md](../docs/agents/workflow.md). Замечания ревью — ниже, в «Ревью N».

- 2026-12-04 — Analyst, Opus 5.5 — задача оформлена по решению владельца 04.12.2026; `lowPrice`/`highPrice` — только по Стандарту — дальше Implementer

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
