"""Liquid-phase Pd/Ni Phase B ADR governance locks (no rate laws).

Machine-readable twin of
``docs/v0.4.1-beta/ADR_LIQUID_PHASE_PD_NI.md``.

This module intentionally does **not** invent liquid surface work functions,
invent H/D liquid ``Z*``, fabricate ``σ_Q``, close EQ-OPEN-*, or flip
``lenr_proved``. TheoryModules ``liquid_phase_pd`` / ``liquid_phase_ni`` are
wired separately and must never blend host coefficients.
"""

from __future__ import annotations

from typing import Any, Dict, FrozenSet, Mapping, Optional, Tuple

from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR

# ---------------------------------------------------------------------------
# ADR identity
# ---------------------------------------------------------------------------

ADR_ID = "ADR_LIQUID_PHASE_PD_NI"
ADR_STATUS = "accepted"
LIQUID_PHASE_STATUS = "PHASE_B_ADR"  # was ON_HOLD (HIP-08)
CLAIM_TIER = "speculative_exploratory"
LENR_PROVED = False

# Reserved TheoryModule ids (Pd + Ni Prefer-merges register separately; never blend)
LIQUID_PHASE_THEORY_IDS: Tuple[str, ...] = ("liquid_phase_pd", "liquid_phase_ni")
LIQUID_PHASE_REGISTERED_IDS: Tuple[str, ...] = ("liquid_phase_pd", "liquid_phase_ni")
FORBIDDEN_BLENDED_THEORY_IDS: FrozenSet[str] = frozenset(
    {
        "liquid_phase",
        "liquid_phase_pd_ni",
        "liquid_phase_ni_pd",
        "liquid_phase_pd+ni",
        "pd_ni_liquid",
        "ni_pd_liquid",
    }
)

# ---------------------------------------------------------------------------
# Heating modes (reactor-class locked)
# ---------------------------------------------------------------------------

HEATING_MODES: Tuple[Dict[str, str], ...] = (
    {
        "reactor_class": "electrolytic",
        "mode_name": "joule",
        "source_term": "P_joule",
        "channel_id": "heat.P_joule",
    },
    {
        "reactor_class": "gaseous",
        "mode_name": "resistive",
        "source_term": "P_resistive",
        "channel_id": "heat.P_resistive",
    },
    {
        "reactor_class": "laser",
        "mode_name": "photonic",
        "source_term": "P_photonic",
        "channel_id": "heat.P_photonic",
    },
)

HEATING_SOURCE_TERMS: Tuple[str, ...] = tuple(
    mode["source_term"] for mode in HEATING_MODES
)

# ---------------------------------------------------------------------------
# Host cite-backed anchors (solid / elemental; not liquid-surface invent)
# ---------------------------------------------------------------------------

HOST_ANCHORS: Mapping[str, Mapping[str, Any]] = {
    "pd": {
        "theory_id": "liquid_phase_pd",
        "melting_point_k": 1828.0,
        "work_function_eV": 5.12,  # Michaelson preferred polycrystal; REPO
        "richardson_A_A_cm2_K2": 60.0,  # DuBridge & Roehr 1932 TE
        "work_function_cite": "michaelson1977",
        "richardson_A_cite": "dubridge1932",
        "melting_point_cite": "rsc_pd",
    },
    "ni": {
        "theory_id": "liquid_phase_ni",
        "melting_point_k": 1728.0,
        "work_function_eV": 5.15,  # Michaelson preferred polycrystal; REPO
        "richardson_A_A_cm2_K2": 1.38e3,  # Fox & Bowie 1933 TE (doi:10.1103/PhysRev.44.345)
        "work_function_cite": "michaelson1977",
        "richardson_A_cite": "fox1933",
        "melting_point_cite": "rsc_ni",
    },
}

# ---------------------------------------------------------------------------
# GAP refuse keys — helpers must not invent these without a primary cite
# ---------------------------------------------------------------------------

GAP_REFUSE_KEYS: FrozenSet[str] = frozenset(
    {
        "liquid_surface_work_function_pd",
        "liquid_surface_work_function_ni",
        "z_star_h_liquid_pd",
        "z_star_d_liquid_pd",
        "z_star_h_liquid_ni",
        "z_star_d_liquid_ni",
        "melt_corrected_wf_without_cite",
        "literature_reported_sigma_q_from_melt_helpers",
        "blended_pd_ni_theory_module",
        "letts_mw_as_pd_melt_validation",
        "mw_laser_as_ni_melt_validation",
        "constantan_as_pure_ni_liquid",
    }
)


def is_forbidden_theory_id(theory_id: str) -> bool:
    """Return True when ``theory_id`` is a blended / reserved-illegal id."""
    token = (theory_id or "").strip().lower()
    if not token:
        return False
    if token in FORBIDDEN_BLENDED_THEORY_IDS:
        return True
    if "pd" in token and "ni" in token and "liquid" in token:
        return True
    return False


def refuse_gap(key: str, *, reason: Optional[str] = None) -> Dict[str, Any]:
    """Return a GAP refuse envelope (never invent liquid Wf / liquid H/D Z*)."""
    if key not in GAP_REFUSE_KEYS:
        # Unknown keys still refuse rather than invent.
        return {
            "status": "REFUSE",
            "gap": True,
            "key": key,
            "value": None,
            "reason": reason or "unknown_gap_key_refused",
            "claim_tier": CLAIM_TIER,
            "lenr_proved": LENR_PROVED,
        }
    return {
        "status": "REFUSE",
        "gap": True,
        "key": key,
        "value": None,
        "reason": reason or "adr_phase_b_gap_do_not_invent",
        "claim_tier": CLAIM_TIER,
        "lenr_proved": LENR_PROVED,
    }


def cap_enhancement(factor: float) -> float:
    """Clamp exploratory enhancement under ``MAX_ENHANCEMENT_FACTOR``."""
    if factor < 1.0:
        return 1.0
    return min(float(factor), float(MAX_ENHANCEMENT_FACTOR))


def honesty_provenance() -> Dict[str, Any]:
    """Standard provenance block for liquid-phase ADR-gated surfaces."""
    return {
        "adr_id": ADR_ID,
        "adr_status": ADR_STATUS,
        "liquid_phase_status": LIQUID_PHASE_STATUS,
        "claim_tier": CLAIM_TIER,
        "lenr_proved": LENR_PROVED,
        "eq_open_closed": False,
        "theory_modules_registered": list(LIQUID_PHASE_REGISTERED_IDS),
        "theory_modules_pending": [
            tid
            for tid in LIQUID_PHASE_THEORY_IDS
            if tid not in LIQUID_PHASE_REGISTERED_IDS
        ],
        "max_enhancement_factor": float(MAX_ENHANCEMENT_FACTOR),
        "heating_source_terms": list(HEATING_SOURCE_TERMS),
        "theory_ids_reserved": list(LIQUID_PHASE_THEORY_IDS),
        "gap_refuse_keys": sorted(GAP_REFUSE_KEYS),
        "no_fabricated_sigma_q": True,
        "implementation_role": "phase_b_adr_governance",
    }
