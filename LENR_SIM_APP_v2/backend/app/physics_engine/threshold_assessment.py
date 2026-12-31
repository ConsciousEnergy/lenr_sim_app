"""Margin-of-error assessments for proposed laboratory tests.

Provisional discrepancy screens use k = 3 (D14). Affirmative discovery claims
keep the ≥5σ bar. Scenario ranges are not converted into standard deviations.
D21 remains pending: when only a scenario range exists, the numeric threshold
is withheld and a conditional sweep is shown.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional, Sequence

from app.physics_engine.calorimetry_significance import (
    DISCOVERY_GRADE_SIGMA,
    EXPLORATORY_NULL_FALSIFY_SNR,
)

DEFAULT_K = float(EXPLORATORY_NULL_FALSIFY_SNR)
DISCOVERY_BAR_SIGMA = float(DISCOVERY_GRADE_SIGMA)
REVIEW_STATUS = "recommended_provisional"


def _finite(value: Any) -> Optional[float]:
    if value is None:
        return None
    number = float(value)
    if not math.isfinite(number):
        return None
    return number


def residual_margin(
    *,
    u_obs: float,
    u_pred: float,
    covariance: float = 0.0,
    k: float = DEFAULT_K,
) -> Dict[str, Any]:
    """Combined residual uncertainty. Impossible covariance is invalid, not zero."""
    obs = _finite(u_obs)
    pred = _finite(u_pred)
    cov = _finite(covariance)
    factor = _finite(k)
    if obs is None or pred is None or cov is None or factor is None:
        return {"state": "invalid", "variance": None, "u_r": None, "margin": None}
    if obs < 0.0 or pred < 0.0 or factor <= 0.0:
        return {"state": "invalid", "variance": None, "u_r": None, "margin": None}
    max_abs_cov = obs * pred
    if abs(cov) > max_abs_cov + 1e-15:
        return {
            "state": "invalid",
            "variance": None,
            "u_r": None,
            "margin": None,
            "reason": "inadmissible_covariance",
        }
    variance = obs * obs + pred * pred - 2.0 * cov
    if variance < 0.0:
        return {
            "state": "invalid",
            "variance": variance,
            "u_r": None,
            "margin": None,
            "reason": "negative_residual_variance",
        }
    u_r = math.sqrt(variance)
    return {
        "state": "ok",
        "variance": variance,
        "u_r": u_r,
        "margin": factor * u_r,
        "k": factor,
        "review_status": REVIEW_STATUS,
        "discovery_bar_sigma": DISCOVERY_BAR_SIGMA,
    }


def discrepancy_flag(*, residual: float, margin: float) -> Dict[str, Any]:
    """Compare the unrounded residual with ±margin. A pass is not equivalence."""
    r = _finite(residual)
    m = _finite(margin)
    if r is None or m is None or m < 0.0:
        return {"state": "invalid", "flagged": None}
    flagged = abs(r) > m
    return {
        "state": "discrepancy_flagged" if flagged else "no_discrepancy_detected",
        "flagged": flagged,
        "residual": r,
        "margin": m,
        "equivalence_established": False,
    }


def positive_deviation(*, z: float, threshold: float = DEFAULT_K) -> bool:
    """Separate positive-deviation flag. Frozen holdout keeps its own ≥3 rule."""
    value = _finite(z)
    cut = _finite(threshold)
    if value is None or cut is None:
        return False
    return value >= cut


def poisson_upper_limit(
    *,
    observed_counts: int,
    background: float,
    confidence: float,
    efficiency: Optional[float],
    live_s: float,
) -> Dict[str, Any]:
    """Classical Poisson inversion. Zero or missing efficiency gives no source limit."""
    n = int(observed_counts)
    bkg = _finite(background)
    conf = _finite(confidence)
    live = _finite(live_s)
    if n < 0 or bkg is None or conf is None or live is None or live <= 0.0:
        return {
            "upper_detected_mean": None,
            "upper_emission_rate_per_s": None,
            "state": "invalid",
        }
    if efficiency is None or float(efficiency) <= 0.0:
        return {
            "upper_detected_mean": None,
            "upper_emission_rate_per_s": None,
            "state": "no_finite_source_limit",
            "reason": "missing_or_zero_efficiency",
        }
    if n == 0 and bkg == 0.0:
        upper = -math.log(1.0 - conf)
    else:
        # Wilson-Hilferty / chi-square quantile via scipy when counts are nonzero.
        from scipy.stats import chi2

        upper = 0.5 * float(chi2.ppf(conf, 2 * (n + 1))) - bkg
        upper = max(upper, 0.0)
    rate = upper / (float(efficiency) * live)
    return {
        "upper_detected_mean": upper,
        "upper_emission_rate_per_s": rate,
        "state": "ok",
        "efficiency": float(efficiency),
        "live_s": live,
    }


def bound_contradiction(
    *,
    model_lower_bound: Optional[float],
    model_upper_bound: Optional[float],
    observed: float,
) -> Dict[str, Any]:
    """An upper-bound-only model permits zero. Nondetection is not a contradiction."""
    obs = _finite(observed)
    lower = _finite(model_lower_bound) if model_lower_bound is not None else None
    upper = _finite(model_upper_bound) if model_upper_bound is not None else None
    if obs is None:
        return {"contradiction": False, "reason": "observed value missing"}
    if lower is None and upper is not None:
        if obs > upper:
            return {
                "contradiction": True,
                "reason": "Observed count exceeds the model upper bound",
            }
        return {"contradiction": False, "reason": "Model allows zero signal"}
    if lower is not None and obs < lower:
        return {
            "contradiction": True,
            "reason": "Observed value is below the model lower bound",
        }
    if upper is not None and obs > upper:
        return {
            "contradiction": True,
            "reason": "Observed value exceeds the model upper bound",
        }
    return {"contradiction": False, "reason": "Observation is compatible with the stated bounds"}


def scenario_range_assessment(
    *,
    prediction_range: Sequence[float],
    model_standard_uncertainty: Optional[float] = None,
    calibrated_distribution: bool = False,
) -> Dict[str, Any]:
    """D21 pending: scenario-only ranges withhold the numeric threshold."""
    values = [float(v) for v in prediction_range]
    if model_standard_uncertainty is not None and calibrated_distribution:
        return {
            "inferred_SD": float(model_standard_uncertainty),
            "automatic_numeric_threshold": None,
            "state": "withheld",
            "allow_scenario_sweep": True,
            "reason": "calibrated_sd_still_needs_measurement_budget",
        }
    return {
        "inferred_SD": None,
        "inferred_SD_W": None,
        "automatic_numeric_threshold": None,
        "state": "withheld",
        "allow_scenario_sweep": True,
        "scenario_sweep": values,
        "withheld_reason": "only_scenario_range",
        "review_status": REVIEW_STATUS,
    }


def tritium_atoms_per_bq() -> float:
    """Atoms corresponding to 1 Bq of tritium. Half-life 12.32 y is a cited nuclear datum."""
    half_life_s = 12.32 * 365.25 * 24.0 * 3600.0
    decay = math.log(2.0) / half_life_s
    return 1.0 / decay


def empty_review_block() -> Dict[str, Any]:
    return {
        "status": REVIEW_STATUS,
        "original_value": None,
        "revised_value": None,
        "reason": None,
        "signer": None,
        "timestamp": None,
        "frozen_protocol_revision": None,
        "note": (
            "Researchers confirm or adjust the threshold before viewing outcomes. "
            "This closeout does not wait for that sign-off."
        ),
    }


def assess_row(row: Mapping[str, Any]) -> Dict[str, Any]:
    """Build the §8.5 assessment for one coverage row from its stated inputs."""
    inputs = dict(row.get("assessment_inputs") or {})
    kind = str(inputs.get("kind") or "withheld")
    assessment: Dict[str, Any] = {
        "prediction": {
            "model_id": row.get("model_id"),
            "observable": row.get("observable"),
            "unit": row.get("unit"),
            "expected_outcome": row.get("expected_outcome"),
            "source": row.get("expected_source"),
            "git_sha": inputs.get("git_sha"),
            "inputs": inputs.get("prediction_inputs"),
        },
        "model_uncertainty": inputs.get("model_uncertainty")
        or {
            "standard_uncertainty": None,
            "scope": None,
            "scenario_range": inputs.get("scenario_range"),
            "note": "No justified standard uncertainty is stored for this row.",
        },
        "measurement_uncertainty": inputs.get("measurement_uncertainty")
        or {
            "instrument_precision": None,
            "calibration": None,
            "background": None,
            "between_run": None,
            "label": "missing",
        },
        "budget": inputs.get("budget")
        or {
            "coverage_factor": DEFAULT_K,
            "note": "Budget incomplete; numeric threshold withheld.",
        },
        "combination": None,
        "margin": None,
        "assumptions": list(inputs.get("assumptions") or row.get("assumptions") or []),
        "decision_rule": inputs.get("decision_rule")
        or {
            "kind": inputs.get("decision_kind") or "unspecified",
            "boundary_operator": inputs.get("boundary_operator"),
        },
        "recommendation": {},
        "review": empty_review_block(),
        "k": DEFAULT_K,
        "discovery_bar_sigma": DISCOVERY_BAR_SIGMA,
        "review_status": REVIEW_STATUS,
    }

    if kind == "scenario_range":
        sweep = scenario_range_assessment(
            prediction_range=inputs.get("scenario_range") or [],
            model_standard_uncertainty=inputs.get("model_standard_uncertainty"),
            calibrated_distribution=bool(inputs.get("calibrated_distribution")),
        )
        assessment["recommendation"] = {
            "threshold_value": None,
            "unit": row.get("unit"),
            "withheld_reason": sweep["withheld_reason"],
            "scenario_sweep": sweep.get("scenario_sweep"),
            "detector_sensitivity": inputs.get("detector_sensitivity"),
            "decision_rule": assessment["decision_rule"],
        }
        assessment["state"] = "withheld"
        return assessment

    if kind == "adopted_band":
        lo = float(inputs["band_lo"])
        hi = float(inputs["band_hi"])
        assessment["recommendation"] = {
            "threshold_value": {"lo": lo, "hi": hi},
            "unit": inputs.get("band_unit") or row.get("unit"),
            "withheld_reason": None,
            "detector_sensitivity": inputs.get("detector_sensitivity"),
            "decision_rule": {
                "kind": "equivalence_band",
                "boundary_operator": "outside_closed_band",
                "retention_caveat": inputs.get("retention_caveat"),
            },
            "label": "Recommended, provisional",
        }
        assessment["margin"] = {"kind": "adopted_band", "lo": lo, "hi": hi, "k": None}
        assessment["state"] = "recommended_provisional"
        return assessment

    if kind == "derived_rate":
        rate = float(inputs["events_per_s_per_w"]) * float(inputs["branch"])
        assessment["prediction"]["derived_rate_per_s_per_w"] = rate
        assessment["recommendation"] = {
            "threshold_value": None,
            "derived_model_rate_per_s_per_w": rate,
            "unit": row.get("unit"),
            "withheld_reason": inputs.get("withheld_reason")
            or "detector_efficiency_background_or_exposure_missing",
            "detector_sensitivity": inputs.get("detector_sensitivity"),
            "decision_rule": assessment["decision_rule"],
        }
        assessment["state"] = "withheld"
        return assessment

    withheld = str(
        inputs.get("withheld_reason")
        or row.get("withheld_reason")
        or "assumptions_do_not_support_a_numeric_threshold"
    )
    assessment["recommendation"] = {
        "threshold_value": None,
        "unit": row.get("unit"),
        "withheld_reason": withheld,
        "scenario_sweep": inputs.get("scenario_range"),
        "detector_sensitivity": inputs.get("detector_sensitivity"),
        "decision_rule": assessment["decision_rule"],
    }
    assessment["state"] = "withheld"
    return assessment
