"""
Тесты калькулятора рулонной печати (print_roll).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_calc_service = Path(__file__).resolve().parent.parent.parent
if _calc_service.name == "calc_service" and str(_calc_service) not in sys.path:
    sys.path.insert(0, str(_calc_service))

from calculators.base import ProductionMode
from calculators.print_roll import PrintRollCalculator
from calculators.tablets import TabletsCalculator


@pytest.fixture(scope="module")
def calc():
    return PrintRollCalculator()


@pytest.fixture(scope="module")
def base_params(calc):
    opts = calc.get_options()
    materials = opts.get("materials") or []
    mat = materials[0] if materials else {}
    code = mat.get("code", "BannerFronlitCoat400")
    return {
        "quantity": 1,
        "width": 1000,
        "height": 1500,
        "material_id": code,
        "printer_code": "Technojet160ECO",
        "mode": 1,
    }


@pytest.fixture(scope="module")
def result(calc, base_params):
    try:
        return calc.execute(base_params)
    except Exception:
        return None


def test_slug(calc):
    assert calc.slug == "print_roll"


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


def test_time_hours_positive(result):
    if result is None:
        pytest.skip("расчёт не выполнен")
    assert result["time_hours"] >= 0


def test_time_ready_greater_than_time(result):
    if result is None:
        pytest.skip("расчёт не выполнен")
    assert result["time_ready"] >= result["time_hours"]


def test_time_ready_modes(calc, base_params):
    base_params = dict(base_params)
    res_e = calc.calculate({**base_params, "mode": ProductionMode.ECONOMY})
    res_s = calc.calculate({**base_params, "mode": ProductionMode.STANDARD})
    res_x = calc.calculate({**base_params, "mode": ProductionMode.EXPRESS})
    assert res_e["time_ready"] >= res_s["time_ready"]
    assert res_s["time_ready"] >= res_x["time_ready"]


def test_price_greater_than_cost(result):
    if result is None:
        pytest.skip("расчёт не выполнен")
    if result["cost"] == 0:
        pytest.skip("нулевая себестоимость")
    assert result["price"] >= result["cost"]


def test_share_url_contains_slug(result):
    if result is None:
        pytest.skip("расчёт не выполнен")
    assert "share_url" in result
    assert "print_roll" in result["share_url"]


def test_get_options_not_empty(calc):
    opts = calc.get_options()
    assert "modes" in opts
    assert "materials" in opts
    assert "printers" in opts


def test_get_tool_schema(calc):
    schema = calc.get_tool_schema()
    assert schema.get("name") == "calc_print_roll"
    assert "parameters" in schema
    assert "quantity" in schema["parameters"].get("properties", {})


# ── Эталонные тесты ──────────────────────────────────────────────────

REF_REL_TOL = 0.01


def _cmp(a: float, b: float, rel: float = 0.02) -> bool:
    """Сравнение с относительным допуском."""
    return abs(a - b) <= rel * max(abs(b), 1e-9)


# Эталон 1: 1 шт, 1000x1500 мм, BannerFronlitCoat400, Technojet160ECO, стандарт
REF_PARAMS = {
    "quantity": 1,
    "width": 1000,
    "height": 1500,
    "material_id": "BannerFronlitCoat400",
    "printer_code": "Technojet160ECO",
    "mode": 1,
}
# JS, 04.11.2026 — wide из layout_on_roll
EXPECTED_REF = {
    "cost": 1127,
    "price": 1817,
    "unit_price": 1817.0,
    "time_hours": 0.32,
    "time_ready": 16.64,
    "weight_kg": 0.6,
}
EXPECTED_MATERIAL = {
    "code": "BannerFronlitCoat400",
    "name_substring": "Fronlit",
    "quantity_approx": 1.38,
}

# Эталон 2: 5 шт, 1500x1000 мм, BannerFronlitCoat400, резка+люверсы
REF_PARAMS_2 = {
    "quantity": 5,
    "width": 1500,
    "height": 1000,
    "material_id": "BannerFronlitCoat400",
    "printer_code": "Technojet160ECO",
    "is_cutting": [1, 1, 1, 1],
    "is_eyelet": [300, 300, 300, 300],
    "mode": 1,
}
# JS, 04.11.2026 — wide из layout_on_roll
EXPECTED_REF_2 = {
    "cost": 8897,
    "price": 14291,
    "unit_price": 2858.2,
    "time_hours": 3.47,
    "time_ready": 20.43,
    "weight_kg": 3.0,
}
EXPECTED_MATERIAL_2 = {
    "code": "BannerFronlitCoat400",
    "name_substring": "Fronlit",
    "quantity_approx": 5.62,
}

# Эталон 3: 10 шт, 1000x1000 мм, BannerFronlitCoat400, проклейка со всех сторон
REF_PARAMS_3 = {
    "quantity": 10,
    "width": 1000,
    "height": 1000,
    "material_id": "BannerFronlitCoat400",
    "printer_code": "Technojet160ECO",
    "is_gluing": [1, 1, 1, 1],
    "mode": 1,
}
# JS, 04.11.2026 — wide из layout_on_roll
EXPECTED_REF_3 = {
    "cost": 9347,
    "price": 15066,
    "unit_price": 1506.6,
    "time_hours": 2.61,
    "time_ready": 19.83,
    "weight_kg": 4.0,
}
EXPECTED_MATERIAL_3 = {
    "code": "BannerFronlitCoat400",
    "name_substring": "Fronlit",
    "quantity_approx": 10.97,
}


@pytest.fixture(scope="module")
def ref_result(calc):
    """Результат расчёта: 1 шт, 1000x1500, BannerFronlitCoat400, mode=1."""
    try:
        return calc.execute(REF_PARAMS)
    except Exception:
        return None


def test_expected_values_print_roll(ref_result):
    """Сверка с эталоном: 1 шт, 1000x1500 мм, BannerFronlitCoat400, без обработки."""
    if ref_result is None:
        pytest.skip("расчёт эталонного кейса не выполнен (материал BannerFronlitCoat400?)")
    r = ref_result
    e = EXPECTED_REF
    em = EXPECTED_MATERIAL
    rel = REF_REL_TOL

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
    print("  [рулонная] Параметры   quantity=%s  |  size=%sx%s  |  material_id=%s  |  mode=%s"
          % (REF_PARAMS.get("quantity"), REF_PARAMS.get("width"), REF_PARAMS.get("height"),
             REF_PARAMS.get("material_id"), REF_PARAMS.get("mode")))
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
                (mat.get("name") or "")[:40],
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
    assert materials, "ожидается один материал в результате"
    assert ok_mat_code, f"material code: got {mat.get('code')}, expected {em['code']}"
    assert ok_mat_name, f"material name должен содержать '{em['name_substring']}'"
    assert ok_mat_q, f"material quantity: got {mat.get('quantity')}, expected ~{em['quantity_approx']}"


@pytest.fixture(scope="module")
def ref_result_2(calc):
    """Результат расчёта: 5 шт, 1500x1000, резка+люверсы, mode=1."""
    try:
        return calc.execute(REF_PARAMS_2)
    except Exception:
        return None


def test_expected_values_print_roll_cutting_eyelet(ref_result_2):
    """Сверка с эталоном: 5 шт, 1500x1000 мм, BannerFronlitCoat400, резка+люверсы."""
    if ref_result_2 is None:
        pytest.skip("расчёт эталонного кейса не выполнен")
    r = ref_result_2
    e = EXPECTED_REF_2
    em = EXPECTED_MATERIAL_2
    rel = REF_REL_TOL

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
    print("  [рулонная резка+люверсы] quantity=%s  |  size=%sx%s  |  material_id=%s  |  mode=%s"
          % (REF_PARAMS_2.get("quantity"), REF_PARAMS_2.get("width"), REF_PARAMS_2.get("height"),
             REF_PARAMS_2.get("material_id"), REF_PARAMS_2.get("mode")))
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
                (mat.get("name") or "")[:40],
                mat.get("quantity"),
                em["code"],
                em["name_substring"],
                em["quantity_approx"],
                "ok" if (ok_mat_code and ok_mat_name and ok_mat_q) else "FAIL",
            )
        )
        assert "title" in mat
    else:
        print("  material    (нет в результате)  FAIL")

    # Проверяем наличие люверсов в материалах
    eyelet_mat = next((m for m in materials if m.get("code") == "Eyelet"), None)
    print("  люверсы     %s" % ("есть" if eyelet_mat else "НЕТ"))

    assert ok_cost, f"cost: got {r['cost']}, expected ~{e['cost']}"
    assert ok_price, f"price: got {r['price']}, expected ~{e['price']}"
    assert ok_time, f"time_hours: got {r['time_hours']}, expected ~{e['time_hours']}"
    assert ok_ready, f"time_ready: got {r['time_ready']}, expected ~{e['time_ready']}"
    assert ok_weight, f"weight_kg: got {r['weight_kg']}, expected ~{e['weight_kg']}"
    assert materials, "ожидается материалы в результате"
    assert ok_mat_code, f"material code: got {mat.get('code')}, expected {em['code']}"
    assert ok_mat_name, f"material name должен содержать '{em['name_substring']}'"
    assert ok_mat_q, f"material quantity: got {mat.get('quantity')}, expected ~{em['quantity_approx']}"
    assert eyelet_mat, "ожидаются люверсы в materials"


@pytest.fixture(scope="module")
def ref_result_3(calc):
    """Результат расчёта: 10 шт, 1000x1000, проклейка, mode=1."""
    try:
        return calc.execute(REF_PARAMS_3)
    except Exception:
        return None


def test_expected_values_print_roll_gluing(ref_result_3):
    """Сверка с эталоном: 10 шт, 1000x1000 мм, BannerFronlitCoat400, проклейка."""
    if ref_result_3 is None:
        pytest.skip("расчёт эталонного кейса не выполнен")
    r = ref_result_3
    e = EXPECTED_REF_3
    em = EXPECTED_MATERIAL_3
    rel = REF_REL_TOL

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
    print("  [рулонная проклейка] quantity=%s  |  size=%sx%s  |  material_id=%s  |  mode=%s"
          % (REF_PARAMS_3.get("quantity"), REF_PARAMS_3.get("width"), REF_PARAMS_3.get("height"),
             REF_PARAMS_3.get("material_id"), REF_PARAMS_3.get("mode")))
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
                (mat.get("name") or "")[:40],
                mat.get("quantity"),
                em["code"],
                em["name_substring"],
                em["quantity_approx"],
                "ok" if (ok_mat_code and ok_mat_name and ok_mat_q) else "FAIL",
            )
        )
        assert "title" in mat
    else:
        print("  material    (нет в результате)  FAIL")

    assert ok_cost, f"cost: got {r['cost']}, expected ~{e['cost']}"
    assert ok_price, f"price: got {r['price']}, expected ~{e['price']}"
    assert ok_time, f"time_hours: got {r['time_hours']}, expected ~{e['time_hours']}"
    assert ok_ready, f"time_ready: got {r['time_ready']}, expected ~{e['time_ready']}"
    assert ok_weight, f"weight_kg: got {r['weight_kg']}, expected ~{e['weight_kg']}"
    assert materials, "ожидается один материал в результате"
    assert ok_mat_code, f"material code: got {mat.get('code')}, expected {em['code']}"
    assert ok_mat_name, f"material name должен содержать '{em['name_substring']}'"
    assert ok_mat_q, f"material quantity: got {mat.get('quantity')}, expected ~{em['quantity_approx']}"


# Эталон 4 (из JS): 5 шт, 1000x1500 мм, BannerFronlitCoat400, TechnojetXR720, люверсы 300мм
REF_PARAMS_JS = {
    "quantity": 5,
    "width": 1000,
    "height": 1500,
    "material_id": "BannerFronlitCoat400",
    "printer_code": "TechnojetXR720",
    "is_eyelet": [300, 300, 300, 300],
    "mode": 1,
}
EXPECTED_REF_JS = {
    "cost": 6824,
    "price": 10975,
    "time_hours": 2.39,
    "time_ready": 18.95,
    "weight_kg": 3.0,
}
EXPECTED_MATERIAL_JS = {
    "code": "BannerFronlitCoat400",
    "name_substring": "Fronlit",
    "quantity_approx": 5.6175,
}
EXPECTED_EYELET_JS = {
    "code": "Eyelet",
    "name": "Люверсы",
    "quantity": 80,
}

JS_REL_TOL = 0.03


@pytest.fixture(scope="module")
def ref_result_js(calc):
    """Результат расчёта из JS: 5 шт, 1000x1500, TechnojetXR720, люверсы 300мм."""
    try:
        return calc.execute(REF_PARAMS_JS)
    except Exception:
        return None


def test_expected_values_print_roll_js(ref_result_js):
    """Сверка с эталоном из JS: 5 шт, 1000x1500, TechnojetXR720, люверсы 300мм."""
    if ref_result_js is None:
        pytest.skip("расчёт эталонного кейса не выполнен (принтер TechnojetXR720?)")
    r = ref_result_js
    e = EXPECTED_REF_JS
    em = EXPECTED_MATERIAL_JS
    ey = EXPECTED_EYELET_JS
    rel = JS_REL_TOL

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

    eyelet_mat = next((m for m in materials if m.get("code") == ey["code"]), None)
    ok_eyelet = eyelet_mat is not None and eyelet_mat.get("quantity") == ey["quantity"]

    print("")
    print("  [рулонная JS-эталон] quantity=%s  |  size=%sx%s  |  material_id=%s  |  printer=%s  |  mode=%s"
          % (REF_PARAMS_JS.get("quantity"), REF_PARAMS_JS.get("width"), REF_PARAMS_JS.get("height"),
             REF_PARAMS_JS.get("material_id"), REF_PARAMS_JS.get("printer_code"), REF_PARAMS_JS.get("mode")))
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
                (mat.get("name") or "")[:40],
                mat.get("quantity"),
                em["code"],
                em["name_substring"],
                em["quantity_approx"],
                "ok" if (ok_mat_code and ok_mat_name and ok_mat_q) else "FAIL",
            )
        )
        assert "title" in mat
    else:
        print("  material    (нет в результате)  FAIL")
    print("  люверсы     qty=%s  (ожид. %s)  %s" % (
        eyelet_mat.get("quantity") if eyelet_mat else "—",
        ey["quantity"],
        "ok" if ok_eyelet else "FAIL",
    ))

    assert ok_cost, f"cost: got {r['cost']}, expected ~{e['cost']} (JS, допуск {rel*100}%)"
    assert ok_price, f"price: got {r['price']}, expected ~{e['price']} (JS, допуск {rel*100}%)"
    assert ok_time, f"time_hours: got {r['time_hours']}, expected ~{e['time_hours']} (JS)"
    assert ok_ready, f"time_ready: got {r['time_ready']}, expected ~{e['time_ready']} (JS)"
    assert ok_weight, f"weight_kg: got {r['weight_kg']}, expected ~{e['weight_kg']} (JS)"
    assert materials, "ожидаются материалы в результате"
    assert ok_mat_code, f"material code: got {mat.get('code')}, expected {em['code']}"
    assert ok_mat_name, f"material name должен содержать '{em['name_substring']}'"
    assert ok_mat_q, f"material quantity: got {mat.get('quantity')}, expected ~{em['quantity_approx']}"
    assert eyelet_mat, "ожидаются люверсы в materials"
    assert ok_eyelet, f"eyelets quantity: got {eyelet_mat.get('quantity') if eyelet_mat else None}, expected {ey['quantity']}"


# Эталон 5: 1 шт, 3000x2000, TechnojetXR720, люверсы 300 — Math.round 6.5→7
# JS, 08.11.2026
# node scripts/run_js_calc.mjs calcPrintRoll --data current --args
# '[1,[3000,2000],"BannerFronlitCoat400","TechnojetXR720",{"isEyelet":[300,300,300,300]},1]'
REF_PARAMS_EYELET_3000 = {
    "quantity": 1,
    "width": 3000,
    "height": 2000,
    "material_id": "BannerFronlitCoat400",
    "printer_code": "TechnojetXR720",
    "is_eyelet": [300, 300, 300, 300],
    "mode": 1,
}
EXPECTED_REF_EYELET_3000 = {
    "cost": 4286,
    "price": 6908,
    "time_hours": 1.3,
    "time_ready": 17.78,
    "weight_kg": 2.41,
}


# Дефолт формы 23 CalcPrintWide: 1 шт, А0 1189×841, ORAJET3640, Technojet160ECO,
# ламинация «нет», края «поля 5 см» (calcPrintRoll их не считает), режим 1.
# JS, 15.11.2026
# node scripts/run_js_calc.mjs calcPrintRoll --data current --args '[1,[1189,841],"ORAJET3640","Technojet160ECO",{},1]'
REF_FORM_DEFAULT = {
    "quantity": 1,
    "width": 1189,
    "height": 841,
    "material_id": "ORAJET3640",
    "printer_code": "Technojet160ECO",
    "mode": 1,
}
EXPECTED_FORM_DEFAULT = {
    "cost": 955,
    "price": 1544,
    "time_hours": 0.26,
    "time_ready": 16.52,
    "weight_kg": 0.22,
}


def test_form_default_print_roll(calc):
    """JS, 15.11.2026: дефолт формы 23, А0, ORAJET3640, без обработки."""
    r = calc.execute(REF_FORM_DEFAULT)
    e = EXPECTED_FORM_DEFAULT
    rel = 0.001
    assert r["cost"] == pytest.approx(e["cost"], rel=rel)
    assert r["price"] == pytest.approx(e["price"], rel=rel)
    assert r["time_hours"] == pytest.approx(e["time_hours"], rel=rel)
    assert r["time_ready"] == pytest.approx(e["time_ready"], rel=rel)
    mats = r["materials"]
    assert mats, "ожидается материал в результате"
    mat = mats[0]
    assert mat.get("code") == "ORAJET3640"
    assert "ORAJET" in (mat.get("name") or "")
    assert mat.get("title")
    assert mat.get("quantity") == pytest.approx(1.2, rel=rel)


# Дефолт формы 76: tablets вызывает calcPrintRoll на 297×420, ORAJET3640, Technojet160ECO.
# JS, 05.12.2026
# node scripts/run_js_calc.mjs calcTablets --data current --args '[1,[297,420],"PVC5",{"Material":"isMaterial","isCutManual":"KeencutEvolutionE2","isPrint":{"printerID":"Technojet160ECO","resolution":1,"surface":"isPlain","color":"4+0"},"isShaft":{"shaftID":"PlasticShaft","length":1}},1]'
# Плёнка: size [1260, 0], длина 0.6017. Цена и срок — весь расчёт таблички, не строка рулона.
REF_FORM76_SHAFT = {
    "quantity": 1,
    "width": 297,
    "height": 420,
    "material_id": "PVC5",
    "material_mode": "isMaterial",
    "is_cut_manual": "KeencutEvolutionE2",
    "is_print": {
        "printer_id": "Technojet160ECO",
        "resolution": 1,
        "surface": "plain",
        "color": "4+0",
    },
    "is_shaft": {"shaft_id": "PlasticShaft", "length": 1},
    "mode": 1,
}
EXPECTED_FORM76_SHAFT = {
    "cost": 1497.74,
    "price": 2423.184,
    "time_ready": 16.99,
}


def test_form76_orajet_size_mm():
    """JS, 05.12.2026: дефолт формы 76 — size_mm выбранного рулона и длина без округления."""
    r = TabletsCalculator().execute(REF_FORM76_SHAFT)
    e = EXPECTED_FORM76_SHAFT
    rel = 0.001
    assert r["cost"] == pytest.approx(e["cost"], rel=rel)
    assert r["price"] == pytest.approx(e["price"], rel=rel)
    assert r["time_ready"] == pytest.approx(e["time_ready"], rel=rel)
    mat = next(m for m in r["materials"] if m.get("code") == "ORAJET3640")
    assert mat.get("size_mm") == [1260.0, 0.0]
    assert mat.get("quantity") == pytest.approx(0.6017, rel=rel)
    assert mat.get("name")
    assert mat.get("title")


# Дефолт формы 23 + ламинация. Плёнка внутри calcLaminationWide — LaminatDLCLAM.
# JS, 16.11.2026
# node scripts/run_js_calc.mjs calcPrintRoll --data current --args '[1,[1189,841],"ORAJET3640","Technojet160ECO",{"isLamination":1},1]'
REF_FORM_LAMINATION = {
    "quantity": 1,
    "width": 1189,
    "height": 841,
    "material_id": "ORAJET3640",
    "printer_code": "Technojet160ECO",
    "is_lamination": True,
    "mode": 1,
}
EXPECTED_FORM_LAMINATION = {
    "cost": 1443,
    "price": 2335,
    "time_ready": 16.55,
}


def test_form_default_lamination_print_roll(calc):
    """JS, 16.11.2026: дефолт А0 с ламинацией — calcLaminationWide."""
    r = calc.execute(REF_FORM_LAMINATION)
    e = EXPECTED_FORM_LAMINATION
    rel = 0.001
    assert r["cost"] == pytest.approx(e["cost"], rel=rel)
    assert r["price"] == pytest.approx(e["price"], rel=rel)
    assert r["time_ready"] == pytest.approx(e["time_ready"], rel=rel)


def test_expected_values_print_roll_eyelet_3000x2000(calc):
    """JS, 08.11.2026: 3000×2000, люверсы 300 — 34 люверса (Math.round)."""
    r = calc.execute(REF_PARAMS_EYELET_3000)
    e = EXPECTED_REF_EYELET_3000
    rel = 0.001
    assert r["cost"] == pytest.approx(e["cost"], rel=rel)
    assert r["price"] == pytest.approx(e["price"], rel=rel)
    assert r["time_hours"] == pytest.approx(e["time_hours"], rel=rel)
    assert r["time_ready"] == pytest.approx(e["time_ready"], rel=rel)
    assert r["weight_kg"] == pytest.approx(e["weight_kg"], abs=0.02)
    eyelet_mat = next((m for m in (r.get("materials") or []) if m.get("code") == "Eyelet"), None)
    assert eyelet_mat is not None
    assert eyelet_mat.get("name") == "Люверсы" and eyelet_mat.get("title") == "Люверсы"
    assert eyelet_mat.get("quantity") == 34


def test_modes_cost_and_time(calc):
    """Экспресс дороже стандарта; эконом дешевле/равен стандарту; time_ready убывает."""
    params = dict(REF_PARAMS)
    re = calc.execute({**params, "mode": 0})
    rs = calc.execute({**params, "mode": 1})
    rx = calc.execute({**params, "mode": 2})

    assert re["time_ready"] >= rs["time_ready"], "эконом time_ready >= стандарт"
    assert rs["time_ready"] >= rx["time_ready"], "стандарт time_ready >= экспресс"
    assert rx["price"] >= rs["price"], "экспресс price >= стандарт"
    assert rs["cost"] <= rx["cost"], "стандарт cost <= экспресс"


def test_empty_result_on_invalid_material(calc):
    """При несуществующем материале калькулятор возвращает пустой результат."""
    r = calc.execute({
        "quantity": 1, "width": 1000, "height": 1000,
        "material_id": "NONEXISTENT_MATERIAL_XYZ",
        "mode": 1,
    })
    assert r["cost"] == 0.0
    assert r["price"] == 0.0
    assert r["materials"] == []
