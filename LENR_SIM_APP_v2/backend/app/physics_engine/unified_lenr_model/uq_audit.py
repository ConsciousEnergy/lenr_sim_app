"""Audit helpers for the reaction-rate uncertainty summary (Review 03 P1-07).

Draw accounting, the experimental-band likelihood normalized in log space,
prior-only and weighted quantiles, the input / log-rate correlation screen and
the four uncertainty components, each reported separately and never pooled.

Likelihood (log-normal in the rate, i.e. Gaussian in log10 rate):

    z_i = (log10 R_i − log10 sqrt(lo·hi)) / σ,   σ = max(log10(hi/lo)/2, 0.1) dex
    ln L_i = −z_i²/2,   w_i = exp(ln L_i − logsumexp(ln L)),   ESS = 1 / Σ w_i²

An exact-zero draw has ln L = −inf. The data are flagged incompatible with the
prior when no draw lies within ``INCOMPATIBLE_Z`` σ of the band centre; the
headline interval is then the prior-only one.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
from scipy.special import logsumexp

from .thermal_sigmav import VALUE_EXACT_ZERO, VALUE_FINITE, VALUE_UNDERFLOW

QUANTILES = (("p05", 0.05), ("p25", 0.25), ("p50", 0.50), ("p75", 0.75), ("p95", 0.95))
VALID_VALUE_STATUSES = (VALUE_FINITE, VALUE_UNDERFLOW, VALUE_EXACT_ZERO)

LIKELIHOOD_FORM = "gaussian_in_log10_rate"
SIGMA_FLOOR_LOG10 = 0.1
# Audit thresholds (model assumptions, not statistical standards).
INCOMPATIBLE_Z = 3.0
ESS_MIN = 10.0

RATE_UNITS = "reactions_per_m3_per_s"
LOG10_RATE_UNITS = "log10(reactions m^-3 s^-1)"

CORRELATION_METHOD = "abs_pearson_unit_input_vs_log10_rate_normalized"
CORRELATION_NOTE = (
    "Share of |Pearson r| between each input's unit-cube coordinate and log10 rate over the prior draws "
    "(exact zeros excluded). A screening score, not a Sobol index and not a variance fraction."
)


@dataclass(frozen=True)
class DrawStatus:
    """Classification of one evaluated draw."""

    valid: bool
    value_status: str
    excluded_reason: Optional[str]
    out_of_domain_reasons: Tuple[str, ...]
    domain_checked: bool
    log10_step_halving_delta: Optional[float]


def classify_draw(rate: float, rate_status: str, provenance: Mapping[str, Any]) -> DrawStatus:
    """Valid = computed rate with a finite, underflow or exact-zero value status."""
    value_status = provenance.get("rate_value_status") or VALUE_FINITE
    excluded: Optional[str] = None
    if rate_status != "computed":
        excluded = rate_status
    elif value_status not in VALID_VALUE_STATUSES:
        excluded = value_status
    elif not np.isfinite(rate):
        excluded = "non_finite_rate"
    domain_checked = "s_factor_extrapolated" in provenance
    reasons: List[str] = []
    if provenance.get("s_factor_extrapolated"):
        reasons.append(f"s_factor_{provenance.get('s_factor_range_status')}")
    quadrature = provenance.get("quadrature") or {}
    if quadrature.get("window_at_grid_edge"):
        reasons.append("quadrature_window_at_grid_edge")
    delta = quadrature.get("log10_step_halving_delta")
    return DrawStatus(
        valid=excluded is None,
        value_status=str(value_status),
        excluded_reason=excluded,
        out_of_domain_reasons=tuple(reasons),
        domain_checked=domain_checked,
        log10_step_halving_delta=None if delta is None else float(delta),
    )


def _tally(items: Sequence[str]) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for item in items:
        out[item] = out.get(item, 0) + 1
    return dict(sorted(out.items()))


def draw_counts(statuses: Sequence[DrawStatus]) -> Dict[str, Any]:
    """Attempted / valid / excluded / out-of-domain counts (out-of-domain is None when unchecked)."""
    valid = [s for s in statuses if s.valid]
    checked = any(s.domain_checked for s in statuses)
    reasons = [r for s in valid for r in s.out_of_domain_reasons]
    return {
        "attempted": len(statuses),
        "valid": len(valid),
        "excluded": len(statuses) - len(valid),
        "out_of_domain": sum(1 for s in valid if s.out_of_domain_reasons) if checked else None,
        "excluded_reasons": _tally([s.excluded_reason for s in statuses if s.excluded_reason]),
        "out_of_domain_reasons": _tally(reasons),
        "value_statuses": _tally([s.value_status for s in valid]),
        "domain_checks": ["s_factor_range_status", "quadrature_window_at_grid_edge"] if checked else [],
        "out_of_domain_policy": "kept in the interval and counted; the scenario's extrapolation_flags name the domain",
    }


def invalid_band_reason(band: Tuple[float, float]) -> Optional[str]:
    lo, hi = float(band[0]), float(band[1])
    if not (np.isfinite(lo) and np.isfinite(hi)):
        return "non_finite_band"
    if lo <= 0.0 or hi <= 0.0:
        return "non_positive_band"
    if hi < lo:
        return "band_high_below_low"
    return None


def band_likelihood(log10_rates: np.ndarray, band: Tuple[float, float]) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Normalized weights and the likelihood report for valid draws (NaN log10 = exact zero)."""
    lo, hi = float(band[0]), float(band[1])
    centre = 0.5 * (np.log10(lo) + np.log10(hi))
    sigma = max(np.log10(hi / lo) / 2.0, SIGMA_FLOOR_LOG10)
    report: Dict[str, Any] = {
        "status": "applied",
        "form": LIKELIHOOD_FORM,
        "band": [lo, hi],
        "centre_log10": float(centre),
        "sigma_log10": float(sigma),
        "sigma_floor_log10": SIGMA_FLOOR_LOG10,
        "units": LOG10_RATE_UNITS,
        "normalization": "log_sum_exp",
        "incompatible_z": INCOMPATIBLE_Z,
        "ess_min": ESS_MIN,
    }
    positive = np.isfinite(log10_rates)
    z = np.where(positive, (np.where(positive, log10_rates, 0.0) - centre) / sigma, np.inf)
    log_like = np.where(positive, -0.5 * z**2, -np.inf)
    if not positive.any():
        weights = np.zeros(log10_rates.size)
        report.update(effective_sample_size=0.0, min_abs_z=None, max_log_likelihood=None,
                      incompatible_data=True, incompatible_reason="no_draw_with_positive_rate")
        return weights, report
    weights = np.exp(log_like - logsumexp(log_like))
    ess = float(1.0 / np.sum(weights**2))
    min_abs_z = float(np.min(np.abs(z[positive])))
    incompatible = min_abs_z > INCOMPATIBLE_Z
    report.update(
        effective_sample_size=ess,
        effective_sample_fraction=ess / log10_rates.size,
        ess_below_min=ess < ESS_MIN,
        min_abs_z=min_abs_z,
        max_log_likelihood=float(np.max(log_like)),
        incompatible_data=bool(incompatible),
        incompatible_reason=f"no_draw_within_{INCOMPATIBLE_Z:g}_sigma_of_band" if incompatible else None,
    )
    return weights, report


def weighted_summary(values: np.ndarray, weights: np.ndarray) -> Dict[str, float]:
    """Weighted percentiles + mean (log-stable for many-decade spreads)."""
    order = np.argsort(values)
    v = values[order]
    w = weights[order]
    cw = np.cumsum(w)
    if cw[-1] <= 0:
        cw = np.arange(1, len(v) + 1, dtype=float)
    cw = cw / cw[-1]

    def q(p: float) -> float:
        return float(np.interp(p, cw, v))

    mean = float(np.average(values, weights=weights)) if weights.sum() > 0 else float(np.mean(values))
    return {
        "p05": q(0.05), "p25": q(0.25), "p50": q(0.50),
        "p75": q(0.75), "p95": q(0.95), "mean": mean,
    }


def weighted_log10_quantiles(log10_values: np.ndarray, weights: np.ndarray) -> Dict[str, Optional[float]]:
    """Inverse-CDF quantiles of log10 rate; exact zeros sort first and report None."""
    v = np.where(np.isnan(log10_values), -np.inf, log10_values)
    order = np.argsort(v, kind="stable")
    v, w = v[order], weights[order]
    cw = np.cumsum(w)
    cw = cw / cw[-1] if cw[-1] > 0 else np.arange(1, len(v) + 1, dtype=float) / len(v)
    out: Dict[str, Optional[float]] = {}
    for key, p in QUANTILES:
        value = v[min(int(np.searchsorted(cw, p)), len(v) - 1)]
        out[key] = float(value) if np.isfinite(value) else None
    return out


def log_rate_correlation(unit: np.ndarray, log10_rates: np.ndarray, names: Sequence[str]) -> Dict[str, Any]:
    """Normalized |Pearson r| of each unit input with log10 rate (not a Sobol index)."""
    keep = np.isfinite(log10_rates)
    y = log10_rates[keep]
    scores: Dict[str, float] = {}
    for i, name in enumerate(names):
        col = unit[keep, i]
        if y.size < 2 or np.std(col) < 1e-12 or np.std(y) < 1e-12:
            scores[name] = 0.0
        else:
            scores[name] = float(abs(np.corrcoef(col, y)[0, 1]))
    total = sum(scores.values()) or 1.0
    return {
        "method": CORRELATION_METHOD,
        "not_sobol_indices": True,
        "scores": {k: v / total for k, v in scores.items()},
        "n_draws_used": int(y.size),
        "n_exact_zero_excluded": int(log10_rates.size - y.size),
        "note": CORRELATION_NOTE,
    }


def uncertainty_components(
    *,
    varied: Sequence[str],
    held: Mapping[str, float],
    likelihood: Mapping[str, Any],
    convergence: Mapping[str, Any],
    quadrature_delta_max: Optional[float],
    model_id: str,
    extrapolation_flags: Sequence[str],
) -> Dict[str, Any]:
    """Measurement, parameter, discretization and model-structure uncertainty, kept apart."""
    return {
        "parameter": {
            "status": "propagated" if varied else "none_varied",
            "method": "scrambled Sobol quasi-Monte Carlo over the scenario priors",
            "varied": list(varied),
            "held": dict(held),
        },
        "measurement": {
            "status": likelihood.get("status", "not_supplied"),
            "detail": "The experimental band enters only through the likelihood weights; "
                      "it is not added to the predictive spread.",
        },
        "discretization": {
            "sampling": dict(convergence),
            "quadrature": {
                "status": "reported" if quadrature_delta_max is not None else "not_applicable",
                "max_log10_step_halving_delta": quadrature_delta_max,
                "detail": "Largest per-draw thermal <sigma v> step-halving difference (dex); not added to the interval.",
            },
        },
        "model_structure": {
            "status": "not_quantified",
            "model_id": model_id,
            "extrapolation_flags": list(extrapolation_flags),
            "detail": "One model ID per interval. Other model structures are separate scenarios and are never pooled.",
        },
    }


__all__ = [
    "QUANTILES",
    "LIKELIHOOD_FORM",
    "SIGMA_FLOOR_LOG10",
    "INCOMPATIBLE_Z",
    "ESS_MIN",
    "RATE_UNITS",
    "LOG10_RATE_UNITS",
    "CORRELATION_METHOD",
    "DrawStatus",
    "classify_draw",
    "draw_counts",
    "invalid_band_reason",
    "band_likelihood",
    "weighted_summary",
    "weighted_log10_quantiles",
    "log_rate_correlation",
    "uncertainty_components",
]
