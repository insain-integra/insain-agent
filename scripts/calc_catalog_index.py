#!/usr/bin/env python3
"""Сводный индекс калькуляторов, материалов, оборудования и наценок calc_service.

Используется агентами (Analyst, Implementer) для быстрого аудита существующей
базы перед созданием нового калькулятора без чтения десятков JSON-файлов целиком.

Примеры:
  python scripts/calc_catalog_index.py
  python scripts/calc_catalog_index.py --section materials --filter PVC
  python scripts/calc_catalog_index.py --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

import json5

ROOT = Path(__file__).resolve().parents[1]
CALC_DIR = ROOT / "calc_service"
DATA_DIR = CALC_DIR / "data"

_ITEM_HINT_KEYS = ("title", "description", "name", "cost", "size", "density")
_EQUIPMENT_SCALAR_KEYS = (
    "name",
    "title",
    "description",
    "cost",
    "timePrepare",
    "processPerHour",
    "defects",
)


def _is_section_dict(value: Any) -> bool:
    """True, если словарь представляет группу позиций, а не одну запись."""
    if not isinstance(value, dict):
        return False
    if "Default" in value and isinstance(value["Default"], dict):
        # В cards.json / metalpins.json верхний объект тоже имеет пустой "Default",
        # но при этом содержит поля самого оборудования на верхнем уровне.
        if any(k in value for k in _EQUIPMENT_SCALAR_KEYS if k != "Default"):
            return False
        return True
    for sub_k, sub_v in value.items():
        if sub_k == "Default":
            continue
        if isinstance(sub_v, dict) and any(k in sub_v for k in _ITEM_HINT_KEYS):
            return True
    return False


def _extract_label(item: dict[str, Any]) -> tuple[str, str]:
    """Возвращает (короткое имя для UI, полное описание)."""
    title = str(item.get("title") or "").strip()
    desc = str(item.get("description") or item.get("name") or "").strip()
    short = title or desc
    full = desc or title
    return short, full


def _load_calculators(calc_dir: Path = CALC_DIR) -> list[dict[str, str]]:
    calc_str = str(calc_dir.resolve())
    if calc_str not in sys.path:
        sys.path.insert(0, calc_str)
    from calculators import CALCULATORS  # type: ignore[import-not-found]

    items: list[dict[str, str]] = []
    for slug in sorted(CALCULATORS.keys()):
        calc = CALCULATORS[slug]
        items.append(
            {
                "slug": slug,
                "name": str(getattr(calc, "name", "") or "").strip(),
                "description": str(getattr(calc, "description", "") or "").strip(),
            }
        )
    return items


def _scan_data_folder(folder: Path, *, is_equipment: bool = False) -> list[dict[str, Any]]:
    """Сканирует materials/*.json или equipment/*.json."""
    categories: list[dict[str, Any]] = []
    if not folder.is_dir():
        return categories

    for path in sorted(folder.glob("*.json")):
        raw = json5.loads(path.read_text(encoding="utf-8"))
        groups: dict[str, list[dict[str, str]]] = {}
        total_items = 0

        if isinstance(raw, dict):
            for top_key, top_val in raw.items():
                if top_key == "Default" or not isinstance(top_val, dict):
                    continue

                # В оборудовании объект уровня MetalPins/PlasticCards имеет собственные поля,
                # поэтому не разворачиваем его как секцию.
                is_equip_item = is_equipment and any(
                    k in top_val for k in _EQUIPMENT_SCALAR_KEYS
                )
                if not is_equip_item and _is_section_dict(top_val):
                    entries: list[dict[str, str]] = []
                    for code, item_val in top_val.items():
                        if code == "Default" or not isinstance(item_val, dict):
                            continue
                        short, full = _extract_label(item_val)
                        entries.append({"code": str(code), "title": short, "description": full})
                    groups.setdefault(str(top_key), []).extend(entries)
                    total_items += len(entries)
                else:
                    short, full = _extract_label(top_val)
                    groups.setdefault("", []).append(
                        {"code": str(top_key), "title": short, "description": full}
                    )
                    total_items += 1

        categories.append(
            {
                "category": path.stem,
                "file": f"{folder.name}/{path.name}",
                "count": total_items,
                "groups": [
                    {"group": grp_name, "items": grp_items}
                    for grp_name, grp_items in groups.items()
                ],
            }
        )
    return categories


def _load_common(data_dir: Path = DATA_DIR) -> dict[str, Any]:
    common_path = data_dir / "common.json"
    if not common_path.is_file():
        return {"margins": {}, "base_times": {}, "rates": {}}
    raw = json5.loads(common_path.read_text(encoding="utf-8"))
    margins = {k: v for k, v in raw.items() if isinstance(k, str) and k.startswith("margin")}
    base_times = {
        k: v for k, v in raw.items() if isinstance(k, str) and k.startswith("baseTimeReady")
    }
    rates = {
        k: raw[k]
        for k in ("costOperator", "USD", "EUR")
        if k in raw
    }
    return {
        "margins": margins,
        "base_times": base_times,
        "rates": rates,
    }


def collect_catalog_index(
    *,
    calc_dir: Path = CALC_DIR,
    data_dir: Path = DATA_DIR,
    filter_text: str = "",
) -> dict[str, Any]:
    """Собирает сводный индекс калькуляторов, материалов, оборудования и наценок."""
    needle = filter_text.strip().lower()

    calculators = _load_calculators(calc_dir)
    if needle:
        calculators = [
            c
            for c in calculators
            if needle in c["slug"].lower()
            or needle in c["name"].lower()
            or needle in c["description"].lower()
        ]

    def _filter_categories(cats: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not needle:
            return cats
        out: list[dict[str, Any]] = []
        for cat in cats:
            cat_match = needle in cat["category"].lower()
            kept_groups: list[dict[str, Any]] = []
            total = 0
            for grp in cat["groups"]:
                grp_match = cat_match or (needle in grp["group"].lower())
                if grp_match:
                    kept_items = list(grp["items"])
                else:
                    kept_items = [
                        it
                        for it in grp["items"]
                        if needle in it["code"].lower()
                        or needle in it["title"].lower()
                        or needle in it["description"].lower()
                    ]
                if kept_items:
                    kept_groups.append({"group": grp["group"], "items": kept_items})
                    total += len(kept_items)
            if kept_groups:
                out.append(
                    {
                        "category": cat["category"],
                        "file": cat["file"],
                        "count": total,
                        "groups": kept_groups,
                    }
                )
        return out

    materials = _filter_categories(_scan_data_folder(data_dir / "materials", is_equipment=False))
    equipment = _filter_categories(_scan_data_folder(data_dir / "equipment", is_equipment=True))
    common = _load_common(data_dir)
    if needle:
        common["margins"] = {
            k: v for k, v in common["margins"].items() if needle in k.lower()
        }
        common["base_times"] = {
            k: v for k, v in common["base_times"].items() if needle in k.lower()
        }

    return {
        "calculators": calculators,
        "materials": materials,
        "equipment": equipment,
        "common": common,
    }


def _format_item_compact(item: dict[str, str]) -> str:
    label = item["title"] or item["description"]
    if label:
        return f"{item['code']} ({label})"
    return item["code"]


def format_text_index(
    index: dict[str, Any],
    *,
    section: str = "all",
    verbose: bool = False,
) -> str:
    """Форматирует сводный индекс в компактный текст для stdout."""
    lines: list[str] = []

    if section in ("all", "calculators"):
        calcs = index["calculators"]
        lines.append(f"=== Калькуляторы CALCULATORS ({len(calcs)}) ===")
        for c in calcs:
            if verbose and c["description"]:
                lines.append(f"  {c['slug']}: {c['name']} — {c['description']}")
            else:
                lines.append(f"  {c['slug']}: {c['name']}")
        lines.append("")

    if section in ("all", "materials"):
        mats = index["materials"]
        total_mat = sum(c["count"] for c in mats)
        lines.append(f"=== Материалы materials/*.json ({len(mats)} файлов, {total_mat} поз.) ===")
        for cat in mats:
            lines.append(f"  [{cat['file']}] ({cat['count']})")
            if not cat["groups"]:
                lines.append("    (пусто)")
                continue
            for grp in cat["groups"]:
                grp_prefix = f"{grp['group']} ({len(grp['items'])}): " if grp["group"] else ""
                if verbose:
                    if grp["group"]:
                        lines.append(f"    {grp['group']} ({len(grp['items'])}):")
                    for it in grp["items"]:
                        desc = it["description"] or it["title"]
                        lines.append(f"      - {it['code']}: {desc}")
                else:
                    preview = ", ".join(_format_item_compact(it) for it in grp["items"])
                    lines.append(f"    {grp_prefix}{preview}")
        lines.append("")

    if section in ("all", "equipment"):
        eqs = index["equipment"]
        total_eq = sum(c["count"] for c in eqs)
        lines.append(f"=== Оборудование equipment/*.json ({len(eqs)} файлов, {total_eq} поз.) ===")
        for cat in eqs:
            lines.append(f"  [{cat['file']}] ({cat['count']})")
            if not cat["groups"]:
                lines.append("    (пусто)")
                continue
            for grp in cat["groups"]:
                grp_prefix = f"{grp['group']} ({len(grp['items'])}): " if grp["group"] else ""
                if verbose:
                    if grp["group"]:
                        lines.append(f"    {grp['group']} ({len(grp['items'])}):")
                    for it in grp["items"]:
                        desc = it["description"] or it["title"]
                        lines.append(f"      - {it['code']}: {desc}")
                else:
                    preview = ", ".join(_format_item_compact(it) for it in grp["items"])
                    lines.append(f"    {grp_prefix}{preview}")
        lines.append("")

    if section in ("all", "margins"):
        common = index["common"]
        margins = common["margins"]
        lines.append(f"=== Наценки common.json ({len(margins)} ключей margin*) ===")
        for k, v in margins.items():
            lines.append(f"  {k}: {v}")
        if common["base_times"]:
            lines.append("  --- Базовые сроки ---")
            for k, v in common["base_times"].items():
                lines.append(f"  {k}: {v}")
        if common["rates"]:
            rates_str = ", ".join(f"{k}={v}" for k, v in common["rates"].items())
            lines.append(f"  --- Ставки/курсы: {rates_str} ---")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Сводный обзор калькуляторов, материалов, оборудования и наценок"
    )
    parser.add_argument(
        "--section",
        choices=("all", "calculators", "materials", "equipment", "margins"),
        default="all",
        help="Какой раздел вывести (по умолчанию all)",
    )
    parser.add_argument(
        "--filter",
        default="",
        help="Подстрока фильтрации по slug, коду, группе или описанию",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Подробный вывод по одной позиции на строку",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Вывести индекс в формате JSON",
    )
    args = parser.parse_args(argv)

    index = collect_catalog_index(filter_text=args.filter)
    if args.json:
        if args.section == "all":
            payload: Any = index
        elif args.section == "margins":
            payload = index["common"]
        else:
            payload = index[args.section]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(format_text_index(index, section=args.section, verbose=args.verbose), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
