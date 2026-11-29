#!/usr/bin/env python3
"""Сверка видимой таблицы https://insain.ru/rekvizity/ с юрлицом города.

Без cookie и с городом Екатеринбург — ООО «ИНСАЙН-ПРИНТ» (ИНН 6671350438),
юрадрес с помещ. 8. Снежинск, Челябинск, Пермь, Тюмень — ООО «ИНСАЙН»
(ИНН 7423023065) без «ИНСАЙН-ПРИНТ».

Cookie: wt_geolocation_data. JSON как в skill site-page-seo:
{"city","region","district","country":"RU"}. Без cookie WT отдаёт регион
by_default — Екатеринбург.

Печатает по строке `ok <город>` или причину. Код 0 — только если все 6 запросов ok.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html import unescape

URL = "https://insain.ru/rekvizity/"
COOKIE_NAME = "wt_geolocation_data"
PRINT_INN = "6671350438"
OTHER_INN = "7423023065"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

# «ОФИС 103» содержит подстроку «офис 1», но это не «офис 1».
OFFICE1_RE = re.compile(r"(?:офис|оф\.)\s*1(?!\d)", re.IGNORECASE)
POMESH8_RE = re.compile(r"помещ\w*\.?\s*8(?!\d)", re.IGNORECASE)
PRINT_NAME_RE = re.compile(r"инсайн\s*-\s*принт")
TABLE_RE = re.compile(r"<table\b[^>]*>.*?</table>", re.IGNORECASE | re.DOTALL)
ROW_RE = re.compile(r"<tr\b[^>]*>.*?</tr>", re.IGNORECASE | re.DOTALL)
CELL_RE = re.compile(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", re.IGNORECASE | re.DOTALL)
PAGE_CONTENT_RE = re.compile(
    r'<div class="page-content">(.*?)</article>',
    re.IGNORECASE | re.DOTALL,
)
ARTICLE_RE = re.compile(r"<article\b[^>]*>(.*?)</article>", re.IGNORECASE | re.DOTALL)

# (подпись в выводе, город для cookie или None, какое юрлицо ждать)
CHECKS = (
    ("без cookie", None, "print"),
    ("Екатеринбург", "Екатеринбург", "print"),
    ("Снежинск", "Снежинск", "other"),
    ("Челябинск", "Челябинск", "other"),
    ("Пермь", "Пермь", "other"),
    ("Тюмень", "Тюмень", "other"),
)


def _stdout_utf8() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def geo_cookie(city: str) -> str:
    """Короткий JSON города, urlencoded. Имя cookie — после обновления WT."""
    payload = json.dumps(
        {"city": city, "region": "", "district": "", "country": "RU"},
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return f"{COOKIE_NAME}={urllib.parse.quote(payload)}"


def _plain(fragment: str) -> str:
    text = re.sub(r"<[^>]+>", " ", fragment)
    text = unescape(text).replace("\xa0", " ")
    return re.sub(r"\s+", " ", text).strip()


def _fold(text: str) -> str:
    folded = text.lower().replace("ё", "е")
    for ch in "«»\"'„“”":
        folded = folded.replace(ch, "")
    folded = folded.replace("—", "-").replace("–", "-").replace("−", "-")
    return re.sub(r"\s+", " ", folded)


def _content_html(html: str) -> str:
    visible = re.sub(r"<script\b[^>]*>.*?</script>", " ", html, flags=re.IGNORECASE | re.DOTALL)
    visible = re.sub(r"<style\b[^>]*>.*?</style>", " ", visible, flags=re.IGNORECASE | re.DOTALL)
    visible = re.sub(r"<!--.*?-->", " ", visible, flags=re.DOTALL)
    match = PAGE_CONTENT_RE.search(visible)
    if match:
        return match.group(1)
    match = ARTICLE_RE.search(visible)
    return match.group(1) if match else visible


def _tables(html: str) -> list[str]:
    return TABLE_RE.findall(_content_html(html))


def _rows(table_html: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for row in ROW_RE.findall(table_html):
        cells = [_plain(cell) for cell in CELL_RE.findall(row)]
        if len(cells) >= 2:
            found.append((cells[0], cells[1]))
    return found


def _label(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().replace("ё", "е")).strip(" :")


def _legal_addresses(tables: list[str]) -> list[str]:
    addresses: list[str] = []
    for table in tables:
        for label, value in _rows(table):
            if _label(label) == "юридический адрес":
                addresses.append(value)
    return addresses


def _has_inn(text: str, inn: str) -> bool:
    return re.search(rf"(?<!\d){inn}(?!\d)", text) is not None


def check_html(html: str, kind: str) -> str | None:
    """Проверить видимую таблицу реквизитов.

    kind: `print` — ООО «ИНСАЙН-ПРИНТ», `other` — ООО «ИНСАЙН».
    Возвращает причину или None, если страница подходит.
    """
    if kind not in {"print", "other"}:
        return f"неизвестный вид проверки {kind!r}"

    tables = _tables(html)
    if not tables:
        return "нет таблицы реквизитов"

    text = _plain(" ".join(tables))
    folded = _fold(text)
    has_print_name = PRINT_NAME_RE.search(folded) is not None
    without_print = PRINT_NAME_RE.sub(" ", folded)
    has_other_name = "инсайн" in without_print
    reasons: list[str] = []

    if kind == "print":
        if not _has_inn(text, PRINT_INN):
            reasons.append(f"нет {PRINT_INN}")
        if _has_inn(text, OTHER_INN):
            reasons.append(f"в таблице есть {OTHER_INN}")
        if not has_print_name:
            reasons.append("нет «ИНСАЙН-ПРИНТ»")
        addresses = _legal_addresses(tables)
        if not addresses:
            reasons.append("нет юридического адреса")
        elif not any(POMESH8_RE.search(item) for item in addresses):
            reasons.append("в юрадресе нет помещ. 8")
    else:
        if not _has_inn(text, OTHER_INN):
            reasons.append(f"нет {OTHER_INN}")
        if _has_inn(text, PRINT_INN):
            reasons.append(f"в таблице есть {PRINT_INN}")
        if has_print_name:
            reasons.append("в таблице есть «ИНСАЙН-ПРИНТ»")
        elif not has_other_name:
            reasons.append("нет «ИНСАЙН»")

    if OFFICE1_RE.search(folded):
        reasons.append("в таблице есть «офис 1»")
    return "; ".join(reasons) if reasons else None


def fetch(cookie: str | None) -> str:
    headers = {"User-Agent": USER_AGENT}
    if cookie:
        headers["Cookie"] = cookie
    request = urllib.request.Request(URL, headers=headers)
    last: Exception | None = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                raw = response.read()
                charset = response.headers.get_content_charset() or "utf-8"
                return raw.decode(charset, errors="replace")
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = exc
    assert last is not None
    raise last


def main() -> int:
    _stdout_utf8()
    failed = False
    for label, city, kind in CHECKS:
        cookie = geo_cookie(city) if city else None
        try:
            html = fetch(cookie)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            print(f"{label}: не скачалась: {exc}")
            failed = True
            continue
        reason = check_html(html, kind)
        if reason:
            print(f"{label}: {reason}")
            failed = True
        else:
            print(f"ok {label}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
