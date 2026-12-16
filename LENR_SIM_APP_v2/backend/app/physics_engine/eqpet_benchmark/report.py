"""Always-both-modes EQPET barrier benchmark report.

Mismatches against printed paper tables are recorded. Nothing is retuned to
hit those tables. The independent transcription file is optional; if it is
absent the report says so.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional

from .cluster_potential import cluster_expectation, cluster_potential_both_modes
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

# Tokens that are on the uploaded PDFs. Comparison targets for RECORD rows.
# Nothing here is retuned to hit a table.
PRINTED_TOKENS = {
    "nhfe_ddee_vs1": "-2.59E+02",
    "nhfe_ddee_r_nm": "3.38E-02",
    "nhfe_ddee_vs2": "-4.46E+02",
    "nhfe_gwf2_d2_rgs": "76.69",
    "nhfe_gwf2_d2_egs": "-3.51406375627276E-2",
    "nhfe_gwf2_hpm": "HPM=(1.059E-4)/mu",
    "nhfe_cluster_rdd1_vexpect": "-4.47576559663592",
    "nhfe_cluster_rdd2_vexpect": "-2.31945974025212",
    "galley_fig6_7_mu_rgs_pm": "0.805",
    "galley_fig6_7_mu_egs_kev": "-3.005",
    "galley_fig10_vsmin_kev": "-0.1804",
    "galley_fig10_rvmin_pm": "19.0",
    "galley_table_ii_tsc_p4d": "1.98E-3",
    "galley_table_ii_dde22_p2d": "1.30E-46",
    "galley_table_ii_tsc_rdd_pm": "0.0206",
}

# Plan-review numbers that the double-entry transcription says are not printed
# on the uploaded pages. Kept only as labelled plan comparisons.
PLAN_REVIEW_NOT_PRINTED = {
    "r6_token_minus_259": -259.0,
    "r6_33p8_pm": 33.8,
    "scaled_vsmin_ev": -180.3,
    "scaled_radius_pm": 19.1,
    "hme_listing_bf4_approx": 7.4e-2,
    "hme_listing_bf2_approx": 4.2e-18,
    "corrected_muonic_rgs_pm": 0.856,
    "corrected_kinetic_kev_pm2": 2.090e-2,
    "bare_00_log10": -1685.0,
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


def _record(
    name: str,
    paper_value: object,
    computed: object,
    note: str,
    *,
    source_kind: str,
    printed_in_uploads: bool,
) -> Dict[str, object]:
    matched = paper_value == computed
    if isinstance(paper_value, float) and isinstance(computed, float):
        matched = math.isclose(paper_value, computed, rel_tol=0.02, abs_tol=0.0)
    return {
        "id": name,
        "paper_value": paper_value,
        "computed": computed,
        "matched_within_2pct": matched,
        "tuned_to_paper": False,
        "source_kind": source_kind,
        "printed_in_uploads": printed_in_uploads,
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
        "plan_review_log10_bf": PLAN_REVIEW_NOT_PRINTED["bare_00_log10"],
        "plan_review_printed_in_uploads": False,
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
                "This port was taken from the uploaded NHFE listings and the "
                "ACS 2008 galley. JCF14, JCMNS 1, and R-5/R-6 were not "
                "reconstructed."
            ),
        }
    text = target.read_text(encoding="utf-8")
    return {
        "path": str(target),
        "exists": True,
        "reconciled": True,
        "bytes": len(text.encode("utf-8")),
        "note": (
            "Reconciled against the independent transcription and the uploaded PDFs. "
            "Printed tokens and plan-review numbers are separated. Unread sources "
            "were not reconstructed."
        ),
        "unread_not_reconstructed": [
            "JCF14 listing as a JCF14 document",
            "JCMNS 1 Eqs. 36-43",
            "R-5 and R-6 PDFs; the string 33.8 pm is not in these uploads",
            "HMEQPET console BF/RAM table",
        ],
        "agreements": [
            "NHFE ddee line 24) prints VS1 -2.59E+02 at R=3.38E-02 nm. The token -259.0 is not on that page.",
            "NHFE GWF2 D2 prints RGS 76.69 and EGS -3.51406375627276E-2 after format-overflow asterisks. Line 1115 prints HPM=(1.059E-4)/mu.",
            "Muonic 0.805 pm / -3.005 keV is 2008 galley Figs. 6-7, not an NHFE dump.",
            "HMEQPET has no numeric printout. Galley Table II P4d at 0.0206 pm is 1.98E-3; P2d at 21.8 pm is 1.30E-46.",
            "Cluster run prints RDD=1.000E+00 Vexpect -4.47576559663592 and RDD=2.000E+00 Vexpect -2.31945974025212.",
            "2009 Eqs. (36)-(37) are the Langevin equation and Vtsc, not JCMNS 1.",
        ],
        "recorded_disagreements": [
            "Plan token -259.0 is the rounded reading of printed -2.59E+02, not the printed token.",
            "33.8 pm is not in the uploads. The printed ddee radius is 3.38E-02 nm.",
            "Plan -180.3 eV at 19.1 pm is not printed. Galley Fig. 10 prints Vs-min=-0.1804 keV and RVs-min=19.0 pm. Table I prints Rmin 19.3 pm. The substring -180.3 occurs only inside Table I -180.39.",
            "Plan BF4≈7.4e-2 and BF2≈4.2e-18 are listing-port computations. They are not NHFE prints.",
            "Corrected muonic 0.856 pm and 2.090e-2 are plan-review / CODATA computations, not source prints.",
            "Bare (0,0) 1e-1685 was not found in the uploaded text layers. It is a plan-review token, not a source print from these PDFs.",
            "Galley Fig. 5 prints Rgs=0.58 pm for dd-muon. Figs. 6-7 print 0.805 pm. Unresolved figure conflict; the port was not retuned to 0.58.",
            "Galley Fig. 10 Egs=-0.1720 keV disagrees with Table I Egs -0.1702 keV for dde*(2,2). Recorded, not tuned.",
            "Transcription section 3.3 quotes the RDD=2 overflow and does not quote RDD=1. The NHFE page prints both. Resolved against the PDF; the RDD=1 fixture stays.",
            "2009 Table-2 image reads disagree on P2d at 0.0412 (1.06E-2 vs 1.05E-2). The 2008 text layer prints 1.06E-2. Not used as a fixture lock.",
            "Uploaded K-sign note is the DDL2 erratum on galley (A-4)/(A-9). JCMNS 1 and the JCF14 document were unread.",
        ],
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
            "printed_ddee_token_vs_plan_minus_259",
            PRINTED_TOKENS["nhfe_ddee_vs1"],
            ddee_listing["vs1_ev"],
            "NHFE line 24) prints VS1 -2.59E+02 eV at R=3.38E-02 nm. The plan token -259.0 is a rounded reading, not the printed token. Port mesh value is the unrounded listing evaluation.",
            source_kind="nhfe_printed_token",
            printed_in_uploads=True,
        ),
        _record(
            "plan_r6_33p8_pm_not_in_uploads",
            PLAN_REVIEW_NOT_PRINTED["r6_33p8_pm"],
            ddee_listing["radius_pm"],
            "The string 33.8 pm is not in these uploads. Printed radius is 3.38E-02 nm. R-6 PDF was unread.",
            source_kind="plan_review_not_printed",
            printed_in_uploads=False,
        ),
        _record(
            "scaled_depth_vs_galley_fig10",
            float(PRINTED_TOKENS["galley_fig10_vsmin_kev"]) * 1000.0,
            scaled_corrected["vs1_ev"],
            "Galley Fig. 10 prints Vs-min=-0.1804 keV at RVs-min=19.0 pm. Plan -180.3 eV at 19.1 pm is a plan-review computation, not a printed token.",
            source_kind="galley_printed_figure",
            printed_in_uploads=True,
        ),
        _record(
            "gwf2_kinetic_vs_listing",
            LISTING_GWF2_HPM,
            corrected_hbar2_over_2mu_kev_pm2(1.0),
            "Listing prints HPM=(1.059E-4)/mu. The identification with ħc/(2μc²) and the corrected (ħc)²/(2μc²) ≈ 2.090e-2 are plan-review / CODATA, not printed next to HPM.",
            source_kind="nhfe_printed_listing_plus_plan_review_identification",
            printed_in_uploads=True,
        ),
        _record(
            "hmeqpet_tsc_min_bf4_vs_2008",
            1.98e-3,
            hme_tsc_table_radius["listing_faithful"]["bf4"]["value"],
            "Table II prints P4d 1.98E-3 at Rdd=0.0206 pm. The listing has no numeric printout. Plan 21 fm and BF4≈7.4e-2 are not printed tokens. Listing-port BF4 is a computation.",
            source_kind="galley_table_ii_vs_listing_port_computation",
            printed_in_uploads=True,
        ),
        _record(
            "hmeqpet_dde22_bf2_vs_2008",
            1.30e-46,
            hme_dde["listing_faithful"]["bf2"]["value"],
            "Table II prints P2d 1.30E-46 at 21.8 pm. Plan BF2≈4.2e-18 is a listing-port computation, not an NHFE print.",
            source_kind="galley_table_ii_vs_listing_port_computation",
            printed_in_uploads=True,
        ),
        _record(
            "bare_00_plan_review_vs_standard_gamow",
            PLAN_REVIEW_NOT_PRINTED["bare_00_log10"],
            bare["bf2"]["log10"],
            "Plan-review (0,0) 1e-1685 was not found in the uploaded PDFs. Compared in log10 with the standard bare d-d Gamow factor. Not a source print from these uploads.",
            source_kind="plan_review_not_printed",
            printed_in_uploads=False,
        ),
        _record(
            "hmeqpet_corrected_tsc_min_bf4",
            1.98e-3,
            hme_tsc["corrected"]["bf4"]["value"],
            "Corrected r0-to-turning integral: the port finds the TSC-min barrier vanishes. That vanishing sentence is not printed in the PDFs. Table II P4d remains 1.98E-3.",
            source_kind="galley_table_ii_vs_corrected_port",
            printed_in_uploads=True,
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
            "galley_a4_k_without_minus_at_20pm": jcmns_k_without_listing_minus(20.0, 1.0, 1.0),
            "k_sign_source": (
                "Uploaded erratum is DDL2 line 5 on galley (A-4)/(A-9). "
                "JCMNS 1 Eqs. 36-43 and the JCF14 document were unread."
            ),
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
        "printed_tokens": PRINTED_TOKENS,
        "plan_review_not_printed": PLAN_REVIEW_NOT_PRINTED,
        "cluster_printed_rdd2": cluster_expectation(
            2.0, 1.0, 1.0, mode=LISTING_FAITHFUL, ek_kev_pm=11.85, n_faces=4.0, bias=0.85
        ),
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
