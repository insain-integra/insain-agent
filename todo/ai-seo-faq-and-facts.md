# ai-seo-faq-and-facts

Статус: выкатка
Сложность: высокая
Implementer: Grok 4.7
Reviewer: Auto
Site ops: Opus 5.5
Почему: полный трек, смешанная задача (git + боевые страницы, меню, удаление рубрик и переключение `/faq/` с CPT на страницу делаются впервые и частично вне skill `site-page-seo`).

## Цель

На https://insain.ru убрать устаревшие сроки/счётчики, рубрику календарей 2020–2021 и неверные контакты на `/contacts/all/`, а на `/faq/` заменить демо-FAQ Porto на 20 подтверждённых вопросов (№ 1–16 и 18–21 из `docs/site/facts.md`) с валидной разметкой `FAQPage`.

## Контекст и ссылки

- `docs/site/facts.md` — единственный источник фактов (таблица «Города», реквизиты, «Срок работы и счётчики» 2026, 20 вопросов FAQ № 1–16 и 18–21, решение по `/contacts/all/` от 29.11.2026). Цифры, «более 17 лет», пороги оплаты/доставки и `sameAs` из `insain-ru-ai-audit.md` не брать.
- `.cursor/skills/site-page-seo/SKILL.md` — порядок правки страниц (`5502`, `55`, `4799`, новая `/faq/`): бэкап, замер до, канал WPBakery/CLI, Yoast, кэш, замер после, откат.
- `docs/site/access-tools.md` — каналы доступа WP и правила правки контента/меню.
- `scripts/check_org_schema.py`, `scripts/check_rekvizity.py` — образец живого чекера и его юнит-тестов.
- `todo/EPIC-ai-seo.md` — эпик (T04 + T05).
- Остальное не открывать.

## Scope

Смешанная задача — два подпункта:

- В git (Implementer):
  - Подготовить контент страницы `/faq/` — `site/pages/faq.html` в формате блока Gutenberg `<!-- wp:yoast/faq-block ... -->` с 20 вопросами (№ 1–16 и 18–21 из `docs/site/facts.md` своими словами, в том же порядке). Требования к текстам:
    - Вопрос 17 («требования к макету») не включать, URL не выдумывать.
    - Вопрос 2 (Екатеринбург): фактический адрес (офис 1), телефон, почта; юрадрес (помещ. 8) не указывать.
    - Вопрос 6 (ООО «ИНСАЙН-ПРИНТ»): реквизиты из `facts.md` + ссылка на `https://insain.ru/rekvizity/`; юрадрес — помещ. 8, «офис 1» не подставлять.
    - Вопрос 7 (ООО «ИНСАЙН»): ссылка на `https://insain.ru/rekvizity/` и табличные данные из `facts.md`.
    - Вопросы 8–9: значения 2026 из `facts.md` (с 2008 года; 18 лет полиграфии/сувенирам, 14 лет вывескам; опыт команды > 10 лет; 9100 клиентов, 36 000 заказов, 6200 тыс. ед. продукции, без 99%).
    - Вопросы 12–13: ссылки на `https://insain.ru/payment/` и `https://insain.ru/shipment/`, пороги из аудита (50 000 / 750 ₽, 25 000 / 300 ₽, 100% предоплата) не писать.
    - Вопросы 1 и 19: только ВК (`https://vk.com/insain_ru`) и Telegram (`https://t.me/insainbot`), без WhatsApp и Instagram.
    - Вопрос 18: форма «Ошибка на сайте?» в подвале.
    - Данные `/contacts/all/` в FAQ и schema не использовать.
  - Написать чекер `scripts/check_faq_and_facts.py`:
    - локальный режим `--check-draft site/pages/faq.html` (валидирует JSON `wp:yoast/faq-block`, ровно 20 вопросов, отсутствие Lorem/вопроса 17/порогов аудита/WhatsApp/Instagram/офиса 1 в вопросе 6/помещ. 8 в вопросе 2);
    - боевой режим (по умолчанию): проверяет на `https://insain.ru`:
      1. `/` и `/about/` — есть `18 лет`, `14 лет`, `2008`, на `/about/` — `9100`, `36000`/`36 000`, `6200`, нет «11 лет», «7 лет», «конец 2019», «3900», «22000», «3781», «99%»;
      2. `/contacts/all/` — есть `+7 (343) 383-02-73` и `ekb@insain.ru`, нет `173-63-16`, `info@insain.ru`, «действует в формате онлайн»;
      3. `/category/print/kalendari/nastolnye-kalendari-2020-2021/` — HTTP `404`; в HTML `/` нет `nastolnye-kalendari-2020-2021`;
      4. `/faq/` — HTTP `200`, `robots` без `noindex`, один `<h1>`, нет `Lorem`/`Curabitur`, валидный JSON-LD с `@type` `FAQPage`, ровно 20 `Question` (все с непустым `acceptedAnswer.text`), без вопроса 17, порогов аудита, WhatsApp/Instagram.
  - Покрыть чекер и черновик `site/pages/faq.html` тестами в `calc_service/tests/test_check_faq_and_facts.py`.

- На проде (Site ops, под `python scripts/dev.py lock acquire prod ai-seo-faq-and-facts`):
  - **Шаг 0 (бэкап):** `wp db export /tmp/insain-db-ai-seo-faq-and-facts-<ГГГГММДД-ЧЧММ>.sql` + дампы `post_content` (5502, 55, 4799), `porto_settings`, пункта меню 3268 и термов 166/429 в `/tmp/`.
  - **Шаг 1 (тексты и счётчики по `site-page-seo`):**
    - `porto_builder` **5502** (`5reasons`, `_wpb_vc_js_status=true`, через Browser MCP / WPBakery): в блоке «Опыт и профессионализм» заменить `11 лет` → `18 лет`, `7 лет` → `14 лет`. Остальные 4 колонки не менять.
    - Страница **55** (`/about/`, `_wpb_vc_js_status=true`, через Browser MCP / WPBakery): в текстовом блоке убрать «на конец 2019 года» и заменить `22000` / `3900` на `36 000` / `9 100`; в строке счётчиков обновить `3900` → `9100`, `22000` → `36000`, `3781` → `6200` (`ТЫС. ЕД.` оставить), удалить 4-й счётчик `99%` и сменить ширину оставшихся 3 колонок с `1/4` на `1/3`.
    - Страница **4799** (`/contacts/all/`, `_wpb_vc_js_status=false`, `wp post update` с diff): заменить `+7 904 173-63-16` (`tel:+79041736316`) → `+7 (343) 383-02-73` (`tel:+73433830273`), `info@insain.ru` → `ekb@insain.ru`, убрать фразу «Офис в г. [wt_location get='region'][/wt_location] действует в формате онлайн, » (с сохранением связного предложения про приём заказов и доставку).
  - **Шаг 2 (удаление рубрики 2020–2021 и пункта меню — вне `site-page-seo`):**
    - Проверить перед удалением, что у `product_cat` **166** и `category` **429** по-прежнему `count = 0` и нет дочерних термов, а у `nav_menu_item` **3268** нет дочерних пунктов меню.
    - Удалить пункт меню: `wp menu item delete 3268`.
    - Удалить оба терма, резолвящихся в один URL: `wp term delete product_cat 166` и `wp term delete category 429`. Новую рубрику календарей 2027 не создавать.
    - Откат при необходимости: пересоздание термов/пункта меню по сохранённому снимку из `/tmp/`.
  - **Шаг 3 (перевод `/faq/` с CPT на страницу с `FAQPage` — частично вне `site-page-seo`):**
    - В `porto_settings` выключить CPT `faq`: `enable-faq` → `"0"` (через админку Porto Theme Options или `wp eval` с бэкапом сериализованной опции).
    - Демо-записи CPT `faq` **1428** и **1429** перевести в корзину (`wp post delete 1428 1429` без `--force`, чтобы сохранить точку отката в корзине).
    - Создать опубликованную страницу `page` (`post_name=faq`, `post_title="Вопросы и ответы"`, без WPBakery) с контентом из `site/pages/faq.html` (блок `yoast/faq-block`).
    - Задать Yoast SEO мету новой страницы (`/faq/`): `_yoast_wpseo_title` («Вопросы и ответы — Инсайн» или с `%%sep%% %%sitename%%`), `_yoast_wpseo_metadesc` (краткое описание без цифр аудита), убедиться в отсутствии `noindex`.
    - Выполнить `wp rewrite flush --hard`, `wp yoast index`, `wp cache flush`.
  - **Шаг 4 (проверка `sameAs` и приёмка):**
    - Прогнать `python scripts/check_org_schema.py` (подтвердить, что WhatsApp/Instagram сняты и `sameAs` не затронут; если уже чисто — ничего не менять).
    - Прогнать `python scripts/check_faq_and_facts.py` и проверить визуально в Browser MCP (`/`, `/about/`, `/contacts/all/`, `/faq/` — нет сырых `[vc_…]`, аккуратная вёрстка, чистая консоль, скриншот `/faq/` и `/about/` на приёмку человеку).

## Файлы

- `site/pages/faq.html`
- `scripts/check_faq_and_facts.py`
- `calc_service/tests/test_check_faq_and_facts.py`
- `todo/ai-seo-faq-and-facts.md`
- WordPress (только в сессии Site ops под `lock prod`): шаблон `porto_builder` 5502 (`5reasons`), страницы 55 (`/about/`), 4799 (`/contacts/all/`), новая страница `/faq/`, демо-записи CPT `faq` 1428/1429, опция `porto_settings['enable-faq']`, пункт меню 3268 (`main-menu`), термы `product_cat` 166 и `category` 429.
- Общие файлы (править только в `main` при закрытии): `docs/site/content-inventory.md` (отметить перенос `/faq/` на `page`, удаление 166/429/3268), `docs/site/facts.md` (снять пометку «не подтверждено» у `/contacts/all/`), `todo/EPIC-ai-seo.md`.

## Не-scope

- `Organization`, `LocalBusiness`, `sameAs` (ВК, Telegram, снятие WhatsApp/Instagram) — закрыты в `ai-seo-org-schema`; на проде только проверка.
- Новая рубрика календарей 2027.
- Вопрос 17 («требования к макету») и ссылка «Требования к макетам» в подвале (`widget_text[8]`).
- Страница `/rekvizity/` (5518) — закрыта в `ai-seo-rekvizity-geo`, не переписывать.
- Упоминания `info@insain.ru` на юридических и служебных страницах (`agreement` 2975, `payment` 3095, `usloviya-vozvrata-tovara` 5561), а также остальные колонки `5reasons` (доставка от 10 000 р, скидки до 10%).
- Папки WP Media Folder (`wpmf-category` / `wpmf-gallery-category`).
- `llms.txt`, карточки `INS`, меню пустых рубрик (`T07`), 301/410 (`T09`), вебмастера (`T10`).

## Критерии приёмки

- [x] `python scripts/check_faq_and_facts.py --check-draft site/pages/faq.html` — код 0, `ok draft (20 questions)`.
- [x] `python -m pytest calc_service/tests/test_check_faq_and_facts.py` — все тесты зелёные (включая негативные кейсы: 19 вопросов, вопрос 17, порог 50 000 / 750, `офис 1` в вопросе 6, `Lorem`, `11 лет`, `99%`, `173-63-16`).
- [ ] `python scripts/check_faq_and_facts.py` (после выкатки на прод) — код 0, все проверки `ok` (`/`, `/about/`, `/contacts/all/`, `/faq/`, `404` по `/category/print/kalendari/nastolnye-kalendari-2020-2021/`).
- [x] `python scripts/check_org_schema.py` — код 0, 6 строк `ok`.
- [x] `curl.exe -fsS --retry 3 --retry-all-errors "https://insain.ru/page-sitemap.xml" | Select-String "/faq/"` — найдена строка с `https://insain.ru/faq/`.
- [ ] Browser MCP: на `/`, `/about/`, `/contacts/all/`, `/faq/` нет сырых `[vc_…]`, ровно один `<h1>` на каждой странице, в консоли нет новых ошибок, визуальная приёмка `/faq/` и `/about/` человеком.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: правка боевых WPBakery-страниц (`5502`, `55`), отключение CPT `faq` в `porto_settings`, удаление пункта главного меню и двух пустых рубрик. Снижение: полный дамп БД и бэкапы отдельных объектов в `/tmp/` до начала, правка WPBakery только через Browser MCP с проверкой ревизий, удаление демо-FAQ в корзину без `--force`.
- Цены: нет.
- Формы: нет (ezFC не затрагиваются).

## Режим

прод

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату
[docs/agents/workflow.md](../docs/agents/workflow.md). Замечания ревью — ниже, в «Ревью N».

2026-12-02 — Analyst, Gemini 4 Neon — поставлена задача, проверен прод (чтение) и пересечения `## Файлы` — дальше Implementer (через Orchestrator)
2026-12-02 — Implementer, Grok 4.7 — git-часть сдана: черновик FAQ, чекер и тесты, прод не трогался — дальше Reviewer
2026-12-02 — Reviewer, Auto — принято: локальные критерии и scope git-части — дальше человек
2026-12-02 — человек — принято: слить в main, статус выкатка, push — дальше Site ops
2026-12-02 — человек — запустить Site ops в этом чате под lock prod — дальше Site ops
2026-12-02 — Site ops, Opus 5.5 — шаги 0, 2, 3 и 4799 выкачены; 5502 и 55 не правлены (нет входа в админку WP), боевой чекер красный по /, /about/ и из-за двух дефектов чекера на /faq/ — дальше человек (вход в админку) и Implementer (чекер)
2026-12-02 — человек — войти в админку WP и продолжить 5502/55; чекер вернуть Implementer (разворот @id, фраза только в FAQ) — дальше Implementer

```text
Блокер: шаг 1 для 5502 и 55 (WPBakery) не выполнен; боевой check_faq_and_facts.py красный.
Пробовал: Browser MCP и Cursor IDE browser — https://insain.ru/wp-admin/post.php?post=5502&action=edit редиректит на wp-login.php (reauth=1), админ-сессии нет; пароль агент не вводит. /faq/: живой JSON-LD — FAQPage, mainEntity из 20 ссылок {"@id": …#faq-question-N}, 20 узлов Question в @graph, все acceptedAnswer.text непустые, но чекер пишет «Question 0, ожидалось 20; есть вопрос 17 (требования к макету)».
Гипотеза: (1) нужен вход человека в WP в Chrome Browser MCP; (2) faq_questions() в scripts/check_faq_and_facts.py не разворачивает @id-ссылки mainEntity (формат Yoast), а MAKET_RE применяется ко всему HTML и ловит ссылку подвала «Требования к макетам» (widget_text[8], Не-scope, есть на каждой странице).
Вопрос: (а) войти в админку WP в Chrome Browser MCP и продолжить Site ops шаг 1 (рекомендуется) / разрешить точечную замену текста в post_content 5502 и 55 через wp eval с бэкапом (отступление от правила 3 access-tools) / вынести 5502 и 55 в отдельную задачу; (б) Implementer чинит чекер: развернуть @id по @graph и проверять «требования к макету» только в блоке FAQ и JSON-LD, плюс тесты.
Следующая сессия: Site ops, модель Opus 5.5 (после входа человека); Implementer, модель Grok 4.7 (чекер, в worktree)
```

2026-12-02 — Implementer, Grok 4.7 — чекер: `@id` по `@graph` и «требования к макету» только в FAQ и JSON-LD — дальше Reviewer
2026-12-02 — Reviewer, Auto — принято: починка чекера `@id` и scope «макет» — дальше человек
2026-12-02 — человек — принято: закоммитить и запушить починку чекера, затем Site ops доделывает 5502 и 55 — дальше Site ops

## Ревью 1

**Вердикт:** принято.

**Локальные критерии (повтор Reviewer):**

- `python scripts/check_faq_and_facts.py --check-draft site/pages/faq.html` → код 0, `ok draft (20 questions)`.
- `python -m pytest calc_service/tests/test_check_faq_and_facts.py -q --tb=short` → 10 passed.

**Сверка с scope и критериями задачи:**

- `site/pages/faq.html` — один блок `wp:yoast/faq-block`, 20 вопросов в порядке № 1–16 и 18–21; тексты соответствуют ограничениям из задачи (ВК/Telegram, реквизиты, счётчики 2026, ссылки payment/shipment, без вопроса 17 и порогов аудита). Вопрос 2 — фактический адрес с «офис 1»; вопрос 6 — юрадрес с «ПОМЕЩ 8» без «офис 1».
- `scripts/check_faq_and_facts.py` — локальный `--check-draft` и боевой режим по спецификации задачи; стиль и приёмы согласованы с `scripts/check_rekvizity.py` (`OFFICE1_RE`, `folded_html`, fetch без редиректов). Тесты в `calc_service/tests/` — как у соседних site-чекеров.
- `calc_service/tests/test_check_faq_and_facts.py` — позитивные проверки черновика и негативные кейсы из критериев приёмки (19 вопросов, макет, пороги, офис 1 в Q6, помещ. 8 в Q2, Lorem, WhatsApp/Instagram, старые годы/99%, старые контакты, FAQPage).
- `docs/dashboard.md` — пересборка под статус `ревью`, без замечаний.
- Боевые критерии (живой чекер, org schema, sitemap, Browser MCP) в diff не ожидаются — закрывает Site ops после слияния.

**Инварианты AGENTS.md:** цены/наценки не затронуты; diff в пределах scope.

**Замечания:**

- `желательно` — в HTML-разметке id `faq-question-18`…`21` при отсутствии вопроса 17 в нумерации facts: на чекер и Yoast не влияет, косметика.
- `желательно` (для Site ops, не git) — боевой чекер требует «18 лет», «14 лет» и «2008» и на `/`, и на `/about/`; при выкладке шага 1 убедиться, что фразы есть на обеих страницах (см. «Требуется решение» в «Результат»).

## Ревью 2

**Вердикт:** принято.

**Локальные критерии (круг после Site ops, только diff чекера):**

- `python scripts/check_faq_and_facts.py --check-draft site/pages/faq.html` → код 0, `ok draft (20 questions)`.
- `python -m pytest calc_service/tests/test_check_faq_and_facts.py -q --tb=short` → 12 passed.

**Закрытие блокеров из журнала Site ops (дефекты чекера, не прода):**

- `faq_questions()` — индекс `_index_by_id`, разворот `{"@id"}` и строкового `@id` через `_resolve_entity`; подсчёт 20 `Question` с непустым `acceptedAnswer.text` на графе Yoast (`test_faq_page_counts_yoast_graph_id_refs`).
- Вопрос 17 — на боевой `/faq/` `forbidden_faq(..., maket=False)` и отдельная проверка `MAKET_RE` по `_maket_scope` (блок `schema-faq` / `wp-block-yoast-faq-block`, иначе `schema-faq-section`, плюс тексты развёрнутых вопросов JSON-LD); ссылка подвала «Требования к макетам» не ловится (`test_faq_page_ignores_maket_phrase_outside_faq`). Режим `--check-draft` без изменений — макет по всему файлу блока.

**Сверка со scope:** diff только `scripts/check_faq_and_facts.py`, `calc_service/tests/test_check_faq_and_facts.py`, шапка журнала задачи и `docs/dashboard.md` (статус `ревью` уже в diff Implementer). `site/pages/faq.html` не менялся.

**Инварианты AGENTS.md:** цены и калькуляторы не затронуты; комментарии и docstring по-русски.

**Замечания:**

- `желательно` (для человека после коммита) — один раз прогнать `python scripts/check_faq_and_facts.py` на проде и убедиться, что `/faq/` зелёная вместе с остальными URL; `/` и `/about/` останутся красными до шага 1 Site ops (5502, 55), это не блокер этого diff.
- `желательно` — без изменений с «Ревью 1»: id `faq-question-18`…`21` в черновике при пропуске вопроса 17 в нумерации facts.

## Найдено вне scope

- Упоминания `info@insain.ru` / `+7 904 ...` остаются на юридических страницах (`agreement` 2975, `payment` 3095, `usloviya-vozvrata-tovara` 5561) и в `woocommerce_tinkoff_settings` — вынесено в Не-scope.
- Время WP на проде опережает реальное: `current_time("mysql", true)` = 22:31 при `date -u` 19:31, поэтому `wp_insert_post` без явной даты ставит `future` (так вышло с `/faq/`, исправлено явной `post_date_gmt`).

## Результат

- Ветка, PR или коммит: `task/ai-seo-faq-and-facts`, коммит git-части (черновик FAQ, чекер, тесты), слияние в `main`.
- Период: 2026-12-02 — 2026-12-02
- Часы человека: оценка 2 ч на git-часть — 1 ч на коммит ещё впереди | факт сессии не измерялся
- Работа агентов: 3 сессии; Analyst Gemini 4 Neon, Implementer Grok 4.7, Reviewer Auto
- Было / стало: `/faq/` — демо Porto без FAQPage / в git черновик 20 вопросов (`site/pages/faq.html`) и чекер `scripts/check_faq_and_facts.py`; прод не менялся.
- Сделано: черновик блока `wp:yoast/faq-block` на 20 вопросов (№ 1–16 и 18–21, своими словами по `docs/site/facts.md`); `scripts/check_faq_and_facts.py` (локальный `--check-draft` и боевой режим); тесты `calc_service/tests/test_check_faq_and_facts.py`.
- Чем проверено: `python scripts/check_faq_and_facts.py --check-draft site/pages/faq.html` → `ok draft (20 questions)`, код 0. `python -m pytest calc_service/tests/test_check_faq_and_facts.py -q --tb=short` → 10 passed. `python scripts/dev.py check` → код 0: calc_service 968 passed, bot_service 81 passed. `docs/dashboard.md` пересобран из-за статуса `ревью`.
- Не сделано и почему: прод (шаги 0–4), боевой `python scripts/check_faq_and_facts.py`, `check_org_schema.py`, sitemap и Browser MCP — это Site ops после ревью и слияния. Коммит и push не делались. Общие файлы не правились.
- Требуется решение: нет, git-часть сдана на ревью. Для Site ops: чекер ждёт «18 лет», «14 лет» и «2008» и на `/`, и на `/about/`. Шаг 1 явно меняет 11→18 и 7→14 только в шаблоне 5502. Если на странице 55 этих фраз нет, их нужно добавить в текст, иначе боевой чекер не станет зелёным. «2008» на главной часто уже есть в подвале.
- **Site ops 2026-12-02 (Opus 5.5), под `lock prod ai-seo-faq-and-facts`:**
  - Шаг 0, бэкап (до правок): дамп `/tmp/insain-db-ai-seo-faq-and-facts-20261201-2224.sql` (261 МБ, время сервера). Дампы в `/tmp/`: `page-{5502,55,4799}-ai-seo-faq-and-facts-before.txt`, `porto_settings-ai-seo-faq-and-facts-before.json`, `menu-main-ai-seo-faq-and-facts-before.json`, `menuitem-3268-ai-seo-faq-and-facts-before.json` и `menuitem-3268-meta-…`, `term-product_cat-166-…`, `term-category-429-…`, `term-{166,429}-meta-…`. `_wpb_vc_js_status`: 5502 `true`, 55 `true`, 4799 `false`.
  - Предусловия шага 2: `term list product_cat --parent=166` → 0, `term list category --parent=429` → 0, `term_relationships` по tt 166/429 — пусто, count 0 у обоих. Дочерних у пункта 3268 нет. На терм 166 ссылается только сам 3268 (меню `main-menu`, родитель 3260, `menu_order` 212).
  - Шаг 1, страница 4799: через `wp post update` из файла `/tmp/page-4799-ai-seo-faq-and-facts-after.txt`. Замены: `tel:+79041736316` / `+7 904 173-63-16` → `tel:+73433830273` / `+7 (343) 383-02-73`, `info@insain.ru` → `ekb@insain.ru`, «Офис в г. [wt_location get='region'][/wt_location] действует в формате онлайн, заказы принимаются…» → «Заказы принимаются…». Проверка: `post get | diff - …-after.txt` → `matches`, `_wpb_vc_js_status` остался `false`. Title и description Yoast не менялись.
  - Шаг 1, шаблон 5502 и страница 55: **не сделано**. Конструктор WPBakery недоступен: оба браузера (Browser MCP и Cursor IDE browser) редиректят на `wp-login.php?reauth=1`. Прод по ним не менялся. «2008» уже есть и на `/`, и на `/about/`. Страница 55 подключает `[porto_block name="5reasons"]`, поэтому правка 5502 сама даст «18 лет» / «14 лет» на `/about/` и `/`, добавлять их в текст 55 не нужно.
  - Шаг 2: `wp menu item delete 3268` → `Deleted 1 of 1 menu items`, `wp term delete product_cat 166` и `wp term delete category 429` → `Deleted 1 of 1 terms`. Проверка: `post get 3268` → `Could not find the post`, `term get` → `Term doesn't exist`.
  - Шаг 3: `porto_settings['enable-faq']` `'1'` → `'0'` через `wp eval` (`update_option` → `true`). Сравнение JSON до и после: изменён только ключ `enable-faq`, `post_type_exists("faq")` → false. Демо 1428 и 1429 переведены в корзину через `wp_trash_post` (без `--force`). `wp post delete` после отключения CPT отказал («Posts of type 'faq' do not support being sent to trash»). Проверка по БД: `post_status=trash` у обоих. Создана страница **2586923** (`post_name=faq`, «Вопросы и ответы», `publish`, без WPBakery, комментарии закрыты), контент — `site/pages/faq.html` байт в байт (`content_match=yes`). Yoast: `_yoast_wpseo_title` = «Вопросы и ответы — Инсайн», `_yoast_wpseo_metadesc` = «Ответы на частые вопросы о заказе, оплате, доставке, сроках и реквизитах компании Инсайн: полиграфия, сувениры, наградная продукция и вывески.». Страница сначала встала в `future` (сдвиг времени WP, см. «Найдено вне scope»), опубликована `wp_update_post` с `post_date_gmt` = реальное UTC. Дальше `wp rewrite flush --hard` (`Rewrite rules flushed`), `wp yoast index`, `wp cache flush` (`Success`). `wp litespeed-purge all` → `Got 400`: это известно, LiteSpeed на nginx нет.
  - Замер до → после: `/contacts/all/` title «Контактная информация Инсайн Екатеринбург - insain.ru», h1 «Контакты Инсайн» (1), description и JSON-LD без изменений. `/faq/` было «Архив FAQs - insain.ru», h1 «FAQs», без description, демо Curabitur. Стало: HTTP 200, title «Вопросы и ответы — Инсайн», один h1 «Вопросы и ответы», description как выше, `robots: index, follow, …`. В JSON-LD `@type ['WebPage','FAQPage']`, `mainEntity` из 20 `@id`, 20 узлов `Question`, пустых ответов 0. На странице 20 `.schema-faq-section`, нет WhatsApp/Instagram/Lorem/Curabitur, сырых `[vc_` нет. `/category/print/kalendari/nastolnye-kalendari-2020-2021/`: было 200, стало 404.
  - Шаг 4: `python scripts/check_org_schema.py` → 6 строк `ok`, код 0, `sameAs` не трогали. `curl.exe … page-sitemap.xml | Select-String "/faq/"` → `<loc>https://insain.ru/faq/</loc>`. Browser MCP `/faq/`: консоль без ошибок сайта (только логи расширения Госуслуг, JQMIGRATE, SGR_3), скриншот `C:\Users\79222\AppData\Roaming\Cursor\browser-screenshots\faq-ai-seo-faq-and-facts-after.png`.
  - Боевой `python scripts/check_faq_and_facts.py` → код 1:
    - `ok /contacts/all/`, `ok /category/print/kalendari/nastolnye-kalendari-2020-2021/`;
    - `/` и `/about/` красные — ждут 5502 и 55;
    - `/faq/: Question 0, ожидалось 20; есть вопрос 17 (требования к макету)` — два дефекта чекера, не прода. `faq_questions()` не разворачивает `{"@id"}` из `mainEntity` по `@graph` (так Yoast выводит FAQ), а `MAKET_RE` проверяет весь HTML и ловит ссылку подвала «Требования к макетам» (`widget_text[8]`, Не-scope).
  - Не сделано: 5502 и 55 (нет входа в админку), скриншот `/about/` (после 5502/55), Browser MCP `/` и `/about/` после правки. Боевой чекер не зелёный до правки чекера Implementer и шага 1.
  - Откат:
    - 4799 — `wp post update 4799 --post_content="$(cat /tmp/page-4799-ai-seo-faq-and-facts-before.txt)"` по skill `site-page-seo` шаг 5;
    - `/faq/` — `wp eval 'wp_trash_post(2586923);'`, затем вернуть `enable-faq` `"1"` тем же `wp eval`, `wp_untrash_post` для 1428/1429 и `post_status=publish`, затем `wp rewrite flush --hard`;
    - термы и пункт меню — `wp term create product_cat "<name из term-product_cat-166-…json>" --slug=nastolnye-kalendari-2020-2021 --parent=160`, `wp term create category … --parent=423`, `wp menu item add-term main-menu product_cat <новый id> --parent-id=3260` (id изменятся);
    - всё сразу — импорт дампа, только с подтверждением человека.
- Дописка при закрытии на `main` (после Site ops, сейчас не вносить):
  - `docs/site/content-inventory.md`: `/faq/` — страница `page` (`post_name=faq`, «Вопросы и ответы»), блок `yoast/faq-block`, 20 вопросов. `porto_settings['enable-faq']=0`, демо CPT `faq` 1428 и 1429 в корзине. Удалены `product_cat` 166, `category` 429 и пункт меню 3268. Шаблон 5502: «18 лет» / «14 лет». Страница 55: 9100 / 36 000 / 6200, без «конец 2019» и без 99%. Страница 4799: +7 (343) 383-02-73, ekb@insain.ru, без «действует в формате онлайн».
  - `docs/site/facts.md`: абзац про `/contacts/all/` перенести из «не подтверждено» в подтверждённое: телефон +7 (343) 383-02-73, почта ekb@insain.ru, фразы «действует в формате онлайн» нет.
  - `todo/EPIC-ai-seo.md`: у T04/T05 отметить, что git-часть сдана, выкладка на прод закрывается Site ops.
- **Чекер 2026-12-02 (Implementer, Grok 4.7), ветка `main`, без коммита:**
  - Сделано: `faq_questions()` разворачивает ссылку `{"@id"}` и строку `@id` по узлам `@graph` и считает `Question` с непустым `acceptedAnswer.text`. На боевой странице фраза «требования к макету» ищется в блоке `schema-faq` / `wp-block-yoast-faq-block` (если обёртки нет — в `schema-faq-section`) и в текстах развёрнутой `FAQPage`, не по всему HTML. Черновик `--check-draft` по-прежнему проверяет весь файл блока. Страницы 5502 и 55 не менялись.
  - Чем проверено: `python scripts/check_faq_and_facts.py --check-draft site/pages/faq.html` → `ok draft (20 questions)`, код 0. `python -m pytest calc_service/tests/test_check_faq_and_facts.py -q --tb=short` → 12 passed. `python scripts/dev.py check` → код 0: calc_service 970 passed, bot_service 81 passed.
  - Не сделано и почему: боевой прогон против https://insain.ru не запускался. `/` и `/about/` ждут шага 1 (5502 и 55), это не блокер правки чекера. Коммит и push не делались. Общие файлы не правились.
  - Требуется решение: нет, чекер сдан на ревью. 5502 и 55 остаются за Site ops после входа в админку.
- Промпт следующей сессии:

```text
Reviewer. todo/ai-seo-faq-and-facts.md, ветка main (worktree удалён после слияния).

Ты субагент Orchestrator. Прочитай docs/agents/roles/reviewer.md и работай только в этой роли. Подтверждений у человека не спрашивай. Не коммить и не пушить. Прод, WordPress, SSH и браузер не трогай. Код чекера не переписывай.

Рабочая папка: D:\Projects\insain-agent. В Shell передавай working_directory на эту папку. Ветку не переключай: оставайся на main. Новый worktree не создавай.

Это повторный круг после «Ревью 1» (то принято и слито). Смотри только незакоммиченный diff починки чекера: scripts/check_faq_and_facts.py, calc_service/tests/test_check_faq_and_facts.py, todo/ai-seo-faq-and-facts.md и пересобранный docs/dashboard.md. Общие файлы не в diff этой сессии.

Два дефекта, которые чинил Implementer: (1) боевой режим разворачивает {"@id"} в mainEntity по @graph и считает 20 Question с непустым acceptedAnswer.text; (2) «требования к макету» ищется в блоке FAQ и в JSON-LD FAQPage, не по всему HTML (ссылка подвала «Требования к макетам» — Не-scope). Локальный --check-draft site/pages/faq.html остаётся зелёным.

Локальные критерии: python scripts/check_faq_and_facts.py --check-draft site/pages/faq.html (код 0, строка ok draft (20 questions)) и python -m pytest calc_service/tests/test_check_faq_and_facts.py. Боевой прогон против https://insain.ru не обязателен: / и /about/ ещё не выкачены (5502 и 55), их красный статус не блокер этого diff.

Итог запиши в «Ревью 2» и строкой в журнал. Принято — статус остаётся ревью, дальше человек. Замечания — с метками блокер / желательно / вне scope.
```
