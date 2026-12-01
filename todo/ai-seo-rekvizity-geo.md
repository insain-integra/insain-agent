# ai-seo-rekvizity-geo

Статус: выкатка
Сложность: средняя
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Opus 5.5
Почему: страница `/rekvizity/` для всех городов показывает только ООО «ИНСАЙН»; владелец 29.11.2026: Екатеринбург — ООО «ИНСАЙН-ПРИНТ», остальные четыре региона — ООО «ИНСАЙН».

## Цель

На https://insain.ru/rekvizity/ посетитель с городом Екатеринбург (и без выбранного города) видит реквизиты ООО «ИНСАЙН-ПРИНТ», посетитель с городом Снежинск, Челябинск, Пермь или Тюмень — реквизиты ООО «ИНСАЙН». Значения — из `docs/site/facts.md`. Юрадрес Принт — помещ. 8, не офис 1.

## Контекст и ссылки

- `docs/site/facts.md` — разделы «Реквизиты»: таблицы ООО «ИНСАЙН-ПРИНТ» и ООО «ИНСАЙН». Эталон. В блоке Принт юридический адрес — помещ. 8; офис 1 туда не подставлять.
- Решение владельца 29.11.2026: в реквизитах для Екатеринбурга — ИНСАЙН-ПРИНТ, для остальных регионов — ООО «ИНСАЙН». Подвал «© 2008-2026 ООО "ИНСАЙН"» в эту задачу не входит.
- Страница: https://insain.ru/rekvizity/, `page-id-5518`, `_wpb_vc_js_status` не `true` (не WPBakery) — текст через редактор или `wp post update`. Сейчас одна таблица ООО «ИНСАЙН» (ИНН 7423023065) для любого города.
- `.cursor/skills/site-page-seo/SKILL.md` — бэкап, замер, правка одной страницы, шорткоды WT, замер после, откат. Маски `{region_*}` в `post_content` не работают.
- Cookie геотаргетинга после `wt-geotargeting-update`: `wt_geolocation_data` (не старый `wt_geo_data`). Имя и JSON на проде сверить до скрипта проверки; без cookie WT отдаёт регион `by_default` — Екатеринбург.
- `scripts/check_org_schema.py` — образец скрипта сверки живого HTML с `facts.md`.
- `calc_service/tests/test_wp_plugin_forms.py` — образец pytest по файлам.
- Остальное не открывать.

## Scope

Смешанная задача.

- В git (Implementer, ветка `task/ai-seo-rekvizity-geo`):
  - `scripts/check_rekvizity.py` — качает `/rekvizity/` без cookie и с cookie каждого из 5 городов; печатает по строке `ok <город>` или причину; код 0 только если все 6 запросов ok.
    - Без cookie и город Екатеринбург: в видимом HTML есть `6671350438` и «ИНСАЙН-ПРИНТ» (или «ИНСАЙН-ПРИНТ» в любом регистре/кавычках); нет ИНН `7423023065` как единственных реквизитов (нет снежинского ИНН в таблице).
    - Снежинск, Челябинск, Пермь, Тюмень: есть `7423023065` и «ИНСАЙН» без «ИНСАЙН-ПРИНТ»; нет `6671350438`.
    - Во всех 6 ответах нет «офис 1» / «оф. 1» в таблице реквизитов; у Принт в юрадресе есть «помещ» и «8».
    - Имя cookie и JSON — как на проде (сначала прочитать skill и факт `wt_geolocation_data`; если Site ops уточнит другое имя — поправить скрипт).
  - `calc_service/tests/test_check_rekvizity.py` — по тексту скрипта и/или хелперу: оба ИНН и оба юрлица из `facts.md` есть в ожидаемых проверках; синтетический HTML Принт без `6671350438` даёт провал, HTML Снежинска с «ИНСАЙН-ПРИНТ» даёт провал. Падает, если из скрипта пропал ИНН.
- На проде (Site ops, после слияния в `main`, `lock acquire prod ai-seo-rekvizity-geo`), skill `site-page-seo`:
  1. Снимок до: `wp post get 5518 --field=post_content` в `/tmp/page-5518-ai-seo-rekvizity-geo-before.txt`; замер curl `/rekvizity/` без cookie.
  2. Синтаксис шорткода WT взять с прода (справка плагина `wt_geotargeting_pro` или рабочий пример на сайте), не выдумывать. Две таблицы в `post_content`:
     - ООО «ИНСАЙН-ПРИНТ» — когда город не Снежинск/Челябинск/Пермь/Тюмень (Екатеринбург, нет cookie, «чужой» город). Значения только из таблицы Принт в `facts.md`. Юрадрес — помещ. 8. Строки, которых нет в этой таблице (ИНН банка, юрадрес банка), не копировать со снежинской карточки.
     - ООО «ИНСАЙН» — когда город Снежинск, Челябинск, Пермь или Тюмень. Текущую таблицу сохранить (она совпадает с `facts.md`).
     - Пустой страницы быть не должно: хотя бы одна таблица видна всегда.
  3. Разметку таблицы держать как сейчас (те же заголовки строк, что есть). Новые поля (директор, ЭДО) не добавлять.
  4. `wp cache flush`. `wp litespeed-purge all` на этом сервере даёт 400 — достаточно flush (см. `docs/site/access-tools.md`).
  5. `python scripts/check_rekvizity.py` — 6 ok. Browser MCP: переключить город в шапке на Екатеринбург и на Снежинск, убедиться, что таблица меняется. `curl` 200 на `/rekvizity/` и на одной странице калькулятора (smoke, что правкой страницы ничего не уронили).

## Файлы

- `scripts/check_rekvizity.py`, `calc_service/tests/test_check_rekvizity.py`, `todo/ai-seo-rekvizity-geo.md`.
- WordPress: только страница 5518 (`/rekvizity/`).
- Общие, только в `main` при закрытии: в `docs/site/facts.md` у таблицы ООО «ИНСАЙН» поправить фразу «Источник — https://insain.ru/rekvizity/» — страница теперь геозависимая; в `docs/site/content-inventory.md` — строка, что реквизиты на 5518 зависят от города WT. Пересечений с активными `todo/` по файлам ветки нет.

## Не-scope

- Подпись подвала «© 2008-2026 ООО "ИНСАЙН"» — владелец 29.11.2026 оставил как есть.
- JSON-LD `Organization` / `LocalBusiness` и mu-plugin `insain-org-schema.php` — закрытая `ai-seo-org-schema`; на `/rekvizity/` граф не дополнять юрлицом.
- Страницы `/contacts/<город>/`, `/contacts/all/`, шапка, виджеты, Porto, Yoast sameAs.
- Поля WT `region` (адреса офисов) — не реквизиты юрлица; в CPT `region` банковских реквизитов нет, их туда не заводить.
- FAQ и `/faq/` — `ai-seo-faq-and-facts`.
- Плагин `wp-plugin/` не трогать.

## Критерии приёмки

- [x] `python -m pytest calc_service/tests/test_check_rekvizity.py -q` — `7 passed`; без ИНН `6671350438` в ожиданиях скрипта тест `test_script_expects_inns_and_names_from_facts` падает.
- [ ] `python scripts/check_rekvizity.py` — 6 строк `ok`, код возврата 0. На живом сайте до правки страницы 5518 не выполнен: без cookie и Екатеринбург красные, четыре региона `ok`. Закроет Site ops.
- [ ] `curl.exe -s -o NUL -w "%{http_code}" https://insain.ru/rekvizity/` — `200`; одна страница калькулятора — `200`. Site ops.
- [ ] HTML без cookie (или город Екатеринбург) содержит `6671350438` и не содержит `7423023065` в таблице; HTML с cookie Снежинска — наоборот. Юрадрес Принт содержит помещ. 8 и не содержит «офис 1». Site ops.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: одна URL отдаёт разные юрлица. Бот без cookie и DaData видит Принт (Екатеринбург по умолчанию) — так задумано. Ошибка в шорткоде WT — пустая таблица или обе сразу. Откат: вернуть `post_content` из `/tmp/page-5518-ai-seo-rekvizity-geo-before.txt`.
- Прод: «чужой» город в шапке (не из пяти) должен показывать Принт, не пустоту.
- Прод: cookie переименовывали (`wt_geo_data` → `wt_geolocation_data`); неверный ключ в скрипте даст ложный красный.
- Цены: нет
- Формы: нет; smoke одной страницы калькулятора.

## Режим

прод

## Журнал передач

2026-11-29 — Analyst, Grok 4.6 — задача: геоподмена реквизитов на `/rekvizity/` (стр. 5518) по решению владельца; подвал вне scope — дальше Implementer.
2026-11-29 — Implementer, Grok 4.7 — скрипт `check_rekvizity.py` и тест, `make check` зелёный; живой `/rekvizity/` ещё без геоподмены (без cookie и Екатеринбург красные — это Site ops) — дальше Reviewer.

```text
Reviewer. todo/ai-seo-rekvizity-geo.md, ветка task/ai-seo-rekvizity-geo

Прочитай docs/agents/roles/reviewer.md и файл задачи. Ревьюй diff ветки task/ai-seo-rekvizity-geo против main: scripts/check_rekvizity.py, calc_service/tests/test_check_rekvizity.py, этот файл и docs/dashboard.md.

Git-часть сдана (коммит 09a2119). pytest calc_service/tests/test_check_rekvizity.py — 7 passed. python scripts/check_rekvizity.py на живом сайте сейчас красный по «без cookie» и «Екатеринбург»: страница ещё отдаёт только ООО «ИНСАЙН» (ИНН 7423023065). Четыре региона — ok. Это ожидаемо до правки страницы 5518. Прод не трогай.

Cookie в скрипте: wt_geolocation_data и короткий JSON из skill site-page-seo (city, region, district, country=RU). На проде Set-Cookie уже с этим именем; короткий JSON с новым именем переключает город в title главной. «ОФИС 103» не считается «офис 1». Подвал вне таблицы на проверку не влияет.

Рабочая папка: D:\Projects\insain-agent-ai-seo-rekvizity-geo; в Shell передавай working_directory на эту папку, в Read/Write/StrReplace используй только абсолютные пути внутри неё; основную папку D:\Projects\insain-agent на main не трогай.
Ты субагент Orchestrator: подтверждений у человека не спрашивай; шаг с подтверждением или развилкой — блокер `заблокировано: человек` с 2–4 готовыми вариантами решения.
Общие файлы (docs/site/forms.md, todo/EPIC-*.md, todo/forms-batch-switch.md, docs/js-runner-cases.md, STATUS.md, BACKLOG.md, docs/site/facts.md, docs/site/content-inventory.md) не правь — дописку пиши в «Результат» или «Ревью N».
```

2026-11-29 — Reviewer, Auto — git-часть принято: скрипт и тест по критериям scope, pytest 7 passed, make check у Implementer зелёный; `check_rekvizity.py` на проде красный по без cookie и Екатеринбург — ожидаемо до 5518 — дальше человек (слияние в main, затем Site ops).
2026-11-29 — человек — принято: слить git-часть в `main` и запушить, затем правка страницы 5518 — дальше Site ops.

```text
Site ops. todo/ai-seo-rekvizity-geo.md на main после слияния, skill site-page-seo

lock acquire prod ai-seo-rekvizity-geo. Бэкап page 5518, две таблицы WT по facts.md (Принт — Екатеринбург/по умолчанию, ИНСАЙН — Снежинск/Челябинск/Пермь/Тюмень), wp cache flush. python scripts/check_rekvizity.py — 6 ok; Browser MCP Екатеринбург vs Снежинск; curl 200 /rekvizity/ и smoke калькулятора. «Чужой» город в шапке — таблица Принт, не пустота. Откат из /tmp/page-5518-ai-seo-rekvizity-geo-before.txt при сбое.

Рабочая папка: D:\Projects\insain-agent на main. Прод по .cursor/rules/insain-site-autonomous.mdc.
```

## Ревью 1

**Итог:** принято (git-часть). Статус остаётся `ревью`.

**Критерии (git):**

- [x] `pytest calc_service/tests/test_check_rekvizity.py` — 7 passed (повторно в сессии Reviewer).
- [x] Скрипт: 6 сценариев, `wt_geolocation_data`, короткий JSON skill, разбор только таблиц в `page-content`, логика print/other по задаче.
- [x] Тест: оба ИНН и имена в скрипте и facts; синтетические провалы; подвал с «офис 1» вне таблицы не ломает print; `ОФИС 103` в other — ok.
- [x] `make check` — отмечен Implementer, diff без calc_service/bot_service вне теста — регрессий по инвариантам нет.

**Критерии (прод, не блокируют ревью diff):** 6 ok `check_rekvizity`, curl, HTML — на Site ops после слияния; текущий красный без cookie/Екатеринбург согласован с «Результатом».

**Замечания:**

- `желательно` (Site ops): по риску задачи проверить «чужой» город (не из пяти) — видна таблица Принт; в скрипте отдельного запроса нет, scope git этого не требует.
- `вне scope`: skill `site-page-seo` всё ещё упоминает `wt_geo_data` — при правке страницы ориентироваться на скрипт/`wt_geolocation_data` (BACKLOG).

## Найдено вне scope

- Подвал на всех страницах: `© 2008-2026 ООО "ИНСАЙН"` — в шапке браузера 29.11.2026 город мог быть «Нижний Новгород»; подпись юрлица от города не зависит.

## Результат

- Ветка, PR или коммит: `task/ai-seo-rekvizity-geo`, коммит проверки `09a2119`. Сдача — коммит этого файла вместе с `docs/dashboard.md`.
- Период: 2026-11-29 — 2026-11-29
- Часы человека: оценка 0.5–1 ч | факт: сессия Implementer, человек код не правил
- Работа агентов: Implementer — Grok 4.7
- Было / стало: проверки геоподмены `/rekvizity/` не было; есть `scripts/check_rekvizity.py` (6 запросов, cookie `wt_geolocation_data`) и тест. На проде страница по-прежнему одна таблица ООО «ИНСАЙН».
- Сделано: скрипт сверяет видимую таблицу в `page-content`: без cookie и Екатеринбург — ИНН `6671350438`, «ИНСАЙН-ПРИНТ», юрадрес с помещ. 8, без `7423023065`; Снежинск, Челябинск, Пермь, Тюмень — ИНН `7423023065` и «ИНСАЙН» без «ИНСАЙН-ПРИНТ» и без `6671350438`. Во всех вариантах в таблице нет «офис 1» / «оф. 1» (`ОФИС 103` не считается). Cookie — `wt_geolocation_data` и JSON `{city, region, district, country: RU}` из skill site-page-seo.
- Чем проверено: `python -m pytest calc_service/tests/test_check_rekvizity.py -q` — `7 passed in 0.06s`. `python scripts/check_rekvizity.py` — код 1: `без cookie` и `Екатеринбург` без `6671350438`, с `7423023065` и без «ИНСАЙН-ПРИНТ»; `ok Снежинск`, `ok Челябинск`, `ok Пермь`, `ok Тюмень`. Короткий JSON с новым именем cookie меняет title главной на Пермь и Снежинск. `python scripts/dev.py check` — код 0: `958 passed` (calc_service), `81 passed` (bot_service).
- Не сделано и почему: прод-шаги (бэкап 5518, две таблицы WT, flush, 6 ok, Browser MCP, curl 200) — Site ops после слияния в `main`. Дописка при закрытии на `main`, эту сессию не правил: в `docs/site/facts.md` у таблицы ООО «ИНСАЙН» фраза «Источник — https://insain.ru/rekvizity/» — страница станет геозависимой; в `docs/site/content-inventory.md` — строка, что реквизиты на 5518 зависят от города WT. Skill `site-page-seo` всё ещё пишет старое имя cookie `wt_geo_data`; на проде имя уже `wt_geolocation_data` (это есть в BACKLOG, skill не трогал).
- Требуется решение: нет.
