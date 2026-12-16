"""HMEQPET barrier factors from the NHFE listing and the 2008 galley.

listing_faithful follows the printed program: the Gamow loop has no E
symbol, b0 = Rgs, m = 43689/b0, R(I) = I·DR from DR to b0 − r0, negative
Vs clipped to 0, and the hard-coded RAM prefactors. ``E = 0`` is the
plan's paraphrase of that missing energy term. The listing has no numeric
BF/RAM printout.

corrected integrates from r0 = 5 fm to the classical turning point at the
supplied energy, with the same HME mass rule so the comparison is about
limits and energy, not a retuned mass.
"""
from __future__ import annotations

import math
from typing import Dict

from .constants import (
    CORRECTED,
    LISTING_FAITHFUL,
    LISTING_GAMOW,
    LISTING_HME_MASS_FM,
    LISTING_R0_FM,
    LISTING_RAM2,
    LISTING_RAM4,
    MODES,
    honesty_tags,
)
from .gamow import barrier_probability, outer_turning_point_fm, trapezoid_gamma
from .potentials import vs1


def _vs1_mev(radius_fm: float, mass: float, charge: float, mode: str) -> float:
    """HMEQPET listing units: R in fm, AZERO = 52.9e3, energy in MeV."""
    row = vs1(radius_fm, mass, charge, mode=mode, program="hmeqpet", units="mev_fm")
    return row["vs1"]


def hmeqpet_listing_faithful(rgs_fm: float, reduced_mass_amu: float = 1.0) -> Dict[str, object]:
    b0 = float(rgs_fm)
    if b0 <= LISTING_R0_FM:
        raise ValueError("listing HMEQPET requires b0 > r0 = 5 fm")
    mass = LISTING_HME_MASS_FM / b0
    charge = 2.0
    dr = (b0 - LISTING_R0_FM) / 100.0
    vs = [0.0] * 101
    for i in range(1, 101):
        vs[i] = max(_vs1_mev(i * dr, mass, charge, LISTING_FAITHFUL), 0.0)
    gamma = 0.0
    for i in range(1, 100):
        gamma += (
            LISTING_GAMOW
            * math.sqrt(reduced_mass_amu)
            * (math.sqrt(vs[i]) + math.sqrt(vs[i + 1]))
            * 0.5
            * dr
        )
    p2 = barrier_probability(2, gamma)
    p4 = barrier_probability(4, gamma)
    return {
        **honesty_tags(LISTING_FAITHFUL),
        "rgs_fm": b0,
        "b0_fm": b0,
        "mass": mass,
        "charge": charge,
        "energy_mev": 0.0,
        "r_start_fm": dr,
        "r_end_fm": b0 - LISTING_R0_FM,
        "gamma": gamma,
        "bf2": p2,
        "bf4": p4,
        "ram2_f_per_s_per_cluster": LISTING_RAM2 * float(p2["value"]),
        "ram4_f_per_s_per_cluster": LISTING_RAM4 * float(p4["value"]),
        "vs_clipped_nonnegative": True,
    }


def hmeqpet_corrected(
    rgs_fm: float,
    energy_mev: float,
    reduced_mass_amu: float = 1.0,
    n_mesh: int = 4000,
) -> Dict[str, object]:
    b0_listed = float(rgs_fm)
    mass = LISTING_HME_MASS_FM / b0_listed
    charge = 2.0

    def potential(radius_fm: float) -> float:
        return _vs1_mev(radius_fm, mass, charge, CORRECTED)

    search_hi = max(b0_listed * 2.0, 8.0e4)
    turning = outer_turning_point_fm(potential, energy_mev, 0.2, search_hi)
    vs_at_r0 = potential(LISTING_R0_FM)
    vanishes = vs_at_r0 <= energy_mev or turning is None or turning <= LISTING_R0_FM
    if vanishes:
        gamma = 0.0
        status = "barrier_vanishes"
        width = 0.0 if turning is None else max(turning - LISTING_R0_FM, 0.0)
    else:
        integrated = trapezoid_gamma(
            potential,
            LISTING_R0_FM,
            turning,
            energy_mev,
            reduced_mass_amu,
            n_mesh,
            CORRECTED,
        )
        gamma = float(integrated["gamma"])
        status = "integrated"
        width = turning - LISTING_R0_FM
    p2 = barrier_probability(2, gamma)
    p4 = barrier_probability(4, gamma)
    return {
        **honesty_tags(CORRECTED),
        "rgs_fm": b0_listed,
        "b0_fm": turning,
        "mass": mass,
        "charge": charge,
        "energy_mev": energy_mev,
        "r_start_fm": LISTING_R0_FM,
        "r_end_fm": turning,
        "gamma": gamma,
        "bf2": p2,
        "bf4": p4,
        "status": status,
        "barrier_width_fm": width,
        "ram_prefactors_applied": False,
    }


def hmeqpet_both_modes(rgs_fm: float, energy_mev: float = 0.0) -> Dict[str, object]:
    return {
        "listing_faithful": hmeqpet_listing_faithful(rgs_fm),
        "corrected": hmeqpet_corrected(rgs_fm, energy_mev),
    }


def mode_guard(mode: str) -> str:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    return mode
