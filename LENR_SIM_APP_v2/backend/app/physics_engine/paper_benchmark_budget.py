"""Fixed paper rate budget, separate from the active-run expected-event count.

Review 03 L03. The manuscript §5A.3 comparator is the five-term sum
``23 + 12 + 5 + 5 - 85 = -40``. That value is a named paper benchmark under a
fixed exposure. It is not a recalculation of the selected experiment.

Active expected events use ``N = ∫ R dV dt``, or ``R · V · Δt · d`` for a
uniform on-state rate with duty ``d``. A cycle-averaged rate already includes
duty. Volume, exposure and time basis must be supplied; none is inferred from
the paper example or from the nominal calorimetric volume.

Unsupported, missing, or invalid rates stay unavailable. A placeholder 0.0 is
not an exact zero. A collapse-peak rate used as a run count is labelled as the
peak-rate approximation, not an empirical yield.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Mapping, Optional

from app.physics_engine.rate_availability import rate_availability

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
PEAK_RATE_APPROXIMATION_NOTE = (
    "If the peak rate persisted throughout the on-time. "
    "This is a peak-rate approximation, not an empirical yield."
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


def _unavailable_payload(
    *,
    availability: Mapping[str, Any],
    volume: Optional[float],
    time: Optional[float],
    duty: Optional[float],
    exposure_kind: Optional[str],
    rate_per_m3_s: Optional[float],
    rate_basis: Optional[str],
) -> Dict[str, Any]:
    return {
        "formula": ACTIVE_EVENTS_FORMULA,
        "status": str(availability.get("status") or "unavailable"),
        "missing": [],
        "n_events": None,
        "log10_n_events": None,
        "volume_m3": volume,
        "time_s": time,
        "duty_fraction": duty,
        "exposure_kind": exposure_kind,
        "rate_per_m3_s": rate_per_m3_s,
        "rate_status": availability.get("status"),
        "rate_basis": rate_basis,
        "peak_rate_approximation": rate_basis == "collapse_peak",
        "empirical_yield_available": False,
        "is_paper_benchmark": False,
        "note": availability.get("note"),
    }


def active_expected_events(
    *,
    rate_per_m3_s: Optional[float],
    volume_m3: Optional[float],
    time_s: Optional[float],
    duty_fraction: Optional[float],
    cycle_averaged: bool = False,
    rate_status: Optional[str] = None,
    rate_value_status: Optional[str] = None,
    log10_rate_per_m3_s: Optional[float] = None,
    rate_basis: Optional[str] = None,
) -> Dict[str, Any]:
    """Return active N only when the rate is available and the basis is supplied."""
    availability = rate_availability(
        {
            "rate_status": rate_status,
            "rate_per_m3_s": rate_per_m3_s,
            "provenance": {
                "rate_value_status": rate_value_status,
                "log10_rate_per_m3_s": log10_rate_per_m3_s,
            },
        }
    )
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

    reported_rate: Optional[float]
    try:
        reported_rate = float(rate_per_m3_s)
    except (TypeError, ValueError):
        reported_rate = None

    if not availability["available"]:
        return _unavailable_payload(
            availability=availability,
            volume=volume,
            time=time,
            duty=None if "exposure" in missing else duty,
            exposure_kind=exposure_kind,
            rate_per_m3_s=reported_rate,
            rate_basis=rate_basis,
        )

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
        "rate_per_m3_s": reported_rate,
        "rate_status": availability["status"],
        "rate_basis": rate_basis,
        "peak_rate_approximation": rate_basis == "collapse_peak",
        "empirical_yield_available": False,
        "is_paper_benchmark": False,
        "note": SUPPLY_BASIS_NOTE,
    }
    if missing:
        return payload

    if rate_per_m3_s is None:
        payload["status"] = "missing"
        payload["note"] = "Active rate is missing; expected events are not estimated."
        payload["n_events"] = None
        payload["log10_n_events"] = None
        return payload

    rate = float(rate_per_m3_s)
    if not math.isfinite(rate) or rate < 0.0:
        payload["status"] = "invalid"
        payload["note"] = "Active rate is missing or non-finite; expected events are not estimated."
        payload["n_events"] = None
        payload["log10_n_events"] = None
        return payload

    log10_rate = availability.get("log10_rate_per_m3_s")
    value_status = availability.get("value_status")
    n_events = rate * float(volume) * float(time) * float(duty)
    payload["missing"] = []

    if n_events > 0.0:
        payload["n_events"] = n_events
        payload["log10_n_events"] = math.log10(n_events)
        payload["status"] = "computed"
        payload["note"] = _computed_note(rate_basis)
        return payload

    if (
        value_status == "underflow"
        and log10_rate is not None
        and float(volume) > 0.0
        and float(time) > 0.0
        and float(duty) > 0.0
    ):
        payload["n_events"] = None
        payload["log10_n_events"] = (
            float(log10_rate)
            + math.log10(float(volume))
            + math.log10(float(time))
            + math.log10(float(duty))
        )
        payload["status"] = "computed"
        payload["note"] = (
            "Linear count underflowed; log10 N is retained from the finite log rate. "
            + _computed_note(rate_basis)
        )
        return payload

    payload["n_events"] = 0.0
    payload["log10_n_events"] = None
    payload["status"] = "exact_zero"
    payload["note"] = (
        "Active expected events are zero under the supplied basis. "
        "Distinct from the Paper benchmark."
    )
    return payload


def _computed_note(rate_basis: Optional[str]) -> str:
    if rate_basis == "collapse_peak":
        return PEAK_RATE_APPROXIMATION_NOTE
    return (
        "Active expected events for the supplied volume, exposure and time basis. "
        "Distinct from the Paper benchmark. Not an empirical yield."
    )
