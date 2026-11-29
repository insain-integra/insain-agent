"""scripts/check_rekvizity.py: ИНН и юрлица из facts.md, провал на чужом HTML."""

from __future__ import annotations

import importlib.util
import json
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check_rekvizity.py"
FACTS = ROOT / "docs" / "site" / "facts.md"

_spec = importlib.util.spec_from_file_location("check_rekvizity", SCRIPT)
assert _spec is not None and _spec.loader is not None
check_rekvizity = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_rekvizity)

PRINT_ADDRESS = "620144, РОССИЯ, Г ЕКАТЕРИНБУРГ, УЛ ХОХРЯКОВА, СТР 104, ПОМЕЩ 8"
OTHER_ADDRESS = (
    "Российская Федерация, 456776, ЧЕЛЯБИНСКАЯ ОБЛ, Г СНЕЖИНСК, "
    "УЛ ТРАНСПОРТНАЯ, Д. 22, ОФИС 103"
)


def _page(rows: list[tuple[str, str]], *, outside: str = "") -> str:
    body = "".join(f"<tr><td>{label}</td><td>{value}</td></tr>" for label, value in rows)
    return (
        "<html><body>"
        f"{outside}"
        '<article class="post-5518 page">'
        '<div class="page-content">'
        f"<table><tbody>{body}</tbody></table>"
        "</div></article></body></html>"
    )


def _print_rows(inn: str = "6671350438", name: str = "ООО «ИНСАЙН-ПРИНТ»") -> list[tuple[str, str]]:
    return [
        ("Наименование организации", name),
        ("Юридический адрес", PRINT_ADDRESS),
        ("ИНН", inn),
    ]


def _other_rows(name: str = "ОБЩЕСТВО С ОГРАНИЧЕННОЙ ОТВЕТСТВЕННОСТЬЮ &#171;ИНСАЙН&#187;") -> list[tuple[str, str]]:
    return [
        ("Наименование организации", name),
        ("Юридический адрес", OTHER_ADDRESS),
        ("ИНН", "7423023065"),
        ("ИНН банка", "7710140679"),
        ("Юридический адрес банка", "Москва, 123060, 1-й Волоколамский проезд, д. 10, стр. 1"),
    ]


def test_script_expects_inns_and_names_from_facts():
    """Оба ИНН и оба юрлица из facts.md записаны в проверках скрипта."""
    facts = FACTS.read_text(encoding="utf-8")
    script = SCRIPT.read_text(encoding="utf-8")
    for needle in ("6671350438", "7423023065", "ИНСАЙН-ПРИНТ", "ИНСАЙН"):
        assert needle in facts, needle
        assert needle in script, needle
    assert "wt_geolocation_data" in script
    assert "wt_geo_data" not in script


def test_print_html_without_inn_fails():
    reason = check_rekvizity.check_html(_page(_print_rows(inn="")), "print")
    assert reason is not None
    assert "6671350438" in reason


def test_snezhinsk_html_with_print_name_fails():
    reason = check_rekvizity.check_html(
        _page(_other_rows(name="ООО «ИНСАЙН-ПРИНТ»")),
        "other",
    )
    assert reason is not None
    assert "ИНСАЙН-ПРИНТ" in reason


def test_print_and_other_html_pass():
    assert check_rekvizity.check_html(_page(_print_rows()), "print") is None
    assert check_rekvizity.check_html(
        _page(_print_rows(name='ООО "ИНСАЙН-ПРИНТ"')),
        "print",
    ) is None
    footer = '<footer>© 2008-2026 ООО "ИНСАЙН", офис 1</footer>'
    assert check_rekvizity.check_html(_page(_print_rows(), outside=footer), "print") is None
    assert check_rekvizity.check_html(_page(_other_rows()), "other") is None


def test_print_rejects_other_inn_office_and_address_without_premises():
    with_other = _print_rows() + [("Примечание", "7423023065")]
    assert "7423023065" in (check_rekvizity.check_html(_page(with_other), "print") or "")

    office = _print_rows()
    office[1] = ("Юридический адрес", PRINT_ADDRESS + ", офис 1")
    assert "офис 1" in (check_rekvizity.check_html(_page(office), "print") or "")

    short = "оф. 1"
    office[1] = ("Юридический адрес", PRINT_ADDRESS + f", {short}")
    assert "офис 1" in (check_rekvizity.check_html(_page(office), "print") or "")

    no_premises = _print_rows()
    no_premises[1] = ("Юридический адрес", "620144, Г ЕКАТЕРИНБУРГ, УЛ ХОХРЯКОВА, СТР 104")
    reason = check_rekvizity.check_html(_page(no_premises), "print")
    assert reason is not None
    assert "помещ" in reason


def test_other_rejects_print_inn():
    rows = _other_rows()
    rows[2] = ("ИНН", "6671350438")
    reason = check_rekvizity.check_html(_page(rows), "other")
    assert reason is not None
    assert "6671350438" in reason
    assert "7423023065" in reason


def test_geo_cookie_is_skill_json_under_new_name():
    raw = check_rekvizity.geo_cookie("Пермь")
    assert raw.startswith("wt_geolocation_data=")
    payload = json.loads(urllib.parse.unquote(raw.split("=", 1)[1]))
    assert payload == {"city": "Пермь", "region": "", "district": "", "country": "RU"}
    labels = [item[0] for item in check_rekvizity.CHECKS]
    assert labels == [
        "без cookie",
        "Екатеринбург",
        "Снежинск",
        "Челябинск",
        "Пермь",
        "Тюмень",
    ]
