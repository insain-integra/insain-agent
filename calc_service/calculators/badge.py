"""
Калькулятор бейджей.

Мигрировано из js_legacy/calc/calcBadge.js.
Поддерживает печать, лазерную резку и гравировку, УФ-печать,
полимерную заливку смолой, металлическую заготовку со стикером,
крепление, карман для имени и упаковку.

Список «не перенесено» (scripts/js_port_gaps_allowed.txt):
- опции: option_isAdhesiveLayer;
- вызовы: calcManualRoll.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional

import json5

from calculators.base import BaseCalculator, ProductionMode, apply_mode_defects, parse_mode
from calculators.print_sheet import PrintSheetCalculator
from calculators.laser import LaserCalculator
from calculators.poly_sticker import PolyStickerCalculator
from calculators.uv_print import UVPrintCalculator
from common.helpers import calc_weight
from common.layout import layout_on_sheet
from common.markups import BASE_TIME_READY, MARGIN_MATERIAL, MARGIN_OPERATION, get_margin, get_time_ready
from common.process_tools import (
    calc_attachment,
    calc_epoxy,
    calc_lamination_roll,
    calc_packing,
    calc_pocket,
    calc_set_sticker,
)
from equipment import tools as tools_catalog
from materials import get_material, hardsheet as hardsheet_catalog, pins as pins_catalog, sheet as sheet_catalog

DEFAULT_PRINT_MATERIAL = "RaflatacMW"
DEFAULT_LAMINATION = "Laminat32G"
SIZE_SHEET_BADGE = [320, 450]
_PINS_PATH = Path(__file__).resolve().parent.parent / "data" / "materials" / "pins.json"
_PIN_DIFFICULTY: Optional[Dict[str, float]] = None


def _metal_blank_difficulty(code: str) -> float:
    """Сложность стикера заготовки: Default группы MetalBlankPins, своё поле важнее."""
    global _PIN_DIFFICULTY
    if _PIN_DIFFICULTY is None:
        raw = json5.loads(_PINS_PATH.read_text(encoding="utf-8"))
        group = raw.get("MetalBlankPins") or {}
        default_raw = (group.get("Default") or {}).get("difficulty", 1)
        try:
            default = float(default_raw)
        except (TypeError, ValueError):
            default = 1.0
        found: Dict[str, float] = {}
        for key, item in group.items():
            if key == "Default" or not isinstance(item, dict):
                continue
            value = item.get("difficulty", default)
            try:
                found[key] = float(value)
            except (TypeError, ValueError):
                found[key] = default
        _PIN_DIFFICULTY = found
    return _PIN_DIFFICULTY.get(code, 1.0)


def _ensure_size_mm(materials: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Дописать size_mm из каталога для креплений, упаковки и карманов, если не заполнено."""
    out: List[Dict[str, Any]] = []
    for raw in materials:
        item = dict(raw)
        if not item.get("size_mm") and item.get("code"):
            for category in ("attachment", "pack", "pocket"):
                try:
                    spec = get_material(category, str(item["code"]))
                except Exception:
                    continue
                if spec.sizes:
                    item["size_mm"] = [float(x) for x in spec.sizes[0]]
                    break
        out.append(item)
    return out


class BadgeCalculator(BaseCalculator):
    """Бейджи: печать + лазерная резка/гравировка + УФ-печать + смола + крепление + карман + упаковка."""

    slug = "badge"
    name = "Бейджи"
    description = "Расчёт стоимости бейджей: печать, лазерная резка, опционально УФ-печать, крепление, упаковка."

    def get_param_schema(self) -> Dict[str, Any]:
        return {
            "slug": self.slug,
            "title": self.name,
            "params": [
                {"name": "quantity", "type": "integer", "required": True, "title": "Тираж", "validation": {"min": 1}},
                {"name": "width", "type": "number", "required": True, "title": "Ширина (мм)", "unit": "мм"},
                {"name": "height", "type": "number", "required": True, "title": "Высота (мм)", "unit": "мм"},
                {"name": "difficulty", "type": "number", "required": False, "default": 1.0, "title": "Сложность формы"},
                {"name": "material_id", "type": "string", "required": True, "title": "Материал основы (hardsheet)"},
                {"name": "is_print", "type": "boolean", "required": False, "default": True, "title": "Печать"},
                {"name": "color", "type": "string", "required": False, "default": "4+0", "title": "Цветность печати"},
                {"name": "is_uv_print", "type": "boolean", "required": False, "default": False, "title": "УФ-печать"},
                {"name": "is_grave", "type": "integer", "required": False, "title": "Гравировка (индекс детализации 0..2)"},
                {"name": "is_grave_fill", "type": "array", "required": False, "title": "Область сплошной гравировки [w, h] (мм)"},
                {"name": "is_grave_contur", "type": "array", "required": False, "title": "Область контурной гравировки [w, l] (мм)"},
                {"name": "is_epoxy", "type": "boolean", "required": False, "default": False, "title": "Полимерная заливка смолой"},
                {"name": "metal_blank_id", "type": "string", "required": False, "title": "Металлическая заготовка"},
                {"name": "is_epoxy_sticker", "type": "boolean", "required": False, "default": False, "title": "Полимерный стикер на заготовку"},
                {"name": "attachment_id", "type": "string", "required": False, "title": "Крепление"},
                {"name": "pocket_id", "type": "string", "required": False, "title": "Карман (окошко для имени)"},
                {"name": "is_pocket", "type": "boolean", "required": False, "default": False, "title": "Окошко для имени (Pocket)"},
                {"name": "is_packing", "type": "boolean", "required": False, "default": False, "title": "Упаковка (автоподбор)"},
                {"name": "packing_id", "type": "string", "required": False, "title": "Упаковка"},
                {"name": "mode", "type": "integer", "required": False, "default": 1, "title": "Режим"},
            ],
            "param_groups": {
                "main": ["quantity", "width", "height"],
                "material": ["material_id"],
                "processing": [
                    "is_print", "color", "is_uv_print",
                    "is_grave", "is_grave_fill", "is_grave_contur",
                    "is_epoxy", "metal_blank_id", "is_epoxy_sticker", "attachment_id", "pocket_id", "is_pocket",
                    "is_packing", "packing_id",
                ],
                "mode": ["mode"],
            },
        }

    def get_options(self) -> Dict[str, Any]:
        materials = hardsheet_catalog.list_for_frontend()
        attachments = []
        try:
            from materials import attachment
            attachments = [{"code": m["code"], "name": m.get("title", m.get("name", ""))} for m in attachment.list_for_frontend()]
        except Exception:
            pass
        return {
            "materials": materials[:50],
            "attachments": attachments[:20],
            "modes": [
                {"value": ProductionMode.ECONOMY, "label": "Экономичный"},
                {"value": ProductionMode.STANDARD, "label": "Стандартный"},
                {"value": ProductionMode.EXPRESS, "label": "Экспресс"},
            ],
        }

    def get_tool_schema(self) -> Dict[str, Any]:
        return {
            "name": "calc_" + self.slug,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "quantity": {"type": "integer", "minimum": 1, "description": "Тираж, шт."},
                    "width": {"type": "number", "minimum": 1, "description": "Ширина, мм"},
                    "height": {"type": "number", "minimum": 1, "description": "Высота, мм"},
                    "difficulty": {"type": "number", "default": 1.0, "description": "Сложность формы"},
                    "material_id": {"type": "string", "description": "Код материала из hardsheet"},
                    "is_print": {"type": "boolean", "default": True, "description": "Печать"},
                    "color": {"type": "string", "default": "4+0", "description": "Цветность"},
                    "is_uv_print": {"type": "boolean", "default": False, "description": "УФ-печать"},
                    "is_grave": {"type": "integer", "description": "Индекс детализации гравировки (0, 1, 2)"},
                    "is_grave_fill": {
                        "type": "array",
                        "items": {"type": "number"},
                        "minItems": 2,
                        "maxItems": 2,
                        "description": "Размер области сплошной гравировки [w, h] в мм",
                    },
                    "is_grave_contur": {
                        "type": "array",
                        "items": {"type": "number"},
                        "minItems": 2,
                        "maxItems": 2,
                        "description": "Размер области контурной гравировки [w, l] в мм",
                    },
                    "is_epoxy": {"type": "boolean", "default": False, "description": "Полимерная заливка смолой"},
                    "metal_blank_id": {"type": "string", "description": "Код металлической заготовки MetalBlankPins"},
                    "is_epoxy_sticker": {
                        "type": "boolean",
                        "default": False,
                        "description": "Полимерный стикер на заготовку",
                    },
                    "attachment_id": {"type": "string", "description": "Код крепления"},
                    "pocket_id": {"type": "string", "description": "Код кармана (например, 'Pocket')"},
                    "is_pocket": {"type": "boolean", "default": False, "description": "Окошко для имени (Pocket)"},
                    "is_packing": {"type": "boolean", "default": False, "description": "Упаковка в зиплок (автоподбор)"},
                    "packing_id": {"type": "string", "description": "Код упаковки"},
                    "mode": {"type": "integer", "enum": [0, 1, 2], "default": 1},
                },
                "required": ["quantity", "width", "height", "material_id"],
            },
        }

    def calculate(self, params: Mapping[str, Any]) -> Dict[str, Any]:
        n = int(params.get("quantity", 1))
        width = float(params.get("width", 0))
        height = float(params.get("height", 0))
        size = [width, height]
        difficulty = float(params.get("difficulty", 1.0) or 1.0)
        material_id = str(params.get("material_id", "") or "").strip()
        is_print = bool(params.get("is_print", True))
        color = str(params.get("color", "4+0") or "4+0").strip()
        is_uv_print = bool(params.get("is_uv_print", False))
        raw_grave = params.get("is_grave")
        is_grave_fill = params.get("is_grave_fill")
        is_grave_contur = params.get("is_grave_contur")
        is_epoxy = bool(params.get("is_epoxy", False))
        attachment_id = str(params.get("attachment_id", "") or "").strip()
        pocket_id = str(params.get("pocket_id", "") or "").strip()
        if pocket_id == "No":
            pocket_id = ""
        is_pocket = bool(params.get("is_pocket", False))
        if is_pocket and not pocket_id:
            pocket_id = "Pocket"
        is_packing = bool(params.get("is_packing", False))
        packing_id = str(params.get("packing_id", "") or "").strip()
        if packing_id == "isPacking":
            is_packing = True
            packing_id = ""
        mode = parse_mode(params.get("mode"))
        metal_blank_id = str(params.get("metal_blank_id") or "").strip()
        is_metal_blank = bool(metal_blank_id)
        raw_epoxy_sticker = params.get("is_epoxy_sticker")
        is_epoxy_sticker = raw_epoxy_sticker not in (None, False, "", 0, "0")

        if is_metal_blank:
            try:
                blank = pins_catalog.get(metal_blank_id)
            except KeyError as exc:
                raise ValueError(f"Неизвестная металлическая заготовка: {metal_blank_id}") from exc
        elif not material_id:
            raise ValueError("material_id обязателен")
        else:
            blank = None
            hardsheet_catalog.get(material_id)

        # Брак полимерной заливки увеличивает тираж для печати и лазерной резки/гравировки
        n_items = n
        if is_epoxy:
            tool_ec = tools_catalog.get("EpoxyCoating")
            epoxy_defects = apply_mode_defects(tool_ec.get_defect_rate(float(n)), mode)
            n_items = math.ceil(n * (1 + epoxy_defects))

        cost_print = 0.0
        price_print = 0.0
        time_print = 0.0
        time_ready_print = 0.0
        weight_print = 0.0
        cost_laser1 = 0.0
        price_laser1 = 0.0
        time_laser1 = 0.0
        time_ready_laser1 = 0.0
        weight_laser1 = 0.0
        cost_roll = 0.0
        price_roll = 0.0
        time_roll = 0.0
        num_sheet = 0

        materials_out: List[Dict[str, Any]] = []

        if is_print and not is_metal_blank:
            # Печать (без резки — no_cut)
            print_calc = PrintSheetCalculator()
            print_params = {
                "quantity": n_items,
                "width": size[0],
                "height": size[1],
                "color": color,
                "margins": [2, 2, 2, 2],
                "interval": 4,
                "material_id": DEFAULT_PRINT_MATERIAL,
                "lamination_id": DEFAULT_LAMINATION,
                "no_cut": True,
                "mode": mode.value,
            }
            try:
                sheet_mat = sheet_catalog.get(DEFAULT_PRINT_MATERIAL)
            except KeyError:
                sheet_mat = None
            if sheet_mat:
                print_result = print_calc.calculate(print_params)
                cost_print = float(print_result.get("cost", 0))
                price_print = float(print_result.get("price", 0))
                time_print = float(print_result.get("time_hours", 0))
                time_ready_print = float(print_result.get("time_ready", 0))
                weight_print = float(print_result.get("weight_kg", 0))
                materials_out.extend(print_result.get("materials") or [])

            # Лазерная резка основы (листы 320x450)
            layout = layout_on_sheet(size, SIZE_SHEET_BADGE, [5, 5, 5, 5], 4)
            if layout["num"] == 0:
                raise ValueError("Размер изделия больше допустимого")
            num_sheet = math.ceil(n_items / layout["num"])

            laser_calc = LaserCalculator()
            laser_params1 = {
                "quantity": num_sheet,
                "width": SIZE_SHEET_BADGE[0],
                "height": SIZE_SHEET_BADGE[1],
                "material_id": material_id,
                "is_cut_laser": {"size_item": size[0] * size[1], "density": 0, "difficulty": 1, "len_cut": 0},
                "mode": mode.value,
            }
            laser_result1 = laser_calc.calculate(laser_params1)
            cost_laser1 = float(laser_result1.get("cost", 0))
            price_laser1 = float(laser_result1.get("price", 0))
            time_laser1 = float(laser_result1.get("time_hours", 0))
            time_ready_laser1 = float(laser_result1.get("time_ready", 0))
            weight_laser1 = float(laser_result1.get("weight_kg", 0))
            materials_out.extend(laser_result1.get("materials") or [])

            # Накатка
            roll_pr = calc_lamination_roll(num_sheet, SIZE_SHEET_BADGE, mode.value)
            cost_roll = roll_pr.cost
            price_roll = roll_pr.price
            time_roll = roll_pr.time_hours

        # Лазерная резка и гравировка изделий.
        # Пустой isCutLaser в calcBadge.js ставит difficulty лазера в 1.
        # При печати сложность формы остаётся у смолы. Без печати (форма 64)
        # сложность по-прежнему множит периметр.
        # Металлическая заготовка в JS не режется, пока нет isCutLaser или isGrave.
        cost_laser2 = 0.0
        price_laser2 = 0.0
        time_laser2 = 0.0
        time_ready_laser2 = 0.0
        weight_laser2 = 0.0
        if not is_metal_blank:
            cut_difficulty = 1.0 if is_print else difficulty
            laser_calc = LaserCalculator()
            laser_params2: Dict[str, Any] = {
                "quantity": n_items,
                "width": size[0],
                "height": size[1],
                "material_id": material_id,
                "is_cut_laser": {
                    "size_item": size[0] * size[1],
                    "density": 0,
                    "difficulty": cut_difficulty,
                    "len_cut": 0,
                },
                "mode": mode.value,
            }
            if isinstance(raw_grave, bool):
                if raw_grave:
                    laser_params2["is_grave"] = 2
                    if is_grave_fill is not None:
                        laser_params2["is_grave_fill"] = [float(x) for x in is_grave_fill]
                    elif is_grave_contur is None:
                        laser_params2["is_grave_fill"] = list(size)
                    if is_grave_contur is not None:
                        laser_params2["is_grave_contur"] = [float(x) for x in is_grave_contur]
            elif raw_grave is not None and raw_grave != "":
                laser_params2["is_grave"] = int(raw_grave)
                if is_grave_fill is not None:
                    laser_params2["is_grave_fill"] = [float(x) for x in is_grave_fill]
                if is_grave_contur is not None:
                    laser_params2["is_grave_contur"] = [float(x) for x in is_grave_contur]

            if is_print:
                laser_params2["material_mode"] = "noMaterial"
            laser_result2 = laser_calc.calculate(laser_params2)
            cost_laser2 = float(laser_result2.get("cost", 0))
            price_laser2 = float(laser_result2.get("price", 0))
            time_laser2 = float(laser_result2.get("time_hours", 0))
            time_ready_laser2 = float(laser_result2.get("time_ready", 0))
            weight_laser2 = float(laser_result2.get("weight_kg", 0))
            if not is_print:
                materials_out.extend(laser_result2.get("materials") or [])

        # УФ-печать (в JS calcBadge передаёт modeProduction = 1 прямо в аргументе,
        # поэтому УФ-печать и последующие шаги работают в стандартном режиме 1)
        post_uv_mode = 1 if is_uv_print else mode.value
        cost_uv = 0.0
        price_uv = 0.0
        time_uv = 0.0
        time_ready_uv = 0.0
        if is_uv_print:
            uv_calc = UVPrintCalculator()
            uv_params = {
                "quantity": n,
                "width": size[0],
                "height": size[1],
                "item_width": size[0],
                "item_height": size[1],
                "printer_code": "RimalSuvUV",
                "resolution": 2,
                "color": color,
                "surface": "plain",
                "mode": 1,
            }
            uv_result = uv_calc.calculate(uv_params)
            cost_uv = float(uv_result.get("cost", 0))
            price_uv = float(uv_result.get("price", 0))
            time_uv = float(uv_result.get("time_hours", 0))
            time_ready_uv = float(uv_result.get("time_ready", 0))
            materials_out.extend(uv_result.get("materials") or [])

        # Полимерная заливка смолой. В JS isEpoxySticker затирает costEpoxy.
        cost_epoxy = 0.0
        price_epoxy = 0.0
        time_epoxy = 0.0
        time_ready_epoxy = 0.0
        weight_epoxy = 0.0
        if is_epoxy and not is_epoxy_sticker:
            epoxy_result = calc_epoxy(n, size, difficulty, {"isLayout": True}, post_uv_mode)
            cost_epoxy = epoxy_result.cost
            price_epoxy = epoxy_result.price
            time_epoxy = epoxy_result.time_hours
            time_ready_epoxy = epoxy_result.time_ready
            weight_epoxy = epoxy_result.weight_kg
            materials_out.extend(epoxy_result.materials)

        # Металлическая заготовка. JS пишет cost и price, вес в result.weight не кладёт.
        cost_blank = 0.0
        price_blank = 0.0
        if is_metal_blank:
            cost_blank = float(blank.cost or 0) * n
            price_blank = cost_blank * (1 + MARGIN_MATERIAL)
            size_mm = [float(x) for x in blank.sizes[0]] if blank.sizes else None
            materials_out.append({
                "code": metal_blank_id,
                "name": blank.description,
                "title": blank.title,
                "quantity": n,
                "unit": "шт",
                "size_mm": size_mm,
            })

        # Полимерный стикер на заготовку и его наклейка.
        cost_set = 0.0
        price_set = 0.0
        time_set = 0.0
        time_ready_set = 0.0
        if is_epoxy_sticker:
            sticker_w = float(size[0])
            sticker_h = float(size[1])
            sticker_diff = _metal_blank_difficulty(metal_blank_id) if is_metal_blank else difficulty
            sticker_mat = DEFAULT_PRINT_MATERIAL
            if isinstance(raw_epoxy_sticker, dict):
                raw_size = raw_epoxy_sticker.get("size")
                if isinstance(raw_size, (list, tuple)) and len(raw_size) >= 2:
                    sticker_w = float(raw_size[0])
                    sticker_h = float(raw_size[1])
                if raw_epoxy_sticker.get("width") is not None:
                    sticker_w = float(raw_epoxy_sticker["width"])
                if raw_epoxy_sticker.get("height") is not None:
                    sticker_h = float(raw_epoxy_sticker["height"])
                if raw_epoxy_sticker.get("difficulty") is not None:
                    sticker_diff = float(raw_epoxy_sticker["difficulty"])
                mat = raw_epoxy_sticker.get("material_id") or raw_epoxy_sticker.get("materialID")
                if mat:
                    sticker_mat = str(mat)
            poly = PolyStickerCalculator().calculate({
                "quantity": n,
                "width": sticker_w,
                "height": sticker_h,
                "difficulty": sticker_diff,
                "material_id": sticker_mat,
                "size_item": sticker_w,
                "density": 0,
                "mode": mode.value,
            })
            cost_epoxy = float(poly.get("cost", 0))
            price_epoxy = float(poly.get("price", 0))
            time_epoxy = float(poly.get("time_hours", 0))
            time_ready_epoxy = float(poly.get("time_ready", 0))
            weight_epoxy = float(poly.get("weight_kg", 0))
            materials_out.extend(poly.get("materials") or [])
            set_result = calc_set_sticker(n, [sticker_w, sticker_h], mode.value)
            cost_set = set_result.cost
            price_set = set_result.price
            time_set = set_result.time_hours
            time_ready_set = set_result.time_ready

        # Крепление
        cost_attach = 0.0
        price_attach = 0.0
        time_attach = 0.0
        weight_attach = 0.0
        if attachment_id:
            attach_result = calc_attachment(n, attachment_id, post_uv_mode)
            cost_attach = attach_result.cost
            price_attach = attach_result.price
            time_attach = attach_result.time_hours
            weight_attach = attach_result.weight_kg
            materials_out.extend(attach_result.materials)

        # Карман (окошко для имени)
        cost_pocket = 0.0
        price_pocket = 0.0
        time_pocket = 0.0
        time_ready_pocket = 0.0
        weight_pocket = 0.0
        if pocket_id:
            pocket_result = calc_pocket(n, pocket_id, post_uv_mode)
            cost_pocket = pocket_result.cost
            price_pocket = pocket_result.price
            time_pocket = pocket_result.time_hours
            time_ready_pocket = pocket_result.time_ready
            weight_pocket = pocket_result.weight_kg
            materials_out.extend(pocket_result.materials)

        # Упаковка
        cost_pack = 0.0
        price_pack = 0.0
        time_pack = 0.0
        weight_pack = 0.0
        if is_packing or packing_id:
            pack_result = calc_packing(n, [size[0], size[1], 5], {"isPacking": packing_id}, post_uv_mode)
            cost_pack = pack_result.cost
            price_pack = pack_result.price
            time_pack = pack_result.time_hours
            weight_pack = pack_result.weight_kg
            materials_out.extend(pack_result.materials)

        # Итог
        cost_total = (
            cost_print + cost_laser1 + cost_roll + cost_laser2
            + cost_uv + cost_epoxy + cost_blank + cost_set
            + cost_attach + cost_pocket + cost_pack
        )
        price_total = (
            price_print + price_laser1 + price_roll + price_laser2
            + price_uv + price_epoxy + price_blank + price_set
            + price_attach + price_pocket + price_pack
        )
        margin_badge = get_margin("marginBadge")
        price_total = math.ceil(price_total * (1 + margin_badge))

        time_hours = (
            time_print + time_laser1 + time_roll + time_laser2
            + time_uv + time_epoxy + time_set
            + time_attach + time_pocket + time_pack
        )
        time_hours = math.ceil(time_hours * 100) / 100.0

        time_ready_list = [
            time_ready_print, time_ready_laser1, time_ready_laser2,
            time_ready_uv, time_ready_epoxy, time_ready_set, time_ready_pocket,
        ]
        base_ready = get_time_ready("baseTimeReady")
        idx = max(0, min(len(base_ready) - 1, mode.value))
        ready_vals = [t for t in time_ready_list if t > 0]
        time_ready = time_hours + max(ready_vals) if ready_vals else time_hours + float(base_ready[idx])

        weight_kg = (
            weight_print + weight_laser1 + weight_laser2
            + weight_epoxy + weight_attach + weight_pocket + weight_pack
        )
        weight_kg = math.ceil(weight_kg * 100) / 100.0

        return {
            "cost": float(cost_total),
            "price": int(price_total),
            "unit_price": float(price_total) / max(1, n),
            "time_hours": time_hours,
            "time_ready": time_ready,
            "weight_kg": weight_kg,
            "materials": _ensure_size_mm(materials_out),
        }
