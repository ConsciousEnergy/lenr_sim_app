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
        "numerical_failure",
        "out_of_domain",
    }
)
UNAVAILABLE_VALUE_STATUSES = frozenset({"unsupported", "missing", "invalid"})
JUSTIFIED_ZERO_STATUSES = frozenset({"underflow", "exact_zero"})
TYPED_STATUS_FROM_REASON = {
    "unsupported_channel": "unsupported_channel",
    "unsupported": "unsupported_channel",
    "population_unknown": "missing_input",
    "loaded_isotope_unknown": "missing_input",
    "not_computable": "unavailable",
    "invalid": "numerical_failure",
    "missing": "missing_input",
    "unavailable": "unavailable",
    "numerical_failure": "numerical_failure",
    "out_of_domain": "out_of_domain",
}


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
    # Tiny positive rates keep a finite log10 even when the linear field is small.
    if log10_rate is None and value_state == "usable" and _number is not None and _number > 0.0:
        log10_rate = math.log10(_number)
    reported = status or "computed"
    if value_state == "invalid":
        return _unavailable(reason="invalid", value_status=value_status or "invalid")
    if reported == "computed" and value_status in UNAVAILABLE_VALUE_STATUSES:
        return _unavailable(reason=value_status, value_status=value_status)
    if reported == "computed" and value_state != "usable" and not justified_zero:
        return _unavailable(reason="invalid", value_status=value_status or "invalid")
    return {
        "available": True,
        "status": reported,
        "value_status": value_status or None,
        "log10_rate_per_m3_s": log10_rate,
        "note": None,
    }


def typed_status_for_rate(
    rate: Optional[Mapping[str, Any]],
    availability: Optional[Mapping[str, Any]] = None,
) -> str:
    """Map a rate block onto quantity-results-v1 statuses."""
    block = dict(rate or {})
    verdict = dict(availability or rate_availability(block))
    provenance = dict(block.get("provenance") or {})
    value_status = str(
        provenance.get("rate_value_status") or verdict.get("value_status") or ""
    ).strip()
    if not verdict.get("available"):
        reason = str(verdict.get("status") or "unavailable")
        return TYPED_STATUS_FROM_REASON.get(reason, "unavailable")
    if value_status in {"finite", "exact_zero", "underflow"}:
        return value_status
    number, state = _rate_value(block)
    if state != "usable" or number is None:
        return "unavailable"
    if number == 0.0:
        return "exact_zero"
    return "finite"


def rates_equal_in_log_space(
    left_log10: Optional[float],
    right_log10: Optional[float],
    *,
    abs_tol: float = 1e-9,
) -> bool:
    """Compare tiny positive rates by their log10 values."""
    left = _finite_log10(left_log10)
    right = _finite_log10(right_log10)
    if left is None or right is None:
        return False
    return abs(left - right) <= abs_tol
