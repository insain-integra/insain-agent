"""Тесты контракта scripts/ezfc_read_file_apply.php и целостности wp-plugin/forms/*.js."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PHP_SCRIPT = ROOT / "scripts" / "ezfc_read_file_apply.php"
FORMS_DIR = ROOT / "wp-plugin" / "forms"
FORMS_REGISTRY = ROOT / "docs" / "site" / "forms.md"

EXPECTED_FORBIDDEN = {10, 71, 72, 77, 134}


def _parse_targets_from_php(text: str) -> dict[int, str]:
    block = re.search(r"\$targets\s*=\s*array\((.*?)\);", text, re.DOTALL)
    assert block, "в ezfc_read_file_apply.php не найден массив $targets"
    pairs = re.findall(r"(\d+)\s*=>\s*'([a-z0-9_]+)'", block.group(1))
    assert pairs, "массив $targets пуст"
    assert len(pairs) == len({int(fid) for fid, _ in pairs}), "дубль form_id в $targets"
    return {int(fid): slug for fid, slug in pairs}


def _parse_targets_from_registry(text: str) -> dict[int, str]:
    """Живые калькуляторы реестра, кроме формы 134 (уже была на read_file до пакета)."""
    targets: dict[int, str] = {}
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        if len(parts) < 4:
            continue
        form_cell, slug, status = parts[1], parts[2], parts[3]
        m = re.match(r"^(\d+)\b", form_cell)
        if not m or slug in {"", "—"} or "calcApi" not in status:
            continue
        fid = int(m.group(1))
        if fid in EXPECTED_FORBIDDEN:
            continue
        targets[fid] = slug
    return targets


def test_read_file_targets_match_task_table():
    """Список 45 живых форм в scripts/ezfc_read_file_apply.php совпадает с docs/site/forms.md."""
    php_text = PHP_SCRIPT.read_text(encoding="utf-8")
    registry_text = FORMS_REGISTRY.read_text(encoding="utf-8")
    php_targets = _parse_targets_from_php(php_text)
    registry_targets = _parse_targets_from_registry(registry_text)
    assert len(php_targets) == 45
    assert php_targets == registry_targets
    assert EXPECTED_FORBIDDEN.isdisjoint(php_targets)


def test_read_file_plugin_js_files_exist_and_have_calc_api():
    """Для каждого slug из $targets есть wp-plugin/forms/<slug>.js с insaincalc.calcApi('<slug>')."""
    targets = _parse_targets_from_php(PHP_SCRIPT.read_text(encoding="utf-8"))
    for slug in sorted(set(targets.values())):
        js_path = FORMS_DIR / f"{slug}.js"
        assert js_path.is_file(), f"нет файла {js_path}"
        js = js_path.read_text(encoding="utf-8")
        assert f"insaincalc.calcApi('{slug}'" in js, f"{js_path.name}: нет insaincalc.calcApi('{slug}'"


def test_read_file_guards_and_whitelist():
    """Скрипт защищён от прямого запуска, запрещённых форм, черновиков и чужих ключей."""
    text = PHP_SCRIPT.read_text(encoding="utf-8")
    assert "if (!defined('ABSPATH'))" in text
    assert "$allowed = array('custom_calculation_function_read_file', 'custom_calculation_function_filename');" in text
    for fid in EXPECTED_FORBIDDEN:
        assert re.search(rf"\b{fid}\b", text.split("$forbidden = array(")[1].split(");")[0])
    assert "post_status = 'publish'" in text
    assert "'custom_calculation' =>" not in text
    assert "ezfc-read-file-" in text
    assert "wp_cache_flush()" in text
    assert "cmd === 'restore'" in text
    assert "cmd === 'apply'" in text
