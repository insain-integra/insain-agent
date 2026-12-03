# ai-seo-ins-products

Статус: выкатка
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

- [x] `python scripts/dev.py check` — зелёный вывод (включая тесты нового чекера и `wp_content_sync.py`).
- [ ] `python scripts/wp_content_sync.py batch --manifest site/products/ins-pilot-manifest.json` — `dry-run` показывает только 4 пилотные карточки с `sku=INS…`, без `prg`/`dbp` и без ошибок.
- [ ] `python scripts/wp_content_sync.py batch --manifest site/products/ins-pilot-manifest.json --apply` — `match=yes` по каждой карточке, путь автобэкапа `/tmp/wp-content-*.json` записан в отчёт, `wp yoast index` и `wp cache flush` отработали без ошибок.
- [ ] `python scripts/check_ins_products.py` — код выхода `0`, по всем пилотным URL выведено `ok`: HTTP 200, ровно один `<h1>`, непустые `<title>` и `<meta name="description">`, есть таблица характеристик `<table>`, валидный JSON-LD `Product` с `Offer`/`AggregateOffer` (`RUB`, `PreOrder`, `seller` → `#organization`, `sku` вида `INS…`), нет масок `{region_*}` и сырых шорткодов `[vc_…]`/`[porto_…]`.
- [ ] `ssh insain-prod "sudo -u www-data wp post meta get <id> ezfc_form_id --path=/var/www/insain.ru"` — значение `ezfc_form_id` на каждой пилотной калькуляторной карточке совпадает с замером до; smoke расчёта на странице карточки работает.
- [ ] При добавлении `wp-mu-plugins/insain-product-schema.php` — `ssh insain-prod "php8.2 -l /var/www/insain.ru/wp-content/mu-plugins/insain-product-schema.php"` выводит `No syntax errors detected`, а на случайной карточке `prg…` и на главной странице HTTP 200 без регрессий (проверено `python scripts/check_org_schema.py`).
- [x] В `.cursor/skills/site-woo-product/SKILL.md` снята пометка «Статус каркаса», зафиксированы проверенные шаги пилота и критерии проверки для массовой волны.

## Проверки

- [x] `python scripts/dev.py check` — зелёный вывод
- [ ] `python scripts/check_ins_products.py` — все пилотные карточки `ok`
- [ ] `python scripts/check_org_schema.py` — зелёный вывод (нет регрессии `Organization`/`LocalBusiness` от `mu-plugin`)
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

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
- 2026-12-03 — Site ops, Opus 5.5 — Шаг 0 (только чтение): 62 карточки `INS…` в `site/products/ins-inventory.json`, аудит JSON-LD 9 страниц и пилот 5 карточек в `site/products/ins-pilot-audit.json`; Yoast не даёт `Product`, WC `Product` только при `_price` и некорректен — нужен `insain-product-schema.php` — дальше Implementer.
- 2026-12-03 — Implementer, Gemini 4 Hydrogen High — реализованы `wp-mu-plugins/insain-product-schema.php`, мета `_insain_price_from`/`_insain_price_to`/`_insain_offer_count` в `wp_content_sync.py`/`wp_content_apply.php`, чекер `scripts/check_ins_products.py`, доработан `.cursor/skills/site-woo-product/SKILL.md`, подготовлены расчёты `calc_service` и черновики 5 карточек (`site/products/ins-pilot-manifest.json` и `*.html`) — дальше человек (согласование цен, текстов и ориентиров до выкладки).

```text
Блокер: для «Магниты ПВХ» (4887, INS5724) нет формы и _price — выдумывать цену/тираж/срок запрещено; также требуется подтвердить цену 35 ₽ для «Шоколад 5 г» (5610, INS5832), выбранные ориентиры «от» из calc_service для 3 калькуляторных карточек (2586792, 3141, 4818) и черновики текстов/Yoast для всех 5 пилотных карточек.
Пробовал: рассчитаны ориентиры через PuzzleCalculator, MetalPinsCalculator и ButtonPinsCalculator (2026-12-03); проверены черновики 4 карточек без TBD (check_ins_products.py --check-draft --only INS7277,INS8573,INS1555,INS5832 — ok); 4887 оставлен с TBD до ответа владельца.
Гипотеза: после подтверждения цены/срока/тиража для 4887 и выбора ориентиров «от» (за минимальный тираж или за шт. на крупном тираже) черновики финализируются за 1 правку в worktree.
Вопрос: какой ориентир цены «от» (и мин. тираж/срок) ставить для «Магниты ПВХ» (4887), актуальна ли цена 35 ₽ для «Шоколад 5 г» (5610), какие ориентиры «от» утвердить для 3 калькуляторных карточек и согласованы ли черновики текстов/таблиц/Yoast?
Следующая сессия: Implementer, модель Gemini 4 Hydrogen High (внести ответы владельца в 4887 и манифест, прогнать check_ins_products.py --check-draft и передать Reviewer)
```
- 2026-12-03 — человек — решения по пилоту: (1) для 3 калькуляторных карточек использовать AggregateOffer с вилкой цены за 1 шт. (пазлы 2586792: 276–448 ₽; значки металл 3141: 80–355 ₽; значки закатные 4818: 20–269 ₽), таблицу тиражей и подсказку для ИИ-агентов про онлайн-калькулятор и API `/api/v1/calc/<slug>` + `/api/v1/schema/<slug>`; (2) для «Шоколад 5 г» (5610) цена от 35 ₽ и черновик подтверждены; (3) «Магниты ПВХ» (4887) убрать из пилота (оставить 4 карточки), а создание калькулятора магнитов ПВХ записать в «Найдено вне scope» (оформить задачей после пилота) — дальше Implementer.
- 2026-12-04 — Implementer, Gemini 4 Hydrogen High — реализованы все решения пилота: исключена карточка `4887`, настроены `AggregateOffer` (`price_from`/`price_to`) и подсказки про онлайн-калькулятор + API для `2586792`/`3141`/`4818`, подтверждена `5610`, усилены `insain-product-schema.php`, `check_ins_products.py`, тесты и `SKILL.md`; `check_ins_products.py --check-draft` и `dev.py check` зелёные — дальше Reviewer.
- 2026-12-04 — Reviewer, Grok 4.7 — принято по diff (Ревью 1): 4 карточки без `4887`, вилки `AggregateOffer` и `Offer` 35 ₽ совпали с решением человека и пересчётом `calc_service`, mu-plugin не трогает `prg…`/`dbp…`, главную и узлы `Organization`/`LocalBusiness`; прод-критерии остаются на Site ops — дальше человек (слияние в `main`, затем выкладка).
- 2026-12-04 — человек — принято по diff, слияние в `main` и выкладка на прод — дальше Site ops.

## Ревью 1

**Итог:** принято. Статус остаётся `ревью`.

**Критерии (git):**

- [x] Пилот — ровно 4 операции `2586792` (`INS7277`, `puzzle`), `3141` (`INS8573`, `metal_pins`), `4818` (`INS1555`, `button_pins`), `5610` (`INS5832`, без формы). `4887` в манифесте и в `site/products/*.html` нет (остаётся только в инвентаре и аудите).
- [x] `AggregateOffer`: `276–448`, `80–355`, `20–269` (`price_from` = lowPrice на крупном тираже, `price_to` = highPrice на минимальном). `5610` — только `price_from` `35` → `Offer`. Пакет `build_batch_package` пишет `_insain_price_from`/`_insain_price_to` и Yoast, не пишет `ezfc_form_id` и `_price`. У трёх калькуляторных карточек `excerpt` не передаётся (пустой отрывок и форма на месте summary не затираются). У `5610` отрывок не `[porto_block name="getprice"]` (инвентарь: `post_excerpt_is_getprice_block=false`).
- [x] Пересчёт `PuzzleCalculator` / `MetalPinsCalculator` / `ButtonPinsCalculator` по `calc_note`: границы вилок и сетки тиражей (пазлы `1/10/50/100`, металл `50/100/500/1000`, закатные `1/100/500/2500`) совпали с HTML. Скидки «от 5%» / «от 10 до 25%» и самовывоз Екатеринбург/Снежинск — из `docs/site/facts.md`.
- [x] Подсказка API на трёх калькуляторных карточках: `POST /api/v1/calc/<slug>`, `GET /api/v1/param_schema/<slug>`, `GET /api/v1/tool_schema/<slug>` — эти маршруты есть в `calc_service/main.py`. Строки `/api/v1/schema/<slug>` нет. У `5610` подсказки нет (`calc_slug` не задан).
- [x] `wp-mu-plugins/insain-product-schema.php` безопасен для прода по чтению кода: не-`INS` SKU (в том числе `prg…`/`dbp…`) получают исходный markup WooCommerce; фильтр графа сразу выходит, если текущий объект не одиночный товар `INS…` (главная, архивы, прочие типы). Узлы `Organization` и `LocalBusiness` не изменяются (приоритет 25, после `insain-org-schema.php` на 20); на карточке `INS…` дописывается `Product` и при отсутствии `mainEntity` у `WebPage` ставится ссылка на `#product`. Пустое, нечисловое, нулевое, отрицательное и нескалярное `_insain_price_from` не создаёт узел. `AggregateOffer` только если `_insain_price_to` разобрался и строго больше `price_from`, иначе один `Offer`. `offerCount` добавляется только при положительном int.
- [x] `scripts/check_ins_products.py --check-draft` — код 0, `ok draft` по всем 4 URL (прогон Reviewer).
- [x] `python -m pytest calc_service/tests/test_check_ins_products.py calc_service/tests/test_mu_product_schema.py calc_service/tests/test_wp_content_sync.py -q` — `16 passed, 2 skipped` (skip — локальный `php -l`, PHP CLI на Windows нет). `python scripts/dev.py check` — по журналу Implementer код 0 (`1003 passed, 2 skipped` / `82 passed`); в diff нет правок калькуляторов и `calc_service/data`.
- [x] `.cursor/skills/site-woo-product/SKILL.md`: пометки «каркас» нет, зафиксированы `AggregateOffer`/`Offer`, эндпоинты `param_schema`/`tool_schema`, чекер и волна на `Grok 4.7`. `docs/dashboard.md` в diff соответствует `Статус: ревью`. Общие файлы (`forms.md`, `EPIC-*`, `STATUS.md`, `BACKLOG.md`, `content-inventory.md`) не менялись.

**Критерии (прод, не блокируют ревью diff):** `batch` dry-run/`--apply`, живой `check_ins_products.py`, `check_org_schema.py`, `php8.2 -l` mu-plugin, неизменность `ezfc_form_id` и smoke калькуляторов — Site ops после слияния в `main`.

**Замечания:**

- `желательно`: в `4818-button-pins.html` два итога тиража на 1 ₽ выше вывода калькулятора: 100 шт. «3 053 ₽» при `3052.35`, 2 500 шт. «47 622 ₽» при `47621.25`. Цена за штуку (31 ₽ и 20 ₽) и вилка `20–269` верные.
- `желательно`: у пазлов срок «от 2 рабочих дней» в стандартном режиме не сходится с `time_ready` ≈ 8,4–10,6 ч (около 1 рабочего дня при делении на 8). Эконом ≈ 3,0–3,3 дня — с первым абзацем «от 3 рабочих дней» сходится; в таблице для эконома написано «3–4».

## Найдено вне scope

- Дубли SKU у опубликованных `INS…`: `INS2932` (2586663, 5531), `INS2941` (2586724, 5553), `INS8859` (2195356, 4932), `INS8915` (2195343, 4931) — `sku` в `Product` не уникален; разобрать до массовой волны.
- `_price=1` (заглушка) у 22 калькуляторных карточек → WooCommerce публикует в JSON-LD `Offer` 1 ₽ `InStock`; закрывается mu-plugin для всех `INS…`, но в пилоте — только 4 карточки.
- У части карточек без Yoast `metadesc` (например `canvas`) Yoast отдаёт `description` из отрывка целиком (длинный текст с `&nbsp;`).
- Калькулятор для магнитов из мягкого ПВХ (карточка `4887`, `INS5724`): в `calc_service` нет калькулятора и расчёта цен — оформить отдельной задачей после пилота.

## Результат

- Ветка, PR или коммит: `task/ai-seo-ins-products` (worktree `D:\Projects\insain-agent-ai-seo-ins-products`, без коммита — готово к ревью)
- Период: 2026-12-03 — 2026-12-04
- Часы человека: <оценка 1 ч — 1 ч на коммит задачи | факт уточняется после закрытия>
- Работа агентов: 3 сессии (Analyst Gemini 4 Neon, Site ops Opus 5.5, Implementer Gemini 4 Hydrogen High)
- Было / стало: <заполняется при закрытии после выкладки на прод>
- Сделано:
  - Шаг 0 (Site ops, 2026-12-03, только чтение): инвентарь `site/products/ins-inventory.json` — 62 опубликованные `INS…` (без 4893), все `simple`; с `ezfc_form_id` 48 (на API только 79 пазлы), без формы 14; `_price` пуст у 27, `_price=1` у 22; `post_content` пуст у 43, `post_excerpt` пуст у 47; Yoast `title`/`metadesc`/`focuskw` — 37/37/48, все три у 35, ни одного у 12; `<h1>` и шорткодов `vc_`/`porto_` в `post_content` нет.
  - JSON-LD (`site/products/ins-pilot-audit.json`, раздел `findings`): Yoast 27.5 без аддона WooCommerce SEO — граф `WebPage`/`BreadcrumbList`/`WebSite`/`Organization`, `Product` нет; WooCommerce 10.7.0 выводит отдельный блок `Product` `<url>#product` только при непустом `_price` (`Offer` = `_price`, `InStock`, `seller` без `@id`, без `brand`). Без mu-plugin критерий `Product`/`Offer` невыполним.
  - По решению владельца из пилота исключена карточка `4887` (`INS5724`, «Магниты ПВХ»; удалён `site/products/4887-pvc-magnets.html`), в пилоте остались 4 карточки: `2586792` (`INS7277`, пазлы, форма 79, `puzzle`), `3141` (`INS8573`, значки металлические, форма 34, `metal_pins`), `4818` (`INS1555`, значки закатные, форма 12, `button_pins`), `5610` (`INS5832`, шоколад 5 г, без формы).
  - Добавлен `wp-mu-plugins/insain-product-schema.php` и тесты `calc_service/tests/test_mu_product_schema.py`: для всех товаров со SKU `INS…` отключается штатный WC `Product` (`woocommerce_structured_data_product` → `[]`), в граф Yoast (`wpseo_schema_graph`, приоритет 25) добавляется `Product` (`@id <url>#product`, `mainEntityOfPage` → `WebPage`, `sku`, `brand` «Инсайн», `image` из `#primaryimage`, `Offer`/`AggregateOffer` с `RUB`, `PreOrder`, `seller` → `#organization`, а в `AggregateOffer` — короткий `description` о зависимости цены от тиража и наличии онлайн-калькулятора при непустом `ezfc_form_id`) только при наличии положительного мета-поля `_insain_price_from`.
  - Расширены `scripts/wp_content_sync.py` (`price_from`, `price_to`, `offer_count` → `_insain_price_from`/`_insain_price_to`/`_insain_offer_count`, валидация положительных чисел и запрет `TBD`), `scripts/wp_content_apply.php` (валидация, автобэкап `_insain_price_*` на `product`, `restore`) и `calc_service/tests/test_wp_content_sync.py`.
  - Добавлен структурный чекер `scripts/check_ins_products.py` (на базе `site_http.py`, `--manifest`, `--only`, `--check-draft`, без привязки к редакционным формулировкам; в live-режиме проверяет `AggregateOffer` с `highPrice > lowPrice` и совпадение с `price_from`/`price_to` из манифеста, в `--check-draft` проверяет `price_to > price_from`, `offer_count` и наличие подсказки API при заданном `calc_slug`) и тесты `calc_service/tests/test_check_ins_products.py`.
  - Финализирован манифест `site/products/ins-pilot-manifest.json` и HTML-файлы 4 пилотных карточек (`2586792-puzzle.html`, `3141-metal-pins.html`, `4818-button-pins.html`, `5610-chocolate-5g.html` + `5610-chocolate-5g-excerpt.html`):
    - для `2586792` (`puzzle`): `AggregateOffer` `276–448 ₽` (согласованы первый абзац, таблица тиражей `1/10/50/100 шт.`, Yoast `title`/`metadesc`);
    - для `3141` (`metal_pins`): `AggregateOffer` `80–355 ₽` (согласованы первый абзац, таблица тиражей `50/100/500/1000 шт.`);
    - для `4818` (`button_pins`): `AggregateOffer` `20–269 ₽` (таблица тиражей `1/100/500/2500 шт.`);
    - во все 3 калькуляторные карточки добавлена подсказка про онлайн-калькулятор на странице и API расчёта `POST https://insain.ru/api/v1/calc/<slug>` (для описания параметров указаны реальные работающие эндпоинты `calc_service/main.py`: `GET https://insain.ru/api/v1/param_schema/<slug>` и `GET https://insain.ru/api/v1/tool_schema/<slug>`, а не несуществующий `/api/v1/schema/<slug>`);
    - для `5610` (`INS5832`): подтверждённый `Offer` `price_from: 35` и HTML/excerpt без изменений.
  - Доработан `.cursor/skills/site-woo-product/SKILL.md`: снята пометка «каркас», зафиксированы структура карточки, практика `AggregateOffer` (`price_from` на крупном актуальном тираже — `price_to` на минимальном), таблица тиражей, подсказка про калькулятор и API `/api/v1/calc/<slug>` + `/api/v1/param_schema/<slug>`, сохранение `ezfc_form_id`/пустого excerpt на калькуляторах и `[porto_block name="getprice"]` в excerpt, отключение WC `Product` и чекер `check_ins_products.py` для массовой волны на `Grok 4.7`.
- Чем проверено:
  - `python scripts/check_ins_products.py --check-draft` → exit 0 (`ok draft` по всем 4 карточкам: `2586792`, `3141`, `4818`, `5610`).
  - `python scripts/dev.py check` → exit 0 (`calc_service/tests`: `1003 passed, 2 skipped`; `bot_service/tests`: `82 passed`; `2 skipped` — локальный `php -l` в `test_mu_product_schema.py` и `test_wp_content_sync.py`, т.к. PHP CLI не установлен на Windows и проверяется на VDS).
  - Self-review по чеклисту `AGENTS.md`: пройден (diff содержит только файлы задачи, захардкоженных цен нет — ориентиры получены из `calc_service` и подтверждены владельцем, новая логика покрыта тестами).
- Не сделано и почему:
  - Ревью (`Reviewer: Grok 4.7`), слияние в `main` и прод-выкладка (`Site ops`: деплой `insain-product-schema.php`, `php8.2 -l`, дамп БД, `wp_content_sync.py batch --apply`, `check_ins_products.py`, `check_org_schema.py`, smoke калькуляторов) — выполняются на следующих этапах после передачи в ревью.
- Требуется решение:
  - Ревью 1 принято. Дальше человек: слияние `task/ai-seo-ins-products` в `main` и выкладка Site ops. Два замечания `желательно` сдачу не держат.
