"""Listing constants and CODATA-derived corrected constants.

Listing values are the printed BASIC literals. Corrected kinetic and Gamow
factors use scipy CODATA. Potential length scale ``a0`` stays 52.9 pm in both
modes so the scaled-Vs comparison is not mixed with a Bohr-radius update.
"""
from __future__ import annotations

import math
from typing import Dict

from scipy import constants as _sc

LISTING_FAITHFUL = "listing_faithful"
CORRECTED = "corrected"
MODES = (LISTING_FAITHFUL, CORRECTED)

LISTING_A0_PM = 52.9
LISTING_DDEE_A0_NM = 0.053
LISTING_E2_KEV_PM = 1.44
LISTING_E2_EV_NM = 1.44
LISTING_VH_KEV = 0.0136
LISTING_VH_EV = 13.6
LISTING_GAMOW = 0.218
LISTING_RATE_PREFACTOR = 3.04e21
LISTING_GWF2_HPM = 1.059e-4
LISTING_PI = 3.14146
LISTING_HME_MASS_FM = 43689.0
LISTING_R0_FM = 5.0
LISTING_RAM2 = 4.5e-14
LISTING_RAM4 = 4.0e-4
LISTING_EULER = 0.5772

PAPER_MODEL_ESTIMATE = True
NOT_A_MEASUREMENT = True

CITATIONS = (
    "takahashi2007bosonized",
    "takahashi2008langevin",
    "takahashirocha2014",
)
SOURCE_NHFE = (
    "Takahashi, NHFE Tech Report 2026-11-30, Some Computing Tools of TSC "
    "Theory System (uploaded PDF; no DOI in the report)"
)


def _amu_rest_mev() -> float:
    return float(_sc.physical_constants["atomic mass constant energy equivalent in MeV"][0])


def hbar_c_mev_fm() -> float:
    # ħc in MeV·fm from CODATA ħ and c.
    return float(_sc.hbar * _sc.c / _sc.e) * 1.0e-6 * 1.0e15


def corrected_hbar2_over_2mu_kev_pm2(reduced_mass_amu: float) -> float:
    """(ħc)² / (2 μ c²) in keV·pm²."""
    mu = float(reduced_mass_amu)
    if mu <= 0.0 or not math.isfinite(mu):
        raise ValueError("reduced_mass_amu must be positive and finite")
    hc_kev_pm = hbar_c_mev_fm() * 1.0e-3 * 1.0e3
    mu_kev = _amu_rest_mev() * 1000.0 * mu
    return (hc_kev_pm ** 2) / (2.0 * mu_kev)


def listing_kinetic_length_pm(reduced_mass_amu: float) -> float:
    """CODATA ħc / (2 μ c²) in pm.

    The listing prints HPM=(1.059E-4)/mu. The identification with ħc/(2μc²)
    is plan-review, not a phrase printed next to HPM.
    """
    mu = float(reduced_mass_amu)
    if mu <= 0.0 or not math.isfinite(mu):
        raise ValueError("reduced_mass_amu must be positive and finite")
    # ħc / (μ c²) is a length. 1 fm = 10⁻³ pm.
    hc_fm = hbar_c_mev_fm()
    return (hc_fm / (2.0 * _amu_rest_mev() * mu)) * 1.0e-3


def corrected_gamow_coeff() -> float:
    """√(2 μ c²) / (ħc) at μ = 1 amu, MeV and fm."""
    return math.sqrt(2.0 * _amu_rest_mev()) / hbar_c_mev_fm()


def rate_prefactor_per_mev_s() -> float:
    """2/ħ in s⁻¹ MeV⁻¹."""
    hbar_mev_s = float(_sc.hbar / _sc.e) * 1.0e-6
    return 2.0 / hbar_mev_s


def honesty_tags(listing_mode: str) -> Dict[str, object]:
    if listing_mode not in MODES:
        raise ValueError(f"listing_mode must be one of {MODES}")
    return {
        "paper_model_estimate": PAPER_MODEL_ESTIMATE,
        "not_a_measurement": NOT_A_MEASUREMENT,
        "listing_mode": listing_mode,
        "citation_keys": list(CITATIONS),
        "source_nhfe": SOURCE_NHFE,
        "lenr_proved": False,
        "feeds_scoring": False,
        "feeds_eq_open": False,
        "feeds_claim_tiers": False,
        "eq_open_stay_open": True,
    }
