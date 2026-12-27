"""Classify whether a rate block can support counts or a threshold verdict."""
from __future__ import annotations

import math
from typing import Any, Dict, Mapping, Optional, Tuple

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
JUSTIFIED_ZERO_STATUSES = frozenset({"underflow", "exact_zero"})


def _finite_log10(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    number = float(value)
    if not math.isfinite(number):
        return None
    return number


def _rate_value(block: Mapping[str, Any]) -> Tuple[Optional[float], str]:
    """Return the linear rate and whether it is absent, invalid, or usable."""
    if "rate_per_m3_s" not in block or block.get("rate_per_m3_s") is None:
        return None, "absent"
    try:
        number = float(block.get("rate_per_m3_s"))
    except (TypeError, ValueError):
        return None, "invalid"
    if not math.isfinite(number) or number < 0.0:
        return number, "invalid"
    return number, "usable"


def _unavailable(
    *,
    reason: str,
    value_status: str,
    note: Optional[str] = None,
) -> Dict[str, Any]:
    return {
        "available": False,
        "status": reason,
        "value_status": value_status or None,
        "log10_rate_per_m3_s": None,
        "note": note
        or (
            f"Rate not computed ({reason}). Event count, log count and "
            "threshold verdict stay unavailable."
        ),
    }


def serialized_rate_per_m3_s(rate: Optional[Mapping[str, Any]]) -> Optional[float]:
    """JSON value for a rate. Unavailable channels serialize as null, not 0.0."""
    block = dict(rate or {})
    if not rate_availability(block)["available"]:
        return None
    raw = block.get("rate_per_m3_s")
    if raw is None:
        return None
    return float(raw)


def rate_availability(rate: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    """Classify whether a rate block can support a count or threshold."""
    block = dict(rate or {})
    status = str(block.get("rate_status") or "").strip()
    provenance = dict(block.get("provenance") or {})
    value_status = str(provenance.get("rate_value_status") or "").strip()
    log10_rate = _finite_log10(provenance.get("log10_rate_per_m3_s"))
    _number, value_state = _rate_value(block)
    justified_zero = (
        status in JUSTIFIED_ZERO_STATUSES or value_status in JUSTIFIED_ZERO_STATUSES
    )

    # A non-finite or negative value is unusable even if a label says otherwise.
    if value_state == "invalid":
        return _unavailable(reason="invalid", value_status=value_status or "invalid")
    if status in UNAVAILABLE_RATE_STATUSES or value_status in UNAVAILABLE_VALUE_STATUSES:
        reason = status or value_status or "unavailable"
        return _unavailable(reason=reason, value_status=value_status)
    if value_state == "absent" and not justified_zero:
        return _unavailable(reason="missing", value_status=value_status or "missing")
    return {
        "available": True,
        "status": status or "computed",
        "value_status": value_status or None,
        "log10_rate_per_m3_s": log10_rate,
        "note": None,
    }
