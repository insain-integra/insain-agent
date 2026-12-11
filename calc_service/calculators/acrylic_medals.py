"""
Калькулятор АКРИЛОВЫХ МЕДАЛЕЙ (acrylic_medals).

Один или два слоя акрила (резка лазером, УФ-печать или гравировка, УФ-склейка),
универсальная лента с карабином (RibbonUniversal) или лента с печатью и пришиванием (RibbonPrint).
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional

import materials
from calculators.base import BaseCalculator, ProductionMode, material_line, parse_mode
from common.acrylic_layers import calc_acrylic_layers, merge_materials
from common.markups import MARGIN_MATERIAL, get_margin
from common.process_tools import calc_sew_ribbon

ALLOWED_SHAPES = ("circle", "custom")
ALLOWED_MATERIALS = ("AcrylTrans3", "AcrylTrans5", "AcrylWhite3", "AcrylColor3")
ALLOWED_TOP_MATERIALS = ALLOWED_MATERIALS + ("ZENOMARKLASER", "ROWMARKLASERMAX")
ALLOWED_DECORS = ("none", "uv_front", "uv_back", "uv_both", "grave")
ALLOWED_TOP_DECORS = ("none", "uv_front", "grave")

QTY_MIN = 1
QTY_MAX = 1000
SIZE_MIN_MM = 40.0
SIZE_MAX_MM = 150.0
TOP_SIZE_MIN_MM = 20.0

DECOR_LABELS = {
    "none": "Без нанесения",
    "uv_front": "УФ-печать с лица",
    "uv_back": "УФ-печать с оборота",
    "uv_both": "УФ-печать с двух сторон",
    "grave": "Лазерная гравировка",
}


def _to_float(val: Any, field_name: str) -> float:
    if isinstance(val, bool):
        raise ValueError(f"Поле {field_name!r} должно быть числом")
    try:
        num = float(val)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Поле {field_name!r} должно быть числом") from exc
    if not math.isfinite(num):
        raise ValueError(f"Поле {field_name!r} должно быть конечным числом")
    return num


class AcrylicMedalsCalculator(BaseCalculator):
    """Акриловые медали: 1–2 слоя акрила, УФ/гравировка, лента с карабином или печатью."""

    slug = "acrylic_medals"
    name = "Акриловые медали"
    description = (
        "Расчёт акриловых медалей: круг или свой размер, 1 или 2 слоя акрила, "
        "УФ-печать (лицо/оборот/обе стороны) или лазерная гравировка, лента Sportpriz или Inari."
    )

    def get_param_schema(self) -> Dict[str, Any]:
        return {
            "slug": self.slug,
            "title": self.name,
            "params": [
                {
                    "name": "quantity",
                    "type": "integer",
                    "required": True,
                    "default": 10,
                    "title": "Тираж",
                    "validation": {"min": QTY_MIN, "max": QTY_MAX},
                    "unit": "шт",
                },
                {
                    "name": "shape",
                    "type": "enum",
                    "required": False,
                    "default": "circle",
                    "title": "Форма",
                    "choices": {
                        "inline": [
                            {"id": "circle", "title": "Круг"},
                            {"id": "custom", "title": "Свой размер"},
                        ]
                    },
                },
                {
                    "name": "width_mm",
                    "type": "number",
                    "required": False,
                    "default": 70,
                    "title": "Ширина / диаметр основы",
                    "validation": {"min": SIZE_MIN_MM, "max": SIZE_MAX_MM},
                    "unit": "мм",
                },
                {
                    "name": "height_mm",
                    "type": "number",
                    "required": False,
                    "default": 70,
                    "title": "Высота / диаметр основы",
                    "validation": {"min": SIZE_MIN_MM, "max": SIZE_MAX_MM},
                    "unit": "мм",
                },
                {
                    "name": "material_id",
                    "type": "enum",
                    "required": False,
                    "default": "AcrylTrans3",
                    "title": "Материал основы",
                    "choices": {
                        "inline": [
                            {"id": code, "title": materials.hardsheet.get(code).title}
                            for code in ALLOWED_MATERIALS
                        ]
                    },
                },
                {
                    "name": "decor",
                    "type": "enum",
                    "required": False,
                    "default": "uv_front",
                    "title": "Нанесение на основе",
                    "choices": {
                        "inline": [
                            {"id": k, "title": DECOR_LABELS[k]} for k in ALLOWED_DECORS
                        ]
                    },
                },
                {
                    "name": "two_layers",
                    "type": "boolean",
                    "required": False,
                    "default": False,
                    "title": "Два слоя (основа + накладка)",
                },
                {
                    "name": "top_material_id",
                    "type": "enum",
                    "required": False,
                    "default": "AcrylWhite3",
                    "title": "Материал накладки",
                    "choices": {
                        "inline": [
                            {"id": code, "title": materials.hardsheet.get(code).title}
                            for code in ALLOWED_TOP_MATERIALS
                        ]
                    },
                },
                {
                    "name": "top_decor",
                    "type": "enum",
                    "required": False,
                    "default": "uv_front",
                    "title": "Нанесение на накладке",
                    "choices": {
                        "inline": [
                            {"id": k, "title": DECOR_LABELS[k]} for k in ALLOWED_TOP_DECORS
                        ]
                    },
                },
                {
                    "name": "top_width_mm",
                    "type": "number",
                    "required": False,
                    "default": 50,
                    "title": "Ширина накладки",
                    "validation": {"min": TOP_SIZE_MIN_MM, "max": SIZE_MAX_MM},
                    "unit": "мм",
                },
                {
                    "name": "top_height_mm",
                    "type": "number",
                    "required": False,
                    "default": 50,
                    "title": "Высота накладки",
                    "validation": {"min": TOP_SIZE_MIN_MM, "max": SIZE_MAX_MM},
                    "unit": "мм",
                },
                {
                    "name": "ribbon_id",
                    "type": "enum",
                    "required": False,
                    "default": "RibbonV2WBLR",
                    "title": "Лента",
                    "choices": {"source": "materials:ribbon"},
                },
                {
                    "name": "mode",
                    "type": "enum",
                    "required": False,
                    "default": int(ProductionMode.STANDARD),
                    "title": "Режим",
                    "choices": {
                        "inline": [
                            {"id": 0, "title": "Экономичный"},
                            {"id": 1, "title": "Стандартный"},
                            {"id": 2, "title": "Экспресс"},
                        ]
                    },
                },
            ],
            "param_groups": {
                "main": ["quantity", "shape", "width_mm", "height_mm", "material_id", "decor"],
                "layers": ["two_layers", "top_material_id", "top_decor", "top_width_mm", "top_height_mm"],
                "ribbon": ["ribbon_id"],
                "mode": ["mode"],
            },
        }

    def get_options(self) -> Dict[str, Any]:
        return {
            "shapes": [
                {"value": "circle", "label": "Круг"},
                {"value": "custom", "label": "Свой размер"},
            ],
            "materials": [
                {
                    "code": code,
                    "name": materials.hardsheet.get(code).title,
                    "title": materials.hardsheet.get(code).title,
                }
                for code in ALLOWED_MATERIALS
            ],
            "top_materials": [
                {
                    "code": code,
                    "name": materials.hardsheet.get(code).title,
                    "title": materials.hardsheet.get(code).title,
                }
                for code in ALLOWED_TOP_MATERIALS
            ],
            "decors": [{"value": k, "label": DECOR_LABELS[k]} for k in ALLOWED_DECORS],
            "top_decors": [{"value": k, "label": DECOR_LABELS[k]} for k in ALLOWED_TOP_DECORS],
            "ribbons": materials.ribbon.list_for_frontend(),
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
                    "quantity": {
                        "type": "integer",
                        "minimum": QTY_MIN,
                        "maximum": QTY_MAX,
                        "default": 10,
                        "description": "Тираж медалей, шт (1–1000)",
                    },
                    "shape": {
                        "type": "string",
                        "enum": list(ALLOWED_SHAPES),
                        "default": "circle",
                        "description": "Форма медали: circle (длина реза π·d) или custom",
                    },
                    "width_mm": {
                        "type": "number",
                        "minimum": SIZE_MIN_MM,
                        "maximum": SIZE_MAX_MM,
                        "default": 70,
                        "description": "Ширина или диаметр основы, мм (40–150)",
                    },
                    "height_mm": {
                        "type": "number",
                        "minimum": SIZE_MIN_MM,
                        "maximum": SIZE_MAX_MM,
                        "default": 70,
                        "description": "Высота или диаметр основы, мм (40–150)",
                    },
                    "material_id": {
                        "type": "string",
                        "enum": list(ALLOWED_MATERIALS),
                        "default": "AcrylTrans3",
                        "description": "Материал основы (акрил из hardsheet)",
                    },
                    "decor": {
                        "type": "string",
                        "enum": list(ALLOWED_DECORS),
                        "default": "uv_front",
                        "description": "Нанесение на основе: none, uv_front, uv_back, uv_both, grave",
                    },
                    "two_layers": {
                        "type": "boolean",
                        "default": False,
                        "description": "Два слоя (основа + накладка со склейкой)",
                    },
                    "top_material_id": {
                        "type": "string",
                        "enum": list(ALLOWED_TOP_MATERIALS),
                        "default": "AcrylWhite3",
                        "description": "Материал накладки при two_layers=true",
                    },
                    "top_decor": {
                        "type": "string",
                        "enum": list(ALLOWED_TOP_DECORS),
                        "default": "uv_front",
                        "description": "Нанесение на накладке при two_layers=true: none, uv_front, grave",
                    },
                    "top_width_mm": {
                        "type": "number",
                        "minimum": TOP_SIZE_MIN_MM,
                        "maximum": SIZE_MAX_MM,
                        "default": 50,
                        "description": "Ширина накладки, мм (не больше ширины основы)",
                    },
                    "top_height_mm": {
                        "type": "number",
                        "minimum": TOP_SIZE_MIN_MM,
                        "maximum": SIZE_MAX_MM,
                        "default": 50,
                        "description": "Высота накладки, мм (не больше высоты основы)",
                    },
                    "ribbon_id": {
                        "type": "string",
                        "description": "Код ленты из каталога ribbon (не передавать или null для варианта без ленты)",
                    },
                    "mode": {
                        "type": "integer",
                        "enum": [0, 1, 2],
                        "default": 1,
                        "description": "Режим производства: 0=эконом, 1=стандарт, 2=экспресс",
                    },
                },
                "required": ["quantity"],
            },
        }

    def calculate(self, params: Mapping[str, Any]) -> Dict[str, Any]:
        raw_qty = params.get("quantity")
        if raw_qty is None or isinstance(raw_qty, bool):
            raise ValueError(f"Тираж должен быть целым числом от {QTY_MIN} до {QTY_MAX} шт")
        try:
            n = int(raw_qty)
            if float(raw_qty) != n:
                raise ValueError("not integer")
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"Тираж должен быть целым числом от {QTY_MIN} до {QTY_MAX} шт"
            ) from exc
        if n < QTY_MIN or n > QTY_MAX:
            raise ValueError(f"Тираж должен быть от {QTY_MIN} до {QTY_MAX} шт")

        mode = parse_mode(params.get("mode"))

        shape = str(params.get("shape") or "circle")
        if shape not in ALLOWED_SHAPES:
            raise ValueError(
                f"Неизвестная форма медали: {shape!r}. Допустимые: {', '.join(ALLOWED_SHAPES)}"
            )

        raw_w = params.get("width_mm")
        raw_h = params.get("height_mm")
        if shape == "circle":
            if raw_w is None and raw_h is None:
                width_mm = 70.0
                height_mm = 70.0
            elif raw_h is None:
                width_mm = _to_float(raw_w, "width_mm")
                height_mm = width_mm
            elif raw_w is None:
                height_mm = _to_float(raw_h, "height_mm")
                width_mm = height_mm
            else:
                width_mm = _to_float(raw_w, "width_mm")
                height_mm = _to_float(raw_h, "height_mm")
                if abs(width_mm - height_mm) > 1e-6:
                    raise ValueError(
                        "Для круглой медали ширина и высота (диаметр) должны совпадать"
                    )
        else:
            width_mm = _to_float(70.0 if raw_w is None else raw_w, "width_mm")
            height_mm = _to_float(70.0 if raw_h is None else raw_h, "height_mm")

        if (
            width_mm < SIZE_MIN_MM
            or width_mm > SIZE_MAX_MM
            or height_mm < SIZE_MIN_MM
            or height_mm > SIZE_MAX_MM
        ):
            raise ValueError(
                f"Размер медали должен быть от {int(SIZE_MIN_MM)} до {int(SIZE_MAX_MM)} мм"
            )

        material_id = str(params.get("material_id") or "AcrylTrans3")
        if material_id not in ALLOWED_MATERIALS:
            raise ValueError(
                f"Неизвестный или недопустимый материал основы: {material_id!r}"
            )
        try:
            materials.hardsheet.get(material_id)
        except KeyError as exc:
            raise ValueError(f"Материал {material_id!r} не найден в каталоге hardsheet") from exc

        decor = str(params.get("decor") or "uv_front")
        if decor not in ALLOWED_DECORS:
            raise ValueError(
                f"Неизвестный тип нанесения на основе: {decor!r}. Допустимые: {', '.join(ALLOWED_DECORS)}"
            )

        two_layers = bool(params.get("two_layers", False))
        top_material_id = "AcrylWhite3"
        top_decor = "uv_front"
        top_width_mm = width_mm
        top_height_mm = height_mm

        if two_layers:
            top_material_id = str(params.get("top_material_id") or "AcrylWhite3")
            if top_material_id not in ALLOWED_TOP_MATERIALS:
                raise ValueError(
                    f"Неизвестный или недопустимый материал накладки: {top_material_id!r}"
                )
            try:
                materials.hardsheet.get(top_material_id)
            except KeyError as exc:
                raise ValueError(
                    f"Материал накладки {top_material_id!r} не найден в каталоге hardsheet"
                ) from exc

            top_decor = str(params.get("top_decor") or "uv_front")
            if top_decor not in ALLOWED_TOP_DECORS:
                raise ValueError(
                    f"Неизвестный тип нанесения на накладке: {top_decor!r}. Допустимые: {', '.join(ALLOWED_TOP_DECORS)}"
                )

            raw_tw = params.get("top_width_mm")
            raw_th = params.get("top_height_mm")
            top_width_mm = width_mm if raw_tw is None else _to_float(raw_tw, "top_width_mm")
            top_height_mm = height_mm if raw_th is None else _to_float(raw_th, "top_height_mm")

            if top_width_mm < TOP_SIZE_MIN_MM or top_height_mm < TOP_SIZE_MIN_MM:
                raise ValueError(
                    f"Размер накладки должен быть не менее {int(TOP_SIZE_MIN_MM)} мм"
                )
            if top_width_mm > width_mm or top_height_mm > height_mm:
                raise ValueError(
                    "Размер накладки не может превышать размер основы"
                )

        raw_ribbon = params.get("ribbon_id")
        ribbon_id = str(raw_ribbon).strip() if raw_ribbon is not None else ""
        ribbon_spec = None
        if ribbon_id and ribbon_id.lower() != "none":
            try:
                ribbon_spec = materials.ribbon.get(ribbon_id)
            except KeyError as exc:
                raise ValueError(f"Неизвестный код ленты: {ribbon_id!r}") from exc

        def _cut_opts(w: float, h: float) -> Dict[str, Any]:
            if shape == "circle" and abs(w - h) <= 1e-6:
                return {"len_cut": math.pi * w}
            return {}

        def _decor_opts(decor_kind: str, w: float, h: float) -> Dict[str, Any]:
            if decor_kind == "none":
                return {}
            if decor_kind in ("uv_front", "uv_back"):
                return {"isUVPrint": {"size": [w, h]}}
            if decor_kind == "uv_both":
                return {"isUVPrint": {"size": [w, h], "double_application": True}}
            fill_share = get_margin("acrylicMedalsGraveFill") or 0.5
            return {"isGrave": 1, "isGraveFill": [w * fill_share, h]}

        layers: List[Dict[str, Any]]
        if not two_layers:
            opts: Dict[str, Any] = {"isCutLaser": _cut_opts(width_mm, height_mm)}
            if decor != "none":
                opts.update(_decor_opts(decor, width_mm, height_mm))
            layers = [
                {
                    "materialID": material_id,
                    "size": [width_mm, height_mm],
                    "isTop": False,
                    "options": opts,
                }
            ]
        else:
            base_opts: Dict[str, Any] = {"isCutLaser": _cut_opts(width_mm, height_mm)}
            if decor != "none":
                base_opts.update(_decor_opts(decor, width_mm, height_mm))
            base_layer = {
                "materialID": material_id,
                "size": [width_mm, height_mm],
                "isTop": False,
                "options": base_opts,
            }
            top_opts: Dict[str, Any] = {"isCutLaser": _cut_opts(top_width_mm, top_height_mm)}
            if top_decor != "none":
                top_opts.update(_decor_opts(top_decor, top_width_mm, top_height_mm))
            top_layer = {
                "materialID": top_material_id,
                "size": [top_width_mm, top_height_mm],
                "isTop": True,
                "options": top_opts,
            }
            layers = [base_layer, top_layer]

        layers_res = calc_acrylic_layers(n, layers, mode, strict=True)

        cost = float(layers_res.cost)
        price_total = float(layers_res.price)
        time_raw = float(layers_res.time_hours)
        weight_total = float(layers_res.weight_kg)
        materials_out = list(layers_res.materials)

        if ribbon_spec is not None:
            ribbon_unit_cost = ribbon_spec.get_cost(n)
            cost_ribbon = ribbon_unit_cost * n
            price_ribbon = cost_ribbon * (1.0 + MARGIN_MATERIAL)
            weight_ribbon = n * float(ribbon_spec.weight_per_unit or 0.0) / 1000.0

            cost += cost_ribbon
            price_total += price_ribbon
            weight_total += weight_ribbon
            materials_out = merge_materials(
                materials_out,
                [
                    material_line(
                        code=ribbon_spec.code,
                        name=ribbon_spec.description,
                        title=ribbon_spec.title or ribbon_spec.description,
                        quantity=n,
                        unit="шт",
                    )
                ],
            )

            if ribbon_spec.group == "RibbonPrint":
                sew_res = calc_sew_ribbon(n, mode.value)
                cost += sew_res.cost
                price_total += sew_res.price
                time_raw += sew_res.time_hours

        margin = get_margin("marginAcrylicMedals")
        price = float(price_total) * (1.0 + margin)
        time_hours = math.ceil(time_raw * 100) / 100
        time_ready = time_hours + layers_res.base_time_ready

        return {
            "cost": float(cost),
            "price": float(price),
            "unit_price": float(price) / max(1, n),
            "time_hours": time_hours,
            "time_ready": time_ready,
            "weight_kg": round(weight_total, 2),
            "materials": materials_out,
        }
