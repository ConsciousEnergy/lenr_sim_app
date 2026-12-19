"""Fixed paper rate budget, separate from the active-run expected-event count.

Review 03 L03. The manuscript §5A.3 comparator is the five-term sum
``23 + 12 + 5 + 5 - 85 = -40``. That value is a named paper benchmark under a
fixed exposure. It is not a recalculation of the selected experiment.

Active expected events use ``N = ∫ R dV dt``, or ``R · V · Δt · d`` for a
uniform on-state rate with duty ``d``. A cycle-averaged rate already includes
duty. Volume, exposure and time basis must be supplied; none is inferred from
the paper example or from the nominal calorimetric volume.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Optional

PAPER_BENCHMARK_LABEL = "Paper benchmark"
PAPER_BENCHMARK_LOG10_N_EVENTS = -40.0
PAPER_BENCHMARK_LOG_TERMS: Dict[str, int] = {
    "n_atoms": 23,
    "attempt_hz": 12,
    "time_s": 5,
    "enhancement": 5,
    "p_bare": -85,
}
PAPER_BENCHMARK_ENHANCED_PROB_LOG10 = -80
ACTIVE_EVENTS_FORMULA = (
    "N = ∫ R dV dt; uniform on-state rate: N = R · V · Δt · d. "
    "A cycle-averaged rate already includes duty."
)
SUPPLY_BASIS_NOTE = (
    "Supply active volume, exposure and duration to estimate events for this run."
)


def paper_benchmark_log10_from_terms(
    terms: Optional[Dict[str, int]] = None,
) -> float:
    """Sum the five log10 terms. Defaults to the §5A.3 paper example."""
    row = dict(terms or PAPER_BENCHMARK_LOG_TERMS)
    return float(
        int(row["n_atoms"])
        + int(row["attempt_hz"])
        + int(row["time_s"])
        + int(row["enhancement"])
        + int(row["p_bare"])
    )


def paper_benchmark_payload() -> Dict[str, Any]:
    """Fixed comparator. Never overwritten by the active run."""
    return {
        "label": PAPER_BENCHMARK_LABEL,
        "log10_n_events": PAPER_BENCHMARK_LOG10_N_EVENTS,
        "log_terms": dict(PAPER_BENCHMARK_LOG_TERMS),
        "enhanced_prob_log10": PAPER_BENCHMARK_ENHANCED_PROB_LOG10,
        "compact_sum": "23+12+5-80",
        "fixed_exposure": True,
        "is_active_run": False,
        "closes_eq_open_rate_01": False,
        "lenr_proved": False,
        "note": (
            "Paper benchmark under the named §5A.3 exposure. "
            "Not the active-run expected-event count. EQ-OPEN-RATE-01 stays OPEN."
        ),
    }


def _finite_positive(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    number = float(value)
    if not math.isfinite(number) or number <= 0.0:
        return None
    return number


def _duty_in_unit_interval(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    number = float(value)
    if not math.isfinite(number) or number < 0.0 or number > 1.0:
        return None
    return number


def rate_includes_duty(provenance: Optional[Dict[str, Any]]) -> bool:
    """True when the imported rate is already cycle-averaged."""
    prov = dict(provenance or {})
    return bool(
        prov.get("cycle_averaged")
        or prov.get("duty_included")
        or prov.get("rate_includes_duty")
    )


def active_expected_events(
    *,
    rate_per_m3_s: float,
    volume_m3: Optional[float],
    time_s: Optional[float],
    duty_fraction: Optional[float],
    cycle_averaged: bool = False,
) -> Dict[str, Any]:
    """Return active N only when volume, exposure and time basis are supplied."""
    missing: list[str] = []
    volume = _finite_positive(volume_m3)
    time = _finite_positive(time_s)
    if volume is None:
        missing.append("volume")
    if time is None:
        missing.append("time_basis")

    duty: Optional[float]
    exposure_kind: Optional[str]
    if cycle_averaged:
        duty = 1.0
        exposure_kind = "cycle_averaged_rate_includes_duty"
    else:
        duty = _duty_in_unit_interval(duty_fraction)
        exposure_kind = "duty_fraction" if duty is not None else None
        if duty is None:
            missing.append("exposure")

    payload: Dict[str, Any] = {
        "formula": ACTIVE_EVENTS_FORMULA,
        "status": "basis_not_supplied",
        "missing": missing,
        "n_events": None,
        "log10_n_events": None,
        "volume_m3": volume,
        "time_s": time,
        "duty_fraction": None if "exposure" in missing else duty,
        "exposure_kind": exposure_kind,
        "rate_per_m3_s": float(rate_per_m3_s),
        "is_paper_benchmark": False,
        "note": SUPPLY_BASIS_NOTE,
    }
    if missing:
        return payload

    rate = float(rate_per_m3_s)
    if not math.isfinite(rate) or rate < 0.0:
        payload["status"] = "invalid"
        payload["note"] = "Active rate is missing or non-finite; expected events are not estimated."
        return payload

    n_events = rate * float(volume) * float(time) * float(duty)
    payload["n_events"] = n_events
    payload["missing"] = []
    if n_events > 0.0:
        payload["log10_n_events"] = math.log10(n_events)
        payload["status"] = "computed"
        payload["note"] = (
            "Active expected events for the supplied volume, exposure and time basis. "
            "Distinct from the Paper benchmark."
        )
        return payload
    payload["status"] = "exact_zero"
    payload["note"] = (
        "Active expected events are zero under the supplied basis. "
        "Distinct from the Paper benchmark."
    )
    return payload
