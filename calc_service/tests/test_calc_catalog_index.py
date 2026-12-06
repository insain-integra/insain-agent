"""Тесты сводного индекса каталогов scripts/calc_catalog_index.py."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import json5

ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = ROOT / "scripts" / "calc_catalog_index.py"

_spec = importlib.util.spec_from_file_location("calc_catalog_index", SCRIPT_PATH)
assert _spec and _spec.loader
catalog_index = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catalog_index)


def test_collect_catalog_index_covers_all_sources():
    index = catalog_index.collect_catalog_index()

    sys.path.insert(0, str(ROOT / "calc_service"))
    from calculators import CALCULATORS

    got_slugs = {item["slug"] for item in index["calculators"]}
    assert got_slugs == set(CALCULATORS.keys())

    expected_materials = {p.stem for p in (ROOT / "calc_service" / "data" / "materials").glob("*.json")}
    got_materials = {cat["category"] for cat in index["materials"]}
    assert got_materials == expected_materials

    expected_equipment = {p.stem for p in (ROOT / "calc_service" / "data" / "equipment").glob("*.json")}
    got_equipment = {cat["category"] for cat in index["equipment"]}
    assert got_equipment == expected_equipment

    common_raw = json5.loads((ROOT / "calc_service" / "data" / "common.json").read_text(encoding="utf-8"))
    expected_margins = {k for k in common_raw if isinstance(k, str) and k.startswith("margin")}
    assert set(index["common"]["margins"].keys()) == expected_margins
    assert "marginLaser" in index["common"]["margins"]
    assert "baseTimeReady" in index["common"]["base_times"]


def test_collect_catalog_index_handles_mixed_and_empty_files():
    index = catalog_index.collect_catalog_index()
    by_mat = {cat["category"]: cat for cat in index["materials"]}

    assert by_mat["misc"]["count"] == 0
    presswall_codes = {
        item["code"]
        for grp in by_mat["presswall"]["groups"]
        for item in grp["items"]
    }
    assert "bag160" in presswall_codes
    assert "Oxford600D" in presswall_codes

    by_eq = {cat["category"]: cat for cat in index["equipment"]}
    metalpins_groups = {grp["group"]: [i["code"] for i in grp["items"]] for grp in by_eq["metalpins"]["groups"]}
    assert "MetalPins" in metalpins_groups.get("", [])
    assert "BC" in metalpins_groups.get("Attachment", [])
    assert "PolyBag" in metalpins_groups.get("Pack", [])


def test_filter_and_text_formatting():
    filtered = catalog_index.collect_catalog_index(filter_text="pvc3")
    mat_codes = [
        item["code"]
        for cat in filtered["materials"]
        for grp in cat["groups"]
        for item in grp["items"]
    ]
    assert "PVC3" in mat_codes

    text = catalog_index.format_text_index(catalog_index.collect_catalog_index(), verbose=False)
    assert "CALCULATORS" in text
    assert "materials/*.json" in text
    assert "equipment/*.json" in text
    assert "marginLaser" in text
    assert "Qualitech11G1290" in text


def test_cli_runs_cleanly_text_and_json():
    res = subprocess.run(
        [sys.executable, str(SCRIPT_PATH)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert res.returncode == 0, res.stderr
    assert "CALCULATORS" in res.stdout
    assert "laser:" in res.stdout
    assert "[materials/hardsheet.json]" in res.stdout
    assert "[equipment/laser.json]" in res.stdout
    assert "marginMaterial:" in res.stdout

    res_json = subprocess.run(
        [sys.executable, str(SCRIPT_PATH), "--json", "--section", "margins"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert res_json.returncode == 0, res_json.stderr
    payload = json.loads(res_json.stdout)
    assert "margins" in payload
    assert "marginOperation" in payload["margins"]
