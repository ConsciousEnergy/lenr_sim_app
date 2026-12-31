"""Rayleigh-Plesset vs Keller-Miksis on identical inputs (Review 03 M06).

Runs both bubble-dynamics models from one set of inputs, the only difference
being ``bubble_dynamics_mode``, and reports:

- integrator-resolved extrema, each with the instant it occurs at;
- a step / tolerance refinement table with relative changes between levels;
- the production (``simulate_collapse``) values next to the resolved ones, so
  output-grid under-resolution of the collapse is visible;
- whether the RP -> KM auto-switch decision changes once extrema are resolved;
- the mechanism enhancement integrated over one timeline shared by both models;
- the time basis: simulated duration, event times, and animation time.

This is a solver diagnostic. It does not change any production output.
"""
from __future__ import annotations

import dataclasses
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.collapse_extrema import energy_balance, resolve_extrema, timed
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine.solver_switch_stability import SWITCH_AT, assess_solver_switch

MODES = ("rayleigh_plesset", "keller_miksis")
# Route-level RP -> KM auto-switch on engine-reported peak Mach (EQ-BBL-LIM-01).
KM_AUTO_MACH_THRESHOLD = SWITCH_AT
# Relative change between the two finest levels below which a metric is converged.
CONVERGENCE_TOLERANCE = 1e-2
# Each level tightens rtol and caps the step at a fraction of the drive period.
DEFAULT_REFINEMENT_LEVELS: Sequence[Dict[str, Any]] = (
    {"label": "coarse", "rtol": 1e-6, "max_step_periods": 1.0 / 200.0},
    {"label": "medium", "rtol": 1e-8, "max_step_periods": 1.0 / 2000.0},
    {"label": "fine", "rtol": 1e-10, "max_step_periods": 1.0 / 8000.0},
)
_CONVERGENCE_METRICS = (
    ("min_radius_m", "value"),
    ("collapse_time_s", None),
    ("max_radius_m", "value"),
    ("peak_wall_speed_m_s", "value"),
)
# Peak-Mach bands. RP uses the engine's compressibility bands. KM is first order
# in Rdot/c; treating it as reliable below 0.3 and unusable from Mach 1 is a
# model assumption, not a cited bound.
_VALIDITY_BANDS = {
    "rayleigh_plesset": ((0.01, "incompressible_valid"), (0.1, "compressibility_marginal")),
    "keller_miksis": ((0.3, "weakly_compressible_valid"), (1.0, "km_marginal")),
}
_OUTSIDE_VALIDITY = {"rayleigh_plesset": "rp_outside_validity", "keller_miksis": "km_outside_validity"}
_RESIDUAL_MEANING = {
    "rayleigh_plesset": "numerical_error (RP energy identity is exact)",
    "keller_miksis": "acoustic_radiation_plus_numerical_error (balance omits radiated energy)",
}


def _model_for(mode: str, bubble: BubbleParameters, lattice: LatticeParameters) -> BubbleLatticeInteraction:
    return BubbleLatticeInteraction(dataclasses.replace(bubble, bubble_dynamics_mode=mode), lattice)


def _integrate(model: BubbleLatticeInteraction, total_time: float, rtol: float, max_step: Optional[float]):
    """Adaptive integration on the model's own steps with dense output."""
    floor = model.hard_core_radius
    solution, label = model._solve_collapse_ivp(
        lambda tau, state: model._dynamics_rhs(state, tau),
        t_span=(0.0, total_time),
        y0=np.array([model.bubble.initial_radius, 0.0]),
        t_eval=None,
        atol=np.asarray([floor * 1e-6, 1e-6], dtype=float),
        rtol=rtol,
        max_step=max_step,
        dense_output=True,
    )
    return solution, label


def _validity(mode: str, peak_mach: float) -> Dict[str, Any]:
    """Classify a model's admissibility at its own resolved peak Mach."""
    regime = next(
        (label for bound, label in _VALIDITY_BANDS[mode] if peak_mach < bound),
        _OUTSIDE_VALIDITY[mode],
    )
    return {
        "resolved_peak_mach": float(peak_mach),
        "regime": regime,
        "within_validity": regime not in _OUTSIDE_VALIDITY.values(),
    }


def _relative_change(new: float, old: float) -> float:
    return float(abs(new - old) / max(abs(old), 1e-300))


def _metric(extrema: Dict[str, Any], key: str, field: Optional[str]) -> float:
    entry = extrema[key]
    return float(entry[field] if field else entry)


def _convergence(levels: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Relative change of each metric between consecutive refinement levels."""
    changes: Dict[str, List[float]] = {}
    for key, field in _CONVERGENCE_METRICS:
        values = [_metric(level["extrema"], key, field) for level in levels]
        changes[key] = [_relative_change(b, a) for a, b in zip(values, values[1:])]
    finest = {key: series[-1] for key, series in changes.items() if series}
    return {
        "relative_change_between_levels": changes,
        "finest_relative_change": finest,
        "tolerance": CONVERGENCE_TOLERANCE,
        "converged": bool(finest) and all(v <= CONVERGENCE_TOLERANCE for v in finest.values()),
    }


def _engine_reported(model: BubbleLatticeInteraction, num_cycles: int) -> Dict[str, Any]:
    """Production ``simulate_collapse`` values (output-grid extrema)."""
    result = model.simulate_collapse(num_cycles=num_cycles)
    dyn = result.bubble_dynamics
    return {
        "min_radius_m": timed(result.min_radius, result.collapse_time),
        "peak_wall_speed_m_s": timed(dyn["peak_wall_speed_m_s"], dyn["peak_wall_speed_time_s"]),
        "peak_mach": timed(dyn["peak_mach"], dyn["peak_wall_speed_time_s"]),
        "compression_ratio": float(result.compression_ratio),
        "max_temperature_k": float(result.max_temperature),
        "solver": dyn["solver"],
        "extrema_basis": dyn["extrema_basis"],
    }


def _synchronized_rate_timeline(runs: Dict[str, Dict[str, Any]], total_time: float) -> Dict[str, Any]:
    """Mechanism enhancement of both models on one shared set of instants.

    The shared timeline is the union of both models' integrator steps and their
    extrema times, so each collapse is resolved for both models. The integral is
    a relative exposure (seconds x multiplier on a base rate), not an event count.
    """
    instants = [np.asarray(run["solution"].t, dtype=float) for run in runs.values()]
    for run in runs.values():
        ext = run["extrema"]
        instants.append(np.array([ext["min_radius_m"]["time_s"], ext["peak_wall_speed_m_s"]["time_s"]]))
    grid = np.unique(np.clip(np.concatenate(instants), 0.0, total_time))

    per_model: Dict[str, Any] = {}
    for mode, run in runs.items():
        model = run["model"]
        radii = np.asarray(run["solution"].sol(grid)[0], dtype=float)
        enhancement = np.empty_like(grid)
        for i, radius in enumerate(radii):
            cond = model.conditions_at_radius(float(radius) if np.isfinite(radius) else 0.0)
            enhancement[i] = model._calculate_enhancement_breakdown(
                cond["temperature"], cond["pressure"], cond["electric_field"], cond["compression"]
            )["total"]
        integral = float(np.trapz(enhancement, grid))
        peak = int(np.argmax(enhancement))
        per_model[mode] = {
            "enhancement_time_integral_s": integral,
            "time_averaged_enhancement": integral / total_time,
            # When capped, time_s is the first instant at the cap.
            "peak_enhancement": timed(enhancement[peak], grid[peak]),
            "peak_is_capped": bool(enhancement[peak] >= MAX_ENHANCEMENT_FACTOR),
        }
    rp, km = (per_model[m]["enhancement_time_integral_s"] for m in MODES)
    return {
        "shared_instants": int(grid.size),
        "span_s": [0.0, float(total_time)],
        "quantity": "bubble-lattice mechanism enhancement 'total' (capped at MAX_ENHANCEMENT_FACTOR)",
        "per_model": per_model,
        "km_over_rp_integral_ratio": float(km / rp) if rp > 0 else None,
        "note": "Relative exposure on a base rate; not an event count or a predicted yield.",
    }


def compare_rp_km(
    bubble: Optional[BubbleParameters] = None,
    lattice: Optional[LatticeParameters] = None,
    *,
    num_cycles: int = 2,
    refinement_levels: Sequence[Dict[str, Any]] = DEFAULT_REFINEMENT_LEVELS,
    timeline_level: str = "medium",
) -> Dict[str, Any]:
    """Compare RP and KM on identical inputs (RORO). See module docstring.

    ``timeline_level`` picks the refinement level whose integrator steps form the
    synchronized rate timeline (default: production rtol); it falls back to the
    finest level when absent.
    """
    if num_cycles < 1:
        raise ValueError("num_cycles must be >= 1")
    if len(refinement_levels) < 2:
        raise ValueError("at least two refinement levels are needed for a convergence check")
    bubble = bubble or BubbleParameters()
    lattice = lattice or LatticeParameters()
    period = 1.0 / float(bubble.frequency)
    total_time = num_cycles * period

    models = {mode: _model_for(mode, bubble, lattice) for mode in MODES}
    shared_inputs = {k: v for k, v in dataclasses.asdict(bubble).items() if k != "bubble_dynamics_mode"}
    inputs_identical = all(
        {k: v for k, v in dataclasses.asdict(m.bubble).items() if k != "bubble_dynamics_mode"} == shared_inputs
        and m.lattice == lattice
        for m in models.values()
    )

    labels = [str(level["label"]) for level in refinement_levels]
    timeline_label = timeline_level if timeline_level in labels else labels[-1]
    models_report: Dict[str, Any] = {}
    timeline_runs: Dict[str, Dict[str, Any]] = {}
    for mode, model in models.items():
        sound_speed = float(model.bubble.sound_speed)
        levels: List[Dict[str, Any]] = []
        for level in refinement_levels:
            max_step = level.get("max_step_periods")
            solution, label = _integrate(
                model, total_time, float(level["rtol"]), max_step * period if max_step else None
            )
            extrema = resolve_extrema(
                solution, sound_speed_m_s=sound_speed, hard_core_radius_m=model.hard_core_radius
            )
            levels.append({
                "label": level["label"],
                "rtol": float(level["rtol"]),
                "max_step_s": float(max_step * period) if max_step else None,
                "solver": label,
                "integration_success": bool(solution.success),
                "extrema": extrema,
                "energy_residual": energy_balance(solution, model),
            })
            if level["label"] == timeline_label:
                timeline_runs[mode] = {"model": model, "solution": solution, "extrema": extrema}

        engine = _engine_reported(_model_for(mode, bubble, lattice), num_cycles)
        resolved = levels[-1]["extrema"]
        min_radius_gap = _relative_change(engine["min_radius_m"]["value"], resolved["min_radius_m"]["value"])
        models_report[mode] = {
            "refinement": levels,
            "convergence": _convergence(levels),
            "validity": _validity(mode, resolved["peak_mach"]["value"]),
            "energy_residual_meaning": _RESIDUAL_MEANING[mode],
            "engine_reported": engine,
            "engine_vs_resolved": {
                "min_radius_relative_gap": min_radius_gap,
                "peak_wall_speed_relative_gap": _relative_change(
                    engine["peak_wall_speed_m_s"]["value"], resolved["peak_wall_speed_m_s"]["value"]
                ),
                "engine_extrema_resolved": bool(min_radius_gap <= CONVERGENCE_TOLERANCE),
            },
        }

    rp_engine = models_report["rayleigh_plesset"]["engine_reported"]["peak_mach"]["value"]
    rp_resolved = models_report["rayleigh_plesset"]["refinement"][-1]["extrema"]["peak_mach"]["value"]
    assessment = assess_solver_switch(sampled_mach=rp_engine, refined_mach=rp_resolved)
    solver_switch = {
        "threshold_peak_mach": KM_AUTO_MACH_THRESHOLD,
        "rp_engine_peak_mach": rp_engine,
        "rp_resolved_peak_mach": rp_resolved,
        "switches_on_engine_value": bool(rp_engine >= KM_AUTO_MACH_THRESHOLD),
        "switches_on_resolved_value": bool(rp_resolved >= KM_AUTO_MACH_THRESHOLD),
        "sampled_mach": assessment["sampled_mach"],
        "refined_mach": assessment["refined_mach"],
        "branch_stable": assessment["branch_stable"],
        "unqualified_comparison_allowed": assessment["unqualified_comparison_allowed"],
    }
    solver_switch["decision_stable"] = assessment["branch_stable"]

    return {
        "schema": "rp-km-comparison-v1",
        "review_id": "Review 03 M06",
        "inputs": {**shared_inputs, "host_material": lattice.host_material, "num_cycles": int(num_cycles)},
        "inputs_identical": bool(inputs_identical),
        "models": models_report,
        "solver_switch": solver_switch,
        "synchronized_rate_timeline": {
            **_synchronized_rate_timeline(timeline_runs, total_time),
            "refinement_level": timeline_label,
        },
        "time_basis": {
            "simulated_duration_s": float(total_time),
            "drive_period_s": float(period),
            "num_cycles": int(num_cycles),
            "event_times_s": {
                mode: {
                    "min_radius": report["refinement"][-1]["extrema"]["min_radius_m"]["time_s"],
                    "peak_wall_speed": report["refinement"][-1]["extrema"]["peak_wall_speed_m_s"]["time_s"],
                }
                for mode, report in models_report.items()
            },
            "animation_time": (
                "Client playback maps normalized time [0, 1] onto simulated_duration_s "
                "at a slowed rate; animation seconds are not physical seconds."
            ),
        },
        "kind": "solver_diagnostic",
        "note": (
            "Numerical comparison of two hydrodynamic models on identical inputs. "
            "It makes no nuclear-rate claim and changes no production output."
        ),
    }


__all__ = ["KM_AUTO_MACH_THRESHOLD", "DEFAULT_REFINEMENT_LEVELS", "compare_rp_km"]
