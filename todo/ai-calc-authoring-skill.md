# ai-calc-authoring-skill

Статус: закрытие
Сложность: высокая
Implementer: Gemini 4 Hydrogen High
Reviewer: Grok 4.7
Site ops: не нужен
Почему: проектирует правила работы агентов (новый сквозной skill интервью, аудита базы и сборки «API + форма»).

## Цель

У агентов есть единый воспроизводимый сценарий `.cursor/skills/create-calc-with-form/`: по текстовому описанию нового калькулятора от владельца агент задаёт структурированные уточняющие вопросы (через `AskQuestion`), проверяет существующие калькуляторы, материалы и оборудование, переиспользует их или дописывает новые, генерирует код API, `wp-plugin/forms/<slug>.js` и JSON-спеку для `scripts/ezfc_build_form.py`, после чего доводит форму до черновика товара на сайте и приёмки.

## Контекст и ссылки

- `.cursor/skills/new-calculator/SKILL.md` — текущий skill для Python-части калькулятора (перенос/шаблон).
- `.cursor/skills/ezfc-form-to-api/SKILL.md`, `.cursor/skills/deploy-api/SKILL.md`, `.cursor/skills/deploy-wp-plugin/SKILL.md` — эталоны деплоя и проверки форм.
- `.cursor/rules/interactive-choices.mdc` — правила оформления `AskQuestion`.
- `scripts/ezfc_build_form.py` (из `ezfc-form-builder` (закрыто 2026-11-20, `docs/history/log.md`)) — интерфейс конструктора форм и формат JSON-спеки.
- `calc_service/calculators/_template.py`, `calc_service/calculators/laser.py`, `calc_service/AGENTS.md` — единый стиль кода и контракты калькуляторов.
- `docs/ezfc-api-migration.md` — единый стиль форм ezFC и блока результата.
- `docs/README.md` — оглавление документации (добавить ссылку при необходимости).
- Остальное не открывать.

## Scope

- Создать `.cursor/skills/create-calc-with-form/SKILL.md` и модульные файлы этапов (`interview.md`, `backend.md`, `form.md`) со сквозным маршрутом:
  1. **Интервью (`Analyst`):**
     - обязательный предварительный скан базы (команда быстрого обзора `CALCULATORS`, `materials/*.json`, `equipment/*.json`, `common.json`, чтобы не читать десятки файлов целиком);
     - чеклист уточняющих вопросов владельцу через `AskQuestion` (назначение и диапазон размеров/тиражей, тип исполнения: своё производство / подрядчик / логистика — и логика режимов `mode=0, 1, 2` по стандарту из `docs/migration-guide.md`, переиспользование базовых калькуляторов/операций, выбор существующих или ввод новых материалов/оборудования с источником цены, состав и условия полей формы, наценка `margin…` и срок готовности, целевой товар/страница или новый черновик);
     - формат спецификации задачи `todo/<slug>.md` (включая таблицу маппинга «поле формы → параметр API → источник опций в JSON»).
  2. **Бэкенд и данные (`Implementer`):**
     - переиспользование существующих калькуляторов/утилит (`common/layout.py`, `common/process_tools.py`, вызов существующих калькуляторов как подрасчётов) вместо дублирования формул;
     - порядок добавления новых материалов/оборудования/наценок в `calc_service/data/` (`cost_date`, `cost_source`, комментарии json5);
     - реализация калькулятора (ссылка на шаги `.cursor/skills/new-calculator/SKILL.md`), тестов и `wp-plugin/forms/<slug>.js` + JSON-спеки формы для `scripts/ezfc_build_form.py`.
  3. **Сборка на сайте и приёмка (`Site ops`):**
     - деплой API (`deploy-api`) и плагина (`deploy-wp-plugin`);
     - создание/привязка черновика товара WooCommerce (`draft`, 404 для гостей);
     - сборка новой формы через `scripts/ezfc_build_form.py` + `scripts/ezfc_build_apply.php`;
     - проверка в браузере (Network `POST /api/v1/calc/<slug>` = 200, консоль без ошибок, блок результата по эталону 79, GET-параметры URL, смена всех dropdown/условий) → передача на приёмку владельцу через `AskQuestion` (включая вариант публикации товара после приёмки).
- Добавить компактную CLI-команду/скрипт обзора каталогов (например, в `scripts/dev.py` или `scripts/calc_catalog_index.py`), выводящую список `slug` калькуляторов, файлов `materials/*.json` и `equipment/*.json` с кодами/описаниями и ключами `margin*` из `common.json` — чтобы `Analyst` и `Implementer` мгновенно находили готовую базу для переиспользования.
- Уточнить в `.cursor/skills/new-calculator/SKILL.md` его роль как подэтапа реализации Python-модуля (ссылка на `create-calc-with-form` для полного цикла с интервью и формой), при необходимости обновить `docs/README.md`.

## Файлы

- `.cursor/skills/create-calc-with-form/SKILL.md`
- `.cursor/skills/create-calc-with-form/interview.md`
- `.cursor/skills/create-calc-with-form/backend.md`
- `.cursor/skills/create-calc-with-form/form.md`
- `.cursor/skills/new-calculator/SKILL.md`
- `scripts/calc_catalog_index.py` (или `scripts/dev.py` — если добавляется подкоманда)
- `calc_service/tests/test_calc_catalog_index.py`
- `docs/README.md`

## Не-scope

- Правка `scripts/ezfc_build_form.py` и `scripts/ezfc_build_apply.php` (сделано в `ezfc-form-builder` (закрыто 2026-11-20, `docs/history/log.md`)).
- Реализация конкретного калькулятора C2 (это `todo/pilot-acrylic-medals-calc.md`).
- Правка `AGENTS.md` и `docs/site/forms.md`.

## Критерии приёмки

- [x] `python scripts/calc_catalog_index.py` (или подкоманда `scripts/dev.py`) выводит в stdout актуальный сводный список всех `slug` из `CALCULATORS`, категорий `materials/*.json`, `equipment/*.json` и ключей `margin*` из `common.json` без ошибок.
- [x] `python -m pytest calc_service/tests/test_calc_catalog_index.py -q` — `passed`, `failed` нет.
- [x] В `.cursor/skills/create-calc-with-form/` присутствуют `SKILL.md`, `interview.md`, `backend.md`, `form.md`; все ссылки внутри них на существующие скрипты (`scripts/ezfc_build_form.py`, `scripts/ezfc_build_apply.php`, `scripts/calc_catalog_index.py`) и skills (`new-calculator`, `deploy-api`, `deploy-wp-plugin`) валидны и проверены.
- [x] В `SKILL.md` и `interview.md` явно закреплены: обязательные уточняющие вопросы через `AskQuestion`, правило переиспользования текущих калькуляторов/материалов/оборудования, единый стиль форм (эталон 79) и запрет публикации без приёмки владельца.

## Проверки

- [x] `make check` (или `python scripts/dev.py check`) — зелёный вывод
- [x] Self-review — чеклист «Перед сдачей» в [AGENTS.md](../AGENTS.md)

## Риски

- Прод: нет (изменения только в git: skills, индексный скрипт и тесты).
- Цены: нет.
- Формы: риск рассинхронизации описанных в skill команд с реальным CLI `ezfc_build_form.py`; снимается тем, что задача стартует строго после закрытия `ezfc-form-builder` (закрыто 2026-11-20, `docs/history/log.md`).

## Режим

обычный

## Журнал передач

Строка на сессию: `<дата> — <роль>, <модель> — <итог> — дальше <роль>`. Блокер — по формату
[docs/agents/workflow.md](../docs/agents/workflow.md). Замечания ревью — ниже, в «Ревью N».

- 2026-12-06 — Implementer, Gemini 4 Hydrogen High — созданы skill `.cursor/skills/create-calc-with-form/` (`SKILL.md`, `interview.md`, `backend.md`, `form.md`), `scripts/calc_catalog_index.py`, тесты `calc_service/tests/test_calc_catalog_index.py`, обновлены `.cursor/skills/new-calculator/SKILL.md` и `docs/README.md`; `python scripts/dev.py check` зелёный — дальше Reviewer.
- 2026-12-06 — Reviewer, Grok 4.7 — принято (блокеров нет; два замечания `желательно`) — дальше человек: слияние.
- 2026-12-06 — человек — принято — закрытие

## Ревью 1

Вердикт: `принято`. Статус остаётся `ревью`.

Сверено с критериями:

- `python scripts/calc_catalog_index.py` — код 0: 44 slug `CALCULATORS`, 22 файла `materials/*.json` (326 поз.), 11 файлов `equipment/*.json` (78 поз.), 41 ключ `margin*`. Покрытие источников закрепляет `test_collect_catalog_index_covers_all_sources`.
- `python -m pytest calc_service/tests/test_calc_catalog_index.py -q` — `4 passed` (24.71 с).
- `SKILL.md`, `interview.md`, `backend.md`, `form.md` на месте. Markdown-ссылки в них, в `.cursor/skills/new-calculator/SKILL.md` и `docs/README.md` разрешаются. Скрипты `scripts/ezfc_build_form.py`, `scripts/ezfc_build_apply.php`, `scripts/calc_catalog_index.py` и skills `new-calculator`, `deploy-api`, `deploy-wp-plugin` существуют. Ожидаемая строка сборки `опций: 192` совпадает с `len(form_options)` шаблона 79.
- В `SKILL.md` (инварианты 2–5) и `interview.md` (чеклист `AskQuestion`, переиспользование, эталон 79 и запрет публикации в критериях спецификации) нужные правила закреплены.
- Diff в scope: skill, индекс, тесты, `new-calculator/SKILL.md`, `docs/README.md`, файл задачи. `docs/dashboard.md` — пересборка под статус `ревью`. Общие файлы не менялись.

Замечания (сдачу не держат):

- `желательно` — индекс не показывает вложенные именованные коды внутри записи оборудования, у которой на верхнем уровне есть поля станка (`timePrepare` / `defects`). Не попадают в вывод: `equipment/cards.json` — `White`, `Design`, `ChipEMMarine`, `ChipMifare` (родитель `PlasticCards` есть, без названия); `equipment/tools.json` — `blind` и `foil` внутри `Embossing`. Именованные коды `materials/*.json` сверены полностью, потерь нет.
- `желательно` — `form.md` после приёмки отправляет обновлять `docs/site/forms.md` по шагам 21–23 `.cursor/skills/ezfc-form-to-api/live.md`. Шаги 21–22 (снимок) новой форме подходят. Шаг 23 правит уже существующие строки реестра с этим id и не описывает добавление новой строки товара.

## Найдено вне scope

- —

## Результат

- Ветка, PR или коммит: ветка `task/ai-calc-authoring-skill`
- Период: 2026-12-06 — 2026-12-06
- Часы человека: —
- Работа агентов: 2 сессии; Implementer: Gemini 4 Hydrogen High; Reviewer: Grok 4.7
- Было / стало: 0 сквозных skill создания калькулятора и формы / 1 сквозной skill `.cursor/skills/create-calc-with-form/` (4 файла) + CLI-индекс `scripts/calc_catalog_index.py` (44 калькулятора, 22 файла материалов / 326 поз., 11 файлов оборудования / 78 поз., 41 ключ `margin*`) + 4 unit/CLI-теста
- Сделано:
  - создан `.cursor/skills/create-calc-with-form/SKILL.md` и модульные файлы этапов `interview.md` (`Analyst`), `backend.md` (`Implementer`), `form.md` (`Site ops` + приёмка);
  - создан `scripts/calc_catalog_index.py` (вывод `CALCULATORS`, `materials/*.json`, `equipment/*.json`, `margin*` и `baseTimeReady*` из `common.json`; поддержка `--section`, `--filter`, `--verbose`, `--json`);
  - добавлены тесты `calc_service/tests/test_calc_catalog_index.py`;
  - уточнена роль подэтапа в `.cursor/skills/new-calculator/SKILL.md` и добавлена ссылка в `docs/README.md`.
- Чем проверено:
  - `python scripts/calc_catalog_index.py` (код 0: 44 калькулятора, 22 файла материалов, 11 файлов оборудования, 41 ключ `margin*`);
  - `python -m pytest calc_service/tests/test_calc_catalog_index.py -q` (`4 passed`);
  - проверка всех markdown-ссылок и путей в новых и изменённых файлах (`ALL LINKS AND PATHS VALID: 6 files checked`);
  - `python scripts/dev.py check` (код 0: `1104 passed, 2 skipped` в `calc_service/tests`, `82 passed` в `bot_service/tests`).
- Не сделано и почему: коммит и слияние в `main` не выполнялись по правилам роли Implementer.
- Требуется решение: ревью принято, дальше человек — слияние `task/ai-calc-authoring-skill` в `main`. Два замечания `желательно` сдачу не держат.
