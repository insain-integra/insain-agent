"""
Калькулятор АКРИЛОВЫХ ПРИЗОВ.

Мигрировано из js_legacy/calc/calcAcrilycPrizes.js.
Слои акрила: лазерная резка/гравировка, УФ-печать, УФ-склейка лицевой части к основанию.
"""

from __future__ import annotations

import math
from typing import Any, Dict, Mapping

from calculators.base import BaseCalculator, ProductionMode, parse_mode
from calculators.laser import LaserCalculator
from calculators.uv_print import UVPrintCalculator
from common.acrylic_layers import calc_acrylic_layers
from common.markups import get_margin
from common.process_tools import calc_uv_gluing


class AcrylicPrizesCalculator(BaseCalculator):
    """Акриловые призы: лазерная резка, УФ-печать, склейка слоёв."""

    slug = "acrylic_prizes"
    name = "Акриловые призы"
    description = "Расчёт акриловых призов: лазерная резка/гравировка, УФ-печать, склейка слоёв."

    def get_param_schema(self) -> Dict[str, Any]:
        return {
            "slug": self.slug,
            "title": self.name,
            "params": [
                {
                    "name": "quantity",
                    "type": "integer",
                    "required": True,
                    "title": "Тираж",
                    "validation": {"min": 1, "max": 10000},
                },
                {
                    "name": "layers",
                    "type": "array",
                    "required": True,
                    "title": "Слои",
                    "description": "Список слоёв: [{materialID, size: [w,h], isTop, options: {isGrave, isGraveFill, isGraveContur, isCutLaser, isUVPrint}}]",
                },
                {
                    "name": "mode",
                    "type": "integer",
                    "required": False,
                    "default": int(ProductionMode.STANDARD),
                    "title": "Режим",
                },
            ],
            "param_groups": {"main": ["quantity"], "layers": ["layers"], "mode": ["mode"]},
        }

    def get_options(self) -> Dict[str, Any]:
        return {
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
                    "quantity": {"type": "integer", "minimum": 1, "description": "Тираж"},
                    "layers": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "materialID": {"type": "string", "description": "Код материала hardsheet"},
                                "size": {"type": "array", "items": {"type": "number"}, "description": "[ширина, высота] мм"},
                                "isTop": {"type": "boolean", "description": "Лицевой слой (склеивается с основанием)"},
                                "options": {
                                    "type": "object",
                                    "properties": {
                                        "isGrave": {"type": "integer"},
                                        "isGraveFill": {
                                            "type": "array",
                                            "items": {"type": "number"},
                                            "description": "Заливка гравировки [w,h] мм",
                                        },
                                        "isGraveContur": {
                                            "type": "array",
                                            "items": {"type": "number"},
                                            "description": "Контур гравировки [w,l] мм",
                                        },
                                        "isCutLaser": {"type": "object"},
                                        "isUVPrint": {"type": "object", "description": "Область печати {size: [w,h]}"},
                                    },
                                },
                            },
                        },
                    },
                    "mode": {"type": "integer", "enum": [0, 1, 2], "default": 1},
                },
                "required": ["quantity", "layers"],
            },
        }

    def calculate(self, params: Mapping[str, Any]) -> Dict[str, Any]:
        n = int(params.get("quantity", 1))
        layers = params.get("layers", [])
        mode = parse_mode(params.get("mode"))

        layers_res = calc_acrylic_layers(
            n,
            layers,
            mode,
            strict=False,
            laser_calc=LaserCalculator(),
            uv_calc=UVPrintCalculator(),
            uv_gluing=calc_uv_gluing,
        )

        margin = get_margin("marginAcrilycPrizes")
        # JS: без Math.ceil на price
        price = layers_res.price * (1 + margin)
        time_hours = math.ceil(layers_res.time_hours * 100) / 100
        time_ready = time_hours + layers_res.time_ready_layers

        return {
            "cost": float(layers_res.cost),
            "price": float(price),
            "unit_price": float(price) / max(1, n),
            "time_hours": time_hours,
            "time_ready": time_ready,
            "weight_kg": round(layers_res.weight_kg, 2),
            "materials": layers_res.materials,
        }
