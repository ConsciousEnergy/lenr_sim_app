"""
Coupled heat/He observables bridge (HIP-01 / ENG-HS-01/02).

Bridges theory-pipeline ``total_energy_watts`` into unified simulate heat and
He-4 rates under Miles correlation, stamped as ``model_output`` — never a
discovery claim upgrade, never fabricated σ_Q, never ``lenr_proved``.

Honesty densify (0.4.3 ENG-01/02): label unified nulls on literature-positive
cells and letts off-protocol gating. Does **not** invent a fake heat bridge or
fabricate rates when volumetric / unbridged heat is ~0.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from app.physics_engine.constants import MILES_HEAT_HELIUM_RATE

# LENR-like He-dominant branching (paper §5.2.2); neutron ≲ 10⁻¹¹ of He channel.
_LENR_NEUTRON_TO_HE4 = 1e-11

# Unified volumetric heat on Miles/Kasagi-class cells is often ~1e-18 W —
# treat as algebraic/unbridged null, not a measured residual of zero.
_UNIFIED_NULL_EPS_W = 1e-12

HONESTY_CLASS_MODEL_OUTPUT = "model_output"
CLAIM_TIER_MODEL_OUTPUT = "model_output_hypothetical"

MODEL_Q_NE_LITERATURE_Q_NOTE = (
    "model Q ≠ literature Q — unified / pipeline watts are model_output only; "
    "cite-gated literature calorimetry stays on literature_reported MoE rows."
)
UNIFIED_NULL_NOTE = (
    "unified observables ≈ 0 on unbridged / volumetric path (incl. literature-"
    "positive Miles/Kasagi-class cells) is an algebraic or uncomputed null — "
    "not a measured residual=0 and not literature Q."
)
LETTS_OFF_PROTOCOL_NOTE = (
    "letts_laser is gated off non-photonic regimes so off-protocol laser watts "
    "cannot dominate radiant / electrolytic / resistive rankings."
)


def is_unified_heat_null(excess_heat_watts: float) -> bool:
    """True when unified heat is an algebraic/unbridged null (not measured 0)."""
    return abs(float(excess_heat_watts)) < _UNIFIED_NULL_EPS_W


def heat_bridge_honesty_labels(
    *,
    excess_heat_watts: float,
    bridged: bool,
    heating_mode: str,
    letts_applicable: Optional[bool] = None,
) -> Dict[str, Any]:
    """Stable honesty chip payload for UI / Analytics (RORO; labels only)."""
    letts_gated = (
        heating_mode != "photonic" if letts_applicable is None else (not letts_applicable)
    )
    unified_null = is_unified_heat_null(excess_heat_watts)
    return {
        "model_q_ne_literature_q": True,
        "unified_null_not_literature_residual": unified_null,
        "unified_null_on_literature_positive_cells": unified_null and not bridged,
        "letts_off_protocol_dominance_gated": letts_gated,
        "letts_gated_off_non_laser": letts_gated,
        "is_model_output": True,
        "not_discovery_claim": True,
        "lenr_proved": False,
        "eq_open_stay_open": True,
        "notes": {
            "model_q": MODEL_Q_NE_LITERATURE_Q_NOTE,
            "unified_null": UNIFIED_NULL_NOTE if unified_null else None,
            "letts": LETTS_OFF_PROTOCOL_NOTE if letts_gated else None,
        },
    }


def couple_pipeline_heat_he(
    *,
    pipeline_total_energy_watts: Optional[float],
    volumetric_excess_heat_watts: float,
    volumetric_helium4_rate: float,
    volumetric_neutron_rate: float,
    heating_mode: str,
    letts_applicable: Optional[bool] = None,
) -> Dict[str, Any]:
    """Return coupled heat/He rates plus honesty metadata (RORO).

    When a theory-pipeline total is available, it becomes the canonical
    predictive heat; He-4 follows Miles (atoms/s per watt). Volumetric
    Gamow-rate heat is retained as a diagnostic only. Null volumetric heat
    is labelled honestly — never replaced with invented literature watts.
    """
    if pipeline_total_energy_watts is not None:
        heat = float(pipeline_total_energy_watts)
        helium4_rate = heat * float(MILES_HEAT_HELIUM_RATE)
        neutron_rate = helium4_rate * _LENR_NEUTRON_TO_HE4
        source = "theory_pipeline.total_energy_watts"
        bridged = True
    else:
        heat = float(volumetric_excess_heat_watts)
        helium4_rate = float(volumetric_helium4_rate)
        neutron_rate = float(volumetric_neutron_rate)
        source = "volumetric_reaction_rate"
        bridged = False

    honesty = heat_bridge_honesty_labels(
        excess_heat_watts=heat,
        bridged=bridged,
        heating_mode=heating_mode,
        letts_applicable=letts_applicable,
    )
    note_bits = [
        "Coupled heat/He is model_output for ranking and Lab Ask; "
        "does not raise claim tier, close EQ-OPEN-*, or flip lenr_proved.",
        MODEL_Q_NE_LITERATURE_Q_NOTE,
    ]
    if honesty["unified_null_not_literature_residual"]:
        note_bits.append(UNIFIED_NULL_NOTE)
    if honesty["letts_off_protocol_dominance_gated"]:
        note_bits.append(LETTS_OFF_PROTOCOL_NOTE)

    return {
        "excess_heat_watts": heat,
        "helium4_rate": helium4_rate,
        "neutron_rate": neutron_rate,
        "bridge": {
            "bridged": bridged,
            "source": source,
            "heating_mode": heating_mode,
            "honesty_class": HONESTY_CLASS_MODEL_OUTPUT,
            "claim_tier": CLAIM_TIER_MODEL_OUTPUT,
            "is_model_output": True,
            "not_discovery_claim": True,
            "lenr_proved": False,
            "letts_gated_off_non_laser": honesty["letts_gated_off_non_laser"],
            "letts_off_protocol_dominance_gated": honesty[
                "letts_off_protocol_dominance_gated"
            ],
            "model_q_ne_literature_q": True,
            "unified_null_not_literature_residual": honesty[
                "unified_null_not_literature_residual"
            ],
            "unified_null_on_literature_positive_cells": honesty[
                "unified_null_on_literature_positive_cells"
            ],
            "eq_open_stay_open": True,
            "honesty_labels": honesty,
            "volumetric_excess_heat_watts": float(volumetric_excess_heat_watts),
            "volumetric_helium4_rate": float(volumetric_helium4_rate),
            "miles_he4_per_watt": float(MILES_HEAT_HELIUM_RATE),
            "canonical_nuclear_heat": False,
            "scenario_kind": "model_estimate" if bridged else "legacy_shift",
            "note": " ".join(note_bits),
        },
    }
