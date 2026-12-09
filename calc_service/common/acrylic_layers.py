"""
Общий модуль расчёта слоёв акрила (лазерная резка/гравировка, УФ-печать, УФ-склейка).

Используется калькуляторами ``acrylic_prizes`` и ``acrylic_medals``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from calculators.base import ProductionMode, parse_mode
from calculators.laser import LaserCalculator
from calculators.uv_print import UVPrintCalculator
from common.process_tools import calc_uv_gluing


def merge_materials(
    a: List[Dict[str, Any]],
    b: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Объединить списки материалов по ``code``, суммируя ``quantity``."""
    by_code: Dict[str, Dict[str, Any]] = {}
    for m in a + b:
        code = m.get("code", "")
        if code in by_code:
            q = by_code[code].get("quantity", 0)
            by_code[code]["quantity"] = q + m.get("quantity", 0)
        else:
            by_code[code] = dict(m)
    return list(by_code.values())


@dataclass
class AcrylicLayersResult:
    """Результат расчёта слоёв акрила до итоговой наценки и округления времени."""

    cost: float
    price: float
    time_hours: float
    time_ready_layers: float
    base_time_ready: float
    weight_kg: float
    materials: List[Dict[str, Any]]


def calc_acrylic_layers(
    quantity: int,
    layers: Sequence[Mapping[str, Any]],
    mode: int | ProductionMode = 1,
    *,
    strict: bool = False,
    laser_calc: Optional[LaserCalculator] = None,
    uv_calc: Optional[UVPrintCalculator] = None,
    uv_gluing: Optional[Callable[[int, Sequence[float], int], Any]] = None,
) -> AcrylicLayersResult:
    """
    Рассчитать стоимость, время, вес и материалы набора акриловых слоёв.

    :param quantity: тираж изделий, шт
    :param layers: список слоёв ``[{materialID, size: [w, h], isTop, options: {...}}]``
    :param mode: режим производства (0 — эконом, 1 — стандарт, 2 — экспресс)
    :param strict: если ``True``, пробрасывать ошибки операций (иначе подавлять как в ``acrylic_prizes``)
    """
    n = int(quantity)
    parsed_mode = mode if isinstance(mode, ProductionMode) else parse_mode(mode)

    if not layers:
        raise ValueError("Укажите хотя бы один слой")

    mode_laser = parsed_mode.value
    mode_uv = parsed_mode.value
    mode_gluing = parsed_mode.value

    seen_laser = False
    seen_uv = False
    seen_gluing = False

    max_size_base = [0.0, 0.0]
    for layer in layers:
        if not isinstance(layer, Mapping):
            continue
        if not layer.get("isTop", False):
            size = layer.get("size", [0, 0])
            if len(size) >= 2:
                max_size_base[0] = max(max_size_base[0], float(size[0]))
                max_size_base[1] = max(max_size_base[1], float(size[1]))

    cost_layers = 0.0
    price_layers = 0.0
    time_layers = 0.0
    weight_layers = 0.0
    time_ready_layers = 0.0
    base_time_ready_layers = 0.0
    materials_out: List[Dict[str, Any]] = []

    laser_calc = laser_calc or LaserCalculator()
    uv_calc = uv_calc or UVPrintCalculator()
    gluing_fn = uv_gluing or calc_uv_gluing

    for layer in layers:
        if not isinstance(layer, Mapping):
            continue
        material_id = str(layer.get("materialID", "") or "")
        size = layer.get("size", [0, 0])
        if len(size) < 2:
            size = [0, 0]
        size_f = [float(size[0]), float(size[1])]
        is_top = bool(layer.get("isTop", False))
        options = layer.get("options", {}) or {}

        cost_layer = 0.0
        price_layer = 0.0
        time_layer = 0.0
        weight_layer = 0.0
        time_ready_layer = 0.0
        base_time_ready_layer = 0.0
        materials_layer: List[Dict[str, Any]] = []

        # Как в JS: options.has('isCutLaser') — пустой {} тоже включает резку.
        has_cut_laser = "isCutLaser" in options and options.get("isCutLaser") is not None
        has_grave = options.get("isGrave") is not None
        if has_grave or has_cut_laser:
            laser_params: Dict[str, Any] = {
                "quantity": n,
                "width": size_f[0],
                "height": size_f[1],
                "material_id": material_id or "PVC3",
                "mode": mode_laser,
            }
            if has_grave:
                laser_params["is_grave"] = options["isGrave"]
                # Форма/JS шлют isGraveFill; старый snake_case тоже читаем.
                grave_fill = options.get("isGraveFill", options.get("is_grave_fill"))
                if grave_fill is not None:
                    laser_params["is_grave_fill"] = grave_fill
                grave_contur = options.get("isGraveContur", options.get("is_grave_contur"))
                if grave_contur is not None:
                    laser_params["is_grave_contur"] = grave_contur
            if has_cut_laser:
                cut_raw = options.get("isCutLaser")
                laser_params["is_cut_laser"] = cut_raw if isinstance(cut_raw, dict) else {}
            try:
                laser_result = laser_calc.calculate(laser_params)
                cost_layer += laser_result["cost"]
                price_layer += laser_result["price"]
                time_layer += laser_result["time_hours"]
                weight_layer += laser_result.get("weight_kg", 0)
                materials_layer = merge_materials(materials_layer, laser_result.get("materials", []))
                if not seen_laser:
                    seen_laser = True
                    op_base_ready = max(
                        0.0,
                        float(laser_result.get("time_ready", 0))
                        - float(laser_result.get("time_hours", 0)),
                    )
                    base_time_ready_layer = max(base_time_ready_layer, op_base_ready)
                # Как в JS: timeReady операции только с первого вызова (mode > 0).
                if mode_laser > 0:
                    mode_laser = 0
                    time_ready_layer = max(time_ready_layer, laser_result.get("time_ready", 0))
            except Exception:
                if strict:
                    raise

        if options.get("isUVPrint"):
            uv_opts = options["isUVPrint"]
            if isinstance(uv_opts, Mapping):
                size_print = uv_opts.get("size", size_f)
            else:
                size_print = size_f
            if len(size_print) < 2:
                size_print = size_f
            # Как в JS calcAcrilycPrizes: sizeItem = sizePrint (не размер слоя).
            size_print_f = [float(size_print[0]), float(size_print[1])]
            uv_params = {
                "quantity": n,
                "width": size_print_f[0],
                "height": size_print_f[1],
                "item_width": size_print_f[0],
                "item_height": size_print_f[1],
                "resolution": uv_opts.get("resolution", 2) if isinstance(uv_opts, Mapping) else 2,
                "color": uv_opts.get("color", "4+1") if isinstance(uv_opts, Mapping) else "4+1",
                "surface": uv_opts.get("surface", "plain") if isinstance(uv_opts, Mapping) else "plain",
                "double_application": bool(uv_opts.get("double_application", False))
                if isinstance(uv_opts, Mapping)
                else False,
                "mode": mode_uv,
            }
            try:
                uv_result = uv_calc.calculate(uv_params)
                cost_layer += uv_result["cost"]
                price_layer += uv_result["price"]
                time_layer += uv_result["time_hours"]
                weight_layer += uv_result.get("weight_kg", 0)
                materials_layer = merge_materials(materials_layer, uv_result.get("materials", []))
                if not seen_uv:
                    seen_uv = True
                    op_base_ready = max(
                        0.0,
                        float(uv_result.get("time_ready", 0))
                        - float(uv_result.get("time_hours", 0)),
                    )
                    base_time_ready_layer = max(base_time_ready_layer, op_base_ready)
                if mode_uv > 0:
                    mode_uv = 0
                    time_ready_layer = max(time_ready_layer, uv_result.get("time_ready", 0))
            except Exception:
                if strict:
                    raise

        if is_top and max_size_base[0] > 0 and max_size_base[1] > 0:
            try:
                gluing_result = gluing_fn(n, max_size_base, mode_gluing)
                cost_layer += gluing_result.cost
                price_layer += gluing_result.price
                time_layer += gluing_result.time_hours
                weight_layer += gluing_result.weight_kg
                materials_layer = merge_materials(materials_layer, gluing_result.materials)
                if not seen_gluing:
                    seen_gluing = True
                    op_base_ready = max(
                        0.0,
                        float(gluing_result.time_ready) - float(gluing_result.time_hours),
                    )
                    base_time_ready_layer = max(base_time_ready_layer, op_base_ready)
                if mode_gluing > 0:
                    mode_gluing = 0
                    time_ready_layer = max(time_ready_layer, gluing_result.time_ready)
            except Exception:
                if strict:
                    raise

        cost_layers += cost_layer
        price_layers += price_layer
        time_layers += time_layer
        weight_layers += weight_layer
        time_ready_layers = max(time_ready_layers, time_ready_layer)
        base_time_ready_layers = max(base_time_ready_layers, base_time_ready_layer)
        materials_out = merge_materials(materials_out, materials_layer)

    return AcrylicLayersResult(
        cost=float(cost_layers),
        price=float(price_layers),
        time_hours=float(time_layers),
        time_ready_layers=float(time_ready_layers),
        base_time_ready=float(base_time_ready_layers),
        weight_kg=float(weight_layers),
        materials=materials_out,
    )
