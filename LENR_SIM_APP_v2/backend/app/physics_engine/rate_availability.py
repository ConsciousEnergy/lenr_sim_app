"""Classify whether a rate block can support counts or a threshold verdict."""
from __future__ import annotations

import math
from typing import Any, Dict, Mapping, Optional

UNAVAILABLE_RATE_STATUSES = frozenset(
    {
        "unsupported_channel",
        "population_unknown",
        "loaded_isotope_unknown",
        "not_computable",
        "invalid",
        "missing",
        "unavailable",
    }
)
UNAVAILABLE_VALUE_STATUSES = frozenset({"unsupported", "missing", "invalid"})


def _finite_log10(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    number = float(value)
    if not math.isfinite(number):
        return None
    return number


def rate_availability(rate: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    """Classify whether a rate block can support a count or threshold."""
    block = dict(rate or {})
    status = str(block.get("rate_status") or "").strip()
    provenance = dict(block.get("provenance") or {})
    value_status = str(provenance.get("rate_value_status") or "").strip()
    log10_rate = _finite_log10(provenance.get("log10_rate_per_m3_s"))
    unavailable = (
        status in UNAVAILABLE_RATE_STATUSES
        or value_status in UNAVAILABLE_VALUE_STATUSES
    )
    if unavailable:
        reason = status or value_status or "unavailable"
        return {
            "available": False,
            "status": reason,
            "value_status": value_status or None,
            "log10_rate_per_m3_s": None,
            "note": (
                f"Rate not computed ({reason}). Event count, log count and "
                "threshold verdict stay unavailable."
            ),
        }
    return {
        "available": True,
        "status": status or "computed",
        "value_status": value_status or None,
        "log10_rate_per_m3_s": log10_rate,
        "note": None,
    }
