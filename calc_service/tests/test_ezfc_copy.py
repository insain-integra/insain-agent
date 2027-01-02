"""scripts/ezfc_copy.py: id копии в JS и GET-пакет без касания боевой формы."""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("ezfc_copy", ROOT / "scripts" / "ezfc_copy.py")
ezfc_copy = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ezfc_copy)

MAP_91_191 = "numN\t3463\t19101\nrdoModeProduction\t3484\t19102\ncjsCalc\t3471\t19103\n"


def test_acrylic_prizes_js_gets_copy_ids():
    js = (ROOT / "wp-plugin" / "forms" / "acrylic_prizes.js").read_text(encoding="utf-8")
    out = ezfc_copy.build_copy_js(js, ezfc_copy.parse_id_map(MAP_91_191))
    assert "get_value_from(19102, true)" in out
    assert "get_value_from(3484" not in out
    assert "insaincalc.calcApi('acrylic_prizes'" in out


def test_unknown_live_id_stops():
    id_map = ezfc_copy.parse_id_map(MAP_91_191)
    with pytest.raises(ValueError, match="3999"):
        ezfc_copy.build_copy_js("ezfc_functions.get_value_from(3999, true)[0]", id_map)


@pytest.mark.parametrize(
    "table, msg",
    [
        ("numN\t3463\tNULL\n", "нет id копии"),
        ("numN\t3463\t3463\n", "совпадает с боевым"),
        ("", "пуста"),
    ],
)
def test_bad_id_map_stops(table, msg):
    with pytest.raises(ValueError, match=msg):
        ezfc_copy.parse_id_map(table)


def test_package_has_only_whitelisted_keys(tmp_path):
    js_path = ROOT / "wp-plugin" / "forms" / "acrylic_prizes.js"
    map_path = tmp_path / "map.tsv"
    map_path.write_text(MAP_91_191, encoding="utf-8")
    out = tmp_path / "pkg.json"
    code = ezfc_copy.main(
        [str(js_path), "--live", "91", "--copy", "191", "--map", str(map_path),
         "--get", "numN", "--get", "rdoModeProduction:value", "--out", str(out)]
    )
    assert code == 0
    pkg = json.loads(out.read_text(encoding="utf-8"))
    assert (pkg["live"], pkg["copy"]) == (91, 191)
    assert set(pkg["elements"]) == {"19103", "19101", "19102"}
    assert pkg["elements"]["19102"] == {"GET": "rdoModeProduction", "GET_check_option_value": "value"}
    keys = {k for fields in pkg["elements"].values() for k in fields}
    php = (ROOT / "scripts" / "ezfc_copy_apply.php").read_text(encoding="utf-8")
    for key in keys:
        assert f"'{key}'" in php.split("$allowed = array(")[1].split(");")[0]


def test_same_form_or_bad_check_stops():
    id_map = ezfc_copy.parse_id_map(MAP_91_191)
    with pytest.raises(ValueError, match="одна и та же"):
        ezfc_copy.build_package("", 91, 91, id_map, "cjsCalc", [])
    with pytest.raises(ValueError, match="GET_check"):
        ezfc_copy.build_package("", 91, 191, id_map, "cjsCalc", ["numN:idx"])


def _form_block(js: str, form_id: int) -> str:
    match = re.search(rf"/\*\s*form\s+{form_id}\s*\*/(.*?)/\*\s*/form\s*\*/", js, re.DOTALL)
    assert match, form_id
    return match.group(1)


def _id_map_for(ids: set[int], copy_base: int) -> dict:
    lines = [f"cjsCalc\t3986\t{copy_base}"]
    for offset, live in enumerate(sorted(ids), start=1):
        lines.append(f"el{offset}\t{live}\t{copy_base + offset}")
    return ezfc_copy.parse_id_map("\n".join(lines) + "\n")


def test_sticker_copy_rewrites_only_live_form_block():
    """Форма 108 и форма 97 в одном файле: копия переписывает id только своей ветки."""
    js = (ROOT / "wp-plugin" / "forms" / "sticker.js").read_text(encoding="utf-8")
    ids_108 = {int(n) for n in re.findall(r"get_value_from\(\s*(\d+)", _form_block(js, 108))}
    ids_97 = {int(n) for n in re.findall(r"get_value_from\(\s*(\d+)", _form_block(js, 97))}
    assert {3983, 3984, 4000} <= ids_108
    assert 3643 in ids_97
    assert ids_108.isdisjoint(ids_97)

    out_108 = ezfc_copy.build_copy_js(js, _id_map_for(ids_108, 29000), live=108)
    assert "get_value_from(3643, true)" in out_108
    assert "get_value_from(3984" not in _form_block(out_108, 108)
    assert "get_value_from(29001" in _form_block(out_108, 108)

    out_97 = ezfc_copy.build_copy_js(js, _id_map_for(ids_97, 22000), live=97)
    assert "get_value_from(3984, true)" in out_97
    assert "get_value_from(3643" not in _form_block(out_97, 97)

    broken = js.replace("get_value_from(3984, true)", "get_value_from(3999, true)", 1)
    with pytest.raises(ValueError, match="3999"):
        ezfc_copy.build_copy_js(broken, _id_map_for(ids_108 - {3984}, 29000), live=108)


def test_print_sheet_copy_rewrites_only_live_form_block():
    """Форма 107 и форма 96 в одном файле: копия live=107 переписывает id 107 и оставляет id 96."""
    js = (ROOT / "wp-plugin" / "forms" / "print_sheet.js").read_text(encoding="utf-8")
    ids_107 = {3952, 3953, 3954, 3955, 3957, 3958, 3959, 3960, 3961, 3976}
    ids_96 = {3588, 3589, 3590, 3591, 3592, 3593, 3594, 3595, 3596, 3598, 3599, 3600, 3601, 3602, 3603, 3604, 3621}
    assert ids_107.isdisjoint(ids_96)

    id_map_107 = _id_map_for(ids_107, 19000)
    out_107 = ezfc_copy.build_copy_js(js, id_map_107, live=107)
    assert "get_value_from(3588, true)" in _form_block(out_107, 96)
    assert "get_value_from(3603)" in _form_block(out_107, 96)
    assert "get_value_from(3952" not in _form_block(out_107, 107)
    assert "get_value_from(19001, true)" in _form_block(out_107, 107)
    for live_id in ids_96:
        assert f"get_value_from({live_id}" in out_107
    for live_id in ids_107:
        assert f"get_value_from({live_id}" not in out_107

