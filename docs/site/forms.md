# Реестр форм ezFC

Снято 2026-10-25, только чтение. WordPress не менялся.

Источник строки: товар WooCommerce с непустым meta `ezfc_form_id` (permalink). Формы без товара — строка с пустой страницей. Custom JS — `wp_insain_ezfc_forms_elements.data`. Список slug — `GET https://insain.ru/api/v1/calculators` (38 публичных).

Статус по вызову в custom JS, не по имени формы:

- есть `insaincalc.calcApi('slug', …)` — API, в колонке slug тот аргумент;
- нет `calcApi`, но есть `insaincalc.calc…` (служебный `insaincalc.calcDateReady` не считается) — старый JS, имя функции из кода;
- такого вызова нет — не калькулятор.

Slug из имени функции (`calcLaser` → `laser`) не подставлялся: в JS этих форм строкового slug нет.

| Страница (URL) | Форма ezFC | slug API | Статус |
|---|---|---|---|
| https://insain.ru/catalog/listovki-pod-zakaz/ (Листовки под заказ) | 96 CalcPrint duplicate | print_sheet | API через `insaincalc.calcApi` (резерв JS: форма 6, черновик 2586890, read_file, снимок site/forms/96.json) |
| — | 10 _ExternalTest | — | старый JS `insaincalc.calc_fun1`, `insaincalc.calc_fun2`, `insaincalc.calc_fun3` |
| https://insain.ru/catalog/znachki-zakatnye-kruglye/ (Значки закатные круглые) | 101 CalcButtonPins duplicate | button_pins | API через `insaincalc.calcApi` (резерв JS: форма 12, черновик 2586896, read_file, снимок site/forms/101.json) |
| https://insain.ru/catalog/vizitki/ (Визитки) | 107 CalcCards duplicate | print_sheet | API через `insaincalc.calcApi` (резерв JS: форма 19, черновик 2586903, read_file, снимок site/forms/107.json) |
| https://insain.ru/catalog/plotternaya-rezka/ (Плоттерная резка) | 97 CalcSticker duplicate | sticker | API через `insaincalc.calcApi` (резерв JS: форма 22, черновик 2586891, read_file, снимок site/forms/97.json) |
| https://insain.ru/catalog/shirokoformatnaya-pechat-na-zakaz/ (Широкоформатная печать на заказ) | 99 CalcPrintWide duplicate | print_roll | API через `insaincalc.calcApi` (резерв JS: форма 23, черновик 2586893, read_file); блок материалов добавлен 01.01.2027, снимок `site/forms/99.json` |
| https://insain.ru/catalog/uf-pechat-na-suveniry/ (УФ-печать на сувениры) | 87 CalcUVPrint duplicate | uv_print | API через `insaincalc.calcApi` (резерв JS: форма 26, черновик 2586881, read_file, снимок site/forms/87.json) |
| https://insain.ru/catalog/lazernaya-gravirovka-i-rezka/ (Лазерная гравировка и резка) | 98 CalcLaser duplicate | laser | API через `insaincalc.calcApi` (резерв JS: форма 28, черновик 2586892, read_file, снимок site/forms/98.json) |
| https://insain.ru/catalog/stikerpak/ (Стикерпак) | 108 CalcStickerPack duplicate | sticker | API через `insaincalc.calcApi` (резерв JS: форма 29, черновик 2586904, read_file, снимок site/forms/108.json) |
| https://insain.ru/catalog/naklejki-s-polimernoj-zalivkoj/ (Наклейки с полимерной заливкой) | 106 CalcPolySticker duplicate | poly_sticker | API через `insaincalc.calcApi` (резерв JS: форма 30, черновик 2586902, read_file, снимок site/forms/106.json) |
| https://insain.ru/catalog/bejdzhi-s-polimernoj-zalivkoj/ (Бейджи с полимерной заливкой) | 123 CalcPolyBadge duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 31, черновик 2586920, read_file, снимок site/forms/123.json) |
| https://insain.ru/catalog/znachki-metallicheskie-s-emalyami/ (Значки металлические с эмалями) | 113 CalcMetalPins duplicate | metal_pins | API через `insaincalc.calcApi` (резерв JS: форма 34, черновик 2586909, read_file, снимок site/forms/113.json) |
| https://insain.ru/catalog/frezerovka-listovyh-materialov/ (Фрезеровка листовых материалов) | 111 CalcMilling duplicate | milling | API через `insaincalc.calcApi` (резерв JS: форма 35, черновик 2586907, read_file, снимок site/forms/111.json) |
| https://insain.ru/catalog/tablichki-s-uf-pechatyu/ (Калькулятор табличек) | 120 CalcTabs duplicate | tablets | API через `insaincalc.calcApi` (резерв JS: форма 36, черновик 2586916, read_file, снимок site/forms/120.json) |
| https://insain.ru/catalog/tampopechat/ (Тампопечать) | 110 CalcPadPrint duplicate | pad_print | API через `insaincalc.calcApi` (резерв JS: форма 38, черновик 2586906, read_file, снимок site/forms/110.json) |
| https://insain.ru/catalog/kalkulyator-naneseniya-na-odezhdu/ (Калькулятор нанесения на одежду) | 105 CalcHeatPress duplicate | heat_press | API через `insaincalc.calcApi` (резерв JS: форма 40, черновик 2586901, read_file, снимок site/forms/105.json) |
| https://insain.ru/catalog/kalkulyator-sublimaczionnoj-pechati-na-kruzhki/ (Калькулятор сублимационной печати на кружки) | 88 CalcMug duplicate | mug | API через `insaincalc.calcApi` (резерв JS: форма 41, черновик 2586882, read_file, снимок site/forms/88.json) |
| https://insain.ru/catalog/kalkulyator-bloknotov/ (Калькулятор блокнотов) | 102 CalcNotebook duplicate | notebook | API через `insaincalc.calcApi` (резерв JS: форма 45, черновик 2586897, read_file, снимок site/forms/102.json) |
| https://insain.ru/catalog/kalkulyator-pressvolov/ (Калькулятор прессволов) | 92 CalcPresswall duplicate | presswall | API через `insaincalc.calcApi` (резерв JS: форма 46, черновик 2586885, read_file, снимок site/forms/92.json) |
| https://insain.ru/catalog/kalkulyator-stendov/ (Калькулятор стендов) | 121 CalcStands duplicate | tablets | API через `insaincalc.calcApi` (резерв JS: форма 48, черновик 2586917, read_file, снимок site/forms/121.json) |
| https://insain.ru/catalog/kalkulyator-rollapov/ (Калькулятор роллапов) | 93 CalcRollup duplicate | rollup | API через `insaincalc.calcApi` (резерв JS: форма 49, черновик 2586886, read_file, снимок site/forms/93.json) |
| https://insain.ru/catalog/kalkulyator-kvartalnyh-kalendarej/ (Калькулятор квартальных календарей) | 115 CalcCalendarQuarterly duplicate | calendar | API через `insaincalc.calcApi` (резерв JS: форма 50, черновик 2586911, read_file, снимок site/forms/115.json) |
| https://insain.ru/catalog/kalkulyator-heshtegov/ (Калькулятор хештегов) | 122 CalcHashtags duplicate | tablets | API через `insaincalc.calcApi` (резерв JS: форма 51, черновик 2586919, read_file, снимок site/forms/122.json) |
| https://insain.ru/catalog/kalkulyator-perekidnyh-kalendarej/ (Калькулятор перекидных календарей) | 127 CalcCalendarFlip duplicate | calendar | API через `insaincalc.calcApi` (резерв JS: форма 52, черновик 2586932, read_file, снимок site/forms/127.json) |
| https://insain.ru/catalog/kulkulyator-magnitov-vinilovyh/ (Калькулятор магнитов виниловых) | 119 CalcMagnetLamination duplicate | magnet_laminated | API через `insaincalc.calcApi` (резерв JS: форма 54, черновик 2586915, read_file, снимок site/forms/119.json) |
| https://insain.ru/catalog/kalkulyator-flazhkov-bumazhnyh/ (Калькулятор флажков бумажных) | 95 CalcFlagPaper duplicate | flag | API через `insaincalc.calcApi` (резерв JS: форма 55, черновик 2586888, read_file, снимок site/forms/95.json) |
| https://insain.ru/catalog/kalkulyator-plastikovyh-kart/ (Калькулятор пластиковых карт) | 117 CalcPlasticCards duplicate | cards | API через `insaincalc.calcApi` (резерв JS: форма 56, черновик 2586913, read_file, снимок site/forms/117.json) |
| https://insain.ru/catalog/magnity-polimernye/ (Магниты полимерные) | 129 CalcMagnetPoly duplicate | magnet_laminated | API через `insaincalc.calcApi` (резерв JS: форма 57, черновик 2586934, read_file, снимок site/forms/129.json) |
| https://insain.ru/catalog/znachki-polimernye/ (Значки полимерные) | 124 CalcPolyPin duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 60, черновик 2586929, read_file, снимок site/forms/124.json) |
| https://insain.ru/catalog/znachki-plastikovye-s-gravirovkoj/ (Значки пластиковые с гравировкой) | 125 CalcPins duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 61, черновик 2586930, read_file, снимок site/forms/125.json) |
| https://insain.ru/catalog/znachki-plastikovye-s-uf-pechatyu/ (Значки пластиковые с УФ-печатью) | 125 CalcPins duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 61, черновик 2586930, read_file, снимок site/forms/125.json) |
| https://insain.ru/catalog/znachki-derevyannye/ (Значки деревянные) | 125 CalcPins duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 61, черновик 2586930, read_file, снимок site/forms/125.json) |
| https://insain.ru/catalog/bejdzhi-s-uf-pechatyu/ (Бейджи с УФ-печатью) | 114 CalcBadge duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 64, черновик 2586910, read_file, снимок site/forms/114.json) |
| https://insain.ru/catalog/bejdzhi-s-lazernoj-gravirovkoj/ (Бейджи с лазерной гравировкой) | 114 CalcBadge duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 64, черновик 2586910, read_file, снимок site/forms/114.json) |
| https://insain.ru/catalog/kalkulyator-nastolnyh-perekidnyh-kalendarej/ (Калькулятор настольных перекидных календарей) | 128 CalcCalendarTable duplicate | calendar | API через `insaincalc.calcApi` (резерв JS: форма 66, черновик 2586933, read_file, снимок site/forms/128.json) |
| https://insain.ru/catalog/kalkulyator-shildov/ (Калькулятор шильдов) | 131 CalcShild duplicate | tablets | API через `insaincalc.calcApi` (резерв JS: форма 68, черновик 2586936, read_file, снимок site/forms/131.json) |
| https://insain.ru/catalog/kalkulyator-nagradnyh-plaketok/ (Калькулятор наградных плакеток) | 86 CalcPlaque duplicate | plaque | API через `insaincalc.calcApi` (резерв JS: форма 69, черновик 2586879, read_file, снимок site/forms/86.json) |
| https://insain.ru/catalog/stikerpaki-s-polimernoj-zalivkoj/ (Стикерпаки с полимерной заливкой) | 112 CalcPolyStickerPack duplicate | poly_sticker_pack | API через `insaincalc.calcApi` (резерв JS: форма 70, черновик 2586908, read_file, снимок site/forms/112.json) |
| — | 71 setStickers | — | не калькулятор |
| — | 72 setPockets | — | не калькулятор |
| https://insain.ru/catalog/kalkulyator-vympelov-bumazhnyh/ (Калькулятор вымпелов бумажных) | 94 CalcPennantPaper duplicate | pennant | API через `insaincalc.calcApi` (резерв JS: форма 73, черновик 2586887, read_file, снимок site/forms/94.json) |
| https://insain.ru/catalog/kalkulyator-akrilovyh-brelokov/ (Калькулятор акриловых брелоков) | 116 CalcАcrylicKeychains duplicate | keychain | API через `insaincalc.calcApi` (резерв JS: форма 74, черновик 2586912, read_file, снимок site/forms/116.json) |
| https://insain.ru/catalog/akrilovye-magnity/ (Акриловые магниты) | 118 CalcАcrylicMagnets duplicate | magnet_acrylic | API через `insaincalc.calcApi` (резерв JS: форма 75, черновик 2586914, read_file, снимок site/forms/118.json) |
| https://insain.ru/catalog/transparanty-bessmertnyj-polk/ (Транспаранты Бессмертный полк) | 130 CalcTabs9May duplicate | tablets | API через `insaincalc.calcApi` (резерв JS: форма 76, черновик 2586935, read_file, снимок site/forms/130.json) |
| — | 77 setLayers | — | не калькулятор |
| https://insain.ru/catalog/kalkulyator-akrilovyh-prizov/ (Калькулятор акриловых призов) | 91 CalcAcrilycPrizes duplicate | acrylic_prizes | API через `insaincalc.calcApi` (резерв JS: форма 78, черновик 2586884, read_file, снимок site/forms/91.json) |
| https://insain.ru/catalog/kalkulyator-pazlov/ (Калькулятор пазлов) | 79 CalcPuzzle | puzzle | API через `insaincalc.calcApi` (read_file, снимок site/forms/79.json) |
| https://insain.ru/catalog/canvas/ (Печать на холсте) | 103 CalcCanvas duplicate | canvas | API через `insaincalc.calcApi` (резерв JS: форма 80, черновик 2586898, read_file, снимок site/forms/103.json) |
| https://insain.ru/catalog/listovki-po-akczii/ (Листовки по акции) | 100 CalcPrintPromo duplicate | print_offset | API через `insaincalc.calcApi` (резерв JS: форма 82, черновик 2586895, read_file, снимок site/forms/100.json) |
| https://insain.ru/catalog/vizitki-po-akczii/ (Визитки по акции) | 109 CalcCardPromo duplicate | print_offset | API через `insaincalc.calcApi` (резерв JS: форма 83, черновик 2586905, read_file, снимок site/forms/109.json) |
| https://insain.ru/catalog/bejdzhi-laminirovannye/ (Бейджи ламинированные) | 126 CalcBadgeLamination duplicate | badge | API через `insaincalc.calcApi` (резерв JS: форма 84, черновик 2586931, read_file, снимок site/forms/126.json) |
| https://insain.ru/catalog/kalkulyator-tisneniya/ (Калькулятор тиснения) | 89 CalcEmbossing duplicate | embossing | API через `insaincalc.calcApi` (резерв JS: форма 85, черновик 2586883, read_file, снимок site/forms/89.json) |
| https://insain.ru/catalog/%d0%b0%d0%ba%d1%80%d0%b8%d0%bb%d0%be%d0%b2%d1%8b%d0%b5-%d0%bc%d0%b5%d0%b4%d0%b0%d0%bb%d0%b8/ (Акриловые медали) | 134 CalcAcrylicMedals | acrylic_medals | API через `insaincalc.calcApi` (конструктор по эталону 79, read_file) |

В названиях форм 74 и 75 буква «А» кириллическая (`U+0410`): `CalcАcrylicKeychains`, `CalcАcrylicMagnets`.

Форма 79 считает через `insaincalc.calcApi('puzzle', …)` (элемент 3108). В скрытом HTML-элементе 3101 остаются теги `/icalc/calc/icdc_ls.js` и `/icalc/calc/common.js`. На странице пазлов вызов `calcApi('puzzle'` есть. У форм старого JS в элементах есть `insaincalc.loadData(…/icalc/…)`. У 10, 71, 72, 77 подстроки `icalc` нет.

## Итог

Форм ezFC: 50. Опубликованных товаров с формой: 49 (форма 61 на трёх товарах, форма 64 на двух).

| Статус | Форм | Опубликованных страниц |
|---|---:|---:|
| API через `insaincalc.calcApi` | 46 | 49 |
| старый JS `insaincalc.calc…` | 1 | 0 |
| не калькулятор | 3 | 0 |

Непереведённых форм: **1** (вызова `calcApi` нет). 0 из них на опубликованных товарах. Ещё одна — `_ExternalTest` (id 10), страницы нет. Не калькуляторы без страницы: `setStickers` (71), `setPockets` (72), `setLayers` (77).

К форме через `calcApi` привязаны 32 slug: `acrylic_medals`, `acrylic_prizes`, `badge`, `button_pins`, `calendar`, `canvas`, `cards`, `embossing`, `flag`, `heat_press`, `keychain`, `laser`, `magnet_acrylic`, `magnet_laminated`, `metal_pins`, `milling`, `mug`, `notebook`, `pad_print`, `pennant`, `plaque`, `poly_sticker`, `poly_sticker_pack`, `presswall`, `print_offset`, `print_roll`, `print_sheet`, `puzzle`, `rollup`, `sticker`, `tablets`, `uv_print`.

Не привязаны ни к одной форме (8): `cut_plotter`, `cut_roller`, `lamination`, `print_wide`, `print_inkjet`, `uv_badge`, `design`, `shild`.

Вне таблицы, форм нет. Черновик товара 4893 «Шаблон товара» ссылается на `ezfc_form_id` 44, такой формы нет. Страница https://insain.ru/sample-page/ содержит шорткод `[ezfc id='13' /]`, формы 13 нет. У 9 опубликованных товаров meta `ezfc_form_id` пустое: магниты деревянные, шесть шоколадов с логотипом (5/12/15/20/50/100 г), баннеры, фотообои.
