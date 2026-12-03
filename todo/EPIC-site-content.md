# EPIC-site-content

Статус: черновик
Цель: G2

## Цель

К 28.02.2027 правки страниц, товаров WooCommerce, SEO и меню идут задачами `todo/` по skill. Четыре skill контура сайта прогнаны на реальных задачах (в том числе программы `todo/EPIC-ai-seo.md`). Бывшие пункты 6.1–6.5 архивного плана.

## Задачи

1. `site-content-guardrails` (закрыто 2026-11-16, `docs/history/log.md`) — правила безопасности редакционного контента, дополнение `docs/site/access-tools.md` (WPBakery `[vc_…]`, `wp yoast index`, бэкапы) и базовый каркас skill контура сайта.
2. `site-content-speedup` (закрыто 2026-12-03, `docs/history/log.md`) — ускорение цикла контента и проверок (фикс `bot_service/wiki_parser.py`, `dev.py check --site/--auto`, `gzip` + параллельность и `--only` в чекерах, пакетный `wp_content_sync` с `batch`/`replace`/`restore`, облегчённый контентный трек и каркас skill `site-woo-product`).
3. Прогон 4 skills контура сайта на реальных задачах `todo/EPIC-ai-seo.md` (начиная с `ai-seo-h1-structure` (закрыто 2026-11-16, `docs/history/log.md`) — страница/WPBakery; далее товар Woo + SEO-мета, меню/шаблон темы и медиа по мере постановки волн 1–2).
4. Журнал изменений контента — дополняется только если `docs/history/log.md` после `close` этого не покрывает.

## Порядок

`site-content-guardrails` (2026-11-16), `site-content-speedup` (2026-12-03) и пилот `ai-seo-ins-products` (2026-12-04, `docs/history/log.md`) закрыты: ускорены тесты/чекеры, добавлен пакетный `wp_content_sync.py`, skill `site-woo-product` обкатан на пилоте (4 карточки `INS…`) и снят со статуса «каркас». Дальше — массовая волна `INS…` и остальные задачи `todo/EPIC-ai-seo.md` параллельно с G1 при отсутствии пересечений в `## Файлы`.
