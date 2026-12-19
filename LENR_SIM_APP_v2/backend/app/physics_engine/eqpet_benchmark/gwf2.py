"""Gaussian WF2 variational search from the NHFE listing.

listing_faithful uses HPM = 1.059e-4/μ and the printed 3.14146.
corrected replaces only the kinetic coefficient with (ħc)²/(2 μ c²).
The search grid, σ = 0.3 R, and the printed minimum scan stay as listed.

For m·Z = 1 the listing copies VS2 into VS1 (line 2320) after the first
Hamiltonian mesh pass. D2 therefore uses Vs2.
"""
from __future__ import annotations

import math
from typing import Dict, List

from .constants import (
    CORRECTED,
    LISTING_FAITHFUL,
    LISTING_GWF2_HPM,
    LISTING_PI,
    MODES,
    corrected_hbar2_over_2mu_kev_pm2,
    honesty_tags,
)
from .potentials import vs1, vs2_listing


def _require_mode(mode: str) -> str:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    return mode


def gwf2_search(
    mass: float,
    charge: float,
    reduced_mass_amu: float,
    *,
    mode: str,
    ssmin: float = 0.3,
    dss: float = 0.1,
) -> Dict[str, object]:
    mode = _require_mode(mode)
    mass = float(mass)
    charge = float(charge)
    mu = float(reduced_mass_amu)
    imax = 100
    dr = 4.0 / (mass * charge)
    radius: List[float] = [0.0] * (imax + 1)
    vs_used: List[float] = [0.0] * (imax + 1)
    use_vs2 = mass * charge == 1.0
    for i in range(1, imax + 1):
        radius[i] = i * dr
        row = vs1(radius[i], mass, charge, mode=mode, program="gwf2", units="kev_pm")
        if use_vs2:
            vs_used[i] = vs2_listing(
                radius[i], mass, charge, mode=mode, program="gwf2", units="kev_pm"
            )["vs2"]
        else:
            vs_used[i] = row["vs1"]
    if mode == LISTING_FAITHFUL:
        hpm = LISTING_GWF2_HPM / mu
        pi_used = LISTING_PI
    else:
        hpm = corrected_hbar2_over_2mu_kev_pm2(mu)
        pi_used = math.pi
    jmax = 30
    rg = [0.0] * (jmax + 2)
    energy = [0.0] * (jmax + 2)
    pref = 1.0 / (2.0 * pi_used) ** 0.25
    for j in range(1, jmax + 1):
        rg[j] = 74.0 / (mass * charge) / 4.0 + j * dss * 52.9 / (mass * charge)
        sigma = ssmin * rg[j]
        total = 0.0
        for i in range(1, imax + 1):
            delta = radius[i] - rg[j]
            gauss = math.exp(-(delta * delta) / (4.0 * sigma * sigma))
            wave = pref * (1.0 / sigma ** 0.5) * gauss
            second = (
                -pref
                * (1.0 / sigma ** 0.5)
                * (1.0 / (2.0 * sigma * sigma))
                * (1.0 - (delta * delta) / (2.0 * sigma * sigma))
                * gauss
            )
            total += wave * (-hpm * second + vs_used[i] * wave) * dr
        energy[j] = total
    rgs = None
    egs = None
    scan_limit = jmax
    j = 1
    while j <= scan_limit:
        # Listing reads ES(J+1). ES is DIM 100, so ES(31) is 0.
        slope = energy[j] - energy[j + 1]
        if slope < 0.0:
            egs = energy[j]
            rgs = rg[j]
            scan_limit = j
        j += 1
    return {
        **honesty_tags(mode),
        "mass": mass,
        "charge": charge,
        "reduced_mass_amu": mu,
        "ssmin": ssmin,
        "dss": dss,
        "kinetic_coefficient": hpm,
        "uses_vs2": use_vs2,
        "rgs_pm": rgs,
        "egs_kev": egs,
        "search_grid_last_pm": rg[jmax],
        "potential_mesh_min_kev": min(vs_used[1:]),
    }
