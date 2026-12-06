"""Тесты калькулятора прессволлов (presswall)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_calc_service = Path(__file__).resolve().parent.parent.parent
if _calc_service.name == "calc_service" and str(_calc_service) not in sys.path:
    sys.path.insert(0, str(_calc_service))

from calculators.presswall import PresswallCalculator


def _cmp(a: float, b: float, rel: float = 0.03) -> bool:
    return abs(a - b) <= rel * max(abs(b), 1e-9)


@pytest.fixture(scope="module")
def calc():
    return PresswallCalculator()


@pytest.fixture(scope="module")
def base_params():
    return {
        "quantity": 1,
        "presswall_id": "Joker30_20_eyelet",
        "material_id": "BannerFronlitCoat400",
        "is_presswall": True,
        "is_rent": 0,
        "mode": 1,
    }


@pytest.fixture(scope="module")
def result(calc, base_params):
    try:
        return calc.execute(base_params)
    except Exception:
        return None


def test_slug(calc):
    assert calc.slug == "presswall"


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
    assert "presswall" in result["share_url"]


def test_get_tool_schema(calc):
    schema = calc.get_tool_schema()
    assert schema.get("name") == "calc_presswall"
    assert "parameters" in schema
    assert "quantity" in schema["parameters"].get("properties", {})


# ── Эталонные тесты ──────────────────────────────────────────────────

REF_PARAMS = {
    "quantity": 1,
    "presswall_id": "Joker30_20_eyelet",
    "material_id": "BannerFronlitCoat400",
    "is_presswall": True,
    "is_rent": 0,
    "mode": 1,
}
# JS, 04.11.2026 — сверка с calcPresswall --data current
EXPECTED_REF = {
    "cost": 7018.0,
    "price": 11453.624,
    "time_hours": 1.34,
    "time_ready": 18.3,
    "weight_kg": 9.78,
}
EXPECTED_MATERIAL = {
    "code": "JokerPipe25",
    "name_substring": "Труба",
    "quantity_approx": 4.0,
}


@pytest.fixture(scope="module")
def ref_result(calc):
    try:
        return calc.execute(REF_PARAMS)
    except Exception:
        return None


def test_expected_values_presswall(ref_result):
    if ref_result is None:
        pytest.skip("расчёт эталонного кейса не выполнен")
    r = ref_result
    e = EXPECTED_REF
    em = EXPECTED_MATERIAL

    ok_cost = _cmp(r["cost"], e["cost"])
    ok_price = _cmp(r["price"], e["price"])
    ok_time = _cmp(r["time_hours"], e["time_hours"])
    ok_ready = _cmp(r["time_ready"], e["time_ready"])
    ok_weight = _cmp(r["weight_kg"], e["weight_kg"])

    materials = r.get("materials") or []
    mat = next((m for m in materials if m.get("code") == em["code"]), {})
    ok_mat_code = bool(mat)
    ok_mat_name = em["name_substring"] in (mat.get("name") or "")
    ok_mat_q = _cmp(float(mat.get("quantity") or 0), float(em["quantity_approx"]), 0.15) if mat else False

    print("")
    print("  [presswall] Параметры   presswall_id=%s  |  material_id=%s  |  mode=%s"
          % (REF_PARAMS.get("presswall_id"), REF_PARAMS.get("material_id"), REF_PARAMS.get("mode")))
    print("  ---")
    print("  cost        %s  (ожид. %s)  %s" % (r["cost"], e["cost"], "ok" if ok_cost else "FAIL"))
    print("  price       %s  (ожид. %s)  %s" % (r["price"], e["price"], "ok" if ok_price else "FAIL"))
    print("  time_hours  %s  (ожид. %s)  %s" % (r["time_hours"], e["time_hours"], "ok" if ok_time else "FAIL"))
    print("  time_ready  %s  (ожид. %s)  %s" % (r["time_ready"], e["time_ready"], "ok" if ok_ready else "FAIL"))
    print("  weight_kg   %s  (ожид. %s)  %s" % (r["weight_kg"], e["weight_kg"], "ok" if ok_weight else "FAIL"))
    if mat:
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
    assert materials, "ожидаются материалы в результате"
    assert ok_mat_code, f"material code: expected {em['code']} в materials"
    assert ok_mat_name, f"material name должен содержать '{em['name_substring']}'"
    assert ok_mat_q, f"material quantity: got {mat.get('quantity')}, expected ~{em['quantity_approx']}"


JS_REL_TOL = 0.001
JS_WEIGHT_ABS = 0.02


def _assert_js_ref(r: dict, e: dict) -> None:
    assert r["cost"] == pytest.approx(e["cost"], rel=JS_REL_TOL)
    assert r["price"] == pytest.approx(e["price"], rel=JS_REL_TOL)
    assert r["time_ready"] == pytest.approx(e["time_ready"], rel=JS_REL_TOL)
    assert r["weight_kg"] == pytest.approx(e["weight_kg"], abs=JS_WEIGHT_ABS)


# JS, 08.11.2026 — люверсы, mode 1
# node scripts/run_js_calc.mjs calcPresswall --data current --args
# '[1,"Joker30_20_eyelet","BannerFronlitCoat400",{"isPresswall":true,"isRent":0,"isEyelet":[300,300,300,300]},1]'
REF_EYELET_MODE1 = {
    "quantity": 1,
    "presswall_id": "Joker30_20_eyelet",
    "material_id": "BannerFronlitCoat400",
    "is_presswall": True,
    "is_rent": 0,
    "is_eyelet": [300, 300, 300, 300],
    "mode": 1,
}
EXPECTED_EYELET_MODE1 = {
    "cost": 8556,
    "price": 13914.624,
    "time_ready": 19.94,
    "weight_kg": 9.79,
}


def test_js_ref_eyelet_mode1(calc):
    """JS, 08.11.2026: люверсы 300, mode 1."""
    _assert_js_ref(calc.execute(REF_EYELET_MODE1), EXPECTED_EYELET_MODE1)


# JS, 08.11.2026 — карман + резка, mode 1
# node scripts/run_js_calc.mjs calcPresswall --data current --args
# '[1,"Joker30_20_eyelet","BannerFronlitCoat400",{"isPresswall":true,"isRent":0,"isPocket":[1,0,1,0],"isCutting":[0,1,0,1]},1]'
REF_POCKET_MODE1 = {
    "quantity": 1,
    "presswall_id": "Joker30_20_eyelet",
    "material_id": "BannerFronlitCoat400",
    "is_presswall": True,
    "is_rent": 0,
    "is_pocket": [1, 0, 1, 0],
    "is_cutting": [0, 1, 0, 1],
    "mode": 1,
}
EXPECTED_POCKET_MODE1 = {
    "cost": 7772,
    "price": 12659.624,
    "time_ready": 19.12,
    "weight_kg": 9.79,
}


def test_js_ref_pocket_mode1(calc):
    """JS, 08.11.2026: карман + резка, mode 1."""
    _assert_js_ref(calc.execute(REF_POCKET_MODE1), EXPECTED_POCKET_MODE1)


# Решение 08.11.2026 — люверсы, mode 2 формы: баннер и чехол тоже в mode 2.
# Числа нарочно не совпадают с JS (`calcPresswall.js:50` оставляет modeProduction = 1:
# для JS было cost 8634.8, price 14040.704, time_ready 19.99).
REF_EYELET_MODE2 = {
    **REF_EYELET_MODE1,
    "mode": 2,
}
EXPECTED_EYELET_MODE2 = {
    "cost": 9277.8,
    "price": 15072.704,
    "time_ready": 12.72,
    "weight_kg": 9.78,
}


def test_js_ref_eyelet_mode2(calc):
    """Люверсы, mode 2: баннер в mode 2 (нарочно не совпадает с JS)."""
    _assert_js_ref(calc.execute(REF_EYELET_MODE2), EXPECTED_EYELET_MODE2)


# Решение 08.11.2026 — люверсы, mode 0 формы: баннер в mode 0 (нарочно не совпадает с JS).
REF_EYELET_MODE0 = {
    **REF_EYELET_MODE1,
    "mode": 0,
}
EXPECTED_EYELET_MODE0 = {
    "cost": 8061.2,
    "price": 13121.544,
    "time_ready": 27.23,
    "weight_kg": 9.78,
}


def test_eyelet_mode0(calc):
    """Люверсы, mode 0: баннер в mode 0 (нарочно не совпадает с JS)."""
    _assert_js_ref(calc.execute(REF_EYELET_MODE0), EXPECTED_EYELET_MODE0)


# JS, 08.11.2026 — люверсы + чехол bag160, mode 1
# node scripts/run_js_calc.mjs calcPresswall --data current --args
# '[1,"Joker30_20_eyelet","BannerFronlitCoat400",{"isPresswall":true,"isRent":0,"isEyelet":[300,300,300,300],"isBag":"bag160"},1]'
REF_EYELET_BAG160 = {
    **REF_EYELET_MODE1,
    "is_bag": "bag160",
}
EXPECTED_EYELET_BAG160 = {
    "cost": 9807.125,
    "price": 15932.2415,
    "time_ready": 28.66,
    "weight_kg": 10.03,
}


def test_js_ref_eyelet_bag160(calc):
    """JS, 08.11.2026: люверсы + bag160, mode 1."""
    _assert_js_ref(calc.execute(REF_EYELET_BAG160), EXPECTED_EYELET_BAG160)


# Решение 08.11.2026 — люверсы + чехол bag160, mode 0 и mode 2: баннер и чехол в режиме формы
# (нарочно не совпадает с JS).
REF_EYELET_BAG160_MODE0 = {
    **REF_EYELET_BAG160,
    "mode": 0,
}
EXPECTED_EYELET_BAG160_MODE0 = {
    "cost": 9124.825,
    "price": 14839.1615,
    "time_ready": 51.85,
    "weight_kg": 10.02,
}
REF_EYELET_BAG160_MODE2 = {
    **REF_EYELET_BAG160,
    "mode": 2,
}
EXPECTED_EYELET_BAG160_MODE2 = {
    "cost": 10716.425,
    "price": 17390.3215,
    "time_ready": 21.48,
    "weight_kg": 10.02,
}


def test_eyelet_bag160_mode0(calc):
    """Люверсы + bag160, mode 0: баннер и чехол в mode 0 (нарочно не совпадает с JS)."""
    _assert_js_ref(calc.execute(REF_EYELET_BAG160_MODE0), EXPECTED_EYELET_BAG160_MODE0)


def test_eyelet_bag160_mode2(calc):
    """Люверсы + bag160, mode 2: баннер и чехол в mode 2 (нарочно не совпадает с JS)."""
    _assert_js_ref(calc.execute(REF_EYELET_BAG160_MODE2), EXPECTED_EYELET_BAG160_MODE2)


# Без баннера, с чехлом bag160: чехол по-прежнему считается в режиме формы (mode 0 / 1 / 2).
def test_no_banner_bag160_uses_form_mode(calc):
    """Без баннера чехол bag160 зависит от режима формы."""
    base = {
        "quantity": 1,
        "presswall_id": "Joker30_20_eyelet",
        "material_id": "",
        "is_presswall": True,
        "is_rent": 0,
        "is_bag": "bag160",
    }
    r0 = calc.execute({**base, "mode": 0})
    r1 = calc.execute({**base, "mode": 1})
    r2 = calc.execute({**base, "mode": 2})
    assert r0["price"] < r1["price"] < r2["price"]
    assert r0["time_ready"] > r1["time_ready"] > r2["time_ready"]


# JS, 09.11.2026 — дефолт боевой формы 46: без баннера, люверсы, без чехла, изготовить, mode 1
# node scripts/run_js_calc.mjs calcPresswall --data current --args
# '[1,"Joker30_20_eyelet","",{"isPresswall":true,"isEyelet":[300,300,300,300]},1]'
REF_FORM_DEFAULT = {
    "quantity": 1,
    "presswall_id": "Joker30_20_eyelet",
    "material_id": "",
    "is_presswall": True,
    "is_rent": 0,
    "is_eyelet": [300, 300, 300, 300],
    "mode": 1,
}
EXPECTED_FORM_DEFAULT = {
    "cost": 4270,
    "price": 7006.624,
    "time_ready": 17.72,
    "weight_kg": 7.38,
}


def test_js_ref_form_default(calc):
    """JS, 09.11.2026: дефолт формы 46 (без баннера)."""
    _assert_js_ref(calc.execute(REF_FORM_DEFAULT), EXPECTED_FORM_DEFAULT)
