"""Gamow integral, turning points, bare-Coulomb limit, and mesh convergence."""
from __future__ import annotations

import math
from typing import Callable, Dict, Optional

from .constants import (
    CORRECTED,
    LISTING_E2_KEV_PM,
    LISTING_FAITHFUL,
    LISTING_GAMOW,
    LISTING_R0_FM,
    MODES,
    corrected_gamow_coeff,
    honesty_tags,
)

Potential = Callable[[float], float]


def _coeff(mode: str) -> float:
    if mode == LISTING_FAITHFUL:
        return LISTING_GAMOW
    if mode == CORRECTED:
        return corrected_gamow_coeff()
    raise ValueError(f"mode must be one of {MODES}")


def trapezoid_gamma(
    potential_mev: Potential,
    r_start_fm: float,
    r_end_fm: float,
    energy_mev: float,
    reduced_mass_amu: float,
    n_mesh: int,
    mode: str,
) -> Dict[str, float]:
    if n_mesh < 2:
        raise ValueError("n_mesh must be at least 2")
    if r_end_fm <= r_start_fm:
        return {"gamma": 0.0, "n_mesh": float(n_mesh), "width_fm": 0.0, "status": "empty_interval"}
    dr = (r_end_fm - r_start_fm) / float(n_mesh)
    total = 0.0
    prev = math.sqrt(max(potential_mev(r_start_fm) - energy_mev, 0.0))
    for i in range(1, n_mesh + 1):
        radius = r_start_fm + i * dr
        current = math.sqrt(max(potential_mev(radius) - energy_mev, 0.0))
        total += 0.5 * (prev + current) * dr
        prev = current
    gamma = _coeff(mode) * math.sqrt(reduced_mass_amu) * total
    return {
        "gamma": gamma,
        "n_mesh": float(n_mesh),
        "width_fm": r_end_fm - r_start_fm,
        "r_start_fm": r_start_fm,
        "r_end_fm": r_end_fm,
        "energy_mev": energy_mev,
        "status": "integrated",
    }


def barrier_probability(n_bodies: int, gamma: float) -> Dict[str, object]:
    log_p = -float(n_bodies) * float(gamma)
    if log_p < -700.0:
        return {"value": 0.0, "log": log_p, "log10": log_p / math.log(10.0), "status": "underflow"}
    return {
        "value": math.exp(log_p),
        "log": log_p,
        "log10": log_p / math.log(10.0),
        "status": "ok",
    }


def outer_turning_point_fm(
    potential_mev: Potential,
    energy_mev: float,
    r_lo_fm: float,
    r_hi_fm: float,
    samples: int = 4000,
) -> Optional[float]:
    """Outermost radius where V crosses energy from above while scanning outward."""
    if r_hi_fm <= r_lo_fm:
        raise ValueError("turning-point window is empty")
    step = (r_hi_fm - r_lo_fm) / float(samples)
    prev_r = r_lo_fm
    prev = potential_mev(prev_r) - energy_mev
    crossing = None
    for i in range(1, samples + 1):
        radius = r_lo_fm + i * step
        current = potential_mev(radius) - energy_mev
        if prev > 0.0 and current <= 0.0:
            lo, hi = prev_r, radius
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                if potential_mev(mid) - energy_mev > 0.0:
                    lo = mid
                else:
                    hi = mid
            crossing = 0.5 * (lo + hi)
        prev_r = radius
        prev = current
    return crossing


def bare_coulomb_potential_mev(
    radius_fm: float, z1z2: float = 1.0, coulomb_mev_fm: float = LISTING_E2_KEV_PM
) -> float:
    """e²/R in MeV and fm; the default is the listing Coulomb constant."""
    # 1.44 keV·pm = 1.44e-3 MeV * 1000 fm = 1.44 MeV·fm.
    return (coulomb_mev_fm * z1z2) / radius_fm


def analytic_bare_coulomb_gamma(
    energy_mev: float,
    r0_fm: float,
    reduced_mass_amu: float,
    mode: str,
    z1z2: float = 1.0,
    coulomb_mev_fm: float = LISTING_E2_KEV_PM,
) -> Dict[str, float]:
    k = coulomb_mev_fm * z1z2
    if energy_mev <= 0.0:
        raise ValueError("bare-Coulomb energy must be positive")
    b_fm = k / energy_mev
    if b_fm <= r0_fm:
        return {"gamma": 0.0, "b_fm": b_fm, "status": "no_barrier"}
    x0 = r0_fm / b_fm
    theta0 = math.asin(math.sqrt(x0))
    integral_dimless = 0.5 * math.pi - theta0 - math.sqrt(x0 * (1.0 - x0))
    integral = math.sqrt(energy_mev) * b_fm * integral_dimless
    gamma = _coeff(mode) * math.sqrt(reduced_mass_amu) * integral
    return {"gamma": gamma, "b_fm": b_fm, "integral": integral, "status": "analytic"}


def bare_coulomb_limit_gate(
    energy_mev: float = 1.0e-2,
    r0_fm: float = LISTING_R0_FM,
    reduced_mass_amu: float = 1.0,
    n_mesh: int = 20000,
    mode: str = CORRECTED,
) -> Dict[str, object]:
    analytic = analytic_bare_coulomb_gamma(energy_mev, r0_fm, reduced_mass_amu, mode)
    numeric = trapezoid_gamma(
        lambda radius: bare_coulomb_potential_mev(radius),
        r0_fm,
        analytic["b_fm"],
        energy_mev,
        reduced_mass_amu,
        n_mesh,
        mode,
    )
    rel = abs(numeric["gamma"] - analytic["gamma"]) / analytic["gamma"]
    turning = outer_turning_point_fm(
        lambda radius: bare_coulomb_potential_mev(radius),
        energy_mev,
        r0_fm,
        analytic["b_fm"] * 1.01,
    )
    return {
        **honesty_tags(mode),
        "analytic_gamma": analytic["gamma"],
        "numeric_gamma": numeric["gamma"],
        "relative_error": rel,
        "turning_point_fm": turning,
        "analytic_b_fm": analytic["b_fm"],
        "passed": bool(rel < 2.0e-4 and turning is not None and abs(turning - analytic["b_fm"]) / analytic["b_fm"] < 1.0e-3),
    }


def mesh_convergence_gate(
    potential_mev: Potential,
    r_start_fm: float,
    r_end_fm: float,
    energy_mev: float,
    reduced_mass_amu: float,
    mode: str,
    n_mesh: int = 500,
) -> Dict[str, object]:
    coarse = trapezoid_gamma(potential_mev, r_start_fm, r_end_fm, energy_mev, reduced_mass_amu, n_mesh, mode)
    mid = trapezoid_gamma(potential_mev, r_start_fm, r_end_fm, energy_mev, reduced_mass_amu, 2 * n_mesh, mode)
    fine = trapezoid_gamma(potential_mev, r_start_fm, r_end_fm, energy_mev, reduced_mass_amu, 4 * n_mesh, mode)
    d1 = abs(mid["gamma"] - coarse["gamma"])
    d2 = abs(fine["gamma"] - mid["gamma"])
    scale = max(abs(fine["gamma"]), 1.0e-15)
    return {
        **honesty_tags(mode),
        "gamma_n": coarse["gamma"],
        "gamma_2n": mid["gamma"],
        "gamma_4n": fine["gamma"],
        "delta_n_to_2n": d1,
        "delta_2n_to_4n": d2,
        "relative_fine": d2 / scale,
        "passed": bool(d2 <= d1 + 1.0e-12 and d2 / scale < 5.0e-4),
    }
