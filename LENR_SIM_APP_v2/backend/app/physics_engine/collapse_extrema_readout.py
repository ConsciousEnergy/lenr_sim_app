"""Production-grid vs integrator-resolved collapse extrema for a completed run.

The bubble-lattice product still reports output-grid extrema. This additive
readout repeats those production values and places the same solver's
integrator-step extrema beside them, each with its own time.

Resolved peaks are model output. They are not a laboratory collapse, a nuclear
event, or LENR evidence. At the resolved Mach numbers both Rayleigh-Plesset and
Keller-Miksis can sit outside their validity bands. ``lenr_proved`` stays false.
"""
from __future__ import annotations

from typing import Any, Dict

import numpy as np

from app.physics_engine.bubble_lattice_interaction import BubbleLatticeInteraction
from app.physics_engine.collapse_extrema import resolve_extrema, timed

# Same bands as the RP/KM comparison diagnostic (Review 03 M06). KM limits are a
# model assumption, not a cited bound.
_VALIDITY_BANDS = {
    "rayleigh_plesset": ((0.01, "incompressible_valid"), (0.1, "compressibility_marginal")),
    "keller_miksis": ((0.3, "weakly_compressible_valid"), (1.0, "km_marginal")),
}
_OUTSIDE_VALIDITY = {
    "rayleigh_plesset": "rp_outside_validity",
    "keller_miksis": "km_outside_validity",
}

READOUT_SCHEMA = "collapse-extrema-readout-v1"
PEAK_CONDITIONS_FOLLOW = (
    "max_temperature_k",
    "max_pressure_bar",
    "peak_field_v_m",
    "peak_enhancement",
)


def _timed_um(radius_m: float, time_s: float) -> Dict[str, float]:
    entry = timed(radius_m, time_s)
    entry["value_um"] = float(radius_m) * 1e6
    return entry


def validity_at_peak_mach(mode: str, peak_mach: float) -> Dict[str, Any]:
    """Solver-specific Mach band. Model bookkeeping, not a laboratory measurement."""
    bands = _VALIDITY_BANDS.get(mode, _VALIDITY_BANDS["rayleigh_plesset"])
    outside = _OUTSIDE_VALIDITY.get(mode, "rp_outside_validity")
    regime = next((label for bound, label in bands if peak_mach < bound), outside)
    return {
        "peak_mach": float(peak_mach),
        "regime": regime,
        "within_validity": regime != outside,
        "both_models_can_leave_validity_at_resolved_mach": True,
    }


# Internal alias kept so existing readout builders stay unchanged.
_validity_at_peak_mach = validity_at_peak_mach


def _production_block(collapse_result: Any) -> Dict[str, Any]:
    dyn = collapse_result.bubble_dynamics or {}
    min_time = float(collapse_result.collapse_time)
    speed_time = float(dyn.get("peak_wall_speed_time_s", min_time))
    return {
        "extrema_basis": "output_grid_samples",
        "min_radius_m": _timed_um(float(collapse_result.min_radius), min_time),
        "peak_wall_speed_m_s": timed(float(dyn.get("peak_wall_speed_m_s", 0.0)), speed_time),
        "peak_mach": timed(float(dyn.get("peak_mach", 0.0)), speed_time),
        "collapse_time_s": min_time,
    }


def resolve_model_extrema(
    model: BubbleLatticeInteraction,
    *,
    num_cycles: int,
) -> Dict[str, Any]:
    """Integrator-step extrema of the production model at production rtol."""
    if num_cycles < 1:
        raise ValueError("num_cycles must be >= 1")
    total_time = float(num_cycles) / float(model.bubble.frequency)
    floor = float(model.hard_core_radius)
    solution, solver = model._solve_collapse_ivp(
        lambda tau, state: model._dynamics_rhs(state, tau),
        t_span=(0.0, total_time),
        y0=np.array([model.bubble.initial_radius, 0.0]),
        t_eval=None,
        atol=np.asarray([floor * 1e-6, 1e-6], dtype=float),
        dense_output=True,
    )
    extrema = resolve_extrema(
        solution,
        sound_speed_m_s=float(model.bubble.sound_speed),
        hard_core_radius_m=floor,
    )
    mode = str(getattr(model.bubble, "bubble_dynamics_mode", "rayleigh_plesset")).lower()
    min_radius = extrema["min_radius_m"]
    return {
        "extrema_basis": "integrator_steps_and_dense_output",
        "solver": solver,
        "integration_success": bool(solution.success),
        "min_radius_m": _timed_um(float(min_radius["value"]), float(min_radius["time_s"])),
        "peak_wall_speed_m_s": extrema["peak_wall_speed_m_s"],
        "peak_mach": extrema["peak_mach"],
        "collapse_time_s": float(extrema["collapse_time_s"]),
        "integrator_steps": int(extrema["integrator_steps"]),
        "validity": _validity_at_peak_mach(mode, float(extrema["peak_mach"]["value"])),
        "kind": "model_output",
    }


def attach_rp_switch_mach(
    readout: Dict[str, Any],
    *,
    sampled_mach: Any,
    refined_mach: Any,
) -> Dict[str, Any]:
    """Keep both Rayleigh-Plesset Mach estimates after a solver switch."""
    attached = dict(readout)
    attached["rp_sampled_mach"] = sampled_mach
    attached["rp_resolved_mach"] = refined_mach
    return attached


def build_collapse_extrema_readout(
    model: BubbleLatticeInteraction,
    collapse_result: Any,
    *,
    num_cycles: int,
    rp_sampled_mach: Any = None,
    rp_resolved_mach: Any = None,
) -> Dict[str, Any]:
    """Side-by-side production and resolved extrema. Production values stay put."""
    production = _production_block(collapse_result)
    resolved = resolve_model_extrema(model, num_cycles=num_cycles)
    mode = str((collapse_result.bubble_dynamics or {}).get("mode", "rayleigh_plesset")).lower()
    production["validity"] = _validity_at_peak_mach(mode, production["peak_mach"]["value"])
    readout = {
        "schema": READOUT_SCHEMA,
        "product_uses": "production_output_grid",
        "peak_conditions_follow": "production",
        "peak_conditions_follow_fields": list(PEAK_CONDITIONS_FOLLOW),
        "production": production,
        "resolved": resolved,
        "kind": "model_output",
        "lenr_proved": False,
        "note": (
            "Production extrema come from the output grid the product currently "
            "uses. Resolved extrema are integrator-step model output, not a "
            "laboratory collapse. At the resolved Mach numbers both "
            "Rayleigh-Plesset and Keller-Miksis can sit outside their validity "
            "bands. Peak temperature, reporting-proxy pressure, field, and "
            "enhancement follow the production extremum. These peaks are not "
            "nuclear events, excess heat, or LENR. lenr_proved stays false and "
            "EQ-OPEN-* stay OPEN."
        ),
    }
    if rp_sampled_mach is None and mode == "rayleigh_plesset":
        rp_sampled_mach = production["peak_mach"]["value"]
    if rp_resolved_mach is None and mode == "rayleigh_plesset":
        rp_resolved_mach = resolved["peak_mach"]["value"]
    if rp_sampled_mach is not None or rp_resolved_mach is not None:
        readout = attach_rp_switch_mach(
            readout,
            sampled_mach=rp_sampled_mach,
            refined_mach=rp_resolved_mach,
        )
    return readout


__all__ = [
    "READOUT_SCHEMA",
    "PEAK_CONDITIONS_FOLLOW",
    "attach_rp_switch_mach",
    "build_collapse_extrema_readout",
    "resolve_model_extrema",
    "validity_at_peak_mach",
]
