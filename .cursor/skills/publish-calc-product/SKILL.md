---
name: publish-calc-product
description: Публикация принятого владельцем черновика товара WooCommerce с калькулятором ezFC на проде insain.ru — латинский slug, проверка ezfc_form_id и ACF-ключа, перевод в publish, проверка гостем (HTTP 200 и calcApi), снятие снимка site/forms/<form_id>.json и обновление реестра docs/site/forms.md. Применять после приёмки черновика владельцем через AskQuestion; не для отладки на черновике (create-calc-with-form/form.md) и не для массового обновления текстов карточек INS (site-woo-product).
---

# Публикация товара WooCommerce с калькулятором ezFC

Кто выполняет шаг — `Site ops` (`docs/agents/roles/site-ops.md`) по правилам `.cursor/rules/insain-site-autonomous.mdc`. Skill описывает действия, не подменяет роль и не выбирает модель.

## Предусловия

1. Есть явное решение владельца на публикацию (`publish`) через `AskQuestion` — без него товар остаётся `draft`.
2. Захвачена блокировка прода:

   ```powershell
   python scripts/dev.py lock acquire prod <имя_задачи>
   ```

## 1. Проверка slug и привязки формы до публикации

1. Проверить текущие поля товара `<product_id>` (статус, `post_name`, привязка формы `<form_id>`):

   ```powershell
   ssh insain-prod "sudo -u www-data wp post get <product_id> --fields=ID,post_title,post_name,post_status --path=/var/www/insain.ru; sudo -u www-data wp post meta get <product_id> ezfc_form_id --path=/var/www/insain.ru; sudo -u www-data wp post meta get <product_id> _ezfc_form_id --path=/var/www/insain.ru"
   ```

   Ожидается: `ezfc_form_id` равен `<form_id>`, `_ezfc_form_id` равен `field_6027e275b7206` (если пустой — дописать `wp post meta update <product_id> _ezfc_form_id field_6027e275b7206`).
2. Если `post_name` пустой или содержит кириллицу — **до публикации** задать латинский `--post_name=<latin-slug>` (как у соседних товаров каталога `/catalog/kalkulyator-.../`):

   ```powershell
   ssh insain-prod "sudo -u www-data wp post update <product_id> --post_name=<latin-slug> --path=/var/www/insain.ru"
   ```

## 2. Публикация и проверка гостем

1. Перевести товар в `publish`, получить канонический URL и сбросить кэши:

   ```powershell
   ssh insain-prod "sudo -u www-data wp post update <product_id> --post_status=publish --path=/var/www/insain.ru; sudo -u www-data wp post get <product_id> --field=url --path=/var/www/insain.ru; sudo -u www-data wp cache flush --path=/var/www/insain.ru; sudo -u www-data wp litespeed-purge all --path=/var/www/insain.ru"
   ```

   (`wp litespeed-purge all` может вернуть известный шум `Got 400` на nginx; `wp cache flush` должен вернуть `Success`.)
2. Проверить страницу гостем без cookies:

   ```powershell
   curl.exe -s -o NUL -w "%{http_code}" "<публичный URL>"
   curl.exe -s "<публичный URL>" | Select-String -SimpleMatch "ezfc-form-<form_id>","calcApi('<slug>'"
   ```

   Ожидается: HTTP `200`, в HTML присутствуют `ezfc-form-<form_id>` и вызов `calcApi('<slug>'`.

## 3. Снимок формы и реестр `docs/site/forms.md`

1. Снять и отформатировать снимок формы в `site/forms/<form_id>.json` по шагам 21–22 [.cursor/skills/ezfc-form-to-api/live.md](../ezfc-form-to-api/live.md).
   Ожидается: число элементов и опций совпадает со сборкой, в выводе проверки `True True` (`forms/<slug>.js` и `custom_calculation_function_read_file`).
2. Добавить строку в таблицу `docs/site/forms.md`:

   ```markdown
   | <публичный URL> (<Название товара>) | <form_id> <Имя формы> | <slug> | API через `insaincalc.calcApi` (конструктор по эталону 79, read_file) |
   ```

3. Пересчитать таблицу «Итог» и список slug в `docs/site/forms.md` скриптом из шага 23 [.cursor/skills/ezfc-form-to-api/live.md](../ezfc-form-to-api/live.md) (число форм, опубликованных страниц, список `slug через calcApi` по алфавиту; если `<slug>` был в списке «Не привязаны ни к одной форме», убрать его оттуда).
4. Освободить блокировку прода:

   ```powershell
   python scripts/dev.py lock release prod <имя_задачи>
   ```

5. Проверить локально перед коммитом / `finish-task`:

   ```powershell
   python scripts/dev.py check --site
   ```

   Ожидается: код выхода `0`, `passed`, `failed` нет. (SEO-тексты, характеристики и FAQ карточки при необходимости оформляются отдельно по [.cursor/skills/site-woo-product/SKILL.md](../site-woo-product/SKILL.md).)

## Откат

Вернуть товар в черновик (гостям снова `404`):

```powershell
ssh insain-prod "sudo -u www-data wp post update <product_id> --post_status=draft --path=/var/www/insain.ru; sudo -u www-data wp cache flush --path=/var/www/insain.ru"
```

## Отчёт

Публичный URL, `post_status`, HTTP-код и совпадения `ezfc-form-<form_id>` / `calcApi('<slug>'` гостем, вывод проверки снимка `site/forms/<form_id>.json`, обновлённые числа в `docs/site/forms.md`, вывод `dev.py check --site`.
