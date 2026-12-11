"""Тесты калькулятора акриловых медалей (acrylic_medals) и JS формы."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

_calc_service = Path(__file__).resolve().parent.parent.parent
if _calc_service.name == "calc_service" and str(_calc_service) not in sys.path:
    sys.path.insert(0, str(_calc_service))

import materials as materials_pkg
from calculators.acrylic_medals import AcrylicMedalsCalculator
from common.acrylic_layers import calc_acrylic_layers
from common.process_tools import calc_sew_ribbon

ROOT = _calc_service.parent
FORM_JS_PATH = ROOT / "wp-plugin" / "forms" / "acrylic_medals.js"

# Дефолт формы CalcAcrylicMedals (для сверки test_wp_plugin_forms.py и API)
REF_FORM_DEFAULT = {
    "quantity": 10,
    "shape": "circle",
    "width_mm": 70,
    "height_mm": 70,
    "material_id": "AcrylTrans3",
    "decor": "uv_front",
    "two_layers": False,
    "ribbon_id": "RibbonV2WBLR",
    "mode": 1,
}

EXPECTED_REF_10 = {
    "cost": 1786.0,
    "price": 2879.0,
    "unit_price": 287.9,
    "time_hours": 0.96,
    "time_ready": 32.96,
    "weight_kg": 0.21,
}

REF_QTY_100 = {**REF_FORM_DEFAULT, "quantity": 100}

EXPECTED_REF_100 = {
    "cost": 9964.0,
    "price": 16132.0,
    "unit_price": 161.32,
    "time_hours": 4.9,
    "time_ready": 36.9,
    "weight_kg": 2.15,
}


@pytest.fixture(scope="module")
def calc() -> AcrylicMedalsCalculator:
    return AcrylicMedalsCalculator()


def test_slug_and_schemas(calc: AcrylicMedalsCalculator):
    assert calc.slug == "acrylic_medals"

    param_schema = calc.get_param_schema()
    assert param_schema["slug"] == "acrylic_medals"
    assert len(param_schema["params"]) >= 12

    options = calc.get_options()
    assert {s["value"] for s in options["shapes"]} == {"circle", "custom"}
    assert len(options["materials"]) == 4
    assert len(options["top_materials"]) == 6
    assert len(options["decors"]) == 5
    assert len(options["top_decors"]) == 3
    assert len(options["ribbons"]) == 30
    assert len(options["modes"]) == 3

    tool_schema = calc.get_tool_schema()
    assert tool_schema["name"] == "calc_acrylic_medals"
    props = tool_schema["parameters"]["properties"]
    for key in (
        "quantity",
        "shape",
        "width_mm",
        "height_mm",
        "material_id",
        "decor",
        "two_layers",
        "top_material_id",
        "top_decor",
        "top_width_mm",
        "top_height_mm",
        "ribbon_id",
        "mode",
    ):
        assert key in props


@pytest.mark.parametrize(
    "params, expected",
    [
        (REF_FORM_DEFAULT, EXPECTED_REF_10),
        (REF_QTY_100, EXPECTED_REF_100),
    ],
)
def test_reference_qty_10_and_100(calc: AcrylicMedalsCalculator, params, expected):
    r = calc.execute(params)
    for key in ("cost", "price", "unit_price", "time_hours", "time_ready", "weight_kg", "materials", "share_url"):
        assert key in r
    assert "acrylic_medals" in r["share_url"]
    assert r["price"] >= r["cost"]
    assert r["cost"] == pytest.approx(expected["cost"], rel=1e-4)
    assert r["price"] == pytest.approx(expected["price"], rel=1e-4)
    assert r["unit_price"] == pytest.approx(expected["unit_price"], rel=1e-4)
    assert r["time_hours"] == pytest.approx(expected["time_hours"], rel=1e-4)
    assert r["time_ready"] == pytest.approx(expected["time_ready"], rel=1e-4)
    assert r["weight_kg"] == pytest.approx(expected["weight_kg"], rel=1e-2)
    for m in r["materials"]:
        assert "code" in m and "name" in m and "title" in m


def test_circle_vs_custom_shape(calc: AcrylicMedalsCalculator):
    r_circle = calc.execute({**REF_FORM_DEFAULT, "ribbon_id": None})
    r_custom = calc.execute({**REF_FORM_DEFAULT, "shape": "custom", "ribbon_id": None})
    # У прямоугольника 70×70 длина реза 280 мм > π·70 ≈ 219.91 мм
    assert r_custom["cost"] > r_circle["cost"]
    assert r_custom["price"] > r_circle["price"]


def test_one_vs_two_layers(calc: AcrylicMedalsCalculator):
    r_one = calc.execute({**REF_FORM_DEFAULT, "ribbon_id": None})
    r_two = calc.execute(
        {
            **REF_FORM_DEFAULT,
            "two_layers": True,
            "top_material_id": "AcrylWhite3",
            "top_width_mm": 50,
            "top_height_mm": 50,
            "ribbon_id": None,
        }
    )
    assert r_two["cost"] > r_one["cost"]
    assert r_two["price"] > r_one["price"]
    codes = {m["code"] for m in r_two["materials"]}
    assert {"AcrylTrans3", "AcrylWhite3"}.issubset(codes)


def test_all_decor_variants(calc: AcrylicMedalsCalculator):
    base = {**REF_FORM_DEFAULT, "ribbon_id": None}
    r_none = calc.execute({**base, "decor": "none"})
    r_front = calc.execute({**base, "decor": "uv_front"})
    r_back = calc.execute({**base, "decor": "uv_back"})
    r_both = calc.execute({**base, "decor": "uv_both"})
    r_grave = calc.execute({**base, "decor": "grave"})

    assert r_none["cost"] > 0
    assert r_none["cost"] < r_front["cost"]
    assert r_none["price"] < r_front["price"]
    assert r_front["cost"] == pytest.approx(r_back["cost"])
    assert r_front["price"] == pytest.approx(r_back["price"])
    assert r_both["cost"] > r_front["cost"]
    assert r_both["price"] > r_front["price"]
    assert r_grave["cost"] > 0
    assert r_grave["price"] > r_grave["cost"]


@pytest.mark.parametrize("qty", [10, 50, 100])
@pytest.mark.parametrize("decor", ["none", "uv_front", "uv_both", "grave"])
def test_two_layers_always_more_expensive_than_one_layer(
    calc: AcrylicMedalsCalculator, qty: int, decor: str
):
    r_one = calc.execute(
        {
            **REF_FORM_DEFAULT,
            "quantity": qty,
            "decor": decor,
            "two_layers": False,
        }
    )
    for top_decor in ("none", "uv_front", "grave"):
        r_two = calc.execute(
            {
                **REF_FORM_DEFAULT,
                "quantity": qty,
                "decor": decor,
                "two_layers": True,
                "top_material_id": "AcrylWhite3",
                "top_decor": top_decor,
                "top_width_mm": 50,
                "top_height_mm": 50,
            }
        )
        assert r_two["price"] > r_one["price"], f"qty={qty}, decor={decor}, top_decor={top_decor}"
        assert r_two["cost"] > r_one["cost"], f"qty={qty}, decor={decor}, top_decor={top_decor}"


@pytest.mark.parametrize(
    "top_mat, expected_title",
    [
        ("ZENOMARKLASER", "Двухслойный пластик ZENOMARK 1.5мм"),
        ("ROWMARKLASERMAX", "Двухслойный пластик ROWMARK 1.6мм"),
    ],
)
def test_double_plastic_top_layer_with_engraving(
    calc: AcrylicMedalsCalculator, top_mat: str, expected_title: str
):
    r_one = calc.execute(
        {
            **REF_FORM_DEFAULT,
            "quantity": 50,
            "decor": "uv_both",
            "two_layers": False,
        }
    )
    r_two = calc.execute(
        {
            **REF_FORM_DEFAULT,
            "quantity": 50,
            "decor": "uv_both",
            "two_layers": True,
            "top_material_id": top_mat,
            "top_decor": "grave",
            "top_width_mm": 50,
            "top_height_mm": 50,
        }
    )
    assert r_two["price"] > r_one["price"]
    assert r_two["cost"] > r_one["cost"]
    by_code = {m["code"]: m for m in r_two["materials"]}
    assert {"AcrylTrans3", top_mat, "RibbonV2WBLR"}.issubset(by_code)
    assert by_code[top_mat]["title"] == expected_title
    for m in r_two["materials"]:
        assert m["code"] not in m["title"]
        assert m["code"] not in m["name"]


def test_without_ribbon_matches_calc_acrylic_layers(calc: AcrylicMedalsCalculator):
    r_medal = calc.execute({**REF_FORM_DEFAULT, "ribbon_id": None})
    layers_res = calc_acrylic_layers(
        10,
        [
            {
                "materialID": "AcrylTrans3",
                "size": [70, 70],
                "isTop": False,
                "options": {
                    "isCutLaser": {"len_cut": math.pi * 70},
                    "isUVPrint": {"size": [70, 70]},
                },
            }
        ],
        mode=1,
        strict=True,
    )
    assert r_medal["cost"] == pytest.approx(layers_res.cost)
    assert r_medal["price"] == pytest.approx(layers_res.price)
    assert [m["code"] for m in r_medal["materials"]] == [m["code"] for m in layers_res.materials]

    # "" и "none" также работают как вариант без ленты
    assert calc.execute({**REF_FORM_DEFAULT, "ribbon_id": "none"})["cost"] == pytest.approx(r_medal["cost"])
    assert calc.execute({**REF_FORM_DEFAULT, "ribbon_id": ""})["cost"] == pytest.approx(r_medal["cost"])


def test_universal_and_printed_ribbons_cost_time_weight(calc: AcrylicMedalsCalculator):
    # Универсальная лента RibbonV2WBLR: cost=20, weight=4 г
    base_no_ribbon_100 = calc.execute({**REF_QTY_100, "ribbon_id": None})
    univ_100 = calc.execute({**REF_QTY_100, "ribbon_id": "RibbonV2WBLR"})
    assert univ_100["cost"] == pytest.approx(base_no_ribbon_100["cost"] + 20 * 100)
    assert univ_100["time_hours"] == pytest.approx(base_no_ribbon_100["time_hours"])
    assert univ_100["weight_kg"] - base_no_ribbon_100["weight_kg"] == pytest.approx(0.4, abs=0.02)

    # Лента с печатью Inari на границе ступени (9 шт -> 121 руб/шт, 10 шт -> 96 руб/шт) + SewRibbon
    for qty, expected_unit_cost in ((9, 121.0), (10, 96.0)):
        base_r = calc.execute({**REF_FORM_DEFAULT, "quantity": qty, "ribbon_id": None})
        print_r = calc.execute({**REF_FORM_DEFAULT, "quantity": qty, "ribbon_id": "RibbonPrintSatin20_40"})
        sew = calc_sew_ribbon(qty, mode=1)
        assert materials_pkg.ribbon.get("RibbonPrintSatin20_40").get_cost(qty) == pytest.approx(expected_unit_cost)
        assert print_r["cost"] == pytest.approx(base_r["cost"] + expected_unit_cost * qty + sew.cost)
        assert print_r["time_hours"] > base_r["time_hours"]

    # Блэкаут 25 мм (weight=7.4 г/шт): на 100 шт прибавка веса +0.74 кг
    blackout_100 = calc.execute({**REF_QTY_100, "ribbon_id": "RibbonPrintBlackout25_40"})
    assert blackout_100["weight_kg"] - base_no_ribbon_100["weight_kg"] == pytest.approx(0.74, abs=0.02)


def test_modes_strict_price_and_ready_order(calc: AcrylicMedalsCalculator):
    for extra in (
        {"two_layers": False, "ribbon_id": "RibbonV2WBLR"},
        {"two_layers": True, "ribbon_id": "RibbonPrintSatin25_40", "decor": "grave"},
    ):
        results = [calc.execute({**REF_FORM_DEFAULT, **extra, "mode": m}) for m in (0, 1, 2)]
        assert results[0]["price"] < results[1]["price"] < results[2]["price"]
        assert results[2]["time_ready"] <= results[1]["time_ready"] <= results[0]["time_ready"]


@pytest.mark.parametrize(
    "bad_params, msg_pattern",
    [
        ({**REF_FORM_DEFAULT, "quantity": 0}, "Тираж"),
        ({**REF_FORM_DEFAULT, "quantity": 1001}, "Тираж"),
        ({**REF_FORM_DEFAULT, "quantity": 10.5}, "Тираж"),
        ({**REF_FORM_DEFAULT, "quantity": True}, "Тираж"),
        ({**REF_FORM_DEFAULT, "shape": "custom", "width_mm": 39, "height_mm": 70}, "40 до 150"),
        ({**REF_FORM_DEFAULT, "shape": "custom", "width_mm": 70, "height_mm": 151}, "40 до 150"),
        ({**REF_FORM_DEFAULT, "shape": "triangle"}, "форма"),
        ({**REF_FORM_DEFAULT, "material_id": "PVC3"}, "материал"),
        ({**REF_FORM_DEFAULT, "material_id": "ZENOMARKLASER"}, "материал"),
        ({**REF_FORM_DEFAULT, "decor": "foil"}, "нанесения"),
        ({**REF_FORM_DEFAULT, "ribbon_id": "NoSuchRibbon"}, "ленты"),
        (
            {
                **REF_FORM_DEFAULT,
                "two_layers": True,
                "top_material_id": "UnknownMat",
            },
            "накладки",
        ),
        (
            {
                **REF_FORM_DEFAULT,
                "two_layers": True,
                "top_decor": "uv_both",
            },
            "накладке",
        ),
        (
            {
                **REF_FORM_DEFAULT,
                "two_layers": True,
                "top_decor": "foil",
            },
            "накладке",
        ),
        (
            {
                **REF_FORM_DEFAULT,
                "two_layers": True,
                "width_mm": 70,
                "height_mm": 70,
                "top_width_mm": 75,
                "top_height_mm": 50,
            },
            "превышать",
        ),
        (
            {
                **REF_FORM_DEFAULT,
                "two_layers": True,
                "top_width_mm": 15,
                "top_height_mm": 50,
            },
            "не менее 20",
        ),
    ],
)
def test_validation_errors_russian(calc: AcrylicMedalsCalculator, bad_params, msg_pattern):
    with pytest.raises(ValueError, match=msg_pattern):
        calc.execute(bad_params)


def test_wp_plugin_form_js_branches_in_node():
    node = shutil.which("node")
    if not node:
        pytest.skip("node не установлен")

    js_source = FORM_JS_PATH.read_text(encoding="utf-8")
    harness = r"""
const fs = require('fs');
const vm = require('vm');
const rawJs = fs.readFileSync(process.argv[1], 'utf-8');
const scenarios = JSON.parse(process.argv[2]);

function runScenario(sc) {
    let code = rawJs;
    for (const [k, v] of Object.entries(sc.placeholders)) {
        code = code.split('{{' + k + '}}').join(String(v));
    }
    let syncedUrl = null;
    let calledSlug = null;
    let calledParams = null;
    let shownResult = null;
    let shownError = null;
    const sandbox = {
        __form_id__: 777,
        ezfc_functions: {
            get_element_id_by_name(fid, name) {
                if (fid !== 777) throw new Error('bad form id');
                return name;
            },
            get_value_from(elName, _isRaw, _isText, opts) {
                const entry = sc.elements[elName];
                if (!entry) return [undefined];
                if (opts && opts.return_value === 'index') {
                    if ('rawIndex' in entry) return entry.rawIndex;
                    return entry.index === undefined ? [undefined] : [entry.index];
                }
                return entry.value;
            },
        },
        insaincalc: {
            syncUrl(obj) { syncedUrl = obj; },
            calcApi(slug, params) {
                calledSlug = slug;
                calledParams = params;
                return {
                    then(cb) { cb({ cost: 1, price: 2 }); return { catch() {} }; },
                };
            },
            showResult(res, q, fid) { shownResult = { res, q, fid }; },
            showError(err, fid) { shownError = { err, fid }; },
        },
    };
    vm.runInNewContext(code, sandbox);
    return { syncedUrl, calledSlug, calledParams, shownResult, shownError };
}

console.log(JSON.stringify(scenarios.map(runScenario)));
"""
    scenarios = [
        {
            # Дефолт формы: круг 70, 1 слой, универсальная лента, mode=1
            "placeholders": {"numN": 10, "numWidth": 70, "numHeight": 70, "numTopWidth": 50, "numTopHeight": 50},
            "elements": {
                "dpdShape": {"value": ["circle70"], "index": "2"},
                "dpdMaterial": {"value": ["AcrylTrans3"], "index": "0"},
                "dpdDecor": {"value": ["uv_front"], "index": "1"},
                "ckbTwoLayers": {"value": 0},
                "dpdMaterialTop": {"value": ["AcrylWhite3"], "index": "2"},
                "dpdTopDecor": {"value": ["uv_front"], "index": "1"},
                "dpdRibbonType": {"value": ["universal"], "index": "1"},
                "dpdRibbon": {"value": ["RibbonV2WBLR"], "index": "0"},
                "dpdRibbonPrint": {"value": ["RibbonPrintSatin25_40"], "index": "2"},
                "rdoModeProduction": {"value": ["1"]},
            },
        },
        {
            # Свой размер, 2 слоя, накладка ZENOMARKLASER с гравировкой, лента с печатью, mode=0
            "placeholders": {"numN": 25, "numWidth": 90, "numHeight": 65, "numTopWidth": 55, "numTopHeight": 45},
            "elements": {
                "dpdShape": {"value": ["custom"], "index": "4"},
                "dpdMaterial": {"value": ["AcrylTrans5"], "index": "1"},
                "dpdDecor": {"value": ["grave"], "index": "4"},
                "ckbTwoLayers": {"value": ["1"]},
                "dpdMaterialTop": {"value": ["ZENOMARKLASER"], "index": "4"},
                "dpdTopDecor": {"value": ["grave"], "index": "2"},
                "dpdRibbonType": {"value": ["print"], "index": "2"},
                "dpdRibbon": {"value": ["RibbonV2WBLR"], "index": "0"},
                "dpdRibbonPrint": {"value": ["RibbonPrintBlackout25_40"], "index": "18"},
                "rdoModeProduction": {"value": ["0"]},
            },
        },
        {
            # Без ленты, пустой rdoModeProduction -> fallback mode=1, 1 слой -> dpdTopDecor не пишется в URL
            "placeholders": {"numN": 15, "numWidth": 70, "numHeight": 70, "numTopWidth": 50, "numTopHeight": 50},
            "elements": {
                "dpdShape": {"value": ["circle80"], "index": "3"},
                "dpdMaterial": {"value": ["AcrylWhite3"], "index": "2"},
                "dpdDecor": {"value": ["uv_both"], "index": "3"},
                "ckbTwoLayers": {"value": []},
                "dpdMaterialTop": {"value": ["AcrylWhite3"], "index": "2"},
                "dpdTopDecor": {"value": ["grave"], "index": "2"},
                "dpdRibbonType": {"value": ["none"], "index": "0"},
                "dpdRibbon": {"value": ["RibbonV2WBLR"], "index": "0"},
                "dpdRibbonPrint": {"value": ["RibbonPrintSatin25_40"], "index": "2"},
                "rdoModeProduction": {"value": 0},
            },
        },
        {
            # Скрытый dropdown в ezFC (calculate_when_hidden=0) возвращает скаляр 0 вместо массива:
            # optionIndex(0) не должен записывать '0' в syncUrl.
            "placeholders": {"numN": 10, "numWidth": 70, "numHeight": 70, "numTopWidth": 50, "numTopHeight": 50},
            "elements": {
                "dpdShape": {"value": ["circle70"], "index": "2"},
                "dpdMaterial": {"value": ["AcrylTrans3"], "index": "0"},
                "dpdDecor": {"value": ["uv_front"], "index": "1"},
                "ckbTwoLayers": {"value": ["1"]},
                "dpdMaterialTop": {"value": 0, "rawIndex": 0},
                "dpdTopDecor": {"value": 0, "rawIndex": 0},
                "dpdRibbonType": {"value": ["universal"], "index": "1"},
                "dpdRibbon": {"value": ["RibbonV2WBLR"], "index": "0"},
                "dpdRibbonPrint": {"value": ["RibbonPrintSatin25_40"], "index": "2"},
                "rdoModeProduction": {"value": ["1"]},
            },
        },
    ]

    proc = subprocess.run(
        [node, "-e", harness, str(FORM_JS_PATH), json.dumps(scenarios)],
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(proc.stdout)

    # Сценарий 0: дефолт
    s0 = out[0]
    assert s0["calledSlug"] == "acrylic_medals"
    assert s0["calledParams"] == {
        "quantity": 10,
        "shape": "circle",
        "width_mm": 70,
        "height_mm": 70,
        "material_id": "AcrylTrans3",
        "decor": "uv_front",
        "two_layers": False,
        "ribbon_id": "RibbonV2WBLR",
        "mode": 1,
    }
    assert "top_decor" not in s0["calledParams"]
    assert s0["syncedUrl"]["ckbTwoLayers"] == ""
    assert s0["syncedUrl"]["dpdTopDecor"] == ""
    assert s0["syncedUrl"]["numWidth"] == ""
    assert s0["syncedUrl"]["dpdRibbonPrint"] == ""

    # Сценарий 1: custom + 2 слоя + print + mode=0
    s1 = out[1]
    assert s1["calledParams"] == {
        "quantity": 25,
        "shape": "custom",
        "width_mm": 90,
        "height_mm": 65,
        "material_id": "AcrylTrans5",
        "decor": "grave",
        "two_layers": True,
        "top_material_id": "ZENOMARKLASER",
        "top_decor": "grave",
        "top_width_mm": 55,
        "top_height_mm": 45,
        "ribbon_id": "RibbonPrintBlackout25_40",
        "mode": 0,
    }
    assert s1["syncedUrl"]["ckbTwoLayers"] == "1"
    assert s1["syncedUrl"]["dpdMaterialTop"] == "4"
    assert s1["syncedUrl"]["dpdTopDecor"] == "2"
    assert s1["syncedUrl"]["numWidth"] == 90
    assert s1["syncedUrl"]["dpdRibbon"] == ""
    assert s1["syncedUrl"]["dpdRibbonPrint"] == "18"
    assert s1["syncedUrl"]["rdoModeProduction"] == 0

    # Сценарий 2: без ленты, ribbon_id не передаётся, 1 слой -> dpdTopDecor пуст в URL
    s2 = out[2]
    assert "ribbon_id" not in s2["calledParams"]
    assert "top_decor" not in s2["calledParams"]
    assert s2["calledParams"]["width_mm"] == 80
    assert s2["calledParams"]["height_mm"] == 80
    assert s2["calledParams"]["mode"] == 1
    assert s2["syncedUrl"]["dpdTopDecor"] == ""
    assert s2["syncedUrl"]["dpdRibbon"] == ""
    assert s2["syncedUrl"]["dpdRibbonPrint"] == ""
    assert s2["shownError"] is None

    # Сценарий 3: скрытый dropdown возвращает скаляр 0 — fallback AcrylWhite3 и uv_front, в syncUrl пусто
    s3 = out[3]
    assert s3["calledParams"]["top_material_id"] == "AcrylWhite3"
    assert s3["calledParams"]["top_decor"] == "uv_front"
    assert s3["syncedUrl"]["dpdMaterialTop"] == ""
    assert s3["syncedUrl"]["dpdTopDecor"] == ""
