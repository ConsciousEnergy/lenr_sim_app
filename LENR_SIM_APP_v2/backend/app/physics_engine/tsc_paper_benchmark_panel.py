"""Paper-benchmark panel payload for Takahashi TSC (Review 03 p2).

Assembles the landed Langevin and EQPET reports plus face-rule trajectories
for 2-D Rdd(t) and ED(t) plots. Q_tsc has no default. Required formation rate
is the consistency-calculator inverse. Outputs stay paper model estimates,
outside scoring, EQ-OPEN discharge, claim tiers, and ``lenr_proved``.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Dict, List, Optional

from app.physics_engine.consistency_channels import CHANNEL_TSC_4D
from app.physics_engine.consistency_calculator import inverse_required_formation_rate
from app.physics_engine.eqpet_benchmark import eqpet_barrier_benchmark_report
from app.physics_engine.langevin_benchmark import langevin_base_benchmark_report
from app.physics_engine.langevin_benchmark.constants import (
    DEFAULT_TDT_FS,
    GRADIENT_CONSISTENT,
    LENGTH_TOLERANCE,
    LISTING_FAITHFUL,
    TIME_TOLERANCE,
)
from app.physics_engine.langevin_benchmark.fixtures import FACE_NEW, FACE_OLD, face_case
from app.physics_engine.unified_lenr_model.tsc_formation_yield import (
    RATE_NOT_COMPUTABLE,
    author_speculation_documentation,
    require_per_cluster_yield,
)

SCHEMA_VERSION = "takahashi-tsc-paper-benchmark-v1"
CHIPS = (
    "Paper model estimate — not a measurement",
    "Formation rate unconstrained",
    "Does not affect scoring or EQ-OPEN",
)
LISTING_FAITHFUL_CHIP = "as published; see corrected mode"

LISTING_FAITHFUL_MISSES = (
    "listing_faithful_new_face_vs_jcf14_3p6fs",
    "listing_faithful_muonic_gs_vs_0p79pm",
    "listing_faithful_d3_gs_vs_85pm",
)
LAND_POLICY = (
    "Diadon chose to land the Langevin benchmark with tolerance "
    "misses recorded, not retuned. This Langevin table includes "
    "both force modes, listing_faithful and gradient_consistent. "
    "Listing-faithful new-face time, muonic length, and D3+ length "
    "miss the agreed ±5% / ±2%. All four gradient_consistent rows "
    "are recorded misses. EQPET comparisons stay in their own table."
)


def _honesty() -> Dict[str, object]:
    return {
        "paper_model_estimate": True,
        "not_a_measurement": True,
        "lenr_proved": False,
        "feeds_scoring": False,
        "feeds_eq_open": False,
        "feeds_claim_tiers": False,
        "eq_open_stay_open": True,
        "in_theory_registry": False,
        "tuned_to_paper": False,
    }


def _comparison_label(matched: bool) -> str:
    if matched:
        return "within Diadon tolerance — still a paper model estimate, not a measurement"
    return "recorded miss — not a successful reproduction"


def _series(rows: List[Dict[str, float]]) -> List[Dict[str, float]]:
    return [
        {
            "t_fs": float(row["t_fs"]),
            "rdd_pm": float(row["rdd_pm"]),
            "ed_kev": float(row["ed_kev"]),
        }
        for row in rows
    ]


def _face_trajectory(face: Dict[str, object], mode: str) -> Dict[str, object]:
    run = face_case(face, 0.846, DEFAULT_TDT_FS, mode, record_rows=True)
    return {
        **_honesty(),
        "mode": mode,
        "label": (
            "Vs1(2,2), Nf=6" if face is FACE_OLD else "Vs1(1,1), Nf=4"
        ),
        "status": run["status"],
        "steps": run["steps"],
        "to_20_fm_fs": run["first_cross"]["to_20_fm_fs"],
        "rows": _series(run["rows"]),  # type: ignore[arg-type]
        "array_cap_applied": False,
    }


def _langevin_rows(report: Dict[str, object]) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for item in report["mismatches"]:  # type: ignore[union-attr]
        matched = bool(item["matched_within_diadon_tolerance"])
        rows.append({
            **item,
            "status_label": _comparison_label(matched),
            "successful_reproduction": False,
        })
    return rows


def _eqpet_rows(report: Dict[str, object]) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for item in report["mismatches"]:  # type: ignore[union-attr]
        matched = bool(item.get("matched_within_2pct"))
        rows.append({
            **item,
            "status_label": (
                "within the benchmark's 2% comparison band — still a paper model estimate"
                if matched
                else "recorded miss — not a successful reproduction"
            ),
            "successful_reproduction": False,
            "tuned_to_paper": False,
        })
    return rows


def formation_from_q_tsc(
    q_tsc_m3_s: Optional[float],
    per_cluster_yield: Optional[float],
) -> Dict[str, object]:
    """R = Q_tsc · η. Missing Q_tsc is ``not_computable``. No default Q_tsc."""
    if q_tsc_m3_s is None:
        return {
            **_honesty(),
            "q_tsc_supplied": False,
            "q_tsc_m3_s": None,
            "per_cluster_yield": None,
            "rate_per_m3_s": None,
            "rate_status": RATE_NOT_COMPUTABLE,
            "formation_rate_unconstrained": True,
            "notes": (
                "Formation rate unconstrained. Q_tsc has no default. "
                "Status is not_computable until a volumetric Q_tsc is supplied. "
                "The author's speculated 6e19 TSC s^-1 mol^-1 Ni is documentation only."
            ),
        }
    q_tsc = float(q_tsc_m3_s)
    if q_tsc < 0.0 or q_tsc != q_tsc:
        raise ValueError("q_tsc_m3_s must be finite and >= 0")
    eta = require_per_cluster_yield(per_cluster_yield)
    return {
        **_honesty(),
        "q_tsc_supplied": True,
        "q_tsc_m3_s": q_tsc,
        "per_cluster_yield": eta,
        "rate_per_m3_s": q_tsc * eta,
        "rate_status": "model_estimate",
        "formation_rate_unconstrained": True,
        "notes": (
            "R = Q_tsc · η with a caller-supplied unconstrained Q_tsc and η. "
            "Not a measurement and not a scored rate."
        ),
    }


def required_formation_rate(
    power_w: float,
    *,
    deposited_fraction: float,
    energy_momentum_sink: str,
    per_cluster_yield: float,
) -> Dict[str, object]:
    """Q_tsc,req = P/(ε·Q·η) on the 4D/TSC 47.6 MeV channel. Conditional."""
    result = inverse_required_formation_rate(
        power_w,
        channel_id=CHANNEL_TSC_4D,
        deposited_fraction=deposited_fraction,
        energy_momentum_sink=energy_momentum_sink,
        per_cluster_yield=per_cluster_yield,
    )
    result.update(_honesty())
    result["schema_version"] = SCHEMA_VERSION
    result["q_tsc_default"] = None
    result["predicted_yield"] = False
    return result


@lru_cache(maxsize=1)
def panel_payload() -> Dict[str, object]:
    langevin = langevin_base_benchmark_report()
    eqpet = eqpet_barrier_benchmark_report()
    langevin_rows = _langevin_rows(langevin)
    listing_miss_ids = [
        row["id"]
        for row in langevin_rows
        if row["id"] in LISTING_FAITHFUL_MISSES
        and not row["matched_within_diadon_tolerance"]
    ]
    return {
        "schema_version": SCHEMA_VERSION,
        "panel_id": "p2-tsc-paper-benchmark-panel",
        "title": "Paper benchmark — Takahashi TSC",
        **_honesty(),
        "chips": list(CHIPS),
        "listing_faithful_chip": LISTING_FAITHFUL_CHIP,
        "claim_tier": "speculative_exploratory",
        "q_tsc_default": None,
        "formation": formation_from_q_tsc(None, None),
        "author_speculation_q_tsc": author_speculation_documentation(),
        "required_rate_channel": {
            "channel_id": CHANNEL_TSC_4D,
            "q_MeV": 47.6,
            "basis": "Q_tsc,req = P/(ε·Q·η); 4D/TSC uses 47.6 MeV per event",
            "deposited_fraction_default": None,
            "per_cluster_yield_default": None,
        },
        "tolerances": {
            "time_relative": TIME_TOLERANCE,
            "length_relative": LENGTH_TOLERANCE,
        },
        "face_rule_policy": "both_side_by_side",
        "default_force_mode": LISTING_FAITHFUL,
        "force_modes": [LISTING_FAITHFUL, GRADIENT_CONSISTENT],
        "trajectories": {
            LISTING_FAITHFUL: {
                "old": _face_trajectory(FACE_OLD, LISTING_FAITHFUL),
                "new": _face_trajectory(FACE_NEW, LISTING_FAITHFUL),
            },
            GRADIENT_CONSISTENT: {
                "old": _face_trajectory(FACE_OLD, GRADIENT_CONSISTENT),
                "new": _face_trajectory(FACE_NEW, GRADIENT_CONSISTENT),
            },
        },
        "langevin": {
            "benchmark_id": langevin["benchmark_id"],
            "modes_reported": langevin["modes_reported"],
            "face_rules_side_by_side": {
                LISTING_FAITHFUL: langevin[LISTING_FAITHFUL]["face_rules_side_by_side"],
                GRADIENT_CONSISTENT: langevin[GRADIENT_CONSISTENT]["face_rules_side_by_side"],
            },
            "mismatches": langevin_rows,
            "listing_faithful_recorded_misses": listing_miss_ids,
            "land_policy": LAND_POLICY,
        },
        "eqpet": {
            "benchmark_id": eqpet["benchmark_id"],
            "modes_reported": eqpet["modes_reported"],
            "mismatches": _eqpet_rows(eqpet),
        },
        "ddl2_parked": True,
        "metallic_liquid_phase_viz": False,
    }
