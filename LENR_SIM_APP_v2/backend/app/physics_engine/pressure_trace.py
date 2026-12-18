"""Additive pressure trace on the retained collapse grid.

Review 06 item 1. Each retained sample carries the solver gas law, the
reporting proxy (raw and ceiling), and the wall terms used by the RP/KM
right-hand sides. Undefined cells are ``None`` (JSON null): a blank carries
no numerical value. This module reads solver state. It does not change
``_gas_pressure``, ``conditions_at_radius``, enhancement inputs, or the
production Keller-Miksis derivative.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence

from app.physics_engine.bubble_phase_schedule import (
    CANONICAL_PHASES,
    MINIMUM_CENTER,
    PHASE_SCHEDULE,
)

PRESSURE_TRACE_SCHEMA = "lenr-pressure-trace-v1"
REPORTING_PRESSURE_CEILING_PA = 1.0e10
GAS_LAW_REL_TOL = 1e-9
GUARD_REL = 1e-9

PRESSURE_SERIES = (
    "gas_law_pa",
    "reporting_proxy_raw_pa",
    "reporting_proxy_pa",
    "far_field_pa",
    "surface_pa",
    "viscous_pa",
    "electric_pa",
    "net_drive_pa",
    "gas_over_proxy_raw",
)


def _finite_or_none(value: Any) -> Optional[float]:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    if not math.isfinite(number):
        return None
    return number


def _guard_floor_m(model: Any) -> float:
    return float(model.hard_core_radius) * (1.0 + GUARD_REL)


def analytic_solver_gas_pressure_pa(model: Any, radius_m: float) -> Optional[float]:
    """Hard-core polytropic gas pressure, or ``None`` when the law is undefined."""
    radius = _finite_or_none(radius_m)
    if radius is None:
        return None
    r0 = float(model.bubble.initial_radius)
    h = float(model.hard_core_radius)
    gamma = float(model.bubble.polytropic_index)
    volume = radius**3 - h**3
    reference = r0**3 - h**3
    if volume <= 0.0 or reference <= 0.0:
        return None
    p0 = float(model.bubble.ambient_pressure) + 2.0 * float(model.bubble.surface_tension) / r0
    value = p0 * (reference / volume) ** gamma
    return _finite_or_none(value)


def _blank_pressures(reason: str) -> Dict[str, Any]:
    row = {name: None for name in PRESSURE_SERIES}
    row["blank_reason"] = reason
    return row


def evaluate_sample_pressures(
    model: Any,
    *,
    time_s: Any,
    radius_m: Any,
    wall_velocity_m_s: Any,
) -> Dict[str, Any]:
    """Pressure cells for one retained sample. Undefined cells stay ``None``."""
    time_value = _finite_or_none(time_s)
    radius = _finite_or_none(radius_m)
    velocity = _finite_or_none(wall_velocity_m_s)
    if time_value is None or radius is None:
        return _blank_pressures("state_not_finite")
    if radius <= _guard_floor_m(model):
        return _blank_pressures("hard_core_guard")

    analytic = analytic_solver_gas_pressure_pa(model, radius)
    terms = model.pressure_terms(radius, velocity if velocity is not None else 0.0, time_value)
    gas_law = _finite_or_none(terms.get("P_gas"))
    if analytic is None or gas_law is None:
        return _blank_pressures("gas_law_consistency_failed")
    scale = max(1.0, abs(analytic))
    if abs(gas_law - analytic) > GAS_LAW_REL_TOL * scale:
        return _blank_pressures("gas_law_consistency_failed")

    conditions = model.conditions_at_radius(radius)
    proxy_raw = _finite_or_none(conditions.get("pressure_raw"))
    proxy = _finite_or_none(conditions.get("pressure"))
    far_field = _finite_or_none(terms.get("P_infinity"))
    surface = _finite_or_none(terms.get("P_surface"))
    electric = _finite_or_none(terms.get("P_electric"))
    viscous = None
    net_drive = None
    reason = None
    if velocity is None:
        reason = "wall_velocity_undefined"
    else:
        viscous = _finite_or_none(terms.get("P_viscous"))
        if (
            gas_law is not None
            and surface is not None
            and viscous is not None
            and electric is not None
            and far_field is not None
        ):
            net_drive = gas_law - surface - viscous + electric - far_field
            if not math.isfinite(net_drive):
                net_drive = None
                reason = "state_not_finite"

    ratio = None
    if gas_law is not None and proxy_raw is not None and proxy_raw != 0.0:
        ratio = gas_law / proxy_raw
        if not math.isfinite(ratio):
            ratio = None

    if proxy is None or proxy_raw is None or far_field is None or surface is None or electric is None:
        reason = reason or "state_not_finite"

    return {
        "gas_law_pa": gas_law,
        "reporting_proxy_raw_pa": proxy_raw,
        "reporting_proxy_pa": proxy,
        "far_field_pa": far_field,
        "surface_pa": surface,
        "viscous_pa": viscous,
        "electric_pa": electric,
        "net_drive_pa": net_drive,
        "gas_over_proxy_raw": ratio,
        "blank_reason": reason,
    }


def build_pressure_trace(model: Any, trajectory: Dict[str, Any]) -> Dict[str, Any]:
    """Align solver and reporting pressures to the retained trajectory grid."""
    if not trajectory:
        return {}
    times = trajectory.get("time_s")
    radii_um = trajectory.get("radius_um")
    if not isinstance(times, Sequence) or not isinstance(radii_um, Sequence):
        return {}
    n = min(len(times), len(radii_um))
    if n < 1:
        return {}
    velocities = trajectory.get("wall_velocity_m_s")
    has_velocity = isinstance(velocities, Sequence)

    series: Dict[str, List[Optional[float]]] = {name: [] for name in PRESSURE_SERIES}
    blank_reason: List[Optional[str]] = []
    for i in range(n):
        velocity = velocities[i] if has_velocity and i < len(velocities) else None
        row = evaluate_sample_pressures(
            model,
            time_s=times[i],
            radius_m=float(radii_um[i]) * 1e-6 if _finite_or_none(radii_um[i]) is not None else None,
            wall_velocity_m_s=velocity,
        )
        for name in PRESSURE_SERIES:
            series[name].append(row[name])
        blank_reason.append(row["blank_reason"])

    min_index = trajectory.get("min_radius_sample_index")
    return {
        "schema": PRESSURE_TRACE_SCHEMA,
        "grid": "collapse_trajectory",
        "sample_count": n,
        "min_radius_sample_index": min_index if isinstance(min_index, int) else None,
        "time_s": [float(times[i]) for i in range(n)],
        "radius_um": [float(radii_um[i]) for i in range(n)],
        **series,
        "blank_reason": blank_reason,
        "blank_cell": "JSON null; a blank carries no numerical value",
        "enhancement_input": False,
        "note": (
            "Gas-law pressure is the solver polytropic law with surface tension "
            "and a hard core. The reporting proxy is the ambient-normalized "
            "power law used by enhancement, the 50-row timeline, and "
            "max_pressure. Both definitions stay in place."
        ),
    }


def build_pressure_basis(enhancement_pressure_choice: Optional[str] = None) -> Dict[str, Any]:
    """Name each exported pressure so a client can tell which quantity it is."""
    from app.physics_engine.pressure_choice import apply_pressure_choice_to_basis

    basis = {
        "schema": "lenr-pressure-basis-v1",
        "unit": "Pa",
        "gas_law": {
            "series": "gas_law_pa",
            "law": (
                "(p0 + 2*sigma/R0) * ((R0^3 - h^3) / (R^3 - h^3))^gamma, "
                "h = R0/1000"
            ),
            "source": "BubbleLatticeInteraction.pressure_terms.P_gas",
            "enhancement_input": False,
            "note": (
                "Solver polytropic gas law with surface tension and a hard core. "
                "Not the enhancement input under the legacy default."
            ),
        },
        "reporting_proxy": {
            "series": "reporting_proxy_pa",
            "raw_series": "reporting_proxy_raw_pa",
            "law": "min(p0 * (R0/R)^(3*gamma), 1e10 Pa); radius floored at R0/1000",
            "source": "conditions_at_radius pressure / pressure_raw",
            "ceiling_pa": REPORTING_PRESSURE_CEILING_PA,
            "enhancement_input": True,
            "note": (
                "This is the pressure currently consumed by enhancement, "
                "timeline pressure_bar, and max_pressure_bar. It is not the "
                "solver gas pressure."
            ),
        },
        "far_field": {
            "series": "far_field_pa",
            "law": "p_inf = p0 + p_a * sin(2*pi*f*t)",
        },
        "surface": {"series": "surface_pa", "law": "2*sigma/R"},
        "viscous": {
            "series": "viscous_pa",
            "law": "4*mu*U/R",
            "sign": "signed; a negative wall speed reverses the viscous contribution",
        },
        "electric": {
            "series": "electric_pa",
            "law": "epsilon0 * E0^2 / 2 * (R0/R)^4",
            "assumption": (
                "Field scaling E ~ (R0/R)^2, the positive sign, and vacuum "
                "permittivity are code assumptions."
            ),
        },
        "net_drive": {
            "series": "net_drive_pa",
            "law": "p_g - 2*sigma/R - 4*mu*U/R + p_E - p_inf",
        },
        "ratio": {
            "series": "gas_over_proxy_raw",
            "law": "gas_law / reporting_proxy_raw",
        },
        "blank_cell": "null when the radius is at the hard-core guard, the state is non-finite, wall velocity is missing, or the gas law fails a consistency check",
        "not_fed_to_enhancement": True,
    }
    return apply_pressure_choice_to_basis(basis, enhancement_pressure_choice)


def build_schedule_provenance(
    *,
    simulated_duration_s: float,
    num_cycles: int,
    frequency_hz: float,
) -> Dict[str, Any]:
    """Presentation-schedule provenance for phase names and timeline seconds."""
    duration = _finite_or_none(simulated_duration_s) or 0.0
    frequency = _finite_or_none(frequency_hz) or 0.0
    return {
        "schema": "lenr-schedule-provenance-v1",
        "kind": "presentation_schedule",
        "phase_names_are_motion_labels": False,
        "canonical_phases": list(CANONICAL_PHASES),
        "segments": [
            {"name": name, "start_inclusive": start, "end_exclusive": end}
            for name, start, end in PHASE_SCHEDULE
        ],
        "expansion_cycle_fraction": 0.907,
        "minimum_center": float(MINIMUM_CENTER),
        "anchoring": (
            "The physical minimum-radius sample is remapped to MINIMUM_CENTER "
            "before phase_from_cycle_fraction."
        ),
        "timeline_row_count": 50,
        "timeline_time": (
            "normalized_time in [0, 1] spans simulated_duration_s; "
            "time_s = normalized_time * simulated_duration_s"
        ),
        "simulated_duration_s": duration,
        "num_cycles": int(num_cycles),
        "frequency_hz": frequency,
        "note": (
            "Phase names are presentation cues. Signed wall velocity is the "
            "motion direction."
        ),
    }
