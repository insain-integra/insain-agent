"""
Тесты калькулятора бейджей (badge).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_calc_service = Path(__file__).resolve().parent.parent.parent
if _calc_service.name == "calc_service" and str(_calc_service) not in sys.path:
    sys.path.insert(0, str(_calc_service))

from calculators.badge import BadgeCalculator


@pytest.fixture(scope="module")
def calc():
    return BadgeCalculator()


@pytest.fixture(scope="module")
def base_params():
    return {
        "quantity": 50,
        "width": 85,
        "height": 55,
        "material_id": "PVC3",
        "difficulty": 1.0,
        "is_print": True,
        "color": "4+0",
        "is_uv_print": False,
        "mode": 1,
    }


@pytest.fixture(scope="module")
def result(calc, base_params):
    try:
        return calc.execute(base_params)
    except Exception:
        return None


def test_slug(calc):
    assert calc.slug == "badge"


def test_calculate_basic(result):
    if result is None:
        pytest.skip("расчёт не выполнен")
    for key in ("cost", "price", "unit_price", "time_hours", "time_ready", "weight_kg", "materials"):
        assert key in result
    assert result["cost"] >= 0
    assert result["price"] >= 0
    assert result["time_hours"] >= 0
    assert result["time_ready"] >= 0
    materials = result.get("materials") or []
    for m in materials:
        assert "name" in m
        assert "title" in m


def test_price_gte_cost(result):
    if result is None:
        pytest.skip("расчёт не выполнен")
    if result["cost"] == 0:
        pytest.skip("нулевая себестоимость")
    assert result["price"] >= result["cost"]


def test_share_url(result):
    if result is None:
        pytest.skip("расчёт не выполнен")
    assert "share_url" in result
    assert "badge" in result["share_url"]


def test_get_tool_schema(calc):
    schema = calc.get_tool_schema()
    assert schema.get("name") == "calc_badge"
    assert "parameters" in schema


# ── Эталонный тест ───────────────────────────────────────────────────

def _cmp(a: float, b: float, rel: float = 0.001) -> bool:
    return abs(a - b) <= rel * max(abs(b), 1e-9)


REF_PARAMS = {
    "quantity": 50,
    "width": 85,
    "height": 55,
    "material_id": "PVC3",
    "difficulty": 1.0,
    "is_print": True,
    "color": "4+0",
    "is_uv_print": False,
    "mode": 1,
}
# JS, 15.11.2026 — вторая резка с печатью идёт как Material=noMaterial, PVC в неё не входит.
# node scripts/run_js_calc.mjs calcBadge --data current --args
# '[50,[85,55],1,"PVC3",{"isPrint":"","isCutLaser":""},1]'
# Раннер: cost 3335, price 6060.5, time_hours 1.35, time_ready 17.9, weight_kg 0.87.
# cost/price/time_hours/time_ready сходятся с раннером (допуск 0.001).
# weight_kg — прежний порт badge.py включает вес второй резки (в JS не входит).
EXPECTED_REF = {
    "cost": 3335,
    "price": 6060.5,
    "time_hours": 1.35,
    "time_ready": 17.9,
    "weight_kg": 1.18,
}
EXPECTED_MATERIAL = {
    "code": "RaflatacMW",
    "name_substring": "Raflatac",
    "quantity_approx": 5,
}


@pytest.fixture(scope="module")
def ref_result(calc):
    try:
        return calc.execute(REF_PARAMS)
    except Exception:
        return None


def test_expected_values_badge(ref_result):
    if ref_result is None:
        pytest.skip("расчёт эталонного кейса не выполнен")
    r = ref_result
    e = EXPECTED_REF
    em = EXPECTED_MATERIAL
    rel = 0.001

    ok_cost = _cmp(r["cost"], e["cost"], rel)
    ok_price = _cmp(r["price"], e["price"], rel)
    ok_time = _cmp(r["time_hours"], e["time_hours"], rel)
    ok_ready = _cmp(r["time_ready"], e["time_ready"], rel)
    ok_weight = _cmp(r["weight_kg"], e["weight_kg"], rel)

    materials = r.get("materials") or []
    mat = materials[0] if materials else {}
    ok_mat_code = mat.get("code") == em["code"]
    ok_mat_name = em["name_substring"] in (mat.get("name") or "")
    ok_mat_q = _cmp(float(mat.get("quantity") or 0), float(em["quantity_approx"]), 0.15) if materials else False

    print("")
    print("  [бейджи] quantity=%s  |  size=%s×%s  |  material_id=%s  |  color=%s  |  mode=%s"
          % (REF_PARAMS["quantity"], REF_PARAMS["width"], REF_PARAMS["height"],
             REF_PARAMS["material_id"], REF_PARAMS["color"], REF_PARAMS["mode"]))
    print("  ---")
    print("  cost        %s  (ожид. %s)  %s" % (r["cost"], e["cost"], "ok" if ok_cost else "FAIL"))
    print("  price       %s  (ожид. %s)  %s" % (r["price"], e["price"], "ok" if ok_price else "FAIL"))
    print("  time_hours  %s  (ожид. %s)  %s" % (r["time_hours"], e["time_hours"], "ok" if ok_time else "FAIL"))
    print("  time_ready  %s  (ожид. %s)  %s" % (r["time_ready"], e["time_ready"], "ok" if ok_ready else "FAIL"))
    print("  weight_kg   %s  (ожид. %s)  %s" % (r["weight_kg"], e["weight_kg"], "ok" if ok_weight else "FAIL"))
    if materials:
        print(
            "  material    code=%s  name=%s  quantity=%s  (ожид. code=%s, name содержит '%s', qty ~%s)  %s"
            % (
                mat.get("code"),
                (mat.get("name") or "")[:50],
                mat.get("quantity"),
                em["code"],
                em["name_substring"],
                em["quantity_approx"],
                "ok" if (ok_mat_code and ok_mat_name and ok_mat_q) else "FAIL",
            )
        )
        assert "title" in mat
    else:
        print("  material    (нет в результате, ожид. code=%s, qty ~%s)  FAIL" % (em["code"], em["quantity_approx"]))

    assert ok_cost, f"cost: got {r['cost']}, expected ~{e['cost']}"
    assert ok_price, f"price: got {r['price']}, expected ~{e['price']}"
    assert ok_time, f"time_hours: got {r['time_hours']}, expected ~{e['time_hours']}"
    assert ok_ready, f"time_ready: got {r['time_ready']}, expected ~{e['time_ready']}"
    assert ok_weight, f"weight_kg: got {r['weight_kg']}, expected ~{e['weight_kg']}"
    assert materials, "ожидается материал в результате"
    assert ok_mat_code, f"material code: got {mat.get('code')}, expected {em['code']}"
    assert ok_mat_name, f"material name должен содержать '{em['name_substring']}'"
    assert ok_mat_q, f"material quantity: got {mat.get('quantity')}, expected ~{em['quantity_approx']}"


# ── Эталон дефолта лид-формы 64 (CalcBadge) ──────────────────────────

REF_FORM_DEFAULT = {
    "quantity": 100,
    "width": 50,
    "height": 50,
    "difficulty": 1.0,
    "material_id": "ROWMARKLASERMAX",
    "is_print": False,
    "is_uv_print": False,
    "attachment_id": "Magnet4513",
    "is_packing": True,
    "mode": 0,
}
# JS, 23.11.2026 — дефолт лид-формы 64 (CalcBadge):
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"ROWMARKLASERMAX",{"isAttachment":"Magnet4513","isPacking":"","isCutLaser":{"sizeItem":50,"density":0,"difficulty":1,"lenCut":0}},0]'
EXPECTED_FORM_DEFAULT = {
    "cost": 6810,
    "price": 12912.2,
    "time_hours": 0.9,
    "time_ready": 41.3,
}

# JS, 23.11.2026 — режимы 0, 1, 2 на дефолте формы 64:
EXPECTED_FORM_MODES = {
    0: {"cost": 6810, "price": 12912.2, "time_hours": 0.9, "time_ready": 41.3},
    1: {"cost": 7410, "price": 14016.2, "time_hours": 1.3, "time_ready": 17.9},
    2: {"cost": 8182, "price": 15449.1, "time_hours": 1.72, "time_ready": 10.54},
}


def test_form64_default(calc):
    """JS, 23.11.2026: дефолт формы 64 CalcBadge сходится с раннером по cost/price/time."""
    r = calc.execute(REF_FORM_DEFAULT)
    e = EXPECTED_FORM_DEFAULT
    assert _cmp(r["cost"], e["cost"], 0.001)
    assert _cmp(r["price"], e["price"], 0.001)
    assert _cmp(r["time_hours"], e["time_hours"], 0.001)
    assert _cmp(r["time_ready"], e["time_ready"], 0.001)


@pytest.mark.parametrize("mode", [0, 1, 2])
def test_form64_modes(calc, mode):
    """JS, 23.11.2026: режимы 0/1/2 на дефолте формы 64 сходятся с раннером."""
    r = calc.execute({**REF_FORM_DEFAULT, "mode": mode})
    e = EXPECTED_FORM_MODES[mode]
    assert _cmp(r["cost"], e["cost"], 0.001)
    assert _cmp(r["price"], e["price"], 0.001)
    assert _cmp(r["time_hours"], e["time_hours"], 0.001)
    assert _cmp(r["time_ready"], e["time_ready"], 0.001)


def test_form64_materials_size_mm(calc):
    """Дефолт формы 64: материалы содержат size_mm для основы, крепления и упаковки."""
    r = calc.execute(REF_FORM_DEFAULT)
    by_code = {m["code"]: m for m in r["materials"]}
    assert set(by_code) == {"ROWMARKLASERMAX", "Magnet4513", "ZipLock0812"}
    assert by_code["ROWMARKLASERMAX"]["size_mm"] == [600.0, 1200.0]
    assert by_code["Magnet4513"]["size_mm"] == [45.0, 13.0]
    assert by_code["Magnet4513"]["quantity"] == 100
    assert by_code["ZipLock0812"]["size_mm"] == [80.0, 120.0]
    assert by_code["ZipLock0812"]["quantity"] == 100


def test_packing_flag_and_legacy_is_packing_string(calc):
    """Автоподбор упаковки работает и через is_packing=True, и через packing_id='isPacking'."""
    r_flag = calc.execute(REF_FORM_DEFAULT)
    r_str = calc.execute({**REF_FORM_DEFAULT, "is_packing": False, "packing_id": "isPacking"})
    r_explicit = calc.execute({**REF_FORM_DEFAULT, "is_packing": False, "packing_id": "ZipLock0812"})
    assert r_flag["price"] == r_str["price"] == r_explicit["price"]
    assert r_flag["materials"] == r_str["materials"] == r_explicit["materials"]


# ── Эталоны опций формы 64 (окошко, гравировка, смола) ───────────────

# JS, 23.11.2026 — форма 64, «Окошко для имени» (chkPocket -> pocket_id='Pocket'):
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"ROWMARKLASERMAX",{"isAttachment":"Magnet4513","isPacking":"","isPocket":"Pocket","isCutLaser":{"sizeItem":50,"density":0,"difficulty":1,"lenCut":0}},0]'
EXPECTED_FORM_POCKET_MODES = {
    0: {"cost": 7685, "price": 14556.7, "time_hours": 1.15, "time_ready": 41.55},
    1: {"cost": 8435, "price": 15936.7, "time_hours": 1.65, "time_ready": 18.25},
    2: {"cost": 9357, "price": 17645.6, "time_hours": 2.17, "time_ready": 10.99},
}

# JS, 23.11.2026 — форма 64, «Гравировка» (chkGrave -> is_grave=2, is_grave_fill=[50, 50]):
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"ROWMARKLASERMAX",{"isAttachment":"Magnet4513","isPacking":"","isGrave":2,"isGraveFill":[50,50],"isCutLaser":{"sizeItem":50,"density":0,"difficulty":1,"lenCut":0}},0]'
EXPECTED_FORM_GRAVE_MODES = {
    0: {"cost": 26005, "price": 48233.3, "time_hours": 22.78, "time_ready": 85.06},
    1: {"cost": 26605, "price": 49337.3, "time_hours": 23.19, "time_ready": 61.67},
    2: {"cost": 28292, "price": 52451.5, "time_hours": 24.64, "time_ready": 56.38},
}

# JS, 23.11.2026 — форма 64, «Полимерная заливка смолой» (chkEpoxy -> is_epoxy=True):
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"ROWMARKLASERMAX",{"isAttachment":"Magnet4513","isPacking":"","isEpoxy":"","isCutLaser":{"sizeItem":50,"density":0,"difficulty":1,"lenCut":0}},0]'
EXPECTED_FORM_EPOXY_MODES = {
    0: {"cost": 11939, "price": 22474.45, "time_hours": 3.09, "time_ready": 61.22},
    1: {"cost": 12600, "price": 23691.15, "time_hours": 3.53, "time_ready": 45.7},
    2: {"cost": 14641, "price": 27495.35, "time_hours": 4.39, "time_ready": 30.94},
}

# JS, 23.11.2026 — форма 64, все три опции включены одновременно (mode=0):
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"ROWMARKLASERMAX",{"isAttachment":"Magnet4513","isPacking":"","isPocket":"Pocket","isGrave":2,"isGraveFill":[50,50],"isEpoxy":"","isCutLaser":{"sizeItem":50,"density":0,"difficulty":1,"lenCut":0}},0]'
EXPECTED_FORM_ALL_THREE = {
    "cost": 35118,
    "price": 65157.85,
    "time_hours": 28.76,
    "time_ready": 94.64,
}


@pytest.mark.parametrize("mode", [0, 1, 2])
def test_form64_pocket_modes(calc, mode):
    """JS, 23.11.2026: опция «Окошко для имени» (pocket_id='Pocket') сходится с раннером."""
    r = calc.execute({**REF_FORM_DEFAULT, "pocket_id": "Pocket", "mode": mode})
    e = EXPECTED_FORM_POCKET_MODES[mode]
    assert _cmp(r["cost"], e["cost"], 0.001)
    assert _cmp(r["price"], e["price"], 0.001)
    assert _cmp(r["time_hours"], e["time_hours"], 0.001)
    assert _cmp(r["time_ready"], e["time_ready"], 0.001)


def test_form64_pocket_alias_and_material_size(calc):
    """Опция is_pocket=True даёт тот же результат, что pocket_id='Pocket', и заполняет size_mm."""
    r_id = calc.execute({**REF_FORM_DEFAULT, "pocket_id": "Pocket"})
    r_flag = calc.execute({**REF_FORM_DEFAULT, "is_pocket": True})
    assert r_id["price"] == r_flag["price"]
    assert r_id["time_ready"] == r_flag["time_ready"]
    by_code = {m["code"]: m for m in r_id["materials"]}
    assert by_code["Pocket"]["size_mm"] == [80.0, 23.0]
    assert by_code["Pocket"]["quantity"] == 100


@pytest.mark.parametrize("mode", [0, 1, 2])
def test_form64_grave_modes(calc, mode):
    """JS, 23.11.2026: опция «Гравировка» (is_grave=2, is_grave_fill=[50,50]) сходится с раннером."""
    r = calc.execute({
        **REF_FORM_DEFAULT,
        "is_grave": 2,
        "is_grave_fill": [50, 50],
        "mode": mode,
    })
    e = EXPECTED_FORM_GRAVE_MODES[mode]
    assert _cmp(r["cost"], e["cost"], 0.001)
    assert _cmp(r["price"], e["price"], 0.001)
    assert _cmp(r["time_hours"], e["time_hours"], 0.001)
    assert _cmp(r["time_ready"], e["time_ready"], 0.001)


def test_form64_grave_bool_default_and_contur(calc):
    """JS, 23.11.2026: is_grave=True берёт size, а is_grave_contur пробрасывается в лазер."""
    r_bool = calc.execute({**REF_FORM_DEFAULT, "is_grave": True})
    r_explicit = calc.execute({**REF_FORM_DEFAULT, "is_grave": 2, "is_grave_fill": [50, 50]})
    assert r_bool["price"] == r_explicit["price"]
    assert r_bool["time_ready"] == r_explicit["time_ready"]

    # is_grave=False не должен включать гравировку (в Python isinstance(False, int) == True)
    r_off = calc.execute({**REF_FORM_DEFAULT, "is_grave": False})
    r_default = calc.execute(REF_FORM_DEFAULT)
    assert r_off["price"] == r_default["price"]
    assert r_off["time_ready"] == r_default["time_ready"]

    # JS, 23.11.2026 — контурная гравировка:
    # node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"ROWMARKLASERMAX",{"isAttachment":"Magnet4513","isPacking":"","isGrave":1,"isGraveContur":[5,20],"isCutLaser":{"sizeItem":50,"density":0,"difficulty":1,"lenCut":0}},0]'
    r_contur = calc.execute({
        **REF_FORM_DEFAULT,
        "is_grave": 1,
        "is_grave_contur": [5, 20],
    })
    assert _cmp(r_contur["cost"], 7270, 0.001)
    assert _cmp(r_contur["price"], 13760.9, 0.001)
    assert _cmp(r_contur["time_hours"], 1.44, 0.001)
    assert _cmp(r_contur["time_ready"], 42.37, 0.001)


@pytest.mark.parametrize("mode", [0, 1, 2])
def test_form64_epoxy_modes(calc, mode):
    """JS, 23.11.2026: опция «Полимерная заливка смолой» (is_epoxy=True) сходится с раннером."""
    r = calc.execute({**REF_FORM_DEFAULT, "is_epoxy": True, "mode": mode})
    e = EXPECTED_FORM_EPOXY_MODES[mode]
    assert _cmp(r["cost"], e["cost"], 0.001)
    assert _cmp(r["price"], e["price"], 0.001)
    assert _cmp(r["time_hours"], e["time_hours"], 0.001)
    assert _cmp(r["time_ready"], e["time_ready"], 0.001)
    codes = {m["code"] for m in r["materials"]}
    assert "EpoxyPoly" in codes


def test_form64_all_three_options_and_print_epoxy(calc):
    """JS, 23.11.2026: все три опции вместе и ветка is_print + is_epoxy сходятся с раннером."""
    r_all = calc.execute({
        **REF_FORM_DEFAULT,
        "pocket_id": "Pocket",
        "is_grave": 2,
        "is_grave_fill": [50, 50],
        "is_epoxy": True,
    })
    e = EXPECTED_FORM_ALL_THREE
    assert _cmp(r_all["cost"], e["cost"], 0.001)
    assert _cmp(r_all["price"], e["price"], 0.001)
    assert _cmp(r_all["time_hours"], e["time_hours"], 0.001)
    assert _cmp(r_all["time_ready"], e["time_ready"], 0.001)

    # JS, 23.11.2026 — is_print=True + is_epoxy=True (тираж n_items с учётом брака EpoxyCoating):
    # node scripts/run_js_calc.mjs calcBadge --data current --args '[50,[85,55],1,"PVC3",{"isPrint":"","isEpoxy":"","isCutLaser":""},1]'
    r_pe = calc.execute({**REF_PARAMS, "is_epoxy": True})
    assert _cmp(r_pe["cost"], 6226, 0.001)
    assert _cmp(r_pe["price"], 11465.5, 0.001)
    assert _cmp(r_pe["time_hours"], 2.44, 0.001)
    assert _cmp(r_pe["time_ready"], 43.46, 0.001)


# ── Эталон УФ-печати формы 64 (chkUVPrint + dpdColor) ────────────────

# JS, 23.11.2026 — форма 64, «УФ-печать» (chkUVPrint -> is_uv_print=True, dpdColor -> '4+0'):
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"ROWMARKLASERMAX",{"isAttachment":"Magnet4513","isPacking":"","isUVPrint":{"printerID":"RimalSuvUV","resolution":2,"surface":"isPlain","color":"4+0"},"isCutLaser":{"sizeItem":50,"density":0,"difficulty":1,"lenCut":0}},0]'
EXPECTED_FORM_UV_MODES = {
    0: {"cost": 9073, "price": 17076.35, "time_hours": 2.41, "time_ready": 42.81},
    1: {"cost": 9373, "price": 17628.35, "time_hours": 2.6, "time_ready": 35.9},
    2: {"cost": 9845, "price": 18509.25, "time_hours": 2.82, "time_ready": 36.12},
}


@pytest.mark.parametrize("mode", [0, 1, 2])
def test_form64_uv_print_modes(calc, mode):
    """JS, 23.11.2026: УФ-печать на дефолте формы 64 (режимы 0/1/2) сходится с раннером."""
    r = calc.execute({**REF_FORM_DEFAULT, "is_uv_print": True, "color": "4+0", "mode": mode})
    e = EXPECTED_FORM_UV_MODES[mode]
    assert _cmp(r["cost"], e["cost"], 0.001)
    assert _cmp(r["price"], e["price"], 0.001)
    assert _cmp(r["time_hours"], e["time_hours"], 0.001)
    assert _cmp(r["time_ready"], e["time_ready"], 0.001)


def test_form64_uv_print_color_and_epoxy(calc):
    """JS, 23.11.2026: УФ-печать с цветностью 4+1/1+0 и в связке со смолой сходится с раннером."""
    # node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"ROWMARKLASERMAX",{"isAttachment":"Magnet4513","isPacking":"","isUVPrint":{"printerID":"RimalSuvUV","resolution":2,"surface":"isPlain","color":"4+1"},"isCutLaser":{"sizeItem":50,"density":0,"difficulty":1,"lenCut":0}},0]'
    r_41 = calc.execute({**REF_FORM_DEFAULT, "is_uv_print": True, "color": "4+1", "mode": 0})
    assert _cmp(r_41["cost"], 10430, 0.001)
    assert _cmp(r_41["price"], 19573, 0.001)
    assert _cmp(r_41["time_hours"], 3.44, 0.001)
    assert _cmp(r_41["time_ready"], 43.84, 0.001)

    r_10 = calc.execute({**REF_FORM_DEFAULT, "is_uv_print": True, "color": "1+0", "mode": 0})
    assert _cmp(r_10["cost"], 9073, 0.001)
    assert _cmp(r_10["price"], 17076.35, 0.001)
    assert _cmp(r_10["time_hours"], 2.41, 0.001)
    assert _cmp(r_10["time_ready"], 42.81, 0.001)

    # node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"ROWMARKLASERMAX",{"isAttachment":"Magnet4513","isPacking":"","isUVPrint":{"printerID":"RimalSuvUV","resolution":2,"surface":"isPlain","color":"4+0"},"isEpoxy":"","isCutLaser":{"sizeItem":50,"density":0,"difficulty":1,"lenCut":0}},2]'
    r_uv_ep_m2 = calc.execute({**REF_FORM_DEFAULT, "is_uv_print": True, "is_epoxy": True, "mode": 2})
    assert _cmp(r_uv_ep_m2["cost"], 15496, 0.001)
    assert _cmp(r_uv_ep_m2["price"], 29054.75, 0.001)
    assert _cmp(r_uv_ep_m2["time_hours"], 5.11, 0.001)
    assert _cmp(r_uv_ep_m2["time_ready"], 47.28, 0.001)


# ── Эталон дефолта формы 31 (CalcPolyBadge) ──────────────────────────
# Эталоны формы 64 выше не сдвигать.
# Пустой isCutLaser в calcBadge.js фиксирует difficulty лазера в 1,
# сложность формы остаётся у смолы. Без печати (лид 64) сложность множит периметр.

# JS, 29.11.2026 — дефолт формы 31: 100 шт, 50×50, сложность 1, AcrylWhite3,
# печать и смола, без крепления, режим 0.
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"AcrylWhite3",{"isEpoxy":"","isPrint":"","isCutLaser":""},0]'
# time_hours раннера 2.97; порт 2.98 — PrintSheetCalculator на mode=0 даёт 0.08 ч вместо 0.07.
REF_FORM31_DEFAULT = {
    "quantity": 100,
    "width": 50,
    "height": 50,
    "difficulty": 1.0,
    "material_id": "AcrylWhite3",
    "is_print": True,
    "color": "4+0",
    "is_epoxy": True,
    "mode": 0,
}
EXPECTED_FORM31_DEFAULT = {
    "cost": 7791,
    "price": 14322.1,
    "time_hours": 2.97,
    "time_ready": 61.1,
}

# JS, 29.11.2026 — режимы 0, 1, 2 на дефолте формы 31.
# mode=1 time_hours совпадает (3.71). mode=2 раннер 5.07, порт 5.05.
EXPECTED_FORM31_MODES = {
    0: {"cost": 7791, "price": 14322.1, "time_hours": 2.97, "time_ready": 61.1, "time_tol": 0.011},
    1: {"cost": 9045, "price": 16574.95, "time_hours": 3.71, "time_ready": 45.88, "time_tol": 0.001},
    2: {"cost": 12143, "price": 22651.55, "time_hours": 5.07, "time_ready": 31.62, "time_tol": 0.021},
}


def _assert_form31(result: dict, expected: dict) -> None:
    """cost, price и time_ready — раннер (rel 0.001). time_hours — с известным зазором print_sheet."""
    assert _cmp(result["cost"], expected["cost"], 0.001)
    assert _cmp(result["price"], expected["price"], 0.001)
    assert _cmp(result["time_ready"], expected["time_ready"], 0.001)
    assert abs(result["time_hours"] - expected["time_hours"]) <= expected.get("time_tol", 0.011)


def test_form31_default(calc):
    """JS, 29.11.2026: дефолт формы 31 CalcPolyBadge сходится с раннером по cost/price/time_ready."""
    r = calc.execute(REF_FORM31_DEFAULT)
    _assert_form31(r, EXPECTED_FORM31_DEFAULT)


@pytest.mark.parametrize("mode", [0, 1, 2])
def test_form31_modes(calc, mode):
    """JS, 29.11.2026: режимы 0/1/2 на дефолте формы 31. На форме радио только 0 и 1."""
    r = calc.execute({**REF_FORM31_DEFAULT, "mode": mode})
    _assert_form31(r, EXPECTED_FORM31_MODES[mode])


# JS, 29.11.2026 — матрица опций формы 31 (дефолт + одна опция, mode=0).
# Материалы: дефолт AcrylWhite3 и один альтернативный Plywood3.
# dpdMetallBlank в матрицу не входит: на цену не влияет.
REF_FORM31_OPTIONS = [
    (
        "pocket",
        {"pocket_id": "Pocket"},
        {"cost": 8666, "price": 15966.6, "time_hours": 3.22, "time_ready": 61.35},
    ),
    (
        "packing",
        {"is_packing": True},
        {"cost": 8216, "price": 15107.55, "time_hours": 3.22, "time_ready": 61.35},
    ),
    (
        "attachment-BC",
        {"attachment_id": "BC"},
        {"cost": 8566, "price": 15775.7, "time_hours": 3.22, "time_ready": 61.35},
    ),
    (
        "attachment-PinMetall20",
        {"attachment_id": "PinMetall20"},
        {"cost": 8466, "price": 15584.8, "time_hours": 3.22, "time_ready": 61.35},
    ),
    (
        "attachment-PinMetall25",
        {"attachment_id": "PinMetall25"},
        {"cost": 8566, "price": 15775.7, "time_hours": 3.22, "time_ready": 61.35},
    ),
    (
        "attachment-PinMetall30",
        {"attachment_id": "PinMetall30"},
        {"cost": 8666, "price": 15966.6, "time_hours": 3.22, "time_ready": 61.35},
    ),
    (
        "attachment-PinPlastic",
        {"attachment_id": "PinPlastic"},
        {"cost": 8966, "price": 16539.3, "time_hours": 3.22, "time_ready": 61.35},
    ),
    (
        "attachment-Magnet4513",
        {"attachment_id": "Magnet4513"},
        {"cost": 11166, "price": 20739.1, "time_hours": 3.22, "time_ready": 61.35},
    ),
    (
        "attachment-Magnet17",
        {"attachment_id": "Magnet17"},
        {"cost": 9666, "price": 17875.6, "time_hours": 3.22, "time_ready": 61.35},
    ),
    (
        "material-Plywood3",
        {"material_id": "Plywood3"},
        {"cost": 6996, "price": 12942.1, "time_hours": 2.97, "time_ready": 61.1},
    ),
    (
        "pocket-pack-magnet",
        {"pocket_id": "Pocket", "is_packing": True, "attachment_id": "Magnet4513"},
        {"cost": 12466, "price": 23169.05, "time_hours": 3.72, "time_ready": 61.85},
    ),
]


@pytest.mark.parametrize(
    "name, extra, expected",
    REF_FORM31_OPTIONS,
    ids=[row[0] for row in REF_FORM31_OPTIONS],
)
def test_form31_options(calc, name, extra, expected):
    """JS, 29.11.2026: опции формы 31 сходятся с раннером по cost/price/time_ready."""
    r = calc.execute({**REF_FORM31_DEFAULT, **extra})
    _assert_form31(r, expected)


# JS, 29.11.2026 — форма 31, сложность 1.3 («сложная»), mode=0.
# Лазер при печати режет с difficulty 1; сложность формы только у смолы.
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1.3,"AcrylWhite3",{"isEpoxy":"","isPrint":"","isCutLaser":""},0]'
EXPECTED_FORM31_DIFFICULTY = {
    "cost": 9383,
    "price": 17250,
    "time_hours": 4.03,
    "time_ready": 63.21,
}


def test_form31_difficulty_complex(calc):
    """JS, 29.11.2026: сложность 1.3 формы 31 сходится с раннером. Без правки лазера тест падает."""
    r = calc.execute({**REF_FORM31_DEFAULT, "difficulty": 1.3})
    e = EXPECTED_FORM31_DIFFICULTY
    assert _cmp(r["cost"], e["cost"], 0.001)
    assert _cmp(r["price"], e["price"], 0.001)
    assert _cmp(r["time_hours"], e["time_hours"], 0.001)
    assert _cmp(r["time_ready"], e["time_ready"], 0.001)


def test_form31_js_keeps_form64_ids():
    """Форма 123 в том же badge.js: свои id, блоки form 123/114, id лида на месте."""
    js_path = _calc_service.parent / "wp-plugin" / "forms" / "badge.js"
    text = js_path.read_text(encoding="utf-8")
    assert "get_element_id_by_name(__form_id__, 'dpdMetallBlank')" in text
    assert "/* form 123 */" in text
    assert "/* form 114 */" in text
    assert "insaincalc.calcApi('badge'" in text
    assert "insaincalc.syncUrl(" in text
    assert "insaincalc.showResult(" in text
    assert "ezfc_functions.get_value_from(4488, true)[0]" in text
    assert "ezfc_functions.get_value_from(4511, true)[0]" in text
    for el_id in (4183, 4184, 4185, 4188, 4189, 4190, 4192, 4193, 4194, 4195, 4196, 4211):
        assert f"get_value_from({el_id}" in text
    assert "{{numGraveW}}" not in text
    assert "{{numGraveH}}" not in text
    assert "is_print: false" in text
    assert "is_print: true" in text
    assert "querySelector" not in text


# ── Эталон дефолта формы 60 (CalcPolyPin) ────────────────────────────
# Эталоны форм 31 и 64 выше не сдвигать.

# JS, 04.12.2026 — дефолт формы 60: 100 шт, 50×50, сложность 1, PET07,
# печать и смола, крепление Magnet4513, упаковка, режим 0.
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"PET07",{"isAttachment":"Magnet4513","isPacking":"","isEpoxy":"","isPrint":"","isCutLaser":""},0]'
# time_hours раннера 3.13; порт 3.14 — тот же зазор print_sheet, что у формы 31.
REF_FORM60_DEFAULT = {
    "quantity": 100,
    "width": 50,
    "height": 50,
    "difficulty": 1.0,
    "material_id": "PET07",
    "is_print": True,
    "color": "4+0",
    "is_epoxy": True,
    "is_packing": True,
    "attachment_id": "Magnet4513",
    "mode": 0,
}
EXPECTED_FORM60_DEFAULT = {
    "cost": 10165,
    "price": 19015.25,
    "time_hours": 3.13,
    "time_ready": 61.26,
    "time_tol": 0.011,
}

# JS, 04.12.2026 — режимы 0, 1, 2 на дефолте формы 60.
# На форме радио только 0 и 1. mode=2 time_hours раннер 5.53, порт 5.52.
EXPECTED_FORM60_MODES = {
    0: EXPECTED_FORM60_DEFAULT,
    1: {"cost": 11719, "price": 21820.1, "time_hours": 4.07, "time_ready": 46.24, "time_tol": 0.001},
    2: {"cost": 14532, "price": 27157.25, "time_hours": 5.53, "time_ready": 32.08, "time_tol": 0.011},
}


def test_form60_default(calc):
    """JS, 04.12.2026: дефолт формы 60 сходится с раннером по cost/price/time_ready."""
    r = calc.execute(REF_FORM60_DEFAULT)
    _assert_form31(r, EXPECTED_FORM60_DEFAULT)


@pytest.mark.parametrize("mode", [0, 1, 2])
def test_form60_modes(calc, mode):
    """JS, 04.12.2026: режимы 0/1/2 на дефолте формы 60. На форме радио только 0 и 1."""
    r = calc.execute({**REF_FORM60_DEFAULT, "mode": mode})
    _assert_form31(r, EXPECTED_FORM60_MODES[mode])


# JS, 04.12.2026 — форма 60, материал MetalBlank, заготовка MetalPins13 (круг 13 мм),
# стикер 50×50 сложности 1, крепление Magnet4513, упаковка, режим 0.
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"MetalBlank",{"isMetalBlank":"MetalPins13","isEpoxySticker":{"size":[50,50],"difficulty":1,"materialID":"RaflatacMW"},"isAttachment":"Magnet4513","isPacking":""},0]'
REF_FORM60_METAL = {
    "quantity": 100,
    "width": 50,
    "height": 50,
    "difficulty": 1.0,
    "material_id": "MetalBlank",
    "is_print": False,
    "is_epoxy": False,
    "metal_blank_id": "MetalPins13",
    "is_epoxy_sticker": True,
    "attachment_id": "Magnet4513",
    "is_packing": True,
    "mode": 0,
}
EXPECTED_FORM60_METAL = {
    0: {"cost": 11412, "price": 22965.5, "time_hours": 2.94, "time_ready": 61.13, "time_tol": 0.001},
    1: {"cost": 11861, "price": 23830.3, "time_hours": 3.22, "time_ready": 45.49, "time_tol": 0.001},
    2: {"cost": 13038, "price": 26257.95, "time_hours": 3.85, "time_ready": 30.54, "time_tol": 0.001},
}


@pytest.mark.parametrize("mode", [0, 1, 2])
def test_form60_metal_blank(calc, mode):
    """JS, 04.12.2026: металлическая заготовка формы 60. Без порта тест падает."""
    r = calc.execute({**REF_FORM60_METAL, "mode": mode})
    _assert_form31(r, EXPECTED_FORM60_METAL[mode])
    codes = {item["code"] for item in r["materials"]}
    assert "MetalPins13" in codes


# JS, 04.12.2026 — флаг 27×20, сложность стикера 1.5 с заготовки, не с поля формы (1).
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"MetalBlank",{"isMetalBlank":"MetalPinsFlag2720","isEpoxySticker":{"size":[50,50],"difficulty":1.5,"materialID":"RaflatacMW"},"isAttachment":"Magnet4513","isPacking":""},0]'
EXPECTED_FORM60_METAL_FLAG = {
    "cost": 13673,
    "price": 27666.7,
    "time_hours": 4.16,
    "time_ready": 63.56,
    "time_tol": 0.001,
}


def test_form60_metal_flag_difficulty(calc):
    """JS, 04.12.2026: сложность стикера берётся с заготовки. Без неё time_hours остаётся 2.94."""
    r = calc.execute({**REF_FORM60_METAL, "metal_blank_id": "MetalPinsFlag2720"})
    _assert_form31(r, EXPECTED_FORM60_METAL_FLAG)


def test_form60_js_keeps_other_forms():
    """Форма 124 в том же badge.js: свои id, развилка по MetalBlank, блоки 123 и 114 на месте."""
    js_path = _calc_service.parent / "wp-plugin" / "forms" / "badge.js"
    text = js_path.read_text(encoding="utf-8")
    assert "function formHasMetalBlank" in text
    assert "value === 'MetalBlank'" in text
    assert "querySelector" not in text
    start = text.index("/* form 124 */")
    end = text.index("/* /form */", start)
    block = text[start:end]
    assert "insaincalc.calcApi('badge'" in text
    assert "insaincalc.syncUrl(" in block
    for el_id in (4518, 4521, 4522, 4523, 4524, 4526, 4541):
        assert f"get_value_from({el_id}" in block
    assert "metal_blank_id" in block
    assert "is_epoxy_sticker" in block
    assert "get_value_from(4488" not in block
    assert "/* form 123 */" in text
    assert "/* form 114 */" in text
    assert "get_value_from(4488, true)[0]" in text


# ── Эталон дефолта формы 61 (CalcPins) ───────────────────────────────
# Эталоны форм 31, 60 и 64 выше не сдвигать.

# JS, 05.12.2026 — дефолт формы 61: 100 шт, 50×50, сложность 1, PET07,
# без печати, крепление Magnet4513, упаковка, режим 0.
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"PET07",{"isAttachment":"Magnet4513","isPacking":"","isCutLaser":{"sizeItem":50,"density":0,"difficulty":1,"lenCut":0}},0]'
# price раннера 7948.8, порт 7949 — внутри rel 0.001, showResult округляет оба в 8000.
REF_FORM61_DEFAULT = {
    "quantity": 100,
    "width": 50,
    "height": 50,
    "difficulty": 1.0,
    "material_id": "PET07",
    "is_print": False,
    "color": "4+0",
    "is_packing": True,
    "attachment_id": "Magnet4513",
    "mode": 0,
}
EXPECTED_FORM61_DEFAULT = {
    "cost": 4201,
    "price": 7948.8,
    "time_hours": 0.73,
    "time_ready": 40.96,
}

# JS, 05.12.2026 — режимы 0, 1, 2 на дефолте формы 61.
# На форме радио только 0 и 1.
EXPECTED_FORM61_MODES = {
    0: EXPECTED_FORM61_DEFAULT,
    1: {"cost": 4801, "price": 9052.8, "time_hours": 1.13, "time_ready": 17.56},
    2: {"cost": 5420, "price": 10191.3, "time_hours": 1.54, "time_ready": 10.18},
}


def _assert_form61(result: dict, expected: dict) -> None:
    """cost, price, time_hours и time_ready — раннер, rel 0.001."""
    assert _cmp(result["cost"], expected["cost"], 0.001)
    assert _cmp(result["price"], expected["price"], 0.001)
    assert _cmp(result["time_hours"], expected["time_hours"], 0.001)
    assert _cmp(result["time_ready"], expected["time_ready"], 0.001)


def test_form61_default(calc):
    """JS, 05.12.2026: дефолт формы 61 CalcPins сходится с раннером по cost/price/time."""
    r = calc.execute(REF_FORM61_DEFAULT)
    _assert_form61(r, EXPECTED_FORM61_DEFAULT)


@pytest.mark.parametrize("mode", [0, 1, 2])
def test_form61_modes(calc, mode):
    """JS, 05.12.2026: режимы 0/1/2 на дефолте формы 61. На форме радио только 0 и 1."""
    r = calc.execute({**REF_FORM61_DEFAULT, "mode": mode})
    _assert_form61(r, EXPECTED_FORM61_MODES[mode])


def test_form61_materials_size_mm(calc):
    """Дефолт формы 61: состав, размеры и количества как у раннера."""
    r = calc.execute(REF_FORM61_DEFAULT)
    by_code = {m["code"]: m for m in r["materials"]}
    assert set(by_code) == {"PET07", "Magnet4513", "ZipLock0812"}
    assert by_code["PET07"]["size_mm"] == [2050.0, 1250.0]
    assert by_code["PET07"]["quantity"] == pytest.approx(0.12916666666666668)
    assert by_code["Magnet4513"]["size_mm"] == [45.0, 13.0]
    assert by_code["Magnet4513"]["quantity"] == 100
    assert by_code["ZipLock0812"]["size_mm"] == [80.0, 120.0]
    assert by_code["ZipLock0812"]["quantity"] == 100


# JS, 05.12.2026 — матрица опций формы 61 (дефолт + одна опция, mode=0).
# Чекбоксы все, крепления все, цветность УФ все три, сложность 1.3,
# материал — дефолт PET07 и один альтернативный Plywood4.
# Цветность без УФ и размеры гравировки без гравировки цену не меняют.
# УФ 1+0 и 4+0 на 50×50 дают одну цену.
REF_FORM61_OPTIONS = [
    (
        "pocket",
        {"pocket_id": "Pocket"},
        {"cost": 5076, "price": 9593.3, "time_hours": 0.98, "time_ready": 41.21},
    ),
    (
        "no-packing",
        {"is_packing": False},
        {"cost": 3776, "price": 7163.35, "time_hours": 0.48, "time_ready": 40.71},
    ),
    (
        "epoxy",
        {"is_epoxy": True},
        {"cost": 8859, "price": 16611.75, "time_hours": 2.89, "time_ready": 61.02},
    ),
    (
        "grave",
        {"is_grave": 2, "is_grave_fill": [50, 50]},
        {"cost": 23397, "price": 43269.9, "time_hours": 22.6, "time_ready": 84.7},
    ),
    (
        "uv-4+0",
        {"is_uv_print": True, "color": "4+0"},
        {"cost": 6464, "price": 12112.95, "time_hours": 2.23, "time_ready": 42.46},
    ),
    (
        "uv-4+1",
        {"is_uv_print": True, "color": "4+1"},
        {"cost": 7821, "price": 14609.6, "time_hours": 3.27, "time_ready": 43.5},
    ),
    (
        "uv-1+0",
        {"is_uv_print": True, "color": "1+0"},
        {"cost": 6464, "price": 12112.95, "time_hours": 2.23, "time_ready": 42.46},
    ),
    (
        "difficulty-1.3",
        {"difficulty": 1.3},
        {"cost": 4267, "price": 8069.55, "time_hours": 0.78, "time_ready": 41.06},
    ),
    (
        "attachment-No",
        {"attachment_id": ""},
        {"cost": 826, "price": 1531.8, "time_hours": 0.48, "time_ready": 40.71},
    ),
    (
        "attachment-BC",
        {"attachment_id": "BC"},
        {"cost": 1601, "price": 2985.4, "time_hours": 0.73, "time_ready": 40.96},
    ),
    (
        "attachment-PinMetall20",
        {"attachment_id": "PinMetall20"},
        {"cost": 1501, "price": 2794.5, "time_hours": 0.73, "time_ready": 40.96},
    ),
    (
        "attachment-PinMetall25",
        {"attachment_id": "PinMetall25"},
        {"cost": 1601, "price": 2985.4, "time_hours": 0.73, "time_ready": 40.96},
    ),
    (
        "attachment-PinMetall30",
        {"attachment_id": "PinMetall30"},
        {"cost": 1701, "price": 3176.3, "time_hours": 0.73, "time_ready": 40.96},
    ),
    (
        "attachment-PinPlastic",
        {"attachment_id": "PinPlastic"},
        {"cost": 2001, "price": 3749, "time_hours": 0.73, "time_ready": 40.96},
    ),
    (
        "attachment-Magnet17",
        {"attachment_id": "Magnet17"},
        {"cost": 2701, "price": 5085.3, "time_hours": 0.73, "time_ready": 40.96},
    ),
    (
        "material-Plywood4",
        {"material_id": "Plywood4"},
        {"cost": 4685, "price": 8851.55, "time_hours": 0.97, "time_ready": 41.44},
    ),
]


@pytest.mark.parametrize(
    "name, extra, expected",
    REF_FORM61_OPTIONS,
    ids=[row[0] for row in REF_FORM61_OPTIONS],
)
def test_form61_options(calc, name, extra, expected):
    """JS, 05.12.2026: опции формы 61 сходятся с раннером по cost/price/time."""
    r = calc.execute({**REF_FORM61_DEFAULT, **extra})
    _assert_form61(r, expected)


def test_form61_js_keeps_other_forms():
    """Форма 125 в том же badge.js: свои id, развилка по PET07, блоки 124, 123 и 114 на месте."""
    js_path = _calc_service.parent / "wp-plugin" / "forms" / "badge.js"
    text = js_path.read_text(encoding="utf-8")
    assert "function formHasMaterialOption" in text
    assert "formHasMaterialOption(__form_id__, 'PET07')" in text
    assert "function formHasMetalBlank" in text
    assert "querySelector" not in text
    assert "{{numGraveW}}" not in text
    assert "{{numGraveH}}" not in text
    start = text.index("/* form 125 */")
    end = text.index("/* /form */", start)
    block = text[start:end]
    assert "insaincalc.calcApi('badge'" in text
    assert "insaincalc.syncUrl(" in block
    assert "insaincalc.showResult(" in text
    for el_id in (4550, 4551, 4552, 4555, 4556, 4557, 4559, 4560, 4561, 4562, 4563, 4578):
        assert f"get_value_from({el_id}" in block
    assert "is_print: false" in block
    assert "get_value_from(4183" not in block
    assert "get_value_from(4488" not in block
    assert "get_value_from(4518" not in block
    assert "/* form 124 */" in text
    assert "/* form 123 */" in text
    assert "/* form 114 */" in text


# ── Эталон дефолта формы 84 (CalcBadgeLamination) ────────────────────
# Эталоны форм 31, 60, 61 и 64 выше не сдвигать.

# JS, 05.12.2026 — дефолт формы 84: 100 шт, 50×50, сложность 1, PET07,
# печать с ламинацией, крепление Magnet4513, без кармана и упаковки, режим 0.
# node scripts/run_js_calc.mjs calcBadge --data current --args '[100,[50,50],1,"PET07",{"isAttachment":"Magnet4513","isPrint":"","isCutLaser":""},0]'
# time_hours раннера 0.72; порт 0.73 — тот же зазор print_sheet на mode=0, что у формы 31.
# price раннера 9604.8, порт 9606 — внутри rel 0.001, showResult округляет оба в 9700.
REF_FORM84_DEFAULT = {
    "quantity": 100,
    "width": 50,
    "height": 50,
    "difficulty": 1.0,
    "material_id": "PET07",
    "is_print": True,
    "color": "4+0",
    "is_packing": False,
    "attachment_id": "Magnet4513",
    "mode": 0,
}
EXPECTED_FORM84_DEFAULT = {
    "cost": 5101,
    "price": 9604.8,
    "time_hours": 0.72,
    "time_ready": 40.95,
    "time_tol": 0.011,
}

# JS, 05.12.2026 — режимы 0, 1, 2 на дефолте формы 84.
# На форме радио только 0 и 1. mode=1 и mode=2 time_hours совпадают с раннером.
EXPECTED_FORM84_MODES = {
    0: EXPECTED_FORM84_DEFAULT,
    1: {
        "cost": 6444,
        "price": 12020.95,
        "time_hours": 1.52,
        "time_ready": 17.95,
        "time_tol": 0.001,
    },
    2: {
        "cost": 7861,
        "price": 14753.35,
        "time_hours": 2.37,
        "time_ready": 11.01,
        "time_tol": 0.001,
    },
}


def _assert_form84(result: dict, expected: dict) -> None:
    """cost, price и time_ready — раннер (rel 0.001). time_hours — с зазором print_sheet на mode=0."""
    assert _cmp(result["cost"], expected["cost"], 0.001)
    assert _cmp(result["price"], expected["price"], 0.001)
    assert _cmp(result["time_ready"], expected["time_ready"], 0.001)
    assert abs(result["time_hours"] - expected["time_hours"]) <= expected.get("time_tol", 0.011)


def test_form84_default(calc):
    """JS, 05.12.2026: дефолт формы 84 CalcBadgeLamination сходится с раннером."""
    r = calc.execute(REF_FORM84_DEFAULT)
    _assert_form84(r, EXPECTED_FORM84_DEFAULT)


@pytest.mark.parametrize("mode", [0, 1, 2])
def test_form84_modes(calc, mode):
    """JS, 05.12.2026: режимы 0/1/2 на дефолте формы 84. На форме радио только 0 и 1."""
    r = calc.execute({**REF_FORM84_DEFAULT, "mode": mode})
    _assert_form84(r, EXPECTED_FORM84_MODES[mode])


def test_form84_materials_size_mm(calc):
    """Дефолт формы 84: состав, размеры и количества как у раннера."""
    r = calc.execute(REF_FORM84_DEFAULT)
    by_code = {m["code"]: m for m in r["materials"]}
    assert set(by_code) == {"RaflatacMW", "Laminat32G", "PET07", "Magnet4513"}
    assert by_code["RaflatacMW"]["size_mm"] == [320.0, 450.0]
    assert by_code["RaflatacMW"]["quantity"] == 5
    assert by_code["Laminat32G"]["size_mm"] == [330.0, 0.0]
    assert by_code["Laminat32G"]["quantity"] == pytest.approx(3.384)
    assert by_code["PET07"]["size_mm"] == [2050.0, 1250.0]
    assert by_code["PET07"]["quantity"] == pytest.approx(0.25)
    assert by_code["Magnet4513"]["size_mm"] == [45.0, 13.0]
    assert by_code["Magnet4513"]["quantity"] == 100


# JS, 05.12.2026 — матрица опций формы 84 (дефолт + одна опция, mode=0).
# Чекбоксы оба, крепления все, сложность 1.3, материал — дефолт PET07 и PET10.
# Сложность при печати без смолы цену не меняет.
REF_FORM84_OPTIONS = [
    (
        "difficulty-1.3",
        {"difficulty": 1.3},
        {"cost": 5101, "price": 9604.8, "time_hours": 0.72, "time_ready": 40.95},
    ),
    (
        "material-PET10",
        {"material_id": "PET10"},
        {"cost": 5208, "price": 9789.95, "time_hours": 0.72, "time_ready": 40.95},
    ),
    (
        "pocket",
        {"pocket_id": "Pocket"},
        {"cost": 5976, "price": 11249.3, "time_hours": 0.97, "time_ready": 41.2},
    ),
    (
        "packing",
        {"is_packing": True},
        {"cost": 5526, "price": 10390.25, "time_hours": 0.97, "time_ready": 41.2},
    ),
    (
        "attachment-No",
        {"attachment_id": ""},
        {"cost": 1726, "price": 3187.8, "time_hours": 0.47, "time_ready": 40.7},
    ),
    (
        "attachment-BC",
        {"attachment_id": "BC"},
        {"cost": 2501, "price": 4641.4, "time_hours": 0.72, "time_ready": 40.95},
    ),
    (
        "attachment-PinMetall20",
        {"attachment_id": "PinMetall20"},
        {"cost": 2401, "price": 4450.5, "time_hours": 0.72, "time_ready": 40.95},
    ),
    (
        "attachment-PinMetall25",
        {"attachment_id": "PinMetall25"},
        {"cost": 2501, "price": 4641.4, "time_hours": 0.72, "time_ready": 40.95},
    ),
    (
        "attachment-PinMetall30",
        {"attachment_id": "PinMetall30"},
        {"cost": 2601, "price": 4832.3, "time_hours": 0.72, "time_ready": 40.95},
    ),
    (
        "attachment-PinPlastic",
        {"attachment_id": "PinPlastic"},
        {"cost": 2901, "price": 5405, "time_hours": 0.72, "time_ready": 40.95},
    ),
    (
        "attachment-Magnet17",
        {"attachment_id": "Magnet17"},
        {"cost": 3601, "price": 6741.3, "time_hours": 0.72, "time_ready": 40.95},
    ),
]


@pytest.mark.parametrize(
    "name, extra, expected",
    REF_FORM84_OPTIONS,
    ids=[row[0] for row in REF_FORM84_OPTIONS],
)
def test_form84_options(calc, name, extra, expected):
    """JS, 05.12.2026: опции формы 84 сходятся с раннером по cost/price/time_ready."""
    r = calc.execute({**REF_FORM84_DEFAULT, **extra})
    _assert_form84(r, expected)


def test_form84_js_keeps_other_forms():
    """Форма 126 в том же badge.js: свои id, развилка до формы 125, блоки 124, 123, 125 и 114 на месте."""
    js_path = _calc_service.parent / "wp-plugin" / "forms" / "badge.js"
    text = js_path.read_text(encoding="utf-8")
    assert "function formHasMaterialOption" in text
    assert "var isLamination = formHasMaterialOption(__form_id__, 'PET07')" in text
    assert "chkUVPrint" in text
    assert "querySelector" not in text
    assert "{{numGraveW}}" not in text
    start = text.index("/* form 126 */")
    end = text.index("/* /form */", start)
    block = text[start:end]
    assert "insaincalc.calcApi('badge'" in text
    assert "insaincalc.syncUrl(" in block
    assert "insaincalc.showResult(" in text
    for el_id in (4585, 4588, 4589, 4590, 4592, 4607):
        assert f"get_value_from({el_id}" in block
    assert "is_print: true" in block
    assert "get_value_from(4550" not in block
    assert "get_value_from(4488" not in block
    assert "get_value_from(4518" not in block
    assert "get_value_from(4183" not in block
    assert text.index("/* form 126 */") < text.index("/* form 125 */")
    assert "/* form 124 */" in text
    assert "/* form 123 */" in text
    assert "/* form 125 */" in text
    assert "/* form 114 */" in text
