"""Recompute derived rates in the testable-predictions dataset.

Uses the document constant 2.63e11 events/s per watt for the 23.8 MeV account.
These figures are model arithmetic, not laboratory measurements.
"""
from __future__ import annotations

from typing import Any, Dict, List, Mapping

from app.physics_engine.constants import MILES_HEAT_HELIUM_RATE

EVENTS_PER_S_PER_W = float(MILES_HEAT_HELIUM_RATE)
MEV_BAND = (20.0, 28.0)
MEV_BAND_CENTER = 24.0


def derived_rate_per_s_per_w(*, branch: float, events_per_s_per_w: float = EVENTS_PER_S_PER_W) -> float:
    return float(events_per_s_per_w) * float(branch)


def helium_rate_band_per_s_per_w() -> Dict[str, float]:
    """Adopted 24±4 MeV/He band expressed as He-4 atoms/s/W, ignoring retention."""
    # Rate scales as 1/Q. 23.8 MeV corresponds to 2.63e11.
    scale = 23.8
    return {
        "lo": EVENTS_PER_S_PER_W * scale / MEV_BAND[1],
        "center": EVENTS_PER_S_PER_W * scale / MEV_BAND_CENTER,
        "hi": EVENTS_PER_S_PER_W * scale / MEV_BAND[0],
        "q_mev_lo": MEV_BAND[0],
        "q_mev_hi": MEV_BAND[1],
    }


def recompute_prediction_rates(predictions: List[Mapping[str, Any]]) -> Dict[str, float]:
    """Return derived rates keyed by prediction id for rows that declare a branch."""
    out: Dict[str, float] = {}
    for row in predictions:
        branch = row.get("branch_ratio")
        if branch is None:
            continue
        stated = row.get("derived_rate_per_s_per_w")
        computed = derived_rate_per_s_per_w(branch=float(branch))
        if stated is not None and abs(float(stated) - computed) > 1e-6 * max(computed, 1.0):
            raise ValueError(
                f"{row.get('id')} derived rate {stated} != recomputed {computed}"
            )
        out[str(row["id"])] = computed
    return out


def prediction_register_links_agree(
    predictions: List[Mapping[str, Any]],
    questions: List[Mapping[str, Any]],
) -> None:
    """Fail unless PRED↔EQ-OPEN links agree in both directions."""
    pred_to_eq = {
        str(row["id"]): set(row.get("eq_ids") or [])
        for row in predictions
    }
    eq_to_pred = {
        str(row["id"]): set(row.get("testable_prediction_ids") or [])
        for row in questions
    }
    open_ids = set(eq_to_pred)
    for pred_id, eq_ids in pred_to_eq.items():
        for eq_id in eq_ids:
            if not str(eq_id).startswith("EQ-OPEN-"):
                continue
            if eq_id not in open_ids:
                raise AssertionError(f"{pred_id} links unknown {eq_id}")
            if pred_id not in eq_to_pred[eq_id]:
                raise AssertionError(f"{pred_id} lists {eq_id} but register does not")
    for eq_id, pred_ids in eq_to_pred.items():
        for pred_id in pred_ids:
            if pred_id not in pred_to_eq:
                raise AssertionError(f"{eq_id} lists unknown {pred_id}")
            if eq_id not in pred_to_eq[pred_id]:
                raise AssertionError(f"{eq_id} lists {pred_id} but prediction does not")
