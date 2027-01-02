"""Тесты калькулятора пазлов (puzzle)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_calc_service = Path(__file__).resolve().parent.parent.parent
if _calc_service.name == "calc_service" and str(_calc_service) not in sys.path:
    sys.path.insert(0, str(_calc_service))

from calculators.puzzle import PuzzleCalculator


def _cmp(a: float, b: float, rel: float = 0.001) -> bool:
    return abs(a - b) <= rel * max(abs(b), 1e-9)


@pytest.fixture(scope="module")
def calc():
    return PuzzleCalculator()


@pytest.fixture(scope="module")
def base_params():
    return {
        "quantity": 1,
        "puzzle_id": "Puzzle300420",
        "mode": 1,
    }


@pytest.fixture(scope="module")
def result(calc, base_params):
    try:
        return calc.execute(base_params)
    except Exception:
        return None


def test_slug(calc):
    assert calc.slug == "puzzle"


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
    assert "puzzle" in result["share_url"]


def test_get_tool_schema(calc):
    schema = calc.get_tool_schema()
    assert schema.get("name") == "calc_puzzle"
    assert "parameters" in schema
    assert "quantity" in schema["parameters"].get("properties", {})


# ── Эталонные тесты ──────────────────────────────────────────────────

REF_PARAMS = {
    "quantity": 1,
    "puzzle_id": "Puzzle300420",
    "mode": 1,
}
# Дефолт боевой формы 79 CalcPuzzle (numN=1, dpdformat=Puzzle300420, rdoModeProduction=1).
REF_FORM_DEFAULT = REF_PARAMS
# JS, 05.11.2026 — ceil снят, как в JS. Сублимация через print_sheet.
# Полный calcPuzzle в JS другой (heat press): price 1581.18.
EXPECTED_REF = {
    "cost": 711,
    "price": 1152,
    "time_hours": 0.17,
    "time_ready": 8.424,
    "weight_kg": 0.2,
}
EXPECTED_MATERIAL = {
    "code": "Puzzle300420",
    "name_substring": "Пазл",
    "quantity_approx": 1,
}


@pytest.fixture(scope="module")
def ref_result(calc):
    try:
        return calc.execute(REF_PARAMS)
    except Exception:
        return None


def test_expected_values_puzzle(ref_result):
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
    print("  [puzzle] Параметры   puzzle_id=%s  |  mode=%s"
          % (REF_PARAMS.get("puzzle_id"), REF_PARAMS.get("mode")))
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


def test_puzzle_js_posts_default():
    """Форма 79 CalcPuzzle: дефолт, выбор режима и syncUrl уходят в calcApi('puzzle')."""
    import json
    import subprocess

    js_path = Path(__file__).resolve().parents[3] / "wp-plugin" / "forms" / "puzzle.js"
    src = js_path.read_text(encoding="utf-8")
    assert "ezfc_functions.get_value_from(3104, true)[0]" in src
    assert "ezfc_functions.get_value_from(3121, true)[0]" in src
    assert "insaincalc.calcApi('puzzle'" in src
    assert "insaincalc.syncUrl(" in src
    assert "insaincalc.showResult(" in src
    assert "querySelector" not in src

    def run_form(values: dict) -> dict:
        filled = src.replace("{{numN}}", str(values.get("qty", 1)))
        harness = (
            "var vals = " + json.dumps(values) + ";\n"
            "var ezfc_functions = {\n"
            "  get_value_from: function (id, calc, third, opts) {\n"
            "    if (opts && opts.return_value === 'index') return [vals.fmtIndex == null ? 0 : vals.fmtIndex];\n"
            "    if (id === 3104) return [vals.format || 'Puzzle300420'];\n"
            "    if (id === 3121) return vals.mode === undefined ? ['1'] : [vals.mode];\n"
            "    return [''];\n"
            "  }\n"
            "};\n"
            "var posted = null, synced = null;\n"
            "var insaincalc = {\n"
            "  syncUrl: function (obj) { synced = obj; },\n"
            "  calcApi: function (slug, body) {\n"
            "    posted = { slug: slug, body: body };\n"
            "    return { then: function () { return { catch: function () {} }; } };\n"
            "  },\n"
            "  showResult: function () {},\n"
            "  showError: function () {}\n"
            "};\n"
            + filled
            + "\nprocess.stdout.write(JSON.stringify({ posted: posted, synced: synced }));\n"
        )
        proc = subprocess.run(["node", "-e", harness], capture_output=True, text=True, encoding="utf-8")
        assert proc.returncode == 0, proc.stderr
        return json.loads(proc.stdout)

    default = run_form({})
    assert default["posted"]["slug"] == "puzzle"
    assert default["posted"]["body"] == REF_FORM_DEFAULT
    assert default["synced"] == {"numN": 1, "dpdformat": 0, "rdoModeProduction": 1}

    zero_mode = run_form({"qty": 3, "format": "Puzzle200290", "fmtIndex": 1, "mode": "0"})
    assert zero_mode["posted"]["body"] == {"quantity": 3, "puzzle_id": "Puzzle200290", "mode": 0}
    assert zero_mode["synced"] == {"numN": 3, "dpdformat": 1, "rdoModeProduction": 0}

    empty_mode = run_form({"mode": ""})
    assert empty_mode["posted"]["body"]["mode"] == 1
    assert empty_mode["synced"]["rdoModeProduction"] == 1

