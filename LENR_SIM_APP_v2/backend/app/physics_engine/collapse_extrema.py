"""Time-stamped extrema and mechanical energy balance of a bubble-wall trace.

Review 03 M06. Every extremum is reported with the instant it occurs at, so a
caller cannot combine independently maximised quantities into a state that no
single instant of the simulation reached (the wall is at rest at minimum radius,
so peak wall speed and minimum radius are always different instants).

Extrema are resolved from the integrator's own steps and its dense output, not
from a fixed output grid: a sharp collapse can fall between output samples, in
which case the grid minimum is a slow-oscillation trough rather than the
collapse.
"""
from __future__ import annotations

from typing import Any, Callable, Dict

import numpy as np

# Dense-output samples inside the bracket around an integrator-step extremum.
_BRACKET_SAMPLES = 401
# Interior dense-output points per integrator step for the work quadrature.
_QUADRATURE_SUBSTEPS = 3


def timed(value: float, time_s: float) -> Dict[str, float]:
    """One extremum and the instant it occurs at."""
    return {"value": float(value), "time_s": float(time_s)}


def _parabolic_vertex(t: np.ndarray, y: np.ndarray, k: int) -> tuple[float, float]:
    """Sub-sample vertex of a sampled extremum at index ``k`` (falls back to the sample)."""
    if not 0 < k < y.size - 1:
        return float(t[k]), float(y[k])
    left, centre, right = float(y[k - 1]), float(y[k]), float(y[k + 1])
    curvature = left - 2.0 * centre + right
    if curvature == 0.0:
        return float(t[k]), centre
    offset = 0.5 * (left - right) / curvature
    if not -1.0 < offset < 1.0:
        return float(t[k]), centre
    spacing = float(t[k + 1] - t[k])
    return float(t[k]) + offset * spacing, centre - 0.25 * (left - right) * offset


def _refine_extremum(dense: Callable, t_steps: np.ndarray, series: np.ndarray, component: int, sign: float) -> tuple[float, float]:
    """Locate ``sign * component`` maximum between the neighbouring integrator steps."""
    k = int(np.argmax(sign * series))
    lo = float(t_steps[max(k - 1, 0)])
    hi = float(t_steps[min(k + 1, t_steps.size - 1)])
    if hi <= lo:
        return float(t_steps[k]), float(series[k])
    grid = np.linspace(lo, hi, _BRACKET_SAMPLES)
    values = np.asarray(dense(grid)[component], dtype=float)
    j = int(np.argmax(sign * values))
    t_star, v_star = _parabolic_vertex(grid, sign * values, j)
    v_star *= sign
    # Never report a refined value less extreme than an actual integrator step.
    if sign * v_star < sign * float(series[k]):
        return float(t_steps[k]), float(series[k])
    return t_star, v_star


def resolve_extrema(solution: Any, *, sound_speed_m_s: float, hard_core_radius_m: float) -> Dict[str, Any]:
    """Extrema of an integrated ``[R, Rdot]`` solution, each with its own time.

    ``solution`` must come from ``solve_ivp(..., dense_output=True)`` without
    ``t_eval`` so ``solution.t`` holds the integrator's adaptive steps.
    """
    t = np.asarray(solution.t, dtype=float)
    R = np.asarray(solution.y[0], dtype=float)
    V = np.asarray(solution.y[1], dtype=float)
    dense = solution.sol

    t_min, r_min = _refine_extremum(dense, t, R, 0, -1.0)
    r_min = max(r_min, hard_core_radius_m)
    t_max, r_max = _refine_extremum(dense, t, R, 0, +1.0)
    t_in, v_in = _refine_extremum(dense, t, V, 1, -1.0)
    t_out, v_out = _refine_extremum(dense, t, V, 1, +1.0)
    t_speed, v_speed = (t_in, v_in) if abs(v_in) >= abs(v_out) else (t_out, v_out)
    c = max(float(sound_speed_m_s), 1.0)
    wall_speed_at_min = float(dense(t_min)[1])
    # Collapse time scales reach femtoseconds, so "same instant" is judged
    # against the integrator's own step at the minimum, not a fixed tolerance.
    k_min = int(np.argmin(R))
    local_steps = np.diff(t[max(k_min - 1, 0): k_min + 2])
    local_step = float(np.min(local_steps)) if local_steps.size else 0.0

    return {
        "min_radius_m": timed(r_min, t_min),
        "max_radius_m": timed(r_max, t_max),
        "peak_inward_wall_velocity_m_s": timed(v_in, t_in),
        "peak_outward_wall_velocity_m_s": timed(v_out, t_out),
        "peak_wall_speed_m_s": timed(abs(v_speed), t_speed),
        "peak_mach": timed(abs(v_speed) / c, t_speed),
        "collapse_time_s": float(t_min),
        "wall_velocity_at_min_radius_m_s": timed(wall_speed_at_min, t_min),
        "compression_ratio_at_min_radius": timed(float(R[0]) / r_min, t_min),
        "peak_speed_lead_before_min_radius_s": float(t_min - t_speed),
        "peak_speed_and_min_radius_same_instant": bool(abs(t_speed - t_min) <= local_step),
        "hard_core_reached": bool(r_min <= hard_core_radius_m * (1.0 + 1e-6)),
        "integrator_steps": int(t.size),
    }


def _quadrature_grid(t_steps: np.ndarray) -> np.ndarray:
    """Integrator steps plus evenly spaced interior points in every step."""
    fractions = np.arange(1, _QUADRATURE_SUBSTEPS + 1) / (_QUADRATURE_SUBSTEPS + 1)
    widths = np.diff(t_steps)
    interior = (t_steps[:-1, None] + widths[:, None] * fractions[None, :]).ravel()
    return np.sort(np.concatenate([t_steps, interior]))


def energy_balance(solution: Any, model: Any) -> Dict[str, Any]:
    """Incompressible mechanical energy balance of the liquid around the bubble.

    For Rayleigh-Plesset the identity

        d/dt (2 pi rho R^3 Rdot^2) = 4 pi R^2 Rdot (p_B - p_inf)

    is exact, with p_B = P_gas - 2 sigma/R - 4 mu Rdot/R + eps0 E^2/2, so the
    residual measures integration and quadrature error only. Keller-Miksis
    radiates acoustic energy into the liquid, which this balance omits, so for
    KM the residual is a radiation-plus-error budget, not a pure accuracy check.
    """
    grid = _quadrature_grid(np.asarray(solution.t, dtype=float))
    states = np.asarray(solution.sol(grid), dtype=float)
    rho = float(model.bubble.fluid_density)

    radius = np.array([model._guard_radius(float(r)) for r in states[0]])
    velocity = np.where(np.isfinite(states[1]), states[1], 0.0)
    power = np.empty_like(grid)
    for i, (tau, r, v) in enumerate(zip(grid, radius, velocity)):
        p = model.pressure_terms(float(r), float(v), float(tau))
        p_wall = p["P_gas"] - p["P_surface"] - p["P_viscous"] + p["P_electric"]
        power[i] = 4.0 * np.pi * r**2 * v * (p_wall - p["P_infinity"])

    kinetic = 2.0 * np.pi * rho * radius**3 * velocity**2
    increments = 0.5 * (power[1:] + power[:-1]) * np.diff(grid)
    work = np.concatenate([[0.0], np.cumsum(increments)])
    gross_work = float(np.sum(np.abs(increments)))
    residual = kinetic - kinetic[0] - work
    scale = max(float(np.max(np.abs(kinetic))), gross_work, 1e-300)
    worst = int(np.argmax(np.abs(residual)))

    return {
        "max_abs_residual_j": float(abs(residual[worst])),
        "max_relative_residual": float(abs(residual[worst]) / scale),
        "residual_time_s": float(grid[worst]),
        "final_relative_residual": float(abs(residual[-1]) / scale),
        "peak_kinetic_energy_j": timed(float(np.max(kinetic)), float(grid[int(np.argmax(kinetic))])),
        "gross_work_j": gross_work,
        "quadrature_points": int(grid.size),
    }


__all__ = ["timed", "resolve_extrema", "energy_balance"]
