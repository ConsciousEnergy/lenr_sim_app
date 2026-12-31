"""Decision oracle (Oracle B) — when/how mechanism-path comparison.

Scores chemical/null vs two_body vs trapped_state vs phonon_cascade vs three_body
under explicit priors. Occurrence-anchored priors apply when Miles-class lab
data are present. Never emits LENR_PROVED or P(LENR)=x% as a fact of nature.

SNR / significance honesty:
- ``null_excess_falsified`` uses exploratory SNR ≥ 3 (not discovery-grade).
- Paper discovery bar is S_heat = Q/σ_Q ≥ 5 — see
  ``calorimetry_significance.DISCOVERY_GRADE_SIGMA`` /
  ``discovery_grade_eligible`` (analytics flag only; never closes EQ-OPEN-*).

Evidence-independence honesty (v0.4.4 finalization, E04–E06):
- ``occurrence_anchored`` needs heat and ⁴He observations whose
  ``observation_lineage`` shows two distinct, non-derived, non-simulated
  sources. Heat and ⁴He without lineage stay a scenario input.
- ``oracle_b`` is always the exploratory scenario score under the default or
  user priors. ``ANCHORED_PRIORS`` appear only in the separate
  ``empirical_update`` block, and only when lineage, shared calibration, and a
  prior frozen before viewing the data are all recorded.
- Only an observation (heat, ⁴He, gamma UL, p₄) counts as lab data; an
  uncertainty alone does not. The heat SNR keeps its sign.
- A zero-sum prior is rejected and a zero prior keeps zero posterior weight.
- ``rate_mode`` / ``hagelstein_enabled`` / ``kgrp_locked`` bonuses are
  disclosed as scenario weights; ``next_measurement`` is a fixed list.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional, Tuple

from scipy import constants as const

from app.physics_engine.paper_benchmark_budget import (
    PAPER_BENCHMARK_LABEL,
    paper_benchmark_payload,
)

Q_DD_HE4_MEV = 23.8
MILES_MEV_MIN = 20.0
MILES_MEV_MAX = 28.0
# Fixed §5A.3 paper benchmark. Never replaced by the active-run expected count.
TWO_BODY_LOG10_N_EVENTS = -40.0
E_CHARGE = const.e

HYPOTHESES: Tuple[str, ...] = (
    "chemical_null",
    "two_body",
    "trapped_state",
    "phonon_cascade",
    "three_body",
)

DEFAULT_PRIORS: Dict[str, float] = {
    "chemical_null": 0.35,
    "two_body": 0.50,
    "trapped_state": 0.10,
    "phonon_cascade": 0.00,
    "three_body": 0.05,
}

ANCHORED_PRIORS: Dict[str, float] = {
    "chemical_null": 0.05,
    "two_body": 0.15,
    "trapped_state": 0.45,
    "phonon_cascade": 0.25,
    "three_body": 0.10,
}

FORBIDDEN_STATUS = ("LENR_PROVED", "LENR_DISPROVED_AS_THEOREM")

MECHANISM_STATUS_MAP = {
    "trapped_state": "MECHANISM_PATH_TSC",
    "phonon_cascade": "MECHANISM_PATH_PHONON",
    "three_body": "MECHANISM_PATH_THREE_BODY",
}

# Keys that carry a measurement. ``sigma_Q_W`` and ``gamma_efficiency`` describe
# an instrument and are not observations by themselves.
OBSERVATION_KEYS: Tuple[str, ...] = (
    "excess_power_W",
    "he4_atoms_per_s",
    "gamma_cps_ul",
    "p_4_occupation",
)
# Lineage ``import_source`` values that mark model output rather than a measurement.
SIMULATED_IMPORT_SOURCES = frozenset({"simulated", "model", "model_output", "derived"})
LINEAGE_KEY = "observation_lineage"

# Log-evidence bonuses that depend on run toggles, not on data (scenario weights).
SCENARIO_WEIGHT_BONUSES: Dict[str, float] = {
    "rate_mode_matches_hypothesis": 0.5,
    "hagelstein_enabled_phonon_cascade": 0.8,
    "kgrp_locked_phonon_cascade": 0.5,
}


def log_bayes_factor(log_evidence_i: float, log_evidence_j: float) -> float:
    """EQ-UQ-BF-01 log-evidence difference (Lean ``logBayesFactor`` mirror)."""
    return float(log_evidence_i) - float(log_evidence_j)


def approx_bayes_factor(log_evidence_i: float, log_evidence_j: float) -> float:
    """EQ-UQ-BF-01 approximate Bayes factor ``exp(Δlog_evidence)``.

    Algebraic bookkeeping only — not an empirical posterior and not a LENR proof.
    """
    return float(math.exp(log_bayes_factor(log_evidence_i, log_evidence_j)))


def _lineage_entry(observations: Mapping[str, Any], key: str) -> Optional[Mapping[str, Any]]:
    lineage = observations.get(LINEAGE_KEY)
    if not isinstance(lineage, Mapping):
        return None
    entry = lineage.get(key)
    return entry if isinstance(entry, Mapping) else None


def _is_measured_source(entry: Optional[Mapping[str, Any]]) -> bool:
    if entry is None or not entry.get("source_id"):
        return False
    source = str(entry.get("import_source") or "").strip().lower()
    return bool(source) and source not in SIMULATED_IMPORT_SOURCES


def heat_helium_lineage(observations: Mapping[str, Any]) -> Dict[str, Any]:
    """Classify the heat and ⁴He pair: independent measurements or one origin.

    Independent requires both values, a lineage record for each, measured
    (non-simulated) sources with distinct ``source_id``, and neither value
    derived from the other or from a shared parent.
    """
    power = observations.get("excess_power_W")
    he4 = observations.get("he4_atoms_per_s")
    heat_entry = _lineage_entry(observations, "excess_power_W")
    he4_entry = _lineage_entry(observations, "he4_atoms_per_s")
    reasons: List[str] = []
    if power is None or he4 is None:
        reasons.append("heat_or_helium_missing")
    if heat_entry is None or he4_entry is None:
        reasons.append("lineage_missing")
    else:
        if not (_is_measured_source(heat_entry) and _is_measured_source(he4_entry)):
            reasons.append("simulated_or_unsourced_value")
        if heat_entry.get("source_id") == he4_entry.get("source_id"):
            reasons.append("single_source")
        derived = {heat_entry.get("derived_from"), he4_entry.get("derived_from")} - {None}
        if derived & {"excess_power_W", "he4_atoms_per_s"} or (
            heat_entry.get("derived_from") is not None
            and heat_entry.get("derived_from") == he4_entry.get("derived_from")
        ):
            reasons.append("derived_from_same_origin")
    independent = not reasons
    shared_calibration = bool(
        independent
        and heat_entry is not None
        and he4_entry is not None
        and heat_entry.get("calibration_id")
        and heat_entry.get("calibration_id") == he4_entry.get("calibration_id")
    )
    return {
        "independent": independent,
        "reasons": reasons,
        "shared_calibration": shared_calibration,
        "prior_frozen_before_data": observations.get("prior_frozen_before_data") is True,
    }


def occurrence_anchored(observations: Mapping[str, Any]) -> bool:
    """True when independent Miles-band heat–He measurements anchor occurrence.

    EMP occurrence anchor only, never a mechanism claim. Heat and ⁴He that
    share one origin (for example model ⁴He derived from model heat) or carry
    no lineage do not anchor.
    """
    power = observations.get("excess_power_W")
    he4 = observations.get("he4_atoms_per_s")
    if power is None or he4 is None:
        return False
    if not heat_helium_lineage(observations)["independent"]:
        return False
    q = miles_q_mev(float(power), float(he4))
    return q is not None and MILES_MEV_MIN <= q <= MILES_MEV_MAX


def observation_present(observations: Mapping[str, Any]) -> bool:
    """True when at least one measured observable is supplied (uncertainty alone is not)."""
    return any(observations.get(key) is not None for key in OBSERVATION_KEYS)


def _normalize_priors(
    priors: Optional[Mapping[str, float]],
    *,
    anchored: bool,
) -> Dict[str, float]:
    """Normalize priors over ``HYPOTHESES``; zero weights stay zero.

    Raises ``ValueError`` when the resulting prior sums to zero.
    """
    base = dict(ANCHORED_PRIORS if anchored else DEFAULT_PRIORS)
    if priors:
        for key, value in priors.items():
            if key in base and value is not None:
                base[key] = max(float(value), 0.0)
    total = sum(base.values())
    if not total > 0.0:
        raise ValueError("prior weights sum to zero; at least one hypothesis needs weight")
    return {k: v / total for k, v in base.items()}

def miles_q_mev(excess_power_w: float, he4_atoms_per_s: float) -> Optional[float]:
    """Q (MeV/He) from simultaneous heat and helium rates. None if undefined."""
    if excess_power_w <= 0.0 or he4_atoms_per_s <= 0.0:
        return None
    joule_per_atom = excess_power_w / he4_atoms_per_s
    return joule_per_atom / (E_CHARGE * 1e6)


def _log_evidence(
    *,
    hypothesis: str,
    rate_mode: str,
    q_mev: Optional[float],
    sigma_q_w: Optional[float],
    gamma_cps_ul: Optional[float],
    two_body_log10_n: float,
    unphysical: bool,
    hagelstein_enabled: bool,
    kgrp_locked: bool,
    branching_inconsistent: bool,
) -> float:
    """Approximate log-evidence (toy scoring model, not MCMC)."""
    score = 0.0
    if hypothesis == "two_body":
        score += two_body_log10_n * 2.302585
        if q_mev is not None and MILES_MEV_MIN <= q_mev <= MILES_MEV_MAX:
            score += 1.0
    elif hypothesis == "chemical_null":
        if q_mev is None:
            score += 0.5
        elif q_mev < MILES_MEV_MIN or q_mev > MILES_MEV_MAX:
            score += 1.5
        else:
            score -= 2.0
        if gamma_cps_ul is not None and gamma_cps_ul <= 0.0:
            score += 0.2
    elif hypothesis == "trapped_state":
        score -= 2.0
        if rate_mode == "trapped_state":
            score += SCENARIO_WEIGHT_BONUSES["rate_mode_matches_hypothesis"]
        if q_mev is not None and MILES_MEV_MIN <= q_mev <= MILES_MEV_MAX:
            score += 1.5
        if unphysical:
            score -= 8.0
    elif hypothesis == "phonon_cascade":
        score -= 1.5
        if hagelstein_enabled:
            score += SCENARIO_WEIGHT_BONUSES["hagelstein_enabled_phonon_cascade"]
        if kgrp_locked:
            score += SCENARIO_WEIGHT_BONUSES["kgrp_locked_phonon_cascade"]
        if q_mev is not None and MILES_MEV_MIN <= q_mev <= MILES_MEV_MAX:
            score += 1.0
        if branching_inconsistent:
            score -= 3.0
    else:  # three_body
        score -= 2.5
        if rate_mode == "three_body":
            score += SCENARIO_WEIGHT_BONUSES["rate_mode_matches_hypothesis"]
        if q_mev is not None and MILES_MEV_MIN <= q_mev <= MILES_MEV_MAX:
            score += 0.8
        if unphysical:
            score -= 8.0
    if sigma_q_w is not None and sigma_q_w <= 0:
        score -= 1.0
    return score


def _softmax(log_scores: Mapping[str, float], priors: Mapping[str, float]) -> Dict[str, float]:
    """Posterior weights; a hypothesis with zero prior keeps zero weight."""
    active = [h for h in HYPOTHESES if priors[h] > 0.0]
    if not active:
        raise ValueError("prior weights sum to zero; at least one hypothesis needs weight")
    weighted = {h: log_scores[h] + math.log(priors[h]) for h in active}
    m = max(weighted.values())
    exps = {h: math.exp(weighted[h] - m) for h in active}
    z = sum(exps.values())
    return {h: (exps[h] / z if h in exps else 0.0) for h in HYPOTHESES}


def _empirical_update(
    *,
    lineage: Mapping[str, Any],
    log_ev: Mapping[str, float],
    anchored: bool,
) -> Dict[str, Any]:
    """Separate empirical block; evaluated only with full independent lineage."""
    requirements = {
        "independent_heat_helium_lineage": bool(lineage.get("independent")),
        "shared_calibration_recorded": bool(lineage.get("shared_calibration")),
        "prior_frozen_before_data": bool(lineage.get("prior_frozen_before_data")),
    }
    eligible = all(requirements.values())
    block: Dict[str, Any] = {
        "evaluated": eligible,
        "requirements": requirements,
        "occurrence_anchored": bool(anchored),
        "kind": "empirical_update" if eligible else "not_evaluated",
        "note": (
            "Empirical update needs heat and 4He from independent measured "
            "sources, a shared calibration record, and a prior frozen before "
            "the data were viewed. Scenario scores never feed this block."
        ),
    }
    if eligible:
        frozen = _normalize_priors(None, anchored=anchored)
        block["priors_frozen"] = frozen
        block["priors_source"] = "occurrence_anchored" if anchored else "default_skeptical"
        block["posterior"] = _softmax(log_ev, frozen)
    return block


def _best_mechanism_path(posterior: Mapping[str, float]) -> str:
    spec_paths = ("trapped_state", "phonon_cascade", "three_body")
    return max(spec_paths, key=lambda h: posterior.get(h, 0.0))


def evaluate_determination(
    *,
    rate_mode: str = "two_body",
    route_mode: str = "legacy_unified_model",
    two_body_log10_n_events: float = TWO_BODY_LOG10_N_EVENTS,
    unphysical: bool = False,
    observations: Optional[Mapping[str, Any]] = None,
    priors: Optional[Mapping[str, float]] = None,
    uq_interval_kind: Optional[str] = None,
    hagelstein_enabled: bool = False,
    kgrp_locked: bool = False,
    branching_inconsistent: bool = False,
    threshold_crossed: Optional[bool] = None,
    active_mode_log10_n: Optional[float] = None,
) -> Dict[str, Any]:
    """RORO: when/how determination under named conditions. Never sets lenr_occurs."""
    obs = dict(observations or {})
    lineage = heat_helium_lineage(obs)
    anchored = occurrence_anchored(obs)
    # Scenario score: default or user priors only. Occurrence never swaps the
    # priors here; the anchored prior set lives in ``empirical_update``.
    pi = _normalize_priors(priors, anchored=False)
    mode = (rate_mode or "two_body").strip().lower()
    if mode not in {"two_body", "trapped_state", "three_body"}:
        mode = "two_body"

    if route_mode == "local_fallback":
        return {
            "status": "INCONCLUSIVE",
            "oracle_a": {
                "two_body_budget_closes": False,
                "lean_theorems": [],
                "note": "local_fallback: Oracle A not evaluated on schematic client values.",
            },
            "oracle_b": {
                "hypotheses": [],
                "priors": pi,
                "priors_source": "default_skeptical",
                "note": "UNAVAILABLE on local_fallback",
            },
            "oracle_emp": {"miles_band_gate": None, "evaluated": False},
            "empirical_update": {
                "evaluated": False,
                "kind": "not_evaluated",
                "note": "local_fallback: no empirical update.",
            },
            "next_measurement": [],
            "next_measurement_kind": "fixed_list",
            "forbidden": list(FORBIDDEN_STATUS),
            "disclaimer": (
                "When/how under named conditions. Not LENR_PROVED. "
                "local_fallback must not look closed."
            ),
        }

    power = obs.get("excess_power_W")
    he4 = obs.get("he4_atoms_per_s")
    q_mev = None
    if power is not None and he4 is not None:
        q_mev = miles_q_mev(float(power), float(he4))

    sigma_q = obs.get("sigma_Q_W")
    gamma_ul = obs.get("gamma_cps_ul")
    log_ev = {
        h: _log_evidence(
            hypothesis=h,
            rate_mode=mode,
            q_mev=q_mev,
            sigma_q_w=float(sigma_q) if sigma_q is not None else None,
            gamma_cps_ul=float(gamma_ul) if gamma_ul is not None else None,
            two_body_log10_n=float(two_body_log10_n_events),
            unphysical=bool(unphysical),
            hagelstein_enabled=hagelstein_enabled,
            kgrp_locked=kgrp_locked,
            branching_inconsistent=branching_inconsistent,
        )
        for h in HYPOTHESES
    }
    posterior = _softmax(log_ev, pi)

    def bayes_factor(num: str, den: str) -> float:
        return approx_bayes_factor(log_ev[num], log_ev[den])

    miles_in_band = q_mev is not None and MILES_MEV_MIN <= q_mev <= MILES_MEV_MAX
    # Only a measured observable counts as lab data; sigma_Q_W alone is an
    # instrument description, not an observation.
    has_lab = observation_present(obs)
    p4 = obs.get("p_4_occupation")
    sigma_q_f = float(sigma_q) if sigma_q is not None else None
    power_w = float(power) if power is not None else None
    snr = None
    if sigma_q_f is not None and sigma_q_f > 0 and power_w is not None:
        # Signed: a negative residual is not excess heat.
        snr = power_w / sigma_q_f
    # Exploratory SNR≥3 (Oracle B). Distinct from discovery-grade S_heat≥5
    # in calorimetry_significance — do not treat this as ≥5σ proof.
    null_excess_falsified = (
        miles_in_band
        and snr is not None
        and snr >= 3.0
        and mode != "two_body"
    )

    best_path = _best_mechanism_path(posterior)

    if unphysical:
        status = "UNPHYSICAL_POWER_DENSITY"
    elif branching_inconsistent:
        status = "BRANCHING_INCONSISTENT_WITH_UL"
    elif mode == "two_body" and two_body_log10_n_events < 0 and not anchored:
        status = "RATE_BUDGET_DOES_NOT_CLOSE"
    elif mode == "two_body" and two_body_log10_n_events < 0 and anchored:
        status = "OCCURRENCE_ANCHORED_EMP"
    elif threshold_crossed is True:
        status = "THRESHOLD_CROSSED_UNDER_HYPOTHESIS"
    elif threshold_crossed is False and has_lab:
        status = "THRESHOLD_NOT_CROSSED"
    elif not has_lab and sigma_q is not None:
        # An uncertainty without an observation: detectable only if excess
        # heat is later measured. Never a threshold verdict.
        status = "WOULD_BE_DETECTABLE_IF"
    elif mode in {"trapped_state", "three_body"} and not has_lab:
        status = "PRIOR_SENSITIVE_SPEC"
    elif mode == "trapped_state" and has_lab and p4 is None:
        status = "MEV_GAP_CHANNEL_UNCONSTRAINED"
    elif null_excess_falsified:
        status = "FALSIFIED_UNDER_H0"
    elif miles_in_band and anchored:
        status = MECHANISM_STATUS_MAP.get(best_path, "OCCURRENCE_ANCHORED_EMP")
    elif miles_in_band:
        status = "EMP_CONSISTENT_NUCLEAR_ASH"
    elif has_lab:
        status = "SPEC_SCENARIO_ODDS"
    else:
        status = "INCONCLUSIVE"

    if status in FORBIDDEN_STATUS:
        status = "INCONCLUSIVE"

    ig: List[Dict[str, Any]] = [
        {
            "observable": "he4",
            "rank": 1,
            "rationale": "Separates nuclear ash from chemical_null (Miles EMP band).",
        },
        {
            "observable": "gamma_ul",
            "rank": 2,
            "rationale": "Efficiency-corrected 23.8 MeV γ UL addresses EQ-OPEN-RAD-01.",
        },
        {
            "observable": "sigma_Q",
            "rank": 3,
            "rationale": "Calorimetry resolution for WOULD_BE_DETECTABLE_IF / SNR.",
        },
        {
            "observable": "p_4_occupation",
            "rank": 4,
            "rationale": "Constrains EQ-TSC-OCC-OPEN; never auto-flips two_body default.",
        },
    ]
    for item in ig:
        item["kind"] = "fixed_list"

    scenario_weights = {
        "kind": "scenario_weight",
        "is_evidence": False,
        "bonuses_log": dict(SCENARIO_WEIGHT_BONUSES),
        "active": {
            "rate_mode": mode,
            "hagelstein_enabled": bool(hagelstein_enabled),
            "kgrp_locked": bool(kgrp_locked),
        },
        "note": (
            "Bonuses for the selected rate_mode and the hagelstein_enabled / "
            "kgrp_locked toggles are scenario weights chosen by the run "
            "configuration. They are not observations and earn no evidence."
        ),
    }
    empirical_update = _empirical_update(lineage=lineage, log_ev=log_ev, anchored=anchored)

    ln10 = math.log(10.0)
    hypotheses_out = [
        {
            "id": h,
            "log_evidence": log_ev[h],
            "posterior": posterior[h],
            "log10_bayes_vs_null": (log_ev[h] - log_ev["chemical_null"]) / ln10,
            "log10_bayes_vs_two_body": (log_ev[h] - log_ev["two_body"]) / ln10,
            "claim_tier": (
                "established_reference" if h == "two_body"
                else ("null" if h == "chemical_null" else "speculative_exploratory")
            ),
        }
        for h in HYPOTHESES
    ]

    return {
        "status": status,
        "oracle_a": {
            "two_body_budget_closes": False,
            "log10_n_events_two_body": two_body_log10_n_events,
            "paper_benchmark_label": PAPER_BENCHMARK_LABEL,
            "paper_benchmark": paper_benchmark_payload(),
            "active_mode_log10_n": active_mode_log10_n,
            "threshold_crossed": threshold_crossed,
            "lean_theorems": [
                "EQ-RATE-2B-NC-01",
                "EQ-PHONON-N-01",
                "EQ-RATE-COND-01",
                "EQ-WHEN-THRESH-01",
            ],
            "note": "Lean certifies identities and conditionals under stated defs.",
        },
        "oracle_b": {
            "hypotheses": hypotheses_out,
            "priors": pi,
            "priors_source": "user" if priors else "default_skeptical",
            "score_kind": "exploratory_scenario",
            "scenario_weights": scenario_weights,
            "best_mechanism_path": best_path,
            "bayes_factor_trapped_vs_two_body": bayes_factor("trapped_state", "two_body"),
            "bayes_factor_phonon_vs_two_body": bayes_factor("phonon_cascade", "two_body"),
            "bayes_factor_three_body_vs_two_body": bayes_factor("three_body", "two_body"),
            "bayes_factor_two_body_vs_null": bayes_factor("two_body", "chemical_null"),
            "interval_kind": uq_interval_kind or "none",
            "method": "approximate_log_evidence_softmax",
            "engine_fusion_probability_is_not_the_prior": True,
            "occurrence_anchored": anchored,
            "heat_snr_signed": snr,
        },
        "oracle_emp": {
            # Evaluated only for heat and 4He with independent measured lineage.
            "evaluated": bool(lineage["independent"]) and q_mev is not None,
            "q_mev_per_he4": q_mev,
            "q_mev_kind": (
                None if q_mev is None
                else ("independent_measurements" if lineage["independent"] else "single_origin_scenario")
            ),
            "lineage": lineage,
            "miles_band_gate": miles_in_band if q_mev is not None else None,
            "miles_band_mev": [MILES_MEV_MIN, MILES_MEV_MAX],
            "note": (
                "Miles conversion is THM; heat-He correlation is EMP occurrence "
                "anchor only when heat and 4He are independent measurements."
            ),
        },
        "empirical_update": empirical_update,
        "next_measurement": ig,
        "next_measurement_kind": "fixed_list",
        "forbidden": list(FORBIDDEN_STATUS),
        "disclaimer": (
            "When/how under named conditions and optional user data. "
            "Occurrence EMP ≠ mechanism proof. Not LENR_PROVED. "
            "Bayes odds do not flip EQ-OPEN-* rows."
        ),
    }
