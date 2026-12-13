# EPIC-site-content

Статус: в работе
Цель: G2

## Цель

К 28.02.2027 правки страниц, товаров WooCommerce, SEO и меню идут задачами `todo/` по skill. Четыре skill контура сайта прогнаны на реальных задачах (в том числе программы `todo/EPIC-ai-seo.md`). Бывшие пункты 6.1–6.5 архивного плана.

## Задачи

1. `site-content-guardrails` (закрыто 2026-11-16, `docs/history/log.md`) — правила безопасности редакционного контента, дополнение `docs/site/access-tools.md` (WPBakery `[vc_…]`, `wp yoast index`, бэкапы) и базовый каркас skill контура сайта.
2. `site-content-speedup` (закрыто 2026-12-03, `docs/history/log.md`) — ускорение цикла контента и проверок (фикс `bot_service/wiki_parser.py`, `dev.py check --site/--auto`, `gzip` + параллельность и `--only` в чекерах, пакетный `wp_content_sync` с `batch`/`replace`/`restore`, облегчённый контентный трек и каркас skill `site-woo-product`).
3. Прогон 4 skills контура сайта на реальных задачах `todo/EPIC-ai-seo.md` (начиная с `ai-seo-h1-structure` (закрыто 2026-11-16, `docs/history/log.md`) — страница/WPBakery; далее товар Woo + SEO-мета, меню/шаблон темы и медиа по мере постановки волн 1–2).
4. Журнал изменений контента — дополняется только если `docs/history/log.md` после `close` этого не покрывает.

## Порядок

На 13.12.2026 опробованы 2 из 4 направлений: страницы и SEO (`site-page-seo`, `ai-seo-h1-structure`) и товары WooCommerce (`site-woo-product`, `ai-seo-ins-products`). Владелец откатил тексты четырёх пилотных карточек 04.12.2026 (`BACKLOG.md`); массовое обновление ещё не начато.

1. Для карточек `INS…` сначала `todo/ins-price-matrix.md`, затем `todo/ins-prod-template.md`. Массовое обновление — после приёмки шаблона.
2. Осталось опробовать меню/шаблон темы и медиа. Меню — в Волне 2 `todo/EPIC-ai-seo.md` после `todo/supplier-old-cleanup.md`. Для медиа отдельной задачи пока нет.
