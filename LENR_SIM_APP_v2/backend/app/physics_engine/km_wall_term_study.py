"""Opt-in Keller–Miksis wall-term derivative study (Review 06 §03).

Production ``keller_miksis_rhs`` differentiates only the gas term. This module
evaluates the remaining wall terms (surface, viscous, electric) while holding
the app's far-field convention fixed, and compares local troughs on the same
output grid. It does not change production outputs or enhancement inputs.

This is a labelled sensitivity of one equation variant. It cannot select a
physically superior model without data. States with ``|M| >= 0.1`` are rejected.
"""
from __future__ import annotations

import dataclasses
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)

STUDY_SCHEMA = "km-wall-term-study-v1"
MACH_REJECTION_THRESHOLD = 0.1
# Review 06 table: 0.1 bar, 20 kHz, two periods, 8000 outputs per cycle, T = 300 K.
DEFAULT_DRIVE_PA = 0.1e5
DEFAULT_POINTS_PER_CYCLE = 8000
DEFAULT_NUM_CYCLES = 2
DEFAULT_AMBIENT_TEMPERATURE_K = 300.0
CENTRAL_DIFF_STEP_S = 1e-12
HIGH_C_SOUND_SPEED = 1e12

HONESTY_NOTE = (
    "Labelled sensitivity of the Keller–Miksis wall-term derivative variant. "
    "The study cannot choose a physically superior model without data. "
    "Production KM remains gas-term only."
)


def _finite(value: float) -> float:
    number = float(value)
    if not np.isfinite(number):
        return 0.0
    return number


def wall_pressure_and_D(
    model: BubbleLatticeInteraction,
    radius_m: float,
    wall_velocity_m_s: float,
) -> Tuple[float, float, float, float]:
    """Liquid wall pressure ``p_L``, gas derivative ``ṗ_g``, ``D``, and ``p_E``.

    ``D`` collects every wall-term contribution to ``ṗ_L`` except the viscous
    acceleration piece ``-(4μ/R)Ü``, which moves to the KM left-hand side.
    """
    radius = model._guard_radius(_finite(radius_m))
    velocity = _finite(wall_velocity_m_s)
    r0 = float(model.bubble.initial_radius)
    sigma = float(model.bubble.surface_tension)
    mu = float(model.bubble.dynamic_viscosity)

    p_gas, dp_gas_dt = model._gas_pressure(radius, velocity)
    e_field = float(model.bubble.double_layer_field) * (r0 / radius) ** 2
    p_electric = float(model.EPS0) * e_field ** 2 / 2.0
    p_l = (
        p_gas
        - 2.0 * sigma / radius
        - 4.0 * mu * velocity / radius
        + p_electric
    )
    d_term = (
        dp_gas_dt
        + 2.0 * sigma * velocity / radius ** 2
        + 4.0 * mu * velocity ** 2 / radius ** 2
        - 4.0 * p_electric * velocity / radius
    )
    return float(p_l), float(dp_gas_dt), float(d_term), float(p_electric)


def keller_miksis_wall_term_rhs(
    model: BubbleLatticeInteraction,
    y: np.ndarray,
    t: float,
) -> np.ndarray:
    """KM RHS that differentiates gas, surface, viscous, and electric wall terms.

    Far-field drive matches production: ``P_∞ = P_0 + P_a sin(ωt)`` enters only
    through ``Δp = p_L - P_∞``, not through an extra far-field time derivative.
    """
    radius, velocity = float(y[0]), float(y[1])
    radius = model._guard_radius(radius)
    if not np.isfinite(velocity):
        velocity = 0.0

    omega = 2.0 * np.pi * float(model.bubble.frequency)
    p_infinity = float(model.bubble.ambient_pressure) + float(
        model.bubble.driving_pressure
    ) * np.sin(omega * float(t))
    p_l, _dp_gas_dt, d_term, _p_electric = wall_pressure_and_D(model, radius, velocity)

    sound_speed = max(float(model.bubble.sound_speed), 1.0)
    rho = float(model.bubble.fluid_density)
    mu = float(model.bubble.dynamic_viscosity)
    mach = velocity / sound_speed

    numerator = (
        (1.0 + mach) * (p_l - p_infinity) / rho
        + radius * d_term / (rho * sound_speed)
        - 1.5 * (1.0 - mach / 3.0) * velocity ** 2
    )
    denominator = (1.0 - mach) * radius + 4.0 * mu / (rho * sound_speed)
    if abs(denominator) < 1e-30:
        denominator = 1e-30 if denominator >= 0.0 else -1e-30

    acceleration = numerator / denominator
    if not np.isfinite(acceleration):
        acceleration = 0.0
    return np.array([velocity, float(acceleration)], dtype=float)


def _local_troughs(
    time_s: np.ndarray,
    radius_m: np.ndarray,
    *,
    below_radius_m: Optional[float] = None,
) -> List[Dict[str, float]]:
    """Interior local minima on a fixed output grid (earliest first)."""
    times = np.asarray(time_s, dtype=float)
    radii = np.asarray(radius_m, dtype=float)
    troughs: List[Dict[str, float]] = []
    for index in range(1, radii.size - 1):
        radius = float(radii[index])
        if not np.isfinite(radius):
            continue
        if below_radius_m is not None and radius >= float(below_radius_m):
            continue
        if radius <= float(radii[index - 1]) and radius < float(radii[index + 1]):
            troughs.append(
                {
                    "index": int(index),
                    "time_s": float(times[index]),
                    "time_us": float(times[index]) * 1e6,
                    "radius_m": radius,
                    "radius_um": radius * 1e6,
                }
            )
    return troughs


def _deeper_label(first: Dict[str, float], second: Dict[str, float]) -> str:
    if first["radius_m"] < second["radius_m"]:
        return "first"
    if second["radius_m"] < first["radius_m"]:
        return "second"
    return "tied"


def _integrate_on_grid(
    model: BubbleLatticeInteraction,
    rhs,
    *,
    num_cycles: int,
    points_per_cycle: int,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, str]:
    period = 1.0 / float(model.bubble.frequency)
    total_time = float(num_cycles) * period
    # Same nominal output grid as ``simulate_collapse`` (no endpoint-only +1).
    t_eval = np.linspace(0.0, total_time, int(num_cycles) * int(points_per_cycle))
    floor = float(model.hard_core_radius)
    solution, label = model._solve_collapse_ivp(
        lambda time, state: rhs(state, time),
        t_span=(0.0, total_time),
        y0=np.array([float(model.bubble.initial_radius), 0.0], dtype=float),
        t_eval=t_eval,
        atol=np.asarray([floor * 1e-6, 1e-6], dtype=float),
    )
    if solution.y.ndim != 2 or solution.y.shape[1] < 2:
        raise RuntimeError(
            f"Wall-term study integrator returned no usable solution ({solution.message})"
        )
    times = np.asarray(solution.t, dtype=float)
    radii = np.asarray(solution.y[0], dtype=float)
    velocities = np.asarray(solution.y[1], dtype=float)
    return times, radii, velocities, label


def central_difference_wall_derivative(
    model: BubbleLatticeInteraction,
    *,
    radius_m: float,
    wall_velocity_m_s: float,
    step_s: float = CENTRAL_DIFF_STEP_S,
) -> Dict[str, float]:
    """Compare analytic ``D`` to a central difference of ``p_L`` at fixed ``U``.

    Advancing only ``R`` with ``dR = U dt`` isolates the wall-term pieces that
    belong in ``D`` (gas, surface, viscous ``U²``, electric) without needing ``Ü``.
    """
    radius = model._guard_radius(_finite(radius_m))
    velocity = _finite(wall_velocity_m_s)
    sound_speed = max(float(model.bubble.sound_speed), 1.0)
    mach = velocity / sound_speed
    if abs(mach) >= MACH_REJECTION_THRESHOLD:
        raise ValueError(
            f"|M|={abs(mach):.4g} >= {MACH_REJECTION_THRESHOLD}: "
            "wall-term central-difference check rejects this state"
        )

    _p_l, _dp_gas, d_analytic, _p_e = wall_pressure_and_D(model, radius, velocity)

    def p_l_at(sample_radius: float) -> float:
        pressure, _, _, _ = wall_pressure_and_D(model, sample_radius, velocity)
        return pressure

    step = float(step_s)
    if abs(velocity) < 1e-30:
        # Rest state: D must be identically zero when U = 0.
        d_numeric = 0.0
        relative_error = abs(d_analytic)
    else:
        forward = p_l_at(radius + velocity * step)
        backward = p_l_at(radius - velocity * step)
        d_numeric = (forward - backward) / (2.0 * step)
        relative_error = abs(d_numeric - d_analytic) / max(abs(d_analytic), 1.0)

    return {
        "radius_m": float(radius),
        "wall_velocity_m_s": float(velocity),
        "mach": float(mach),
        "D_analytic_pa_s": float(d_analytic),
        "D_central_difference_pa_s": float(d_numeric),
        "relative_error": float(relative_error),
        "step_s": float(step),
    }


def high_c_wall_term_matches_rayleigh_plesset(
    model: BubbleLatticeInteraction,
    *,
    state: Sequence[float],
    time_s: float,
    sound_speed: float = HIGH_C_SOUND_SPEED,
    relative_tolerance: float = 1e-5,
) -> Dict[str, Any]:
    """As ``c → ∞`` the wall-term KM RHS must recover Rayleigh–Plesset."""
    fast = BubbleLatticeInteraction(
        dataclasses.replace(model.bubble, sound_speed=float(sound_speed)),
        model.lattice,
    )
    y = np.asarray(state, dtype=float)
    wall = keller_miksis_wall_term_rhs(fast, y, float(time_s))
    rp = model.rayleigh_plesset_rhs(y, float(time_s))
    denom = max(abs(float(rp[1])), 1.0)
    relative_error = abs(float(wall[1]) - float(rp[1])) / denom
    return {
        "sound_speed_m_s": float(sound_speed),
        "wall_term_acceleration_m_s2": float(wall[1]),
        "rayleigh_plesset_acceleration_m_s2": float(rp[1]),
        "relative_error": float(relative_error),
        "passes": bool(relative_error <= relative_tolerance),
        "relative_tolerance": float(relative_tolerance),
    }


def _trough_report(troughs: List[Dict[str, float]]) -> Dict[str, Any]:
    if len(troughs) < 2:
        raise RuntimeError(
            f"Need at least two local troughs for the Review 06 table; found {len(troughs)}"
        )
    first, second = troughs[0], troughs[1]
    return {
        "first": {
            "time_us": first["time_us"],
            "radius_um": first["radius_um"],
        },
        "second": {
            "time_us": second["time_us"],
            "radius_um": second["radius_um"],
        },
        "deeper": _deeper_label(first, second),
        "trough_count": int(len(troughs)),
    }


def run_km_wall_term_study(
    bubble: Optional[BubbleParameters] = None,
    lattice: Optional[LatticeParameters] = None,
    *,
    num_cycles: int = DEFAULT_NUM_CYCLES,
    points_per_cycle: int = DEFAULT_POINTS_PER_CYCLE,
    central_difference_states: Optional[Sequence[Tuple[float, float]]] = None,
) -> Dict[str, Any]:
    """Compare production (gas-only) KM to the wall-term derivative on one grid.

    Returns a labelled diagnostic payload. Production ``keller_miksis_rhs`` is
    left unchanged; the wall-term path is study-only.
    """
    if num_cycles < 1:
        raise ValueError("num_cycles must be >= 1")
    if points_per_cycle < 2:
        raise ValueError("points_per_cycle must be >= 2")

    bubble = bubble or BubbleParameters(
        driving_pressure=DEFAULT_DRIVE_PA,
        ambient_temperature=DEFAULT_AMBIENT_TEMPERATURE_K,
        bubble_dynamics_mode="keller_miksis",
    )
    lattice = lattice or LatticeParameters.for_material("palladium")
    # Force KM mode for the gas-only production path without mutating caller state.
    km_bubble = dataclasses.replace(bubble, bubble_dynamics_mode="keller_miksis")
    model = BubbleLatticeInteraction(km_bubble, lattice)

    r0 = float(model.bubble.initial_radius)

    def production_rhs(state: np.ndarray, time: float) -> np.ndarray:
        return model.keller_miksis_rhs(state, time)

    def wall_rhs(state: np.ndarray, time: float) -> np.ndarray:
        return keller_miksis_wall_term_rhs(model, state, time)

    gas_t, gas_r, gas_u, gas_solver = _integrate_on_grid(
        model, production_rhs, num_cycles=num_cycles, points_per_cycle=points_per_cycle
    )
    wall_t, wall_r, wall_u, wall_solver = _integrate_on_grid(
        model, wall_rhs, num_cycles=num_cycles, points_per_cycle=points_per_cycle
    )

    gas_troughs = _local_troughs(gas_t, gas_r, below_radius_m=r0)
    wall_troughs = _local_troughs(wall_t, wall_r, below_radius_m=r0)
    gas_table = _trough_report(gas_troughs)
    wall_table = _trough_report(wall_troughs)

    peak_mach_gas = float(np.nanmax(np.abs(gas_u) / max(float(model.bubble.sound_speed), 1.0)))
    peak_mach_wall = float(np.nanmax(np.abs(wall_u) / max(float(model.bubble.sound_speed), 1.0)))
    peak_mach = max(peak_mach_gas, peak_mach_wall)
    mach_rejected = bool(peak_mach >= MACH_REJECTION_THRESHOLD)

    if central_difference_states is None:
        central_difference_states = (
            (r0, 0.0),
            (0.999 * r0, -1.0),
            (0.998 * r0, -2.0),
        )
    cd_rows: List[Dict[str, float]] = []
    for radius_m, velocity_m_s in central_difference_states:
        cd_rows.append(
            central_difference_wall_derivative(
                model, radius_m=float(radius_m), wall_velocity_m_s=float(velocity_m_s)
            )
        )
    max_cd_error = max(row["relative_error"] for row in cd_rows)

    high_c = high_c_wall_term_matches_rayleigh_plesset(
        model, state=(0.999 * r0, -1.0), time_s=1e-5
    )

    rank_exchange = gas_table["deeper"] != wall_table["deeper"]

    return {
        "schema": STUDY_SCHEMA,
        "review_id": "Review 06 §03",
        "kind": "equation_variant_sensitivity",
        "opt_in": True,
        "production_derivative": "gas_term_only",
        "study_derivative": "wall_terms",
        "far_field_convention": (
            "P_infinity = P0 + Pa sin(omega t); far-field time derivative is not "
            "added to dp_L/dt (same convention as production KM)"
        ),
        "inputs": {
            "initial_radius_m": r0,
            "driving_pressure_pa": float(model.bubble.driving_pressure),
            "frequency_hz": float(model.bubble.frequency),
            "ambient_temperature_k": float(model.bubble.ambient_temperature),
            "num_cycles": int(num_cycles),
            "points_per_cycle": int(points_per_cycle),
            "sound_speed_m_s": float(model.bubble.sound_speed),
            "host_material": lattice.host_material,
        },
        "local_troughs": {
            "gas_only": gas_table,
            "wall_terms": wall_table,
            "rank_exchange": bool(rank_exchange),
        },
        "central_difference": {
            "states": cd_rows,
            "max_relative_error": float(max_cd_error),
            "mach_rejection_threshold": MACH_REJECTION_THRESHOLD,
        },
        "high_c_limit": high_c,
        "mach_gate": {
            "threshold": MACH_REJECTION_THRESHOLD,
            "peak_mach_gas_only": peak_mach_gas,
            "peak_mach_wall_terms": peak_mach_wall,
            "rejects_abs_mach_ge_threshold": True,
            "peak_mach_rejected": mach_rejected,
            "note": (
                "The wall-term study rejects states and runs with |M| >= 0.1; "
                "those regimes are outside this sensitivity's claimed domain."
            ),
        },
        "solvers": {
            "gas_only": gas_solver,
            "wall_terms": wall_solver,
        },
        "note": HONESTY_NOTE,
    }


__all__ = [
    "STUDY_SCHEMA",
    "MACH_REJECTION_THRESHOLD",
    "HONESTY_NOTE",
    "wall_pressure_and_D",
    "keller_miksis_wall_term_rhs",
    "central_difference_wall_derivative",
    "high_c_wall_term_matches_rayleigh_plesset",
    "run_km_wall_term_study",
]
