# ai-seo-org-schema

Статус: выкатка
Сложность: высокая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Opus 5.5
Почему: JSON-LD `Organization` на всех страницах и `LocalBusiness` на 5 городских — впервые, без skill; mu-plugin из git на прод выкладывается впервые; контакты для schema читаются из записей WT Geotargeting.

## Цель

Yoast-граф JSON-LD на https://insain.ru описывает бренд «Инсайн» как `Organization`, а 5 страниц `/contacts/<город>/` — как `LocalBusiness` со своим юрлицом, адресом, телефоном, почтой и графиком. Контакты городов берутся из записей `region` плагина WT Geotargeting по городу страницы (не по геолокации посетителя); записи WT совпадают с `docs/site/facts.md`. Instagram и WhatsApp нет ни в `sameAs`, ни в HTML сайта (шапка, подвал, «Мы в сети», кнопки «поделиться»). Аудит `T08`.

## Контекст и ссылки

- `docs/site/facts.md` — разделы «Города», «Реквизиты», «Профили (sameAs)», «Решения для schema и страниц». Эталон значений; скрипт проверки сверяет с ним.
- Записи WT на проде (чтение 29.11.2026): тип `region`, ID 2995 Екатеринбург (`by_default=true`), 2994 Снежинск, 2996 Челябинск, 2997 Пермь, 2998 Тюмень. Мета: `address`, `phone`, `email`, `working_hours_time`, `working_hours_days`, почтовый индекс (ключ — по `wp-content/plugins/wt_geotargeting_pro/modules/wt_contacts/wt_contacts_admin.php`, сейчас пусто). Телефоны хранятся с ведущим апострофом (`'+7 (343) 383-02-73`).
- Расхождения WT с `docs/site/facts.md` на 29.11.2026: Снежинск — `оф. 104` вместо «этаж 1, офис 103» (владелец подтвердил 103), телефон `+7 9226105767` без форматирования; `working_hours_days` заполнено только у Екатеринбурга; индексов нет ни у кого.
- WT JSON-LD не выводит. Его опция поддержки плагина «Markup (JSON-LD) structured in schema.org» не нужна: тот плагин закрыт на wordpress.org 21.07.2023 (security issue) и не ставится.
- `todo/EPIC-ai-seo.md` — Волна 1.
- `docs/site/access-tools.md` — Yoast (`wpseo_titles`, `wp yoast index`, сброс кэша), правила правки контента.
- `docs/site/content-inventory.md` — строка 14 (Yoast 27.5, Local SEO нет) и строка 109 (`insain-geo-yoast-fix.php` — уже фильтрует `wpseo_schema_graph`; не ломать).
- `calc_service/tests/test_wp_plugin_forms.py` — образец pytest по файлам для WordPress.
- Остальное не открывать.

## Scope

Смешанная задача.

- В git (Implementer, ветка `task/ai-seo-org-schema`):
  - `wp-mu-plugins/insain-org-schema.php` — новый mu-plugin.
    - Карта в начале файла: slug страницы → название записи `region` WT и юрлицо (`legalName`, `taxID`). Екатеринбург — ООО «ИНСАЙН-ПРИНТ» (6671350438), Снежинск, Челябинск, Пермь, Тюмень — ООО «ИНСАЙН» (7423023065). Комментарий-ссылка на `docs/site/facts.md`. Телефонов, почт и адресов в PHP нет.
    - Фильтр `wpseo_schema_graph` на `/contacts/ekaterinburg/`, `/contacts/snezhinsk/`, `/contacts/chelyabinsk/`, `/contacts/perm/`, `/contacts/tyumen/` добавляет `LocalBusiness`: `@id` `<url>#localbusiness`, `name`, `legalName`, `taxID`, `address` (`PostalAddress`: `streetAddress` из `address`, `postalCode`, `addressLocality`, `addressCountry` RU), `telephone` (без апострофа; несколько номеров через запятую — массив), `email`, `openingHoursSpecification` из `working_hours_days` и `working_hours_time`, `url`, `parentOrganization` → `@id` Organization Yoast. Запись WT ищется по городу страницы, геолокация посетителя не участвует.
    - Фильтр `wpseo_schema_organization` дописывает `foundingDate` 2008, `areaServed` (5 городов), `contactPoint` из записи WT с `by_default=true`.
    - Пустое поле WT — свойство не выводится. Нет WT, записи или поля — узел пропускается без PHP-ошибки.
  - `scripts/check_org_schema.py` — читает JSON-LD и HTML с `/` и 5 городских страниц, печатает по строке `ok <url>` или причину; код возврата 0, только если все 6 ok. Проверяет: имя `Organization` — «Инсайн», в `sameAs` есть `vk.com/insain_ru` и `t.me/insainbot`, нет `instagram` и `wa.me`; у каждого `LocalBusiness` `taxID`, адрес, телефон, почта и город совпадают с `docs/site/facts.md`; нигде нет `{region_`; во всём HTML нет `instagram.com/insain_ru`, `wa.me/79226105767` и `whatsapp://`.
  - `calc_service/tests/test_mu_org_schema.py` — по тексту PHP: оба ИНН и 5 slug есть; телефонов и почт городов, `ПОМЕЩ 8`, `instagram`, `wa.me` нет. Падает, если пропал ИНН или контакт захардкожен в PHP.
- На проде (Site ops, после слияния в `main`, `lock acquire prod ai-seo-org-schema`):
  1. Снимок до в `/tmp/ai-seo-org-schema-<дата>/`: `wpseo_titles`, `wpseo_social`, `porto_settings`, `widget_follow-us-widget` (`wp option get … --format=json`); мета 5 записей `region` (`wp post meta list <id> --format=json`); JSON-LD и HTML 6 страниц; вывод `python scripts/check_org_schema.py` (ожидаемо красный).
  2. WT, «Регионы» (админка через Browser MCP): выровнять по `docs/site/facts.md`. Снежинск — адрес «ул. Транспортная, д. 22, этаж 1, офис 103», телефон «+7 (35146) 49998, +7 (922) 610-57-67». У всех 5 — дни «пн-пт». Индексы: Екатеринбург 620144, Снежинск 456776. Прочие поля не трогать. Эти значения видны и в масках `{region_*}` на сайте.
  3. Yoast, «Представление сайта» (админка через Browser MCP): организация, название «Инсайн», логотип — текущий; «Другие профили» — только https://vk.com/insain_ru и https://t.me/insainbot, Instagram удалить.
  4. Porto, «Theme Options» (админка через Browser MCP; `porto_settings` — сериализованная опция 55 КБ, через `wp option update` и SQL не править): в ссылках соцсетей шапки и подвала (`share-links`) и в кнопках «поделиться» убрать Instagram и WhatsApp (в т. ч. `whatsapp://send?text=https://wa.me/79226105767`). ВК и Telegram оставить.
  5. «Внешний вид → Виджеты», виджет Porto «Follow Us» (`widget_follow-us-widget`, блок «Мы в сети»): убрать Instagram и WhatsApp, ВК и Telegram оставить.
  6. `php -l` файла, выкладка `wp-mu-plugins/insain-org-schema.php` с `main` в `wp-content/mu-plugins/` тем же каналом, что `insain-geo-yoast-fix.php` (канал записать в `docs/site/access-tools.md`).
  7. `wp yoast index`, `wp cache flush`, `wp litespeed-purge all`.
  8. `python scripts/check_org_schema.py` — 6 ok; https://validator.schema.org/ для `/` и `/contacts/ekaterinburg/` — 0 ошибок; 200 и форма на одной странице калькулятора (smoke, что mu-plugin ничего не уронил).

## Файлы

- `wp-mu-plugins/insain-org-schema.php`, `scripts/check_org_schema.py`, `calc_service/tests/test_mu_org_schema.py`, `todo/ai-seo-org-schema.md`.
- Общие, только в `main` при закрытии (Site ops): `docs/site/access-tools.md` (канал выкладки mu-plugin), `docs/site/content-inventory.md` (строка про `insain-org-schema.php` и WT как источник контактов schema), `STATUS.md` (строка mu-plugins). Пересечений с активными `todo/` по файлам ветки нет.

## Не-scope

- Рубрика календарей 2020–2021 — отдельная задача.
- Прочие кнопки «поделиться» (LinkedIn, Google+, mailto, vk.com/share.php) — владелец их не подтверждал, не трогать.
- Поля WT вне шага 2 (соцсети, координаты, падежи, «Email администратора»), подключение плагина «Markup (JSON-LD)».
- Правка `/contacts/all/` (телефон, почта, фраза про онлайн-офис) — `ai-seo-faq-and-facts`; в schema эту страницу не размечать.
- `FAQPage`, `/faq/`, тексты страниц, счётчики — `ai-seo-faq-and-facts`.
- Перенос `insain-geo-yoast-fix.php` в git — строка в «Найдено вне scope».
- Координаты `geo`, отзывы, `aggregateRating`, Яндекс Бизнес и 2ГИС — их нет в `docs/site/facts.md`.
- Плагин `wp-plugin/` (insain-calc-bridge) не трогать.

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_mu_org_schema.py -q` — `passed`; с удалённым ИНН `6671350438` или со строкой `+7 (343) 383-02-73` в PHP — `failed` (проверено на копии текста, файл не менялся).
- [ ] `python scripts/check_org_schema.py` — 6 строк `ok`, код возврата 0. Сейчас код 1: на проде ещё старые sameAs, имя Organization и нет LocalBusiness. Закрывает Site ops после шагов 2–8.
- [ ] validator.schema.org для `/` и `/contacts/ekaterinburg/` — 0 ошибок (скриншот или текст результата в отчёте Site ops).
- [ ] `curl -s -o NUL -w "%{http_code}" https://insain.ru/` и 5 городских страниц — `200`; одна страница калькулятора — `200`, форма ezFC на месте.
- [ ] `wp post meta get 2994 address` (через `sudo -u www-data … --path=…`) — «ул. Транспортная, д. 22, этаж 1, офис 103».

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md); в PHP нет контактов городов, только карта slug → запись WT и юрлицо.

## Риски

- Прод: `Organization` выводится в графе на каждой странице — ошибка в mu-plugin ломает JSON-LD или PHP всего сайта. Откат: удалить `wp-content/mu-plugins/insain-org-schema.php` (удаление на сервере — после «да» через `AskQuestion`), вернуть `wpseo_titles` и `wpseo_social` из снимка шага 1, `wp yoast index`, сброс кэша.
- Прод: контакты schema теперь живут в WT. Правка региона в админке WT сразу меняет разметку; расхождение с `docs/site/facts.md` ловит только `scripts/check_org_schema.py`, не `make check`. Обновление WT может переименовать мета-ключи — mu-plugin тогда молча пропустит поля; проверять скриптом после обновлений WT.
- Прод: правка записей WT (шаг 2) меняет маски `{region_*}` на страницах — так и задумано. Откат — значения из снимка шага 1 в админке WT.
- Прод: `porto_settings` и виджеты — общие для всех страниц шапка и подвал. Править только в админке; откат — вернуть ссылки там же по снимку шага 1. Восстановление всей опции из JSON — только после «да» через `AskQuestion`.
- Прод: `insain-geo-yoast-fix.php` тоже фильтрует `wpseo_schema_graph` — проверить, что маски `{region_*}` не вернулись (скрипт проверки).
- Прод: `LocalBusiness` без улицы (Челябинск, Пермь, Тюмень) — решение владельца; валидатор может дать предупреждение, не ошибку.
- Цены: нет
- Формы: нет; smoke одной страницы калькулятора.

## Режим

прод

## Журнал передач

2026-11-29 — Analyst, Opus 5.5 — задача по `docs/site/facts.md` и решениям владельца от 29.11.2026 — дальше Implementer.
2026-11-29 — Analyst, Opus 5.5 — по решению человека в scope добавлено снятие Instagram и WhatsApp из шапки, подвала, «Мы в сети» и кнопок «поделиться» (источники на проде: `wpseo_social`, `porto_settings`, `widget_follow-us-widget`) — дальше Implementer.
2026-11-29 — Analyst, Opus 5.5 — по решению человека контакты городов в mu-plugin читаются из записей `region` WT по городу страницы; добавлен шаг выравнивания WT по `docs/site/facts.md` (Снежинск: офис 103, подтверждено человеком) — дальше Implementer.
2026-11-29 — Implementer, Grok 4.7 — git: mu-plugin, `scripts/check_org_schema.py` и тест; `make check` зелёный; прод не трогал — дальше Reviewer.
2026-11-29 — Reviewer, Auto — git-часть diff: принято; `php -l` и прод-критерии — Site ops после слияния — дальше человек: слияние (`finish-task`).
2026-11-29 — человек — принято: слить git-часть в `main` и запушить, затем прод-шаги 1–8 — дальше Site ops.

## Ревью 1

**Итог:** принято (по diff git-части; прод-критерии приёмки и `php -l` этой сессией не закрывались — см. workflow, смешанная цепочка).

### Сверка с критериями (git / локально)

| Критерий | Результат |
| --- | --- |
| `pytest calc_service/tests/test_mu_org_schema.py` | повтор: `1 passed`; на копии текста без `'6671350438'` и с `+7 (343) 383-02-73` — провал (missing INN / forbidden `+7`, `383-02-73`) |
| `make check` | доверяю отчёту Implementer; отдельный полный прогон Reviewer не дублировал |
| Инварианты AGENTS.md (цены, формы) | не затронуты |
| Scope diff | только три файла из «Файлы» + журнал/результат задачи |

### Замечания по diff

- **Му-plugin:** ранний `ABSPATH`, типы и пустые мета — без notice; на не-городских страницах `LocalBusiness` не добавляется; пустая WT/запись — `null`, граф без изменений. Контакты городов в PHP нет (карта slug → `region` + юрлицо/ИНН). `WP_Query` с `'title'` — штатный параметр WP с 4.4; `suppress_filters` отключает подмену города WT. Фильтр `wpseo_schema_graph` с приоритетом 20 и комментарий про `insain-geo-yoast-fix.php` — согласованы с задачей; дедуп по `@id` есть.
- **`scripts/check_org_schema.py`:** 6 URL, `facts.md`, Organization/`LocalBusiness`, запрет `{region_` и Instagram/WhatsApp в HTML и sameAs; индекс только для городов с улицей в facts — совпадает с риском «улицы нет». `openingHours` в JSON-LD скрипт не сверяет — в тексте критерия для скрипта перечислены taxID/адрес/телефон/почта/город.
- **Тест:** ИНН в кавычках, slug в кавычках, список `FORBIDDEN` ловит типичные захардкоженные контакты; не проверяет регистрацию хуков (достаточно для статического теста в scope).

### Замечания с метками

- `желательно` — Site ops после выкладки mu-plugin сверить на проде порядок фильтров `wpseo_schema_graph` у `insain-geo-yoast-fix.php` и `insain-org-schema.php` (приоритет &lt; 20 у geo-fix) и один раз убедиться, что `check_org_schema.py` не видит `{region_` в HTML.
- `желательно` — `php -l` на VDS в шаге 6 Site ops (локально `php` в PATH нет; Reviewer не запускал).

### Блокеры

нет.

## Найдено вне scope

- `wp-content/mu-plugins/insain-geo-yoast-fix.php` (задача `ai-seo-geo-yoast`) есть только на сервере, исходника в git нет.

## Результат

- Ветка, PR или коммит: `task/ai-seo-org-schema`, коммиты `c23fadd` (mu-plugin и тест), `d84c24e` (скрипт проверки). Push не делался.
- Период: 2026-11-29 — 2026-11-29
- Часы человека: оценка 1 ч — 1 ч на коммит задачи | факт человека в этой сессии не копился
- Работа агентов: Implementer, Grok 4.7, 1 сессия
- Было / стало: в git не было разметки Organization/LocalBusiness / mu-plugin дописывает граф Yoast из записей `region` WT, скрипт сверяет 6 страниц с `docs/site/facts.md`
- Сделано: `wp-mu-plugins/insain-org-schema.php` (карта 5 slug → запись WT и юрлицо; `wpseo_schema_organization` — `foundingDate` 2008, `areaServed`, `contactPoint` региона `by_default`; `wpseo_schema_graph` приоритет 20 — `LocalBusiness` только на `/contacts/<город>/`). Телефон, почта, адрес и индекс читаются из меты, пустое поле не выводится, нет записи — узел пропускается. Индекс: сначала `address_postal_code` («Почтовый индекс» на вкладке «Контакты»), иначе `postal_code` («Почтовый индекс региона»). `scripts/check_org_schema.py`. `calc_service/tests/test_mu_org_schema.py`.
- Чем проверено: `python -m pytest calc_service/tests/test_mu_org_schema.py -q` — `1 passed`. На копии текста PHP без ИНН `6671350438` и со строкой `+7 (343) 383-02-73` те же проверки дают провал. Разбор `docs/site/facts.md` и синтетические JSON-LD на 6 страниц — `check_page` молчит; имя не «Инсайн», `{region_`, `instagram.com/insain_ru` и `whatsapp://` дают причину. `python scripts/check_org_schema.py` по живому сайту — код 1, 6 строк с причинами (имя «Рекламно-производственная компания "Инсайн"», в sameAs нет ВК и Telegram, есть Instagram, в HTML Instagram/WhatsApp, нет LocalBusiness). `python scripts/dev.py check` — зелёный, хвост:

```text
951 passed in 57.77s
........................................................................ [ 88%]
.........                                                                [100%]
81 passed in 1.80s
```

- Не сделано и почему: шаги прода 1–8 не делались — это Site ops после слияния. `php -l` локально не запускался: в PATH нет `php`, линт в шаге 6 Site ops. `check_org_schema.py` не даёт 6 `ok`, пока на проде не выровнен WT, Yoast, Porto, виджет и не выложен mu-plugin. validator.schema.org, curl и `wp post meta get 2994 address` — критерии Site ops.
- Требуется решение: нет. Site ops при шаге 2 может заполнить любой из двух индексов: «Почтовый индекс» (`address_postal_code`) или «Почтовый индекс региона» (`postal_code`); скрипт ждёт 620144 у Екатеринбурга и 456776 у Снежинска.
- Дописка в общие файлы при закрытии, не в этой ветке: `docs/site/access-tools.md` — канал выкладки `insain-org-schema.php` в `wp-content/mu-plugins/` тот же, что у `insain-geo-yoast-fix.php`; `docs/site/content-inventory.md` — строка про mu-plugin и CPT `region` как источник контактов schema; `STATUS.md` — строка про `insain-org-schema.php`.

```text
Человек / Orchestrator. Слияние task/ai-seo-org-schema в main (skill finish-task, смешанная задача: после слияния статус выкатка → Site ops).

Worktree: D:\Projects\insain-agent-ai-seo-org-schema, ветка task/ai-seo-org-schema. Reviewer: принято по git-diff; статус задачи остаётся ревью до слияния.

Site ops. todo/ai-seo-org-schema.md, main после слияния, lock acquire prod ai-seo-org-schema.

Рабочая папка: D:\Projects\insain-agent на main (или worktree по протоколу Site ops). Шаги 1–8 из scope задачи: снимок, WT/Yoast/Porto/виджеты, php -l и выкладка wp-mu-plugins/insain-org-schema.php, кэш, scripts/check_org_schema.py — 6 ok, validator, curl/smoke. Дописки access-tools, content-inventory, STATUS — при закрытии, не в ветке задачи.
```
