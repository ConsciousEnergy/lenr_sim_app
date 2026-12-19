"""Listing literals, Diadon tolerances, and honesty tags.

``listing_faithful`` keeps the printed force. ``gradient_consistent`` uses the
analytic derivative of the listed Vs1. Both are always reported.
"""
from __future__ import annotations

from typing import Dict

from scipy import constants as _sc

LISTING_FAITHFUL = "listing_faithful"
GRADIENT_CONSISTENT = "gradient_consistent"
MODES = (LISTING_FAITHFUL, GRADIENT_CONSISTENT)

LISTING_A0_PM = 52.9
LISTING_E2_KEV_PM = 1.44
LISTING_J_PREFACTOR = 0.0272
LISTING_DERIV_PREFACTOR = 5.14e-4
LISTING_FDD_PREFACTOR = 6.3e-3
LISTING_VH_KEV = 0.0136
LISTING_FMREV_DEUTERON = 4.77e4
LISTING_FMREV_PROTON = 2.0 * LISTING_FMREV_DEUTERON
LISTING_V0_PM_PER_FS = 1.0
LISTING_R0_PM = 74.0
LISTING_STOP_PM = 0.001
LISTING_EK_4D = 11.85
LISTING_EK_3D = 3.65
LISTING_BA_RECOMMENDED = 0.91
LISTING_ARRAY_CAP_JCF14 = 2000
LISTING_ARRAY_CAP_DDL2 = 6000

# Abstract finest step is 0.001 as = 1e-6 fs. Listing line 325 uses 1e-5*TDT,
# so TDT = 0.1 fs makes that finest step equal the abstract. The JCF14 text
# does not print the TDT used for the 1.4 fs and 3.6 fs figures.
DEFAULT_TDT_FS = 0.1

TIME_TOLERANCE = 0.05
LENGTH_TOLERANCE = 0.02
Z141_ROW_TOLERANCE = 0.003

PAPER_MODEL_ESTIMATE = True
NOT_A_MEASUREMENT = True

CITATIONS = (
    "takahashirocha2014",
    "takahashi2008langevin",
    "takahashi2009langevin",
)

SOURCE_JCF14 = (
    "Takahashi and Rocha, D(H)-Cluster Langevin Code and Some Calculated "
    "Results, Proc. JCF-14; public copy viXra:1401.0202v1, appendix listing "
    "read from the PDF. — takahashirocha2014"
)
SOURCE_DDL2 = (
    "Uploaded HME Langevin DDL2 code list (2019). Used only for lines the "
    "narrative identifies as shared with the base code, plus the ms update "
    "and the DDL2 Vs1 print formula required by the z=1.41 row fixture."
)


def honesty_tags(force_mode: str) -> Dict[str, object]:
    if force_mode not in MODES:
        raise ValueError(f"force_mode must be one of {MODES}")
    return {
        "paper_model_estimate": PAPER_MODEL_ESTIMATE,
        "not_a_measurement": NOT_A_MEASUREMENT,
        "force_mode": force_mode,
        "listing_mode": force_mode,
        "citation_keys": list(CITATIONS),
        "source_jcf14": SOURCE_JCF14,
        "lenr_proved": False,
        "feeds_scoring": False,
        "feeds_eq_open": False,
        "feeds_claim_tiers": False,
        "eq_open_stay_open": True,
    }


def codata_inverse_mass_pm2_per_fs2_per_kev(mass_kg: float) -> float:
    """1/m in pm^2 / (fs^2 keV) from a CODATA mass."""
    # acceleration a = F/m. F from keV/pm: 1 keV/pm = 1.602176634e-16 / 1e-12 N
    # = 1.602176634e-4 N. Length pm, time fs.
    force_n_per_kev_per_pm = 1.602176634e-4
    accel = force_n_per_kev_per_pm / float(mass_kg)  # m/s^2 per (keV/pm)
    # m/s^2 to pm/fs^2: 1 m = 1e12 pm, 1 s = 1e15 fs, so * 1e12 / 1e30
    return accel * 1.0e12 / 1.0e30


def mass_convention() -> Dict[str, object]:
    deuteron = float(_sc.physical_constants["deuteron mass"][0])
    proton = float(_sc.physical_constants["proton mass"][0])
    return {
        "listing_fmrev_deuteron": LISTING_FMREV_DEUTERON,
        "listing_fmrev_proton": LISTING_FMREV_PROTON,
        "codata_inverse_deuteron_mass": codata_inverse_mass_pm2_per_fs2_per_kev(deuteron),
        "codata_inverse_proton_mass": codata_inverse_mass_pm2_per_fs2_per_kev(proton),
        "kinetic_energy": "ED = V^2 / (2*fmrev) uses the full deuteron or proton mass on dR_dd/dt",
        "author_note": (
            "JCF14 states the Langevin kinetic energy is about twice the "
            "variational value (365 eV vs 180 eV for muonic dd) because the "
            "variational calculation used reduced mass 1.0 while the code uses "
            "deuteron mass 2.0."
        ),
        "paper_model_estimate": True,
        "not_a_measurement": True,
    }
