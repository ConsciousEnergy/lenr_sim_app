"""Unclamped Gamow probabilities and enhancement caps carried in log space.

``exp(-exponent)`` underflows float64 near exponent ≈ 745. Room-temperature
D–D Gamow exponents are thousands, so a clamp (200, 500, 700) replaces the
barrier with a floor. Keep the log finite, report linear underflow as 0, and
form ratios from the exponent difference.
"""
from __future__ import annotations

import math
import sys
from typing import Any, Dict, Optional

from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR

_LN10 = math.log(10.0)
_LOG10_MAX = math.log10(sys.float_info.max)
_LOG10_MIN = math.log10(sys.float_info.min)
_SATURATION_RTOL = 1e-9


def log10_gamow_probability(exponent: float) -> Optional[float]:
    """log10(exp(-exponent)). Finite for any finite exponent."""
    if not math.isfinite(exponent):
        return None
    return -float(exponent) / _LN10


def linear_gamow_probability(exponent: float) -> tuple[float, str]:
    """Linear P = exp(-exponent), or 0 with status ``underflow``."""
    log10_p = log10_gamow_probability(exponent)
    if log10_p is None:
        return 0.0, "invalid"
    if log10_p >= _LOG10_MIN:
        return math.exp(-float(exponent)), "finite"
    return 0.0, "underflow"


def log10_gamow_ratio(exponent_numerator: float, exponent_denominator: float) -> Optional[float]:
    """log10(P_num / P_den) = (exponent_den - exponent_num) / ln(10)."""
    if not math.isfinite(exponent_numerator) or not math.isfinite(exponent_denominator):
        return None
    return (float(exponent_denominator) - float(exponent_numerator)) / _LN10


def linear_from_log10(log10_value: Optional[float]) -> float:
    if log10_value is None or not math.isfinite(log10_value):
        return 0.0
    if log10_value >= _LOG10_MAX:
        return sys.float_info.max
    if log10_value < _LOG10_MIN:
        return 0.0
    return 10.0 ** float(log10_value)


def log10_product(*factors: float) -> Optional[float]:
    """Sum of log10 of positive finite factors. None if any factor is unusable."""
    total = 0.0
    for factor in factors:
        value = float(factor)
        if not math.isfinite(value) or value <= 0.0:
            return None
        total += math.log10(value)
    return total


def display_enhancement(
    raw: float,
    *,
    ceiling: float = MAX_ENHANCEMENT_FACTOR,
    floor: float = 1.0,
) -> Dict[str, Any]:
    """Cap the displayed multiplier; keep the uncapped log10."""
    raw_value = float(raw)
    if not math.isfinite(raw_value) or raw_value <= 0.0:
        return {
            "enhancement_factor": float(floor),
            "log10_enhancement_raw": None,
            "is_saturated": False,
            "enhancement_raw_status": "invalid",
        }
    log10_raw = math.log10(raw_value)
    displayed = min(max(raw_value, float(floor)), float(ceiling))
    saturated = raw_value >= float(ceiling) * (1.0 - _SATURATION_RTOL)
    return {
        "enhancement_factor": displayed,
        "log10_enhancement_raw": log10_raw,
        "is_saturated": saturated,
        "enhancement_raw_status": "finite",
    }


def display_enhancement_from_log10(
    log10_raw: Optional[float],
    *,
    ceiling: float = MAX_ENHANCEMENT_FACTOR,
    floor: float = 1.0,
) -> Dict[str, Any]:
    """Same as :func:`display_enhancement` when the raw value may overflow."""
    if log10_raw is None or not math.isfinite(log10_raw):
        return display_enhancement(float("nan"), ceiling=ceiling, floor=floor)
    raw = linear_from_log10(log10_raw)
    fields = display_enhancement(raw if raw > 0.0 else float("nan"), ceiling=ceiling, floor=floor)
    fields["log10_enhancement_raw"] = float(log10_raw)
    fields["is_saturated"] = float(log10_raw) >= math.log10(float(ceiling)) * (1.0 - _SATURATION_RTOL)
    if raw <= 0.0 and log10_raw < math.log10(float(floor)):
        fields["enhancement_factor"] = float(floor)
        fields["enhancement_raw_status"] = "underflow"
    return fields


def stamp_observables(observables: Dict[str, Any], fields: Dict[str, Any]) -> Dict[str, Any]:
    """Copy saturation diagnostics onto a module observable map."""
    stamped = dict(observables)
    stamped["log10_enhancement_raw"] = fields.get("log10_enhancement_raw")
    stamped["enhancement_is_saturated"] = 1.0 if fields.get("is_saturated") else 0.0
    return stamped
