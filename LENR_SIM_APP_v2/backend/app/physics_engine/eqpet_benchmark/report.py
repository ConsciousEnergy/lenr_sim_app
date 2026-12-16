"""Always-both-modes EQPET barrier benchmark report.

Mismatches against printed paper tables are recorded. Nothing is retuned to
hit those tables. The independent transcription file is optional; if it is
absent the report says so.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional

from .cluster_potential import cluster_potential_both_modes
from .constants import (
    CORRECTED,
    LISTING_FAITHFUL,
    LISTING_GAMOW,
    LISTING_GWF2_HPM,
    LISTING_RATE_PREFACTOR,
    corrected_gamow_coeff,
    corrected_hbar2_over_2mu_kev_pm2,
    honesty_tags,
    listing_kinetic_length_pm,
    rate_prefactor_per_mev_s,
)
from .gamow import (
    analytic_bare_coulomb_gamma,
    bare_coulomb_limit_gate,
    bare_coulomb_potential_mev,
    barrier_probability,
    mesh_convergence_gate,
    outer_turning_point_fm,
    trapezoid_gamma,
)
from .gwf2 import gwf2_search
from .hmeqpet import hmeqpet_both_modes
from .potentials import jcmns_k_without_listing_minus, vs1

TRANSCRIPTION_PATH = Path(
    "/cursor/stores/bc-5b00a6aa-1b96-4ba5-8554-8c49079a113f/internal/science/"
    "eqpet-double-entry-transcription.md"
)

# Printed paper-table values. These are comparison targets for RECORD rows,
# never pass/fail locks that the implementation is tuned to hit.
PAPER_TABLES = {
    "r6_dde22_vsmin_ev": -259.0,
    "r6_dde22_rgs_pm": 33.8,
    "acs2008_dde22_vsmin_kev": -0.1804,
    "acs2008_dde22_rgs_pm": 21.82,
    "acs2008_d2_rgs_pm": 76.69,
    "acs2008_d2_egs_kev": -0.0351,
    "acs2008_mu_rgs_pm": 0.805,
    "acs2008_mu_egs_kev": -3.005,
    "acs2008_tsc_min_bf4": 1.98e-3,
    "acs2008_dde22_bf2": 1.30e-46,
    "jcmns_bare_00_log10_bf_at_0p22_ev": -1685.0,
}


def _ddee_mesh_min(mode: str) -> Dict[str, float]:
    best_r = None
    best_v = None
    for i in range(1, 51):
        radius_nm = 10.0 * (1.0e-6) * (i ** 3)
        value = vs1(radius_nm, 2.0, 2.0, mode=mode, program="ddee", units="ev_nm")["vs1"]
        if best_v is None or value < best_v:
            best_r = radius_nm
            best_v = value
    return {"radius_nm": float(best_r), "radius_pm": float(best_r) * 1000.0, "vs1_ev": float(best_v)}


def _scaled_vs_min(mode: str) -> Dict[str, float]:
    best_r = None
    best_v = None
    radius = 1.0
    while radius <= 80.0:
        value = vs1(radius, 2.0, 2.0, mode=mode, program="gwf2", units="kev_pm")["vs1"]
        if best_v is None or value < best_v:
            best_r = radius
            best_v = value
        radius += 0.05
    return {"radius_pm": float(best_r), "vs1_kev": float(best_v), "vs1_ev": float(best_v) * 1000.0}


def _record(name: str, paper_value: object, computed: object, note: str) -> Dict[str, object]:
    matched = paper_value == computed
    if isinstance(paper_value, float) and isinstance(computed, float):
        matched = math.isclose(paper_value, computed, rel_tol=0.02, abs_tol=0.0)
    return {
        "id": name,
        "paper_value": paper_value,
        "computed": computed,
        "matched_within_2pct": matched,
        "tuned_to_paper": False,
        "note": note,
        "paper_model_estimate": True,
        "not_a_measurement": True,
    }


def _bare_paper_compare() -> Dict[str, object]:
    energy_mev = 0.22e-6
    analytic = analytic_bare_coulomb_gamma(energy_mev, 5.0, 1.0, CORRECTED)
    prob = barrier_probability(2, analytic["gamma"])
    return {
        "energy_ev": 0.22,
        "gamma": analytic["gamma"],
        "bf2": prob,
        "paper_log10_bf": PAPER_TABLES["jcmns_bare_00_log10_bf_at_0p22_ev"],
    }


def _transcription_status(path: Optional[Path] = None) -> Dict[str, object]:
    target = path or TRANSCRIPTION_PATH
    if not target.is_file():
        return {
            "path": str(target),
            "exists": False,
            "reconciled": False,
            "note": (
                "Independent double-entry transcription was not present. "
                "This port was taken from the NHFE listings, JCF14 appendix, "
                "JCMNS 1 Eqs. 36–43, and the ACS 2008 galley. Unread listings "
                "were not invented."
            ),
        }
    text = target.read_text(encoding="utf-8")
    return {
        "path": str(target),
        "exists": True,
        "reconciled": False,
        "bytes": len(text.encode("utf-8")),
        "note": "Transcription file was present; caller must reconcile before merge.",
        "excerpt_head": text[:400],
    }


def eqpet_barrier_benchmark_report(
    *,
    transcription_path: Optional[str] = None,
) -> Dict[str, object]:
    ddee_listing = _ddee_mesh_min(LISTING_FAITHFUL)
    ddee_corrected = _ddee_mesh_min(CORRECTED)
    scaled_listing = _scaled_vs_min(LISTING_FAITHFUL)
    scaled_corrected = _scaled_vs_min(CORRECTED)
    gwf_d2 = {
        LISTING_FAITHFUL: gwf2_search(1.0, 1.0, 1.0, mode=LISTING_FAITHFUL),
        CORRECTED: gwf2_search(1.0, 1.0, 1.0, mode=CORRECTED),
    }
    gwf_mu = {
        LISTING_FAITHFUL: gwf2_search(207.0, 1.0, 1.0, mode=LISTING_FAITHFUL),
        CORRECTED: gwf2_search(207.0, 1.0, 1.0, mode=CORRECTED),
    }
    gwf_dde = {
        LISTING_FAITHFUL: gwf2_search(2.0, 2.0, 1.0, mode=LISTING_FAITHFUL),
        CORRECTED: gwf2_search(2.0, 2.0, 1.0, mode=CORRECTED),
    }
    # Plan fixture uses Rgs = 21 fm. Galley Table II uses Rdd = 0.0206 pm.
    hme_tsc = hmeqpet_both_modes(21.0, 0.0)
    hme_tsc_table_radius = hmeqpet_both_modes(20.6, 0.0)
    hme_dde = hmeqpet_both_modes(21.8 * 1000.0, 0.0)
    cluster = cluster_potential_both_modes()

    def _vs_tsc(radius_fm: float) -> float:
        mass = 43689.0 / 21.0
        return vs1(radius_fm, mass, 2.0, mode=CORRECTED, program="hmeqpet", units="mev_fm")["vs1"]

    tsc_turning = outer_turning_point_fm(_vs_tsc, 0.0, 0.2, 40.0)
    tsc_vs_at_r0 = _vs_tsc(5.0)
    bare = _bare_paper_compare()
    gates = {
        "bare_coulomb_limit": {
            LISTING_FAITHFUL: bare_coulomb_limit_gate(mode=LISTING_FAITHFUL),
            CORRECTED: bare_coulomb_limit_gate(mode=CORRECTED),
        },
        "turning_points": {
            **honesty_tags(CORRECTED),
            "bare_coulomb_turning_fm": bare_coulomb_limit_gate(mode=CORRECTED)["turning_point_fm"],
            "tsc_min_corrected_turning_fm": tsc_turning,
            "tsc_min_vs_at_r0_mev": tsc_vs_at_r0,
            "r0_fm": 5.0,
            "tsc_min_barrier_vanishes": bool(tsc_vs_at_r0 <= 0.0 or (tsc_turning is not None and tsc_turning <= 5.0)),
        },
        "mesh_convergence": {
            LISTING_FAITHFUL: mesh_convergence_gate(
                lambda radius: bare_coulomb_potential_mev(radius),
                5.0,
                analytic_bare_coulomb_gamma(1.0e-2, 5.0, 1.0, LISTING_FAITHFUL)["b_fm"],
                1.0e-2,
                1.0,
                LISTING_FAITHFUL,
            ),
            CORRECTED: mesh_convergence_gate(
                lambda radius: bare_coulomb_potential_mev(radius),
                5.0,
                analytic_bare_coulomb_gamma(1.0e-2, 5.0, 1.0, CORRECTED)["b_fm"],
                1.0e-2,
                1.0,
                CORRECTED,
            ),
        },
    }

    mismatches: List[Dict[str, object]] = [
        _record(
            "r6_vs_scaled_dde22_depth",
            PAPER_TABLES["r6_dde22_vsmin_ev"],
            scaled_corrected["vs1_ev"],
            "R-6 −259 eV matches unscaled ddee. Scaled y = m·Z·R/a0 gives the 2008 depth near −180 eV.",
        ),
        _record(
            "r6_33p8_pm_vs_mesh",
            PAPER_TABLES["r6_dde22_rgs_pm"],
            ddee_listing["radius_pm"],
            "R-6 33.8 pm is the nearest ddee cubic-mesh point, not the continuous minimum.",
        ),
        _record(
            "gwf2_kinetic_vs_listing",
            LISTING_GWF2_HPM,
            corrected_hbar2_over_2mu_kev_pm2(1.0),
            "Listing HPM is a length, ħc/(2μc²). Corrected kinetic coefficient is (ħc)²/(2μc²).",
        ),
        _record(
            "hmeqpet_tsc_min_bf4_vs_2008",
            PAPER_TABLES["acs2008_tsc_min_bf4"],
            hme_tsc["listing_faithful"]["bf4"]["value"],
            "Listing HMEQPET at Rgs ≈ 21 fm does not reproduce the 2008 TSC-min 4d barrier factor.",
        ),
        _record(
            "hmeqpet_dde22_bf2_vs_2008",
            PAPER_TABLES["acs2008_dde22_bf2"],
            hme_dde["listing_faithful"]["bf2"]["value"],
            "Listing HMEQPET BF2 for dde*(2,2) does not reproduce the 2008 1.30e-46 table value.",
        ),
        _record(
            "bare_00_table_vs_standard_gamow",
            PAPER_TABLES["jcmns_bare_00_log10_bf_at_0p22_ev"],
            bare["bf2"]["log10"],
            "JCMNS (0,0) 1e-1685 at 0.22 eV is not the standard bare d–d Gamow factor. Compared in log10 because the probability underflows.",
        ),
        _record(
            "hmeqpet_corrected_tsc_min_bf4",
            PAPER_TABLES["acs2008_tsc_min_bf4"],
            hme_tsc["corrected"]["bf4"]["value"],
            "Corrected r0-to-turning integral at E = 0: TSC-min turning point lies inside r0, so the barrier vanishes.",
        ),
    ]

    path = Path(transcription_path) if transcription_path else None
    return {
        "benchmark_id": "p1-tsc-eqpet-barrier-benchmark",
        "paper_model_estimate": True,
        "not_a_measurement": True,
        "lenr_proved": False,
        "feeds_scoring": False,
        "feeds_eq_open": False,
        "feeds_claim_tiers": False,
        "eq_open_stay_open": True,
        "in_theory_registry": False,
        "modes_reported": [LISTING_FAITHFUL, CORRECTED],
        "constants": {
            "listing_gamow": LISTING_GAMOW,
            "corrected_gamow": corrected_gamow_coeff(),
            "listing_gwf2_hpm": LISTING_GWF2_HPM,
            "listing_kinetic_length_pm": listing_kinetic_length_pm(1.0),
            "corrected_hbar2_over_2mu_kev_pm2": corrected_hbar2_over_2mu_kev_pm2(1.0),
            "listing_rate_prefactor": LISTING_RATE_PREFACTOR,
            "codata_two_over_hbar": rate_prefactor_per_mev_s(),
            "jcmns_k_eq41_without_minus_at_20pm": jcmns_k_without_listing_minus(20.0, 1.0, 1.0),
        },
        "listing_faithful": {
            **honesty_tags(LISTING_FAITHFUL),
            "ddee_mesh_min": ddee_listing,
            "scaled_vs_min": scaled_listing,
            "gwf2_d2": gwf_d2[LISTING_FAITHFUL],
            "gwf2_muonic_dd": gwf_mu[LISTING_FAITHFUL],
            "gwf2_dde22": gwf_dde[LISTING_FAITHFUL],
            "hmeqpet_tsc_min": hme_tsc["listing_faithful"],
            "hmeqpet_tsc_min_table_radius_20p6_fm": hme_tsc_table_radius["listing_faithful"],
            "hmeqpet_dde22": hme_dde["listing_faithful"],
            "cluster_potential": cluster["listing_faithful"],
        },
        "corrected": {
            **honesty_tags(CORRECTED),
            "ddee_program_with_scaled_y": ddee_corrected,
            "scaled_vs_min": scaled_corrected,
            "gwf2_d2": gwf_d2[CORRECTED],
            "gwf2_muonic_dd": gwf_mu[CORRECTED],
            "gwf2_dde22": gwf_dde[CORRECTED],
            "hmeqpet_tsc_min": hme_tsc["corrected"],
            "hmeqpet_tsc_min_table_radius_20p6_fm": hme_tsc_table_radius["corrected"],
            "hmeqpet_dde22": hme_dde["corrected"],
            "cluster_potential": cluster["corrected"],
        },
        "cluster_listing_defaults": cluster["listing_defaults_not_used"],
        "gates": gates,
        "mismatches": mismatches,
        "transcription": _transcription_status(path),
        "out_of_scope": [
            "Langevin port",
            "Paper benchmark UI",
            "DDL2",
            "screened-WKB comparison against Thomas-Fermi, Yukawa, or dielectric potentials",
        ],
    }
