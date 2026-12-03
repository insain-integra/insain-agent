#!/usr/bin/env python3
"""Структурный чекер карточек своей продукции SKU INS… на https://insain.ru.

Проверяет по манифесту (по умолчанию site/products/ins-pilot-manifest.json):
- HTTP 200;
- ровно один <h1>, непустые <title> и <meta name="description">;
- наличие таблицы характеристик <table>;
- отсутствие масок {region_*} и сырых шорткодов [vc_…]/[porto_…];
- ровно один JSON-LD узел Product (без дубля WC) с sku=INS…, brand=Инсайн,
  mainEntityOfPage → WebPage, Offer/AggregateOffer (RUB, PreOrder, seller → #organization).

Режим --check-draft проверяет локальные черновики HTML и поля манифеста до выкладки.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from html import unescape
from pathlib import Path
from typing import Any

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import site_http

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "site" / "products" / "ins-pilot-manifest.json"
USER_AGENT = site_http.DEFAULT_USER_AGENT

LDJSON_RE = re.compile(
    r"<script[^>]*type=[\"']application/ld\+json[\"'][^>]*>(.*?)</script>",
    re.IGNORECASE | re.DOTALL,
)
H1_RE = re.compile(r"<h1\b[^>]*>.*?</h1>", re.IGNORECASE | re.DOTALL)
H2_RE = re.compile(r"<h2\b[^>]*>.*?</h2>", re.IGNORECASE | re.DOTALL)
TITLE_RE = re.compile(r"<title\b[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
META_TAG_RE = re.compile(r"<meta\b[^>]*>", re.IGNORECASE | re.DOTALL)
ATTR_RE = re.compile(r'([a-zA-Z0-9_-]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', re.DOTALL)
TABLE_RE = re.compile(r"<table\b[^>]*>.*?</table>", re.IGNORECASE | re.DOTALL)
ROW_RE = re.compile(r"<tr\b[^>]*>.*?</tr>", re.IGNORECASE | re.DOTALL)
RAW_SHORTCODE_RE = re.compile(r"\[/?(?:vc|porto)_[a-z0-9_]+\b", re.IGNORECASE)
INS_SKU_RE = re.compile(r"^INS[A-Za-z0-9-]+$")
TBD_RE = re.compile(r"\bTBD\b", re.IGNORECASE)


def _stdout_utf8() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass


def _strip_tags(text: str) -> str:
    cleaned = re.sub(r"<[^>]+>", " ", text)
    cleaned = unescape(cleaned).replace("\xa0", " ")
    return re.sub(r"\s+", " ", cleaned).strip()


def _node_types(node: dict[str, Any]) -> list[str]:
    raw = node.get("@type", [])
    if isinstance(raw, str):
        return [raw]
    if isinstance(raw, list):
        return [str(item) for item in raw]
    return []


def _flatten_ld(data: object) -> list[dict[str, Any]]:
    if isinstance(data, list):
        pieces: list[dict[str, Any]] = []
        for item in data:
            pieces.extend(_flatten_ld(item))
        return pieces
    if isinstance(data, dict):
        if "@graph" in data:
            return _flatten_ld(data["@graph"])
        return [data]
    return []


def parse_ld(html: str) -> tuple[list[dict[str, Any]], str | None]:
    pieces: list[dict[str, Any]] = []
    found = False
    for raw in LDJSON_RE.findall(html):
        found = True
        text = raw.strip()
        if text.startswith("<!--"):
            text = text.removeprefix("<!--").removesuffix("-->").strip()
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            return [], f"JSON-LD не разбирается: {exc}"
        pieces.extend(_flatten_ld(data))
    if not found:
        return [], "нет JSON-LD"
    return pieces, None


def _extract_meta_description(html: str) -> str | None:
    for tag in META_TAG_RE.findall(html):
        attrs: dict[str, str] = {}
        for m in ATTR_RE.finditer(tag):
            key = m.group(1).casefold()
            val = m.group(2) if m.group(2) is not None else (m.group(3) or "")
            attrs[key] = unescape(val).strip()
        if attrs.get("name", "").casefold() == "description":
            return attrs.get("content", "")
    return None


def _parse_positive_number(raw: object) -> float | None:
    if isinstance(raw, bool) or raw is None:
        return None
    text = re.sub(r"\s+", "", str(raw)).replace(",", ".")
    if not re.fullmatch(r"\d+(?:\.\d+)?", text):
        return None
    val = float(text)
    return val if val > 0 else None


def _check_offer(
    offer: object,
    org_ids: set[str],
    *,
    expected_price_from: float | None = None,
    expected_price_to: float | None = None,
) -> list[str]:
    reasons: list[str] = []
    if not isinstance(offer, dict):
        return ["offers должен быть объектом"]
    types = _node_types(offer)
    if "AggregateOffer" in types:
        low = _parse_positive_number(offer.get("lowPrice"))
        if low is None:
            reasons.append("AggregateOffer без положительной lowPrice")
        high_raw = offer.get("highPrice")
        high = _parse_positive_number(high_raw)
        if high is None:
            reasons.append(f"AggregateOffer без положительной highPrice ({high_raw!r})")
        elif low is not None and high <= low:
            reasons.append(f"AggregateOffer.highPrice {high_raw!r} должна быть больше lowPrice {offer.get('lowPrice')!r}")
        if "offerCount" in offer and offer.get("offerCount") is not None:
            oc = offer.get("offerCount")
            if isinstance(oc, bool) or not isinstance(oc, int) or oc <= 0:
                reasons.append(f"некорректный offerCount {oc!r}")
        if expected_price_from is not None and expected_price_to is None:
            reasons.append("ожидался Offer (задан только price_from), но найден AggregateOffer")
        if expected_price_from is not None and low is not None and abs(low - expected_price_from) > 1e-6:
            reasons.append(f"AggregateOffer.lowPrice {low:g} вместо {expected_price_from:g}")
        if expected_price_to is not None and high is not None and abs(high - expected_price_to) > 1e-6:
            reasons.append(f"AggregateOffer.highPrice {high:g} вместо {expected_price_to:g}")
    elif "Offer" in types:
        price_val = _parse_positive_number(offer.get("price"))
        if price_val is None:
            spec = offer.get("priceSpecification")
            if isinstance(spec, list) and spec and isinstance(spec[0], dict):
                price_val = _parse_positive_number(spec[0].get("price"))
            elif isinstance(spec, dict):
                price_val = _parse_positive_number(spec.get("price"))
        if price_val is None:
            reasons.append("Offer без положительной price")
        if expected_price_to is not None:
            reasons.append(f"ожидался AggregateOffer (price_to={expected_price_to:g}), но найден Offer")
        elif expected_price_from is not None and price_val is not None and abs(price_val - expected_price_from) > 1e-6:
            reasons.append(f"Offer.price {price_val:g} вместо {expected_price_from:g}")
    else:
        reasons.append(f"неизвестный @type оффера {types!r}")

    currency = str(offer.get("priceCurrency", "")).strip()
    if currency != "RUB":
        reasons.append(f"priceCurrency {currency!r} вместо 'RUB'")

    availability = str(offer.get("availability", "")).strip()
    if availability != "https://schema.org/PreOrder":
        reasons.append(f"availability {availability!r} вместо 'https://schema.org/PreOrder'")

    seller = offer.get("seller")
    seller_id = seller.get("@id") if isinstance(seller, dict) else None
    if not isinstance(seller_id, str) or not seller_id.endswith("#organization"):
        reasons.append(f"seller без @id #organization: {seller!r}")
    elif org_ids and seller_id not in org_ids:
        reasons.append(f"seller @id {seller_id!r} не совпадает с Organization {sorted(org_ids)}")

    return reasons


def check_product_html(
    url: str,
    html: str,
    *,
    expected_sku: str | None = None,
    expected_price_from: float | None = None,
    expected_price_to: float | None = None,
) -> str | None:
    """Проверить HTML и JSON-LD опубликованной карточки товара INS…"""
    reasons: list[str] = []
    if not html or not html.strip():
        return "пустой HTML"

    if "{region_" in html:
        reasons.append("в HTML есть {region_")

    visible_html = re.sub(r"<script\b[^>]*>.*?</script>", " ", html, flags=re.IGNORECASE | re.DOTALL)
    visible_html = re.sub(r"<style\b[^>]*>.*?</style>", " ", visible_html, flags=re.IGNORECASE | re.DOTALL)
    raw_sc = RAW_SHORTCODE_RE.search(visible_html)
    if raw_sc:
        reasons.append(f"в HTML остался сырой шорткод {raw_sc.group(0)}")

    h1_matches = H1_RE.findall(visible_html)
    if len(h1_matches) != 1:
        reasons.append(f"ожидался ровно 1 <h1>, найдено {len(h1_matches)}")

    title_match = TITLE_RE.search(html)
    title_text = _strip_tags(title_match.group(1)) if title_match else ""
    if not title_text:
        reasons.append("пустой <title>")
    elif "{region_" in title_text:
        reasons.append("в <title> есть {region_")

    meta_desc = _extract_meta_description(html)
    if meta_desc is None or not meta_desc.strip():
        reasons.append("пустой или отсутствует <meta name=\"description\">")
    elif "{region_" in meta_desc:
        reasons.append("в meta description есть {region_")

    tables = TABLE_RE.findall(visible_html)
    has_spec_table = any(len(ROW_RE.findall(tbl)) >= 2 for tbl in tables)
    if not has_spec_table:
        reasons.append("нет таблицы характеристик <table> (минимум 2 строки)")

    pieces, ld_error = parse_ld(html)
    if ld_error:
        reasons.append(ld_error)
        return "; ".join(reasons)

    org_ids = {
        str(node["@id"])
        for node in pieces
        if "Organization" in _node_types(node)
        and "LocalBusiness" not in _node_types(node)
        and isinstance(node.get("@id"), str)
    }
    webpage_ids = {
        str(node["@id"])
        for node in pieces
        if "WebPage" in _node_types(node) and isinstance(node.get("@id"), str)
    }

    products = [node for node in pieces if "Product" in _node_types(node)]
    if len(products) == 0:
        reasons.append("нет Product в JSON-LD")
    elif len(products) > 1:
        reasons.append(f"найдено {len(products)} узлов Product в JSON-LD (ожидался 1)")
    else:
        prod = products[0]
        if not str(prod.get("name", "")).strip():
            reasons.append("Product без name")

        sku = str(prod.get("sku", "")).strip()
        if not INS_SKU_RE.match(sku):
            reasons.append(f"Product.sku {sku!r} не формата INS…")
        elif expected_sku and sku != expected_sku:
            reasons.append(f"Product.sku {sku!r} вместо {expected_sku!r}")

        brand = prod.get("brand")
        brand_name = brand.get("name") if isinstance(brand, dict) else brand
        if str(brand_name or "").strip() != "Инсайн":
            reasons.append(f"Product.brand {brand!r} вместо 'Инсайн'")

        meop = prod.get("mainEntityOfPage")
        meop_id = meop.get("@id") if isinstance(meop, dict) else meop
        if not isinstance(meop_id, str) or not meop_id.strip():
            reasons.append("Product без mainEntityOfPage")
        elif webpage_ids and meop_id not in webpage_ids:
            reasons.append(f"mainEntityOfPage {meop_id!r} не ссылается на WebPage")

        offers = prod.get("offers")
        offer_list = offers if isinstance(offers, list) else ([offers] if offers is not None else [])
        if not offer_list:
            reasons.append("Product без offers")
        else:
            reasons.extend(
                _check_offer(
                    offer_list[0],
                    org_ids,
                    expected_price_from=expected_price_from,
                    expected_price_to=expected_price_to,
                )
            )

    return "; ".join(reasons) if reasons else None


def _resolve_file(raw_path: str, base_dir: Path) -> Path:
    p = Path(raw_path)
    if p.is_absolute():
        return p
    candidate = (base_dir / p).resolve()
    if candidate.is_file():
        return candidate
    return (ROOT / p).resolve()


def check_draft_operation(op: dict[str, Any], *, base_dir: Path) -> str | None:
    """Проверить локальный черновик карточки и поля операции из манифеста."""
    reasons: list[str] = []
    post_id = op.get("post_id")
    if isinstance(post_id, bool) or not isinstance(post_id, int) or post_id <= 0:
        reasons.append(f"некорректный post_id: {post_id!r}")

    sku = str(op.get("sku", "")).strip()
    if not INS_SKU_RE.match(sku):
        reasons.append(f"sku {sku!r} не формата INS…")

    url = str(op.get("url", "")).strip()
    if not url.startswith("https://insain.ru/"):
        reasons.append(f"url {url!r} должен начинаться с https://insain.ru/")

    content = op.get("content")
    if content is None and (op.get("file") or op.get("content_file")):
        rel = str(op.get("file") or op.get("content_file"))
        path = _resolve_file(rel, base_dir)
        if not path.is_file():
            reasons.append(f"не найден файл контента {rel}")
            content = ""
        else:
            content = path.read_text(encoding="utf-8")

    content_str = str(content or "")
    if not content_str.strip():
        reasons.append("пустой content")
    else:
        if H1_RE.search(content_str):
            reasons.append("в content запрещён <h1>")
        if not H2_RE.search(content_str):
            reasons.append("в content нет <h2>")
        tables = TABLE_RE.findall(content_str)
        if not any(len(ROW_RE.findall(tbl)) >= 2 for tbl in tables):
            reasons.append("в content нет таблицы характеристик <table>")
        if "/payment/" not in content_str:
            reasons.append("в content нет ссылки /payment/")
        if "/shipment/" not in content_str:
            reasons.append("в content нет ссылки /shipment/")
        if "{region_" in content_str:
            reasons.append("в content есть {region_")
        if RAW_SHORTCODE_RE.search(content_str):
            reasons.append("в content есть шорткод [vc_…]/[porto_…]")
        if TBD_RE.search(content_str):
            reasons.append("в content остался placeholder TBD")

    for field in ("title", "metadesc", "focuskw"):
        val = str(op.get(field) or "").strip()
        if not val:
            reasons.append(f"пустое поле {field}")
        elif "{region_" in val:
            reasons.append(f"в {field} есть {{region_")
        elif TBD_RE.search(val):
            reasons.append(f"в {field} остался placeholder TBD")

    price_raw = op.get("price_from")
    price_from_val = _parse_positive_number(price_raw) if price_raw is not None else None
    if price_from_val is None:
        reasons.append(f"ожидается положительная цена price_from (сейчас: {price_raw!r})")

    price_to_raw = op.get("price_to")
    price_to_val: float | None = None
    if price_to_raw is not None:
        price_to_val = _parse_positive_number(price_to_raw)
        if price_to_val is None:
            reasons.append(f"ожидается положительная цена price_to (сейчас: {price_to_raw!r})")
        elif price_from_val is not None and price_to_val <= price_from_val:
            reasons.append(f"price_to ({price_to_raw!r}) должен быть больше price_from ({price_raw!r})")

    offer_count_raw = op.get("offer_count")
    if offer_count_raw is not None:
        if price_to_raw is None:
            reasons.append("offer_count используется только вместе с price_from и price_to")
        elif (
            isinstance(offer_count_raw, bool)
            or not (isinstance(offer_count_raw, int) or (isinstance(offer_count_raw, str) and offer_count_raw.isdigit()))
            or int(offer_count_raw) <= 0
        ):
            reasons.append(f"некорректный offer_count: {offer_count_raw!r}")

    calc_slug = str(op.get("calc_slug") or "").strip()
    if calc_slug and content_str.strip():
        expected_calc_api = f"/api/v1/calc/{calc_slug}"
        if expected_calc_api not in content_str:
            reasons.append(f"в content нет подсказки API {expected_calc_api}")
        if (
            f"/api/v1/param_schema/{calc_slug}" not in content_str
            and f"/api/v1/tool_schema/{calc_slug}" not in content_str
        ):
            reasons.append(f"в content нет ссылки на схему параметров API для {calc_slug}")

    if op.get("expect_getprice"):
        excerpt = op.get("excerpt")
        if excerpt is None and op.get("excerpt_file"):
            ex_path = _resolve_file(str(op["excerpt_file"]), base_dir)
            excerpt = ex_path.read_text(encoding="utf-8") if ex_path.is_file() else ""
        if '[porto_block name="getprice"]' not in str(excerpt or ""):
            reasons.append("потерян шорткод [porto_block name=\"getprice\"] в excerpt")

    return "; ".join(reasons) if reasons else None


def load_manifest_entries(manifest_path: Path) -> list[dict[str, Any]]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    ops = data.get("operations")
    if not isinstance(ops, list) or not ops:
        raise ValueError(f"в {manifest_path} отсутствует непустой список operations")
    entries: list[dict[str, Any]] = []
    for op in ops:
        if not isinstance(op, dict):
            continue
        url = str(op.get("url", "")).strip()
        if not url:
            raise ValueError(f"в операции post_id={op.get('post_id')} отсутствует url")
        entries.append(op)
    return entries


def main(argv: list[str] | None = None) -> int:
    _stdout_utf8()
    parser = argparse.ArgumentParser(description="Проверка карточек INS… на https://insain.ru")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
        help=f"JSON-манифест карточек (по умолчанию {DEFAULT_MANIFEST.relative_to(ROOT)})",
    )
    parser.add_argument(
        "--only",
        action="append",
        default=[],
        help="фильтр карточек по post_id, SKU или подстроке URL (повторяемый или через запятую)",
    )
    parser.add_argument(
        "--check-draft",
        action="store_true",
        help="проверить локальные HTML-черновики и поля манифеста без запросов к сайту",
    )
    args = parser.parse_args(argv)

    manifest_path = args.manifest if args.manifest.is_absolute() else (ROOT / args.manifest)
    try:
        entries = load_manifest_entries(manifest_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"manifest: {exc}")
        return 1

    filters = site_http.parse_only_filters(args.only)
    selected = [
        op
        for op in entries
        if site_http.matches_only(
            filters,
            str(op.get("post_id", "")),
            str(op.get("sku", "")),
            str(op.get("url", "")),
        )
    ]
    if not selected:
        print(f"only: ни одна карточка не совпала с {', '.join(filters)}")
        return 1

    if args.check_draft:
        base_dir = manifest_path.resolve().parent
        failed = False
        for op in selected:
            label = f"{op.get('post_id')} {op.get('sku', '')} {op.get('url', '')}".strip()
            reason = check_draft_operation(op, base_dir=base_dir)
            if reason:
                print(f"{label}: {reason}")
                failed = True
            else:
                print(f"ok draft {label}")
        return 1 if failed else 0

    targets = [
        site_http.FetchTarget(url=str(op["url"]), headers={"User-Agent": USER_AGENT})
        for op in selected
    ]
    results = site_http.fetch_many(targets, max_workers=4, raise_for_status=False)

    failed = False
    for op, result in zip(selected, results):
        url = str(op["url"])
        if result.error is not None or result.response is None:
            print(f"{url}: не скачалась: {result.error}")
            failed = True
            continue
        if result.response.status != 200:
            print(f"{url}: HTTP {result.response.status}")
            failed = True
            continue
        reason = check_product_html(
            url,
            result.response.text,
            expected_sku=str(op.get("sku", "")).strip() or None,
            expected_price_from=_parse_positive_number(op.get("price_from")),
            expected_price_to=_parse_positive_number(op.get("price_to")),
        )
        if reason:
            print(f"{url}: {reason}")
            failed = True
        else:
            print(f"ok {url}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
