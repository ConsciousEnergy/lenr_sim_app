"""Always-both-modes Langevin benchmark report.

Paper times and lengths are compared with the Diadon tolerances and recorded
when they miss. Nothing is retuned to hit a published time.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from .constants import (
    DEFAULT_TDT_FS,
    GRADIENT_CONSISTENT,
    LENGTH_TOLERANCE,
    LISTING_FAITHFUL,
    TIME_TOLERANCE,
    honesty_tags,
    mass_convention,
)
from .fixtures import (
    FACE_NEW,
    FACE_OLD,
    face_case,
    muonic_dd,
    three_d_plus,
    within_length,
    within_time,
    z141_shared_force_rows,
)
from .gates import cross_20_fm, numerical_gates, sensitivity_table
from .force import analytic_derivative, listed_derivative

INDEPENDENT_PORT = Path(
    "/cursor/stores/bc-5b00a6aa-1b96-4ba5-8554-8c49079a113f/internal/science/"
    "langevin-independent-port.md"
)

PAPER_TARGETS = {
    "old_face_jcf14_fs": 1.4,
    "old_face_acs2008_fs": 1.4007,
    "new_face_jcf14_fs": 3.6,
    "new_face_acs2008_fs": 3.02095,
    "muonic_gs_pm": 0.79,
    "muonic_time_fs": 8.3,
    "d3_gs_pm": 85.0,
    "d3_acs2009_pm": 80.0,
}


def _record(name: str, paper: object, computed: object, note: str, matched: bool) -> Dict[str, object]:
    return {
        "id": name,
        "paper_value": paper,
        "computed": computed,
        "matched_within_diadon_tolerance": matched,
        "tuned_to_paper": False,
        "note": note,
        "paper_model_estimate": True,
        "not_a_measurement": True,
    }


def _force_ratios() -> Dict[str, object]:
    probes = (
        ("vs1_1_1_74pm", 1.0, 1.0, 74.0),
        ("vs1_1_1_20pm", 1.0, 1.0, 20.0),
        ("vs1_1_1p41_74pm", 1.0, 1.41, 74.0),
        ("vs1_2_2_20pm", 2.0, 2.0, 20.0),
    )
    out = {}
    for name, mass, charge, radius in probes:
        listed = listed_derivative(radius, mass, charge)
        analytic = analytic_derivative(radius, mass, charge)
        out[name] = {
            "listed_dvs": listed,
            "analytic_dvs": analytic,
            "listed_over_analytic": listed / analytic,
        }
    return out


def _mode_block(mode: str, bias: float, tdt: float) -> Dict[str, object]:
    old = face_case(FACE_OLD, bias, tdt, mode)
    new = face_case(FACE_NEW, bias, tdt, mode)
    muonic = muonic_dd(mode, bias, tdt)
    d3 = three_d_plus(mode, bias, tdt)
    z141 = z141_shared_force_rows(mode)
    return {
        **honesty_tags(mode),
        "face_rules_side_by_side": {
            "old": {
                "label": "Vs1(2,2), Nf=6",
                "to_20_fm_fs": cross_20_fm(old),
                "status": old["status"],
                "steps": old["steps"],
            },
            "new": {
                "label": "Vs1(1,1), Nf=4",
                "to_20_fm_fs": cross_20_fm(new),
                "status": new["status"],
                "steps": new["steps"],
            },
        },
        "muonic_dd": {
            "late_midpoint_pm": muonic["late_midpoint_pm"],
            "status": muonic["status"],
            "geometry_assumption": muonic["geometry_assumption"],
            "r0_pm": 74.0,
            "potential": "Vs1(50,2)",
        },
        "d3_plus": {
            "late_midpoint_pm": d3["late_midpoint_pm"],
            "status": d3["status"],
            "window_fs": d3["window_fs"],
            "geometry_source": d3["geometry_source"],
        },
        "z141_shared_force_rows": {
            "max_relative_error": z141["max_relative_error"],
            "worst": z141["worst"],
            "within_plan_0p3pct": z141["within_plan_0p3pct"],
            "within_length_tolerance": z141["within_length_tolerance"],
            "ddl2_reproduction": False,
            "note": z141["note"],
            "comparisons": z141["comparisons"],
        },
    }


def _independent_status(path: Optional[Path] = None) -> Dict[str, object]:
    target = path or INDEPENDENT_PORT
    present = target.is_file()
    return {
        "path": str(target),
        "exists": present,
        "note": (
            "Independent cross-check port was present before this report."
            if present
            else "Independent cross-check port was not present when this report was written."
        ),
    }


def langevin_base_benchmark_report(
    *,
    bias: float = 0.846,
    tdt_fs: float = DEFAULT_TDT_FS,
    independent_port_path: Optional[str] = None,
) -> Dict[str, object]:
    listing = _mode_block(LISTING_FAITHFUL, bias, tdt_fs)
    gradient = _mode_block(GRADIENT_CONSISTENT, bias, tdt_fs)
    mismatches = []
    for mode, block in ((LISTING_FAITHFUL, listing), (GRADIENT_CONSISTENT, gradient)):
        old_t = block["face_rules_side_by_side"]["old"]["to_20_fm_fs"]
        new_t = block["face_rules_side_by_side"]["new"]["to_20_fm_fs"]
        mismatches.append(_record(
            f"{mode}_old_face_vs_jcf14_1p4fs",
            PAPER_TARGETS["old_face_jcf14_fs"],
            old_t,
            "JCF14 text: old rule, 74 pm to 20 fm in 1.4 fs. ACS 2008 Fig. 12 prints 1.4007 fs at BA=0.846.",
            within_time(old_t, PAPER_TARGETS["old_face_jcf14_fs"]),
        ))
        mismatches.append(_record(
            f"{mode}_new_face_vs_jcf14_3p6fs",
            PAPER_TARGETS["new_face_jcf14_fs"],
            new_t,
            "JCF14 text: new rule, 74 pm to 20 fm in 3.6 fs. ACS 2008 Fig. 13 prints 3.02095 fs for Vs(1,1). Not retuned.",
            within_time(new_t, PAPER_TARGETS["new_face_jcf14_fs"]),
        ))
        mu = block["muonic_dd"]["late_midpoint_pm"]
        mismatches.append(_record(
            f"{mode}_muonic_gs_vs_0p79pm",
            PAPER_TARGETS["muonic_gs_pm"],
            mu,
            "JCF14: muonic dd converges to 0.79 pm after about 80 cycles in about 8.3 fs. Geometry is a labelled 2D+ assumption.",
            within_length(mu if isinstance(mu, float) else None, PAPER_TARGETS["muonic_gs_pm"]),
        ))
        d3 = block["d3_plus"]["late_midpoint_pm"]
        mismatches.append(_record(
            f"{mode}_d3_gs_vs_85pm",
            PAPER_TARGETS["d3_gs_pm"],
            d3,
            "JCF14 Fig. 9 prints Rdd(gs) = ca. 85 pm. ACS 2009 prints 80 pm against Helm et al. about 85 pm.",
            within_length(d3 if isinstance(d3, float) else None, PAPER_TARGETS["d3_gs_pm"]),
        ))
    path = Path(independent_port_path) if independent_port_path else None
    return {
        "benchmark_id": "p1-tsc-langevin-base-reproduction",
        "scaffold_target": "langevin_tsc_condensation_trajectory",
        "paper_model_estimate": True,
        "not_a_measurement": True,
        "lenr_proved": False,
        "feeds_scoring": False,
        "feeds_eq_open": False,
        "feeds_claim_tiers": False,
        "eq_open_stay_open": True,
        "in_theory_registry": False,
        "deterministic_only": True,
        "modes_reported": [LISTING_FAITHFUL, GRADIENT_CONSISTENT],
        "face_rule_policy": "both_side_by_side",
        "tolerances": {"time_relative": TIME_TOLERANCE, "length_relative": LENGTH_TOLERANCE},
        "default_inputs": {
            "bias": bias,
            "bias_note": "Default comparison uses ACS 2008 Fig. 12 BA=0.846. Listing comment recommends 0.91. Sensitivity table includes both.",
            "tdt_fs": tdt_fs,
            "tdt_note": "TDT=0.1 fs makes listing line 325 equal the abstract finest step 0.001 as. The 1.4 fs and 3.6 fs figures do not print TDT. TDT was not chosen to hit those times.",
            "v0_pm_per_fs": 1.0,
            "r0_pm": 74.0,
        },
        "jcf14_listing_read": True,
        "jcf14_source": "viXra:1401.0202v1 PDF appendix",
        "array_caps_not_applied": {"jcf14": 2000, "ddl2": 6000},
        "mass_convention": mass_convention(),
        "force_ratios": _force_ratios(),
        LISTING_FAITHFUL: listing,
        GRADIENT_CONSISTENT: gradient,
        "gates": {
            LISTING_FAITHFUL: numerical_gates(LISTING_FAITHFUL, bias, tdt_fs),
            GRADIENT_CONSISTENT: numerical_gates(GRADIENT_CONSISTENT, bias, tdt_fs),
        },
        "sensitivity": {
            LISTING_FAITHFUL: sensitivity_table(LISTING_FAITHFUL, tdt_fs),
            GRADIENT_CONSISTENT: sensitivity_table(GRADIENT_CONSISTENT, tdt_fs),
        },
        "mismatches": mismatches,
        "independent_port": _independent_status(path),
        "out_of_scope": [
            "Paper benchmark UI panel",
            "DDL2 end-state reproduction",
            "screened-WKB comparison",
            "stochastic f(t) sampling",
        ],
    }
