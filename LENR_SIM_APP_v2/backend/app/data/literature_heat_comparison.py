"""Literature heat comparison beside model watts (rank 5 / 0.4.4).

Places recorded Miles, Kasagi, and McKubre Q, typed MoE class, and pairing
status next to simulated watts. Does not fit or retune the engine. Model
watts stay model watts. Seed-scale watts are not measurements. Missing
``sigma_Q`` is not invented.

A Kasagi ``S_heat`` or a Miles 24 ± 4 MeV band is not proof, not a
claim-tier raise, and not EQ-OPEN-YIELD or EQ-OPEN-RAD discharge.
``lenr_proved`` stays false; EQ-OPEN-* stay OPEN.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from app.campaign.avenue_catalog import OPEN_IDS
from app.data.dataset_io import iccf27_literature_records, literature_records
from app.physics_engine.calorimetry_significance import (
    discovery_grade_from_literature_record,
    moe_fields_from_record,
)
from app.physics_engine.miles_heat_scale import (
    MILES_DEFINITION_SCALE_W,
    MILES_LITERATURE_PEAK_W,
)

BOARD_SCHEMA = "lenr-literature-heat-comparison-v1"
LIVE_ENDPOINT = "GET /api/analytics/literature-heat-comparison"

COMPARISON_IDS: tuple[str, ...] = (
    "miles-1993",
    "kasagi-nicu-radiant-2026",
    "kasagi-ni-radiant-2026",
    "mckubre-sri-p13-p14-1992",
    "mckubre-high-loading-1998",
)
KASAGI_DISCOVERY_PAIR_IDS = frozenset(
    {"kasagi-nicu-radiant-2026", "kasagi-ni-radiant-2026"}
)
HISTORICAL_DISCOVERY_PAIR_IDS = KASAGI_DISCOVERY_PAIR_IDS
KASAGI_STUDY_ID = "10.70923/001c.163335"

HONESTY = (
    "Literature Q, typed MoE class, and pairing status sit beside model "
    "watts for comparison only. Model watts are not laboratory watts. "
    "Miles seed 1.0 W and literature peak 0.52 W are two scales. "
    "Two entries from one study meet the catalog filter. Point-specific "
    "uncertainty and replication are unconfirmed. "
    "discovery_grade_eligible is an analytics flag, not proof. "
    "A Kasagi S_heat or a Miles 24 ± 4 MeV "
    "band is not a claim-tier raise and not EQ-OPEN-YIELD or EQ-OPEN-RAD "
    "discharge. Seed-scale watts are not measurements. Missing sigma_Q is "
    "not invented. Unified algebraic null is not a measured residual of "
    "zero and not the literature wattage. The engine is not fitted so "
    "simulated heat matches 0.52 W or 1.1 W. lenr_proved stays false; "
    "EQ-OPEN-* stay OPEN; claim tiers are unchanged."
)


def _records_by_id() -> Dict[str, Dict[str, Any]]:
    rows = list(literature_records()) + list(iccf27_literature_records())
    return {str(row["literature_id"]): dict(row) for row in rows}


def family_for_literature_id(literature_id: Optional[str]) -> Optional[str]:
    """Return miles / kasagi / mckubre for a matching literature id."""
    if not literature_id:
        return None
    token = str(literature_id).strip().lower()
    if token.startswith("miles"):
        return "miles"
    if token.startswith("kasagi"):
        return "kasagi"
    if token.startswith("mckubre"):
        return "mckubre"
    return None


def _pairing_status(fields: Mapping[str, Any]) -> str:
    if fields.get("sigma_q_w") is None:
        return "sigma_q_absent"
    if fields.get("moe_sigma_q_pairing_verified") is True:
        return "verified"
    return "unverified"


def comparison_row(record: Mapping[str, Any]) -> Dict[str, Any]:
    """One literature heat comparison row from a dataset record (RORO)."""
    literature_id = str(record["literature_id"])
    family = family_for_literature_id(literature_id)
    fields = moe_fields_from_record(record)
    analytics = discovery_grade_from_literature_record(record)
    seed_w = record.get("excess_heat_watts")
    is_miles = literature_id == "miles-1993"
    pairing = _pairing_status(fields)
    return {
        "literature_id": literature_id,
        "family": family,
        "name": record.get("name"),
        "literature_q_w": fields.get("excess_power_w"),
        "q_source": fields.get("q_source"),
        "q_is_seed_scale": bool(fields.get("q_is_seed_scale")),
        "seed_scale_w": float(seed_w) if seed_w is not None else None,
        "literature_peak_w": (
            float(MILES_LITERATURE_PEAK_W) if is_miles else None
        ),
        "definition_scale_w": (
            float(MILES_DEFINITION_SCALE_W) if is_miles else None
        ),
        "sigma_q_w": fields.get("sigma_q_w"),
        "moe_provenance": fields.get("moe_provenance"),
        "moe_citation_keys": list(fields.get("moe_citation_keys") or []),
        "pairing_status": pairing,
        "moe_sigma_q_pairing_verified": fields.get("moe_sigma_q_pairing_verified") is True,
        "s_heat": analytics.get("s_heat"),
        "discovery_grade_eligible": bool(
            analytics.get("discovery_grade_eligible")
        ),
        "discovery_grade_calorimetry_pair": bool(
            analytics.get("discovery_grade_eligible")
        ),
        "historical_discovery_pair": literature_id in HISTORICAL_DISCOVERY_PAIR_IDS,
        "study_id": record.get("study_id") or (
            KASAGI_STUDY_ID if literature_id.startswith("kasagi-") else record.get("doi")
        ),
        "miles_two_scales": is_miles,
        "miles_band_mev_per_he": "24±4" if is_miles else None,
        "claim_tier_raised": False,
        "lenr_proved": False,
        "closes_eq_open": False,
    }


def comparison_catalog() -> List[Dict[str, Any]]:
    """Miles, Kasagi, and McKubre comparison rows from the locked datasets."""
    by_id = _records_by_id()
    missing = [lit_id for lit_id in COMPARISON_IDS if lit_id not in by_id]
    if missing:
        raise ValueError(f"comparison literature rows missing: {missing}")
    return [comparison_row(by_id[lit_id]) for lit_id in COMPARISON_IDS]


def associated_families(
    *,
    literature_id: Optional[str] = None,
    host_material: Optional[str] = None,
    reactant: Optional[str] = None,
    radiant: bool = False,
    heating_mode: Optional[str] = None,
) -> List[str]:
    """Families to show beside a run or analytics cell.

    Explicit literature_id wins. Otherwise Pd-D electrolytic cells associate
    with Miles and McKubre; radiant cells associate with Kasagi.
    """
    family = family_for_literature_id(literature_id)
    if family:
        return [family]
    if literature_id:
        return []
    mode = str(heating_mode or "").strip().lower()
    if radiant or mode == "radiant":
        return ["kasagi"]
    host = str(host_material or "").strip().lower()
    fuel = str(reactant or "").strip().lower()
    if host in {"palladium", "pd"} and fuel in {"deuterium", "d", "d2"}:
        return ["miles", "mckubre"]
    return []


def rows_for_families(families: Sequence[str]) -> List[Dict[str, Any]]:
    wanted = {str(name) for name in families}
    return [row for row in comparison_catalog() if row["family"] in wanted]


def literature_heat_comparison_board() -> Dict[str, Any]:
    """Catalog payload for Analytics Evidence."""
    rows = comparison_catalog()
    kasagi_pairs = [
        row["literature_id"]
        for row in rows
        if row["discovery_grade_calorimetry_pair"]
    ]
    study_ids = sorted({str(row.get("study_id")) for row in rows if row.get("study_id")})
    return {
        "schema": BOARD_SCHEMA,
        "rows": rows,
        "n_rows": len(rows),
        "n_studies": len(study_ids),
        "study_ids": study_ids,
        "kasagi_study_id": KASAGI_STUDY_ID,
        "kasagi_study_count": 1,
        "historical_discovery_pair_ids": sorted(HISTORICAL_DISCOVERY_PAIR_IDS),
        "kasagi_discovery_grade_pair_ids": kasagi_pairs,
        "n_discovery_grade_calorimetry_pairs": len(kasagi_pairs),
        "only_discovery_grade_calorimetry_pairs_in_tree": True,
        "model_q_ne_literature_q": True,
        "engine_fitted_to_literature_watts": False,
        "is_experimental_proof": False,
        "lenr_proved": False,
        "closes_eq_open": False,
        "claim_tier_raised": False,
        "eq_open_status": {oid: "OPEN" for oid in OPEN_IDS},
        "honesty": HONESTY,
        "live_endpoint": LIVE_ENDPOINT,
    }


def associate_run_literature_heat(
    *,
    literature_id: Optional[str] = None,
    host_material: Optional[str] = None,
    reactant: Optional[str] = None,
    radiant: bool = False,
    heating_mode: Optional[str] = None,
    simulated_watts: Optional[float] = None,
    bridged: Optional[bool] = None,
    enabled_theories: Optional[Iterable[str]] = None,
) -> Dict[str, Any]:
    """Comparison stamp for one Unified run (labels only; no fit)."""
    del enabled_theories  # association is literature / host / radiant, not a fit
    families = associated_families(
        literature_id=literature_id,
        host_material=host_material,
        reactant=reactant,
        radiant=radiant,
        heating_mode=heating_mode,
    )
    rows = rows_for_families(families)
    watts = float(simulated_watts) if simulated_watts is not None else None
    unified_null = watts is not None and abs(watts) < 1e-12
    literature_positive = any(
        (row.get("literature_q_w") or 0) > 0 for row in rows
    )
    return {
        "schema": BOARD_SCHEMA,
        "associated": bool(rows),
        "families": families,
        "literature_id": literature_id,
        "rows": rows,
        "simulated_watts": watts,
        "simulated_watts_are_model_output": True,
        "model_q_ne_literature_q": True,
        "unified_null_not_literature_residual": bool(unified_null),
        "unified_null_on_literature_positive_cells": bool(
            unified_null and literature_positive and bridged is False
        ),
        "engine_fitted_to_literature_watts": False,
        "is_experimental_proof": False,
        "lenr_proved": False,
        "closes_eq_open": False,
        "claim_tier_raised": False,
        "honesty": HONESTY,
    }
