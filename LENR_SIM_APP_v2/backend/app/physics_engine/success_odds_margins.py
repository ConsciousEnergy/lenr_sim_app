"""
Non-saturating success-odds margin features (HIP-04 / ENG-HS-05).

Association-screen high-L Pd–D cells often sit at the ``MAX_ENHANCEMENT_FACTOR``
(1e5) display ceiling, so capped enhancement / confidence stop discriminating
Miles vs McKubre vs ARPA-E. This module exposes **uncapped** discrimination
features for Analytics success-odds ranking:

* rate-space — ``log10`` reaction / He rates (never clamped to 1e5)
* oracle separation — Miles-band vs null log10 hypothesis separation
* loading sensitivity — distance above the EMP loading threshold
* enhancement residual — ``log10_raw − log10(ceiling)`` when saturated

The enhancement terms are numerical diagnostics only: the discrimination
score does not read them, so crossing the display ceiling cannot change it
(v0.4.4 E07). Oracle inputs built here are model-scenario values with
simulated lineage, so they never anchor occurrence (E04). The 0.85 loading
threshold is the Pd–D correlation and is scoped to Pd–D.

Honesty: model_output / analytics aid only. Never discovery claim, never
fabricated σ_Q, never EQ-OPEN close, never ``lenr_proved``.
"""

from __future__ import annotations

import math
from typing import Any, Dict, Mapping, Optional

from scipy import constants as const

from app.physics_engine.constants import (
    MAX_ENHANCEMENT_FACTOR,
    PD_D_LOADING_CORRELATION,
)
from app.physics_engine.decision_oracle import (
    MILES_MEV_MAX,
    MILES_MEV_MIN,
    evaluate_determination,
    miles_q_mev,
)

# EMP / association-screen loading gate (Miles / McKubre class).
# 0.85 is the McKubre Pd-D literature correlation; it applies to Pd-D only.
LOADING_EMP_THRESHOLD = PD_D_LOADING_CORRELATION
LOADING_EMP_SPAN = 0.10  # 0.85 → 0.95
LOADING_THRESHOLD_HOST = "palladium"
LOADING_THRESHOLD_REACTANT = "deuterium"

# Lineage stamped on oracle inputs built from model output.
MODEL_SCENARIO_SOURCE_ID = "model-scenario"

HONESTY_NOTE = (
    "Non-saturating margin features for success-odds discrimination when "
    "enhancement hits the 1e5 claim-tier ceiling. Model_output analytics "
    "only — not P(LENR), not discovery MoE, not EQ-OPEN discharge, not "
    "lenr_proved."
)


def _safe_log10(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or number <= 0.0:
        return None
    return math.log10(number)


def _safe_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def rate_space_margins(
    *,
    reaction_rate: Optional[float] = None,
    helium4_rate: Optional[float] = None,
    excess_heat_watts: Optional[float] = None,
) -> Dict[str, Any]:
    """Uncapped log10 rate-space features (never clamped to 1e5)."""
    log_rate = _safe_log10(reaction_rate)
    log_he4 = _safe_log10(helium4_rate)
    log_heat = _safe_log10(excess_heat_watts)
    return {
        "log10_reaction_rate": log_rate,
        "log10_helium4_rate": log_he4,
        "log10_excess_heat_watts": log_heat,
        "reaction_rate": _safe_float(reaction_rate),
        "helium4_rate": _safe_float(helium4_rate),
        "excess_heat_watts": _safe_float(excess_heat_watts),
        "units": {
            "reaction_rate": "events/s/m^3_or_model",
            "helium4_rate": "atoms/s",
            "excess_heat_watts": "W",
        },
    }


def loading_threshold_applies(
    host_material: Optional[str],
    reactant: Optional[str],
) -> Optional[bool]:
    """True for Pd–D, False for another named host/reactant, None when unnamed."""
    if host_material is None and reactant is None:
        return None
    host = str(host_material or "").strip().lower()
    fuel = str(reactant or "").strip().lower()
    return host == LOADING_THRESHOLD_HOST and fuel == LOADING_THRESHOLD_REACTANT


def loading_sensitivity_margins(
    *,
    loading_ratio: Optional[float],
    threshold: float = LOADING_EMP_THRESHOLD,
    span: float = LOADING_EMP_SPAN,
    host_material: Optional[str] = None,
    reactant: Optional[str] = None,
) -> Dict[str, Any]:
    """Loading-margin features that stay informative at saturated enhancement.

    The numeric margin is a model-scenario feature on every host. The EMP gate
    (``loading_emp_gate_met``) is the Pd–D correlation and is reported only
    when the host and reactant are Pd–D or unnamed; other hosts get ``None``.
    """
    applies = loading_threshold_applies(host_material, reactant)
    scope = {
        "threshold": float(threshold),
        "span": float(span),
        "threshold_scope": "pd_d",
        "threshold_applies": applies,
        "host_material": host_material,
        "reactant": reactant,
        "kind": "model_scenario",
    }
    loading = _safe_float(loading_ratio)
    if loading is None:
        return {
            "loading_ratio": None,
            "loading_above_threshold": None,
            "loading_sensitivity_01": None,
            "loading_emp_gate_met": None if applies is False else False,
            **scope,
        }
    above = loading - float(threshold)
    sensitivity = min(max(above / float(span), 0.0), 1.0) if span > 0 else 0.0
    # The EMP gate is the Pd-D correlation; another named host gets no gate.
    gate: Optional[bool] = None if applies is False else loading >= float(threshold)
    return {
        "loading_ratio": loading,
        "loading_above_threshold": above,
        "loading_sensitivity_01": sensitivity,
        "loading_emp_gate_met": gate,
        **scope,
    }


def enhancement_residual_margins(
    *,
    enhancement_factor: Optional[float] = None,
    log10_enhancement_raw: Optional[float] = None,
    is_saturated: Optional[bool] = None,
    ceiling: float = MAX_ENHANCEMENT_FACTOR,
) -> Dict[str, Any]:
    """Residual above the display ceiling for saturated cells."""
    capped = _safe_float(enhancement_factor)
    log10_raw = _safe_float(log10_enhancement_raw)
    saturated_guess = bool(is_saturated)
    if is_saturated is None and capped is not None:
        saturated_guess = capped >= float(ceiling) * (1.0 - 1e-9)
    # A display-capped total is not the uncapped raw value.
    if log10_raw is None and capped is not None and capped > 0 and not saturated_guess:
        log10_raw = math.log10(capped)
    log10_ceiling = math.log10(float(ceiling)) if ceiling > 0 else None
    residual = None
    if log10_raw is not None and log10_ceiling is not None:
        residual = log10_raw - log10_ceiling
    saturated = bool(is_saturated)
    if is_saturated is None and capped is not None:
        saturated = capped >= float(ceiling) * (1.0 - 1e-9)
    return {
        "enhancement_factor_display": capped,
        "log10_enhancement_raw": log10_raw,
        "log10_ceiling": log10_ceiling,
        "log10_residual_above_ceiling": residual,
        "is_saturated": saturated,
        "ceiling": float(ceiling),
        "discriminates_when_saturated": bool(
            saturated and residual is not None and abs(residual) > 1e-9
        ),
        # Saturation is a numerical diagnostic; it earns no evidence credit
        # and does not enter ``discrimination_score``.
        "is_diagnostic_only": True,
        "evidence_credit": False,
    }


def oracle_separation_margins(
    *,
    excess_power_w: Optional[float] = None,
    helium4_rate: Optional[float] = None,
    sigma_q_w: float = 0.1,
) -> Dict[str, Any]:
    """Miles-band vs null oracle separation in log10 Bayes-factor space.

    Uses model-output ``sigma_Q_W`` (default 0.1 W) — **not** literature MoE
    and never a fabricated discovery σ. Every oracle input here is a
    model-scenario value: heat and ⁴He carry simulated lineage (⁴He derived
    from the heat when absent), and the gamma limit is a fixed scenario value,
    so the oracle never reports occurrence anchored from this path.
    """
    power = _safe_float(excess_power_w)
    he4 = _safe_float(helium4_rate)
    null = evaluate_determination(rate_mode="two_body", observations={})
    observations: Dict[str, Any] = {}
    he4_derived = False
    if power is not None and power > 0:
        observations["excess_power_W"] = power
        observations["sigma_Q_W"] = float(sigma_q_w)
        if he4 is not None and he4 > 0:
            observations["he4_atoms_per_s"] = he4
        else:
            # Ideal Miles-band He rate for the supplied heat (correlation check).
            q_target = 0.5 * (MILES_MEV_MIN + MILES_MEV_MAX)
            observations["he4_atoms_per_s"] = 1.0 / (q_target * const.e * 1e6) * power
            he4_derived = True
        observations["gamma_cps_ul"] = 1e-3
        simulated = {"import_source": "Simulated", "source_id": MODEL_SCENARIO_SOURCE_ID}
        he4_lineage: Dict[str, Any] = dict(simulated)
        if he4_derived:
            he4_lineage["derived_from"] = "excess_power_W"
        observations["observation_lineage"] = {
            "excess_power_W": dict(simulated),
            "he4_atoms_per_s": he4_lineage,
            "gamma_cps_ul": {**simulated, "fixed_scenario_value": True},
        }

    miles = evaluate_determination(
        rate_mode="trapped_state",
        observations=observations,
    )
    oracle_b = miles.get("oracle_b") or {}
    bf_trap = float(oracle_b.get("bayes_factor_trapped_vs_two_body") or 1.0)
    bf_null = float(oracle_b.get("bayes_factor_two_body_vs_null") or 1.0)
    separation = abs(math.log10(max(bf_trap, 1e-300))) + abs(
        math.log10(max(bf_null, 1e-300))
    )
    q_check = None
    if "excess_power_W" in observations and "he4_atoms_per_s" in observations:
        q_check = miles_q_mev(
            float(observations["excess_power_W"]),
            float(observations["he4_atoms_per_s"]),
        )
    return {
        "null_status": null.get("status"),
        "miles_status": miles.get("status"),
        "log10_hypothesis_separation": separation,
        "bayes_factor_trapped_vs_two_body": bf_trap,
        "bayes_factor_two_body_vs_null": bf_null,
        "q_mev_check": q_check,
        "miles_band_mev": [MILES_MEV_MIN, MILES_MEV_MAX],
        "sigma_q_w_model_output": float(sigma_q_w),
        "sigma_q_is_literature_moe": False,
        "occurrence_anchored": bool(oracle_b.get("occurrence_anchored")),
        "claim_tier": "model_output_hypothetical",
        "inputs_kind": "model_scenario",
        "inputs_are_measurements": False,
        "helium_derived_from_heat": he4_derived,
        "gamma_cps_ul_kind": "fixed_scenario_value" if observations else None,
        "oracle_input_lineage": observations.get("observation_lineage"),
    }


def _discrimination_score(
    *,
    rate_space: Mapping[str, Any],
    loading: Mapping[str, Any],
    enhancement: Mapping[str, Any],
    oracle: Mapping[str, Any],
) -> float:
    """Blend uncapped features into one ranking aid (not a probability)."""
    parts = []
    log_he4 = rate_space.get("log10_helium4_rate")
    if isinstance(log_he4, (int, float)):
        # Map typical Miles ~11.4 log10(atoms/s) into ~[0,1] soft band.
        parts.append(min(max((float(log_he4) - 8.0) / 6.0, 0.0), 1.0))
    sens = loading.get("loading_sensitivity_01")
    if isinstance(sens, (int, float)):
        parts.append(float(sens))
    # Enhancement (raw log, ceiling residual, saturation) is a numerical
    # diagnostic and earns no score credit, so the display cap cannot move it.
    sep = oracle.get("log10_hypothesis_separation")
    if isinstance(sep, (int, float)):
        parts.append(min(max(float(sep) / 6.0, 0.0), 1.0))
    if not parts:
        return 0.0
    return sum(parts) / len(parts)


def build_success_odds_margins(
    *,
    reaction_rate: Optional[float] = None,
    helium4_rate: Optional[float] = None,
    excess_heat_watts: Optional[float] = None,
    loading_ratio: Optional[float] = None,
    enhancement_factor: Optional[float] = None,
    log10_enhancement_raw: Optional[float] = None,
    enhancement_is_saturated: Optional[bool] = None,
    literature_id: Optional[str] = None,
    confidence: Optional[float] = None,
    ceiling: float = MAX_ENHANCEMENT_FACTOR,
    host_material: Optional[str] = None,
    reactant: Optional[str] = None,
) -> Dict[str, Any]:
    """Build the additive success-odds margins block (RORO)."""
    rate_space = rate_space_margins(
        reaction_rate=reaction_rate,
        helium4_rate=helium4_rate,
        excess_heat_watts=excess_heat_watts,
    )
    loading = loading_sensitivity_margins(
        loading_ratio=loading_ratio,
        host_material=host_material,
        reactant=reactant,
    )
    enhancement = enhancement_residual_margins(
        enhancement_factor=enhancement_factor,
        log10_enhancement_raw=log10_enhancement_raw,
        is_saturated=enhancement_is_saturated,
        ceiling=ceiling,
    )
    oracle = oracle_separation_margins(
        excess_power_w=excess_heat_watts,
        helium4_rate=helium4_rate,
    )
    score = _discrimination_score(
        rate_space=rate_space,
        loading=loading,
        enhancement=enhancement,
        oracle=oracle,
    )
    return {
        "schema": "lenr-success-odds-margins-v1",
        "rate_space": rate_space,
        "loading_sensitivity": loading,
        "enhancement_residual": enhancement,
        "oracle_separation": oracle,
        "discrimination_score": score,
        "discrimination_score_kind": "heuristic_ranking_aid_not_probability",
        "discrimination_score_inputs": ["rate_space", "loading_sensitivity", "oracle_separation"],
        "literature_id": literature_id,
        "confidence_display": _safe_float(confidence),
        "enhancement_ceiling": float(ceiling),
        "is_model_output": True,
        "not_discovery_claim": True,
        "lenr_proved": False,
        "note": HONESTY_NOTE,
    }


def margins_discriminate(
    left: Mapping[str, Any],
    right: Mapping[str, Any],
    *,
    rtol: float = 1e-9,
) -> bool:
    """True when two margin blocks differ on at least one uncapped feature."""
    keys = (
        ("rate_space", "log10_helium4_rate"),
        ("rate_space", "log10_reaction_rate"),
        ("loading_sensitivity", "loading_sensitivity_01"),
        ("enhancement_residual", "log10_residual_above_ceiling"),
        ("enhancement_residual", "log10_enhancement_raw"),
        ("oracle_separation", "log10_hypothesis_separation"),
    )
    for section, field in keys:
        a = (left.get(section) or {}).get(field)
        b = (right.get(section) or {}).get(field)
        if a is None and b is None:
            continue
        if a is None or b is None:
            return True
        if abs(float(a) - float(b)) > rtol * max(1.0, abs(float(a)), abs(float(b))):
            return True
    left_score = left.get("discrimination_score")
    right_score = right.get("discrimination_score")
    if left_score is None or right_score is None:
        return left_score != right_score
    return abs(float(left_score) - float(right_score)) > rtol
