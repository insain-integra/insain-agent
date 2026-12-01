# ai-seo-faq-and-facts

Статус: черновик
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

- [ ] `python scripts/check_faq_and_facts.py --check-draft site/pages/faq.html` — код 0, `ok draft (20 questions)`.
- [ ] `python -m pytest calc_service/tests/test_check_faq_and_facts.py` — все тесты зелёные (включая негативные кейсы: 19 вопросов, вопрос 17, порог 50 000 / 750, `офис 1` в вопросе 6, `Lorem`, `11 лет`, `99%`, `173-63-16`).
- [ ] `python scripts/check_faq_and_facts.py` (после выкатки на прод) — код 0, все проверки `ok` (`/`, `/about/`, `/contacts/all/`, `/faq/`, `404` по `/category/print/kalendari/nastolnye-kalendari-2020-2021/`).
- [ ] `python scripts/check_org_schema.py` — код 0, 6 строк `ok`.
- [ ] `curl.exe -fsS --retry 3 --retry-all-errors "https://insain.ru/page-sitemap.xml" | Select-String "/faq/"` — найдена строка с `https://insain.ru/faq/`.
- [ ] Browser MCP: на `/`, `/about/`, `/contacts/all/`, `/faq/` нет сырых `[vc_…]`, ровно один `<h1>` на каждой странице, в консоли нет новых ошибок, визуальная приёмка `/faq/` и `/about/` человеком.

## Проверки

- [ ] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [ ] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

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

## Найдено вне scope

- Упоминания `info@insain.ru` / `+7 904 ...` остаются на юридических страницах (`agreement` 2975, `payment` 3095, `usloviya-vozvrata-tovara` 5561) и в `woocommerce_tinkoff_settings` — вынесено в Не-scope.

## Результат

- Ветка, PR или коммит:
- Период: <ГГГГ-ММ-ДД — ГГГГ-ММ-ДД>
- Часы человека: <оценка N ч — 1 ч на коммит задачи | N ч факт>
- Работа агентов: <N сессий; модели>
- Было / стало: <одна строка с числами — для docs/history/log.md>
- Сделано:
- Чем проверено:
- Не сделано и почему:
- Требуется решение:
