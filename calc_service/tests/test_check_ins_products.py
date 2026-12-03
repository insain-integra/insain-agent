"""Тесты структурного чекера карточек INS… scripts/check_ins_products.py."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check_ins_products.py"

_spec = importlib.util.spec_from_file_location("check_ins_products", SCRIPT)
assert _spec is not None and _spec.loader is not None
checker = importlib.util.module_from_spec(_spec)
sys.modules["check_ins_products"] = checker
_spec.loader.exec_module(checker)


def _make_html(
    *,
    url: str = "https://insain.ru/catalog/kalkulyator-pazlov/",
    h1_count: int = 1,
    title: str = "Пазлы на заказ в Екатеринбурге от 276 ₽",
    metadesc: str = "Изготовление пазлов с фото и логотипом от 1 шт.",
    has_table: bool = True,
    sku: str = "INS7277",
    brand: object = None,
    price: str = "276",
    high_price: str | None = "448",
    offer_type: str = "Offer",
    currency: str = "RUB",
    availability: str = "https://schema.org/PreOrder",
    seller_id: str = "https://insain.ru/#organization",
    extra_product: bool = False,
    extra_html: str = "",
) -> str:
    h1_block = "".join('<h1 class="page-title">Калькулятор пазлов</h1>' for _ in range(h1_count))
    table_block = (
        "<table><tr><th>Параметр</th><th>Значение</th></tr>"
        "<tr><td>Цена</td><td>от 276 ₽</td></tr></table>"
        if has_table
        else "<p>Без таблицы</p>"
    )
    brand_obj = {"@type": "Brand", "name": "Инсайн"} if brand is None else brand
    if offer_type == "AggregateOffer":
        offer_obj: dict = {
            "@type": "AggregateOffer",
            "lowPrice": price,
            "priceCurrency": currency,
            "availability": availability,
            "seller": {"@id": seller_id} if seller_id else {"@type": "Organization", "name": "insain.ru"},
        }
        if high_price is not None:
            offer_obj["highPrice"] = high_price
    else:
        offer_obj = {
            "@type": "Offer",
            "price": price,
            "priceCurrency": currency,
            "availability": availability,
            "seller": {"@id": seller_id} if seller_id else {"@type": "Organization", "name": "insain.ru"},
        }

    graph: list[dict] = [
        {"@type": "WebPage", "@id": url, "url": url},
        {"@type": "Organization", "@id": "https://insain.ru/#organization", "name": "Инсайн"},
        {
            "@type": "Product",
            "@id": f"{url}#product",
            "name": "Калькулятор пазлов",
            "url": url,
            "mainEntityOfPage": {"@id": url},
            "sku": sku,
            "brand": brand_obj,
            "offers": offer_obj,
        },
    ]
    if extra_product:
        graph.append({"@type": "Product", "@id": f"{url}#dup", "name": "Dup", "sku": sku})

    meta_tag = f'<meta name="description" content="{metadesc}">' if metadesc is not None else ""
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    return (
        f"<html><head><title>{title}</title>{meta_tag}"
        f'<script type="application/ld+json">{ld}</script></head>'
        f"<body>{h1_block}{table_block}{extra_html}</body></html>"
    )


def test_check_product_html_accepts_offer_and_aggregate_offer():
    assert checker.check_product_html(
        "https://insain.ru/catalog/shokolad-5-gr-s-logotipom/",
        _make_html(
            url="https://insain.ru/catalog/shokolad-5-gr-s-logotipom/",
            sku="INS5832",
            price="35",
        ),
        expected_sku="INS5832",
        expected_price_from=35,
    ) is None

    assert checker.check_product_html(
        "https://insain.ru/catalog/znachki-metallicheskie-s-emalyami/",
        _make_html(
            url="https://insain.ru/catalog/znachki-metallicheskie-s-emalyami/",
            sku="INS8573",
            offer_type="AggregateOffer",
            price="80",
            high_price="355",
        ),
        expected_sku="INS8573",
        expected_price_from=80,
        expected_price_to=355,
    ) is None


def test_check_product_html_validates_aggregate_offer_bounds():
    url = "https://insain.ru/catalog/kalkulyator-pazlov/"

    assert "highPrice" in (
        checker.check_product_html(url, _make_html(offer_type="AggregateOffer", price="276", high_price=None)) or ""
    )
    assert "больше lowPrice" in (
        checker.check_product_html(url, _make_html(offer_type="AggregateOffer", price="448", high_price="276")) or ""
    )
    assert "больше lowPrice" in (
        checker.check_product_html(url, _make_html(offer_type="AggregateOffer", price="276", high_price="276")) or ""
    )
    assert "ожидался AggregateOffer" in (
        checker.check_product_html(
            url,
            _make_html(offer_type="Offer", price="276"),
            expected_price_from=276,
            expected_price_to=448,
        )
        or ""
    )
    assert "ожидался Offer" in (
        checker.check_product_html(
            url,
            _make_html(offer_type="AggregateOffer", price="276", high_price="448"),
            expected_price_from=276,
        )
        or ""
    )
    assert "lowPrice" in (
        checker.check_product_html(
            url,
            _make_html(offer_type="AggregateOffer", price="290", high_price="448"),
            expected_price_from=276,
            expected_price_to=448,
        )
        or ""
    )
    assert "highPrice" in (
        checker.check_product_html(
            url,
            _make_html(offer_type="AggregateOffer", price="276", high_price="490"),
            expected_price_from=276,
            expected_price_to=448,
        )
        or ""
    )


def test_check_product_html_rejects_broken_invariants():
    url = "https://insain.ru/catalog/kalkulyator-pazlov/"

    assert "1 <h1>" in (checker.check_product_html(url, _make_html(h1_count=0)) or "")
    assert "1 <h1>" in (checker.check_product_html(url, _make_html(h1_count=2)) or "")
    assert "пустой <title>" in (checker.check_product_html(url, _make_html(title="")) or "")
    assert "description" in (checker.check_product_html(url, _make_html(metadesc="")) or "")
    assert "таблицы" in (checker.check_product_html(url, _make_html(has_table=False)) or "")
    assert "{region_" in (checker.check_product_html(url, _make_html(title="Пазлы в {region_name}")) or "")
    assert "шорткод" in (checker.check_product_html(url, _make_html(extra_html='[porto_block name="getprice"]')) or "")
    assert "2 узлов Product" in (checker.check_product_html(url, _make_html(extra_product=True)) or "")
    assert "RUB" in (checker.check_product_html(url, _make_html(currency="USD")) or "")
    assert "PreOrder" in (checker.check_product_html(url, _make_html(availability="https://schema.org/InStock")) or "")
    assert "seller" in (checker.check_product_html(url, _make_html(seller_id="")) or "")
    assert "brand" in (checker.check_product_html(url, _make_html(brand={"@type": "Brand", "name": "Other"})) or "")
    assert "INS" in (checker.check_product_html(url, _make_html(sku="prg123")) or "")
    assert "вместо 'INS7277'" in (
        checker.check_product_html(url, _make_html(sku="INS9999"), expected_sku="INS7277") or ""
    )


def test_cli_only_filter_and_draft_check(tmp_path, monkeypatch, capsys):
    html_ok = tmp_path / "ok.html"
    html_ok.write_text(
        '<p>Описание от 276 ₽.</p><h2>Характеристики</h2>'
        '<table><tr><th>П</th><th>З</th></tr><tr><td>Цена</td><td>от 276 ₽</td></tr></table>'
        '<h2>Заказ</h2><p><a href="/payment/">Оплата</a> и <a href="/shipment/">Доставка</a>. '
        'API: POST https://insain.ru/api/v1/calc/puzzle, '
        'GET https://insain.ru/api/v1/param_schema/puzzle.</p>',
        encoding="utf-8",
    )
    html_tbd = tmp_path / "tbd.html"
    html_tbd.write_text(
        '<p>Описание от TBD ₽.</p><h2>Характеристики</h2>'
        '<table><tr><th>П</th><th>З</th></tr><tr><td>Цена</td><td>TBD</td></tr></table>'
        '<h2>Заказ</h2><p><a href="/payment/">Оплата</a> и <a href="/shipment/">Доставка</a>.</p>',
        encoding="utf-8",
    )
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "tag": "pilot",
                "operations": [
                    {
                        "op": "push",
                        "post_id": 2586792,
                        "sku": "INS7277",
                        "url": "https://insain.ru/catalog/kalkulyator-pazlov/",
                        "calc_slug": "puzzle",
                        "file": "ok.html",
                        "title": "Пазлы от 276 ₽",
                        "metadesc": "Пазлы на заказ от 276 ₽",
                        "focuskw": "пазлы",
                        "price_from": "276",
                        "price_to": "448",
                    },
                    {
                        "op": "push",
                        "post_id": 4887,
                        "sku": "INS5724",
                        "url": "https://insain.ru/catalog/magnity-pvh/",
                        "file": "tbd.html",
                        "excerpt": '[porto_block name="getprice"]',
                        "expect_getprice": True,
                        "title": "Магниты ПВХ",
                        "metadesc": "Магниты ПВХ",
                        "focuskw": "магниты ПВХ",
                        "price_from": "TBD",
                    },
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    # --check-draft --only INS7277 -> 0
    rc_ok = checker.main(["--manifest", str(manifest), "--check-draft", "--only", "INS7277"])
    assert rc_ok == 0
    assert "ok draft 2586792 INS7277" in capsys.readouterr().out

    # --check-draft без фильтра -> 1 (из-за TBD на 4887)
    rc_tbd = checker.main(["--manifest", str(manifest), "--check-draft"])
    assert rc_tbd == 1
    out_tbd = capsys.readouterr().out
    assert "TBD" in out_tbd

    # Live mode через monkeypatch fetch_many + --only
    def _fake_fetch_many(targets, **kwargs):
        return [
            checker.site_http.FetchResult(
                url=targets[0].url,
                response=checker.site_http.HttpResponse(
                    status=200,
                    headers={},
                    text=_make_html(
                        url=targets[0].url,
                        sku="INS7277",
                        offer_type="AggregateOffer",
                        price="276",
                        high_price="448",
                    ),
                ),
            )
        ]

    monkeypatch.setattr(checker.site_http, "fetch_many", _fake_fetch_many)
    rc_live = checker.main(["--manifest", str(manifest), "--only", "kalkulyator-pazlov"])
    assert rc_live == 0
    assert "ok https://insain.ru/catalog/kalkulyator-pazlov/" in capsys.readouterr().out


def test_draft_operation_checks_price_to_and_calc_api(tmp_path):
    html = tmp_path / "calc.html"
    html.write_text(
        "<p>Описание</p><h2>Характеристики</h2>"
        "<table><tr><th>П</th><th>З</th></tr><tr><td>Цена</td><td>от 80 ₽</td></tr></table>"
        '<h2>Заказ</h2><p><a href="/payment/">Оплата</a> <a href="/shipment/">Доставка</a></p>',
        encoding="utf-8",
    )
    err = checker.check_draft_operation(
        {
            "op": "push",
            "post_id": 3141,
            "sku": "INS8573",
            "url": "https://insain.ru/catalog/znachki-metallicheskie-s-emalyami/",
            "calc_slug": "metal_pins",
            "file": "calc.html",
            "title": "Значки",
            "metadesc": "Описание",
            "focuskw": "значки",
            "price_from": "200",
            "price_to": "100",
        },
        base_dir=tmp_path,
    )
    assert err is not None
    assert "price_to" in err
    assert "/api/v1/calc/metal_pins" in err
    assert "metal_pins" in err
