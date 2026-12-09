# Этап 3. Деплой, сборка формы на сайте и приёмка (`Site ops` + владелец)

Часть skill `create-calc-with-form`. Перед любым действием на сервере прочитать `.cursor/rules/insain-site-autonomous.mdc` и `docs/agents/roles/site-ops.md`.

## Предусловия

- Ветка задачи (калькулятор, данные JSON5, тесты, `wp-plugin/forms/<slug>.js`, JSON-спека формы) прошла ревью и смёржена в `main`, CI на коммите зелёный.
- На время прод-операций захвачена блокировка:

  ```powershell
  python scripts/dev.py lock acquire prod <имя_задачи>
  ```

## 1. Деплой API и плагина `insain-calc-bridge`

1. Если менялись `calc_service/` (код калькулятора или `calc_service/data/*.json`) — выкатить API с `main` по [.cursor/skills/deploy-api/SKILL.md](../deploy-api/SKILL.md) (`bash infra/deploy.sh` на VDS) и проверить живой расчёт:

   ```powershell
   curl.exe -fsS https://insain.ru/api/v1/calculators | Select-String -SimpleMatch '"<slug>"'
   ```

2. Выкатить плагин с новым `wp-plugin/forms/<slug>.js` по [.cursor/skills/deploy-wp-plugin/SKILL.md](../deploy-wp-plugin/SKILL.md) и убедиться, что файл на сервере:

   ```powershell
   ssh insain-prod "ls -l /var/www/insain.ru/wp-content/plugins/insain-calc-bridge/forms/<slug>.js"
   ```

## 2. Сборка новой формы в WordPress (`ezfc_build_form.py` + `ezfc_build_apply.php`)

Прямой ручной SQL на вставку форм запрещён — использовать только пару `scripts/ezfc_build_form.py` + `scripts/ezfc_build_apply.php`.

1. Сформировать пакет из спеки на `main` (в `build_form_package` также проверяется `wp-plugin/forms/<slug>.js`):

   ```powershell
   python scripts/ezfc_build_form.py <путь_к_спеке.json> --out $env:TEMP\ezfc-build-<slug>.json
   ```

2. Скопировать скрипт и пакет на сервер:

   ```powershell
   scp scripts/ezfc_build_apply.php $env:TEMP\ezfc-build-<slug>.json insain-prod:/tmp/
   ```

3. Обязательный `dry-run` (ничего не пишет в БД):

   ```powershell
   ssh insain-prod "sudo -u www-data wp eval-file /tmp/ezfc_build_apply.php /tmp/ezfc-build-<slug>.json --path=/var/www/insain.ru"
   ```

   Ожидается: таблица позиций, `e_id != 10`, имена элементов и опций соответствуют спеке, без `стоп:`.

4. Применение (`apply`):

   ```powershell
   ssh insain-prod "sudo -u www-data wp eval-file /tmp/ezfc_build_apply.php /tmp/ezfc-build-<slug>.json apply --path=/var/www/insain.ru"
   ```

   Ожидается: `создана форма id=<form_id> «...»` и `манифест отката: /tmp/ezfc-build-<form_id>-....json`. Оба значения сохранить для отчёта.
   *(Если позже дорабатываются только опции `dropdown`/`radio`/`checkbox` — собирать пакет с `--update-options --form-id <form_id>` и прогонять `dry-run` → `apply`. Если изменились структура полей или `conditional`, `--update-options` не подходит: выполнить `dry-run` → `apply` новой формы, перепривязать `ezfc_form_id` на товаре, затем удалить старую форму через `restore` по её манифесту, чтобы не оставлять лишней формы в БД.)*

## 3. Черновик товара WooCommerce (`draft`, закрыт от гостей)

1. Если в задаче не указан готовый черновик товара — создать новый простой товар WooCommerce в статусе **`draft`** с **латинским** `--slug` (без `--slug` WordPress при публикации сгенерирует кириллический URL):

   ```powershell
   ssh insain-prod "sudo -u www-data wp wc product create --user=1 --name='<Название товара>' --slug='<latin-slug>' --type=simple --status=draft --porcelain --path=/var/www/insain.ru"
   ```

2. Привязать новую форму к черновику (включая ACF-ключ `_ezfc_form_id`, как у боевых товаров с формой ezFC) и перепроверить статус:

   ```powershell
   ssh insain-prod "sudo -u www-data wp post meta update <product_id> ezfc_form_id <form_id> --path=/var/www/insain.ru; sudo -u www-data wp post meta update <product_id> _ezfc_form_id field_6027e275b7206 --path=/var/www/insain.ru"
   ssh insain-prod "sudo -u www-data wp post get <product_id> --field=post_status --path=/var/www/insain.ru"
   ```

   Ожидается: `draft` (или `private`). Если статус стал `publish` — немедленно вернуть `draft`.

3. Проверить, что гость черновик не видит:

   ```powershell
   curl.exe -s -o NUL -w "%{http_code}" "https://insain.ru/?post_type=product&p=<product_id>"
   ```

   Ожидается: строго `404`. При `200` — стоп, вернуть товар в `draft`.

4. Проверить флаги скрытых полей блока скидки через SQL (файл через `scp` + `wp db query`, как в `ezfc-form-to-api/SKILL.md`): у `sbtPriceTotalDiscount` и `sbtPriceDiscount` должны быть `hidden = "1"` и `calculate_when_hidden = "1"`, у `sbtPriceTotalManager` и `sbtPriceManager` — `hidden = "0"`.

5. Сбросить кэши:

   ```powershell
   ssh insain-prod "sudo -u www-data wp litespeed-purge all --path=/var/www/insain.ru; sudo -u www-data wp cache flush --path=/var/www/insain.ru"
   ```

## 4. Проверка в браузере (Browser MCP)

1. Префлайт админ-сессии: открыть `https://insain.ru/?post_type=product&p=<product_id>&preview=true` в Chrome под админом. Если страница отдаёт `404` или `wp-admin` редиректит на `wp-login.php` — сразу остановить проверку (блокер `заблокировано: человек`: войти в `wp-admin` в Chrome).
2. Проверить Network и Console:
   - в Network есть `POST https://insain.ru/api/v1/calc/<slug>` со статусом `200`;
   - в теле запроса реальные коды материалов и параметров из спеки, без `0` и `NaN`;
   - в консоли нет ошибок `insaincalc` и `ezfc`.
3. Проверить расчёт и вёрстку по эталону формы 79 (`docs/ezfc-api-migration.md`):
   - цена и срок на эталонном входе совпадают с `REF_FORM_DEFAULT` / ответом API;
   - менеджерская цена и блок «со скидкой» стоят в одной строке (`grpPrice`);
   - `rdoModeProduction` находится внутри `grpTime` под строкой «Срок …», у подсказки дат есть `data-bs-original-title`;
   - отображаются вес и таблица материалов (`grpMaterial`) с названиями и без внутренних `code`.
4. Проверить интерактивность и URL:
   - сменить все `dropdown`, `radio` (включая `mode = 0, 1, 2`), `checkbox` и условия `conditional` — для каждой опции параметр реально уходит в `POST /api/v1/calc/<slug>`, цена и материалы обновляются;
   - GET-параметры URL обновляются при изменениях и при перезагрузке страницы сохраняют выбранные опции, режим `0/1/2` и цену.
5. При любой ошибке JS или спеки править исходники в git (`wp-plugin/forms/<slug>.js` или спеку) и заново выкладывать, а не латать форму в админке в обход репозитория.

## 5. Передача на приёмку владельцу и запрет преждевременной публикации

1. Освободить блокировку прода:

   ```powershell
   python scripts/dev.py lock release prod <имя_задачи>
   ```

2. **Запрет публикации без приёмки:** самостоятельно переводить черновик `<product_id>` в `publish`, вешать `<form_id>` на опубликованную страницу/товар или удалять существующую форму запрещено.
3. Записать в «Результат» задачи: `<form_id>`, `<product_id>`, `post_status=draft`, HTTP-код гостем `404`, ссылку предпросмотра, результаты проверки Network/Console/матрицы опций и команду отката:

   ```powershell
   ssh insain-prod "sudo -u www-data wp eval-file /tmp/ezfc_build_apply.php restore /tmp/ezfc-build-<form_id>-....json --path=/var/www/insain.ru; sudo -u www-data wp litespeed-purge all --path=/var/www/insain.ru"
   ```

4. Передать задачу владельцу на приёмку через `AskQuestion` с готовыми вариантами:
   - «Принято, опубликовать товар и закрыть задачу (Рекомендуется)» (или «Принято, оставить черновиком и закрыть задачу» — в зависимости от цели задачи);
   - «Нужны доработки по форме или расчёту»;
   - «Оставить форму на черновике без публикации».
5. Только после выбора владельцем варианта с публикацией/закрытием: если выбрана публикация — выполнить [.cursor/skills/publish-calc-product/SKILL.md](../publish-calc-product/SKILL.md) (латинский slug, `publish`, проверка гостем `200`, снимок `site/forms/<form_id>.json` и обновление `docs/site/forms.md`); если товар остаётся черновиком — снять снимок `site/forms/<form_id>.json` и обновить `docs/site/forms.md` по шагам 21–23 [.cursor/skills/ezfc-form-to-api/live.md](../ezfc-form-to-api/live.md); затем закрыть задачу по [.cursor/skills/finish-task/SKILL.md](../finish-task/SKILL.md).
