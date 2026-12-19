"""Geometric-mesh Gamow integral and turning points, built on the EQPET integrator.

``trapezoid_gamma`` integrates on a uniform R mesh. At thermal energies the
outer turning point sits ~10⁷ fm out while the integrand is largest near r0,
so the harness maps R = r0·(b/r0)^s and integrates uniformly in s. The
Jacobian is folded into the potential handed to ``trapezoid_gamma``:
√(V(R(s)) − E)·R'(s) = √((V − E)·R'² + E − E).
"""
from __future__ import annotations

import math
from typing import Dict, List, Optional

from app.physics_engine.eqpet_benchmark.gamow import (
    Potential,
    barrier_probability,
    mesh_convergence_gate,
    outer_turning_point_fm,
    trapezoid_gamma,
)

TURNING_SCAN_SAMPLES = 2000


def _mapped_potential(potential: Potential, r_start_fm: float, r_end_fm: float, energy_mev: float) -> Potential:
    log_ratio = math.log(r_end_fm / r_start_fm)

    def mapped(s: float) -> float:
        radius = r_start_fm * math.exp(s * log_ratio)
        jacobian = radius * log_ratio
        return energy_mev + (potential(radius) - energy_mev) * jacobian * jacobian

    return mapped


def geometric_gamma(
    potential: Potential,
    r_start_fm: float,
    r_end_fm: float,
    energy_mev: float,
    reduced_mass_amu: float,
    n_mesh: int,
    mode: str,
) -> Dict[str, float]:
    if r_end_fm <= r_start_fm:
        return trapezoid_gamma(potential, r_start_fm, r_end_fm, energy_mev, reduced_mass_amu, n_mesh, mode)
    mapped = _mapped_potential(potential, r_start_fm, r_end_fm, energy_mev)
    out = trapezoid_gamma(mapped, 0.0, 1.0, energy_mev, reduced_mass_amu, n_mesh, mode)
    return {**out, "r_start_fm": r_start_fm, "r_end_fm": r_end_fm, "width_fm": r_end_fm - r_start_fm}


def geometric_mesh_convergence(
    potential: Potential,
    r_start_fm: float,
    r_end_fm: float,
    energy_mev: float,
    reduced_mass_amu: float,
    mode: str,
    n_mesh: int,
) -> Dict[str, object]:
    mapped = _mapped_potential(potential, r_start_fm, r_end_fm, energy_mev)
    return mesh_convergence_gate(mapped, 0.0, 1.0, energy_mev, reduced_mass_amu, mode, n_mesh=n_mesh)


def crossings_fm(potential: Potential, energy_mev: float, r_lo_fm: float, r_hi_fm: float) -> List[Dict[str, object]]:
    """Every sign change of V − E on a log-spaced scan, refined by bisection."""
    log_ratio = math.log(r_hi_fm / r_lo_fm)
    found: List[Dict[str, object]] = []
    prev_r = r_lo_fm
    prev = potential(prev_r) - energy_mev
    for i in range(1, TURNING_SCAN_SAMPLES + 1):
        radius = r_lo_fm * math.exp(log_ratio * i / TURNING_SCAN_SAMPLES)
        current = potential(radius) - energy_mev
        if (prev > 0.0) != (current > 0.0):
            lo, hi = prev_r, radius
            for _ in range(80):
                mid = 0.5 * (lo + hi)
                if (potential(mid) - energy_mev > 0.0) == (prev > 0.0):
                    lo = mid
                else:
                    hi = mid
            found.append({"radius_fm": 0.5 * (lo + hi), "direction": "down" if prev > 0.0 else "up"})
        prev_r, prev = radius, current
    return found


def evaluate_barrier(
    spec: Dict[str, object],
    energy_mev: float,
    *,
    r0_fm: float,
    reduced_mass_amu: float,
    mode: str,
    n_mesh: int,
) -> Dict[str, object]:
    """Γ from r0 to the outer turning point, with turning-point and mesh diagnostics."""
    potential: Potential = spec["potential"]  # type: ignore[assignment]
    scan_hi = 1.05 * float(spec["coulomb_mev_fm"]) / energy_mev
    if potential(r0_fm) <= energy_mev:
        return {"status": "barrier_vanishes", "gamma": 0.0, "turning_point_fm": None, "mesh": None,
                "crossings": [], "probability": barrier_probability(2, 0.0)}
    uniform_turning = outer_turning_point_fm(potential, energy_mev, r0_fm, scan_hi)
    crossings = crossings_fm(potential, energy_mev, r0_fm, scan_hi)
    log_turning: Optional[float] = None
    for item in crossings:
        if item["direction"] == "down":
            log_turning = float(item["radius_fm"])
    if uniform_turning is None and log_turning is None:
        return {"status": "no_turning_point", "gamma": None, "turning_point_fm": None, "mesh": None,
                "crossings": crossings, "probability": None}
    turning = log_turning if log_turning is not None else uniform_turning
    mesh = geometric_mesh_convergence(potential, r0_fm, float(turning), energy_mev, reduced_mass_amu, mode, n_mesh)
    gamma = float(mesh["gamma_4n"])
    return {
        "status": "integrated",
        "gamma": gamma,
        "probability": barrier_probability(2, gamma),
        "turning_point_fm": turning,
        "turning_point_uniform_scan_fm": uniform_turning,
        "turning_point_log_scan_fm": log_turning,
        "classically_allowed_pockets": sum(1 for item in crossings if item["direction"] == "up"),
        "crossings": crossings,
        "mesh": {key: mesh[key] for key in ("gamma_n", "gamma_2n", "gamma_4n", "delta_n_to_2n",
                                            "delta_2n_to_4n", "relative_fine", "passed")},
    }
