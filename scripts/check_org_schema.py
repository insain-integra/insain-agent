#!/usr/bin/env python3
"""Сверка JSON-LD и HTML https://insain.ru с docs/site/facts.md.

Печатает по строке `ok <url>` или причину. Код 0 — только если все 6 страниц ok.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import site_http

ROOT = Path(__file__).resolve().parents[1]
FACTS_PATH = ROOT / "docs" / "site" / "facts.md"
HOME = "https://insain.ru/"
USER_AGENT = site_http.DEFAULT_USER_AGENT
LDJSON_RE = re.compile(
    r"<script[^>]*type=[\"']application/ld\+json[\"'][^>]*>(.*?)</script>",
    re.IGNORECASE | re.DOTALL,
)
HTML_FORBIDDEN = (
    "instagram.com/insain_ru",
    "wa.me/79226105767",
    "whatsapp://",
)
INN_RE = re.compile(r"^\|\s*ИНН\s*\|\s*(\d+)\s*\|")
LEGAL_ADDRESS_RE = re.compile(r"^\|\s*Юридический адрес\s*\|\s*(.*?)\s*\|")


def _stdout_utf8() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def norm_addr(value: str) -> str:
    text = value.lower().replace("ё", "е")
    text = text.replace("—", "-").replace("–", "-").replace("−", "-")
    text = re.sub(r"\([^)]*\)", " ", text)
    text = text.replace("«", "").replace("»", "").replace('"', "")
    text = re.sub(r"\s+", " ", text)
    return text.strip(" ,")


def phone_keys(value: object) -> set[str]:
    if value is None:
        return set()
    items = value if isinstance(value, list) else [value]
    keys: set[str] = set()
    for item in items:
        for part in re.split(r"\s*,\s*", str(item)):
            digits = re.sub(r"\D", "", part)
            if len(digits) == 11 and digits.startswith("8"):
                digits = "7" + digits[1:]
            elif len(digits) == 10:
                digits = "7" + digits
            if digits:
                keys.add(digits)
    return keys


def node_types(node: dict) -> list[str]:
    raw = node.get("@type", [])
    if isinstance(raw, str):
        return [raw]
    if isinstance(raw, list):
        return [str(item) for item in raw]
    return []


def flatten_ld(data: object) -> list[dict]:
    if isinstance(data, list):
        pieces: list[dict] = []
        for item in data:
            pieces.extend(flatten_ld(item))
        return pieces
    if isinstance(data, dict):
        if "@graph" in data:
            return flatten_ld(data["@graph"])
        return [data]
    return []


def parse_ld(html: str) -> tuple[list[dict], str | None]:
    pieces: list[dict] = []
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
        pieces.extend(flatten_ld(data))
    if not found:
        return [], "нет JSON-LD"
    return pieces, None


def parse_facts(text: str) -> list[dict]:
    """Таблица «Города» и ИНН/индекс из разделов реквизитов."""
    cities: list[dict] = []
    in_cities = False
    for line in text.splitlines():
        if line.startswith("## Города"):
            in_cities = True
            continue
        if in_cities and line.startswith("## "):
            in_cities = False
        if not in_cities or not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 6 or cells[0] in {"Город", ""} or cells[0].startswith("-"):
            continue
        address = cells[2]
        cities.append(
            {
                "name": cells[0],
                "url": cells[1].rstrip("/") + "/",
                "address": address,
                "no_street": address.lower().startswith("улицы нет"),
                "phones": phone_keys(cells[3]),
                "email": cells[4].strip().lower(),
                "tax_id": "",
                "postal": "",
            }
        )

    legal_by_city: dict[str, dict[str, str]] = {}
    heading = ""
    city_name = ""
    for line in text.splitlines():
        if line.startswith("### "):
            heading = line[4:].strip()
            city_name = heading.split("—")[-1].strip() if "—" in heading else ""
            if city_name and city_name not in legal_by_city:
                legal_by_city[city_name] = {"inn": "", "postal": "", "heading": heading}
            continue
        if not city_name:
            continue
        inn_match = INN_RE.match(line)
        if inn_match and not legal_by_city[city_name]["inn"]:
            legal_by_city[city_name]["inn"] = inn_match.group(1)
        address_match = LEGAL_ADDRESS_RE.match(line)
        if address_match and not legal_by_city[city_name]["postal"]:
            postal_match = re.search(r"\b(\d{6})\b", address_match.group(1))
            if postal_match:
                legal_by_city[city_name]["postal"] = postal_match.group(1)

    print_inn = ""
    other_inn = ""
    for data in legal_by_city.values():
        if "ПРИНТ" in data["heading"] and data["inn"]:
            print_inn = data["inn"]
        elif "ИНСАЙН" in data["heading"] and "ПРИНТ" not in data["heading"] and data["inn"]:
            other_inn = data["inn"]
    if not print_inn or not other_inn:
        raise ValueError("в docs/site/facts.md не найдены оба ИНН")
    if len(cities) != 5:
        raise ValueError(f"в docs/site/facts.md городов {len(cities)}, ожидалось 5")

    for city in cities:
        legal = legal_by_city.get(city["name"], {})
        city["postal"] = legal.get("postal", "")
        city["tax_id"] = print_inn if city["name"] == "Екатеринбург" else other_inn
    return cities


def fetch(url: str) -> str:
    return site_http.fetch(url, headers={"User-Agent": USER_AGENT}, raise_for_status=True).text


def _organization(pieces: list[dict]) -> dict | None:
    for node in pieces:
        types = node_types(node)
        if "Organization" in types and "LocalBusiness" not in types:
            return node
    return None


def _local_business(pieces: list[dict], city_name: str) -> dict | None:
    fallback = None
    for node in pieces:
        if "LocalBusiness" not in node_types(node):
            continue
        fallback = node
        address = node.get("address")
        if isinstance(address, dict) and str(address.get("addressLocality", "")).strip() == city_name:
            return node
    return fallback


def check_page(url: str, html: str, cities: list[dict]) -> str | None:
    reasons: list[str] = []
    folded = html.lower()
    if "{region_" in html:
        reasons.append("в HTML есть {region_")
    for needle in HTML_FORBIDDEN:
        if needle.lower() in folded:
            reasons.append(f"в HTML есть {needle}")

    pieces, error = parse_ld(html)
    if error:
        reasons.append(error)
        return "; ".join(reasons)

    org = _organization(pieces)
    if org is None:
        reasons.append("нет Organization")
    else:
        name = str(org.get("name", "")).strip().strip("«»\"'")
        if name != "Инсайн":
            reasons.append(f"имя Organization {name!r}")
        same_as = org.get("sameAs")
        same_items = same_as if isinstance(same_as, list) else [same_as]
        same_text = " ".join(str(item) for item in same_items if item).lower()
        if "vk.com/insain_ru" not in same_text:
            reasons.append("sameAs без vk.com/insain_ru")
        if "t.me/insainbot" not in same_text:
            reasons.append("sameAs без t.me/insainbot")
        if "instagram" in same_text or "wa.me" in same_text:
            reasons.append("sameAs содержит instagram или wa.me")

    key = url.rstrip("/") + "/"
    city = next((item for item in cities if item["url"] == key), None)
    if city is None:
        if any("LocalBusiness" in node_types(node) for node in pieces):
            reasons.append("на главной есть LocalBusiness")
    else:
        local = _local_business(pieces, city["name"])
        if local is None:
            reasons.append("нет LocalBusiness")
        else:
            if str(local.get("taxID", "")) != city["tax_id"]:
                reasons.append(f"taxID {local.get('taxID')!r} вместо {city['tax_id']}")
            address = local.get("address")
            if not isinstance(address, dict):
                reasons.append("нет адреса")
            else:
                locality = str(address.get("addressLocality", "")).strip()
                if locality != city["name"]:
                    reasons.append(f"город {locality!r} вместо {city['name']}")
                street = address.get("streetAddress")
                street_text = street.strip() if isinstance(street, str) else ""
                if city["no_street"]:
                    if street_text and norm_addr(street_text) != norm_addr(city["address"]):
                        reasons.append(f"улица {street_text!r}, в facts улицы нет")
                elif norm_addr(street_text) != norm_addr(city["address"]):
                    reasons.append(f"адрес {street_text!r} не совпал с facts")
                if city["postal"] and not city["no_street"]:
                    postal = re.sub(r"\D", "", str(address.get("postalCode", "")))
                    if postal != city["postal"]:
                        reasons.append(f"индекс {postal or 'пусто'} вместо {city['postal']}")
            got_phones = phone_keys(local.get("telephone"))
            if got_phones != city["phones"]:
                reasons.append(f"телефон {sorted(got_phones)} вместо {sorted(city['phones'])}")
            email = local.get("email", "")
            if isinstance(email, list):
                email = email[0] if len(email) == 1 else ",".join(str(item) for item in email)
            if str(email).strip().lower() != city["email"]:
                reasons.append(f"почта {email!r} вместо {city['email']}")

    return "; ".join(reasons) if reasons else None


def main(argv: list[str] | None = None) -> int:
    _stdout_utf8()
    parser = argparse.ArgumentParser(description="Сверка JSON-LD и HTML insain.ru с docs/site/facts.md")
    parser.add_argument(
        "--only",
        action="append",
        default=[],
        help="фильтр страниц (подстрока URL/города/home, повторяемый или через запятую)",
    )
    args = parser.parse_args(argv)

    try:
        cities = parse_facts(FACTS_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"facts: {exc}")
        return 1

    pages = [("home", HOME), *[(city["name"], city["url"]) for city in cities]]
    filters = site_http.parse_only_filters(args.only)
    selected = [
        (label, url)
        for label, url in pages
        if site_http.matches_only(filters, label, url)
    ]
    if not selected:
        print(f"only: ни одна страница не совпала с {', '.join(filters)}")
        return 1

    targets = [
        site_http.FetchTarget(url=url, headers={"User-Agent": USER_AGENT})
        for _label, url in selected
    ]
    results = site_http.fetch_many(targets, max_workers=4, raise_for_status=True)

    failed = False
    for (_label, url), result in zip(selected, results):
        if result.error is not None or result.response is None:
            print(f"{url}: не скачалась: {result.error}")
            failed = True
            continue
        reason = check_page(url, result.response.text, cities)
        if reason:
            print(f"{url}: {reason}")
            failed = True
        else:
            print(f"ok {url}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
