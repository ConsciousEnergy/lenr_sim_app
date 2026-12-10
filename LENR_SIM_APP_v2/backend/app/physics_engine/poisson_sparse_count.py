"""Exact Poisson sparse-count significance (Review 02 R2-04 / F11).

The large-count score (n − b) / √b overstates significance for sparse counts.
For known background b=1 and n=6 the Gaussian score is 5, but the exact
one-sided Poisson tail is ≈5.94e-4 (~3.24σ). Zero observed counts with b=0
still admit a one-sided 95% upper limit ≈2.9957 on expected signal — not zero.

Structural zero ≠ censored ≠ measured zero ≠ not_measured.
Does not close EQ-OPEN-* or set lenr_proved.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Optional

import numpy as np
from scipy.stats import norm, poisson

# Review 02 §9 anchors (MATH-R2-05 / MATH-R2-06).
REVIEW02_N_OBS = 6
REVIEW02_B_KNOWN = 1.0
REVIEW02_POISSON_PVALUE = 5.94184817581693e-4
REVIEW02_GAUSS_EQUIV_SIGMA = 3.241656983088677
REVIEW02_P_ANY_AT_ONE = 1.0 - math.exp(-1.0)
REVIEW02_ZERO_COUNT_UL95 = -math.log(0.05)


class CountObservationKind(str, Enum):
    """Typed count observation states (stats layer)."""

    STRUCTURAL_ZERO = "structural_zero"
    CENSORED = "censored"
    MEASURED_ZERO = "measured_zero"
    MEASURED_POSITIVE = "measured_positive"
    NOT_MEASURED = "not_measured"
    MISSING = "missing"


@dataclass(frozen=True)
class PoissonSignificanceResult:
    """Exact Poisson sparse-count significance vs optional large-count score."""

    n_observed: int
    background: float
    p_value_onesided: Optional[float]
    gaussian_equivalent_sigma: Optional[float]
    large_count_gaussian_score: Optional[float]
    method: str
    reason: Optional[str] = None

    def as_dict(self) -> Dict[str, object]:
        return {
            "n_observed": self.n_observed,
            "background": self.background,
            "p_value_onesided": self.p_value_onesided,
            "gaussian_equivalent_sigma": self.gaussian_equivalent_sigma,
            "large_count_gaussian_score": self.large_count_gaussian_score,
            "method": self.method,
            "reason": self.reason,
        }


def classify_count_observation(
    *,
    n_observed: Optional[int] = None,
    structural_zero: bool = False,
    detection_threshold: Optional[float] = None,
    measured: bool = True,
) -> CountObservationKind:
    """Distinguish structural zero, censor, measured zero, and not-measured."""
    if structural_zero:
        return CountObservationKind.STRUCTURAL_ZERO
    if not measured:
        return CountObservationKind.NOT_MEASURED
    if n_observed is None:
        return CountObservationKind.MISSING
    if detection_threshold is not None and math.isfinite(detection_threshold):
        if float(n_observed) < float(detection_threshold):
            return CountObservationKind.CENSORED
    if n_observed == 0:
        return CountObservationKind.MEASURED_ZERO
    if n_observed > 0:
        return CountObservationKind.MEASURED_POSITIVE
    return CountObservationKind.MISSING


def exact_poisson_pvalue_known_background(
    *,
    n_observed: int,
    background: float,
) -> Optional[float]:
    """One-sided P(N ≥ n_observed | Poisson(background))."""
    if n_observed < 0 or not math.isfinite(background) or background < 0.0:
        return None
    if background == 0.0:
        return 1.0 if n_observed == 0 else 0.0
    return float(poisson.sf(n_observed - 1, background))


def gaussian_equivalent_sigma(p_value: float) -> Optional[float]:
    """One-sided Gaussian σ equivalent of a p-value (norm.isf)."""
    if not math.isfinite(p_value) or p_value <= 0.0 or p_value > 1.0:
        return None
    if p_value == 1.0:
        return 0.0
    return float(norm.isf(p_value))


def large_count_gaussian_score(
    *,
    n_observed: int,
    background: float,
) -> Optional[float]:
    """Large-count approximation (n−b)/√b — not licensed for sparse counts."""
    if n_observed < 0 or not math.isfinite(background) or background <= 0.0:
        return None
    return float((n_observed - background) / math.sqrt(background))


def poisson_significance_known_background(
    *,
    n_observed: int,
    background: float,
) -> PoissonSignificanceResult:
    """Exact Poisson significance with optional large-count score for contrast."""
    if n_observed < 0:
        return PoissonSignificanceResult(
            n_observed=n_observed,
            background=background,
            p_value_onesided=None,
            gaussian_equivalent_sigma=None,
            large_count_gaussian_score=None,
            method="refused",
            reason="negative_counts",
        )
    if not math.isfinite(background) or background < 0.0:
        return PoissonSignificanceResult(
            n_observed=n_observed,
            background=background,
            p_value_onesided=None,
            gaussian_equivalent_sigma=None,
            large_count_gaussian_score=None,
            method="refused",
            reason="background must be finite and >= 0",
        )

    p_value = exact_poisson_pvalue_known_background(
        n_observed=n_observed,
        background=background,
    )
    gauss_eq = (
        gaussian_equivalent_sigma(p_value) if p_value is not None else None
    )
    return PoissonSignificanceResult(
        n_observed=n_observed,
        background=background,
        p_value_onesided=p_value,
        gaussian_equivalent_sigma=gauss_eq,
        large_count_gaussian_score=large_count_gaussian_score(
            n_observed=n_observed,
            background=background,
        ),
        method="exact_poisson_known_background",
    )


def poisson_signal_upper_limit(
    *,
    n_observed: int,
    background: float = 0.0,
    confidence: float = 0.95,
) -> Optional[float]:
    """One-sided upper limit on expected signal count (known background).

    For n=0, b=0, CL=0.95: −ln(0.05) ≈ 2.9957 (not zero).
    """
    if n_observed < 0 or not math.isfinite(background) or background < 0.0:
        return None
    if not math.isfinite(confidence) or not (0.0 < confidence < 1.0):
        return None
    alpha = 1.0 - confidence
    if n_observed == 0 and background == 0.0:
        return float(-math.log(alpha))

    lo = 0.0
    hi = max(float(n_observed) + background + 50.0, 10.0)

    def cdf_at(signal: float) -> float:
        return float(poisson.cdf(n_observed, background + signal))

    for _ in range(60):
        if cdf_at(hi) <= alpha:
            break
        hi *= 2.0
    else:
        return None

    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if cdf_at(mid) > alpha:
            lo = mid
        else:
            hi = mid
    return float(0.5 * (lo + hi))


def probability_any_event(expected_count: float) -> Optional[float]:
    """P(N ≥ 1 | Poisson(λ)) = 1 − e^{−λ}. Expected count ≠ guaranteed detection."""
    if not math.isfinite(expected_count) or expected_count < 0.0:
        return None
    return float(1.0 - math.exp(-expected_count))


def synthetic_poisson_upper_limit_coverage(
    *,
    true_signal: float = 0.0,
    background: float = 0.0,
    confidence: float = 0.95,
    n_trials: int = 2000,
    seed: int = 7,
) -> Dict[str, object]:
    """Monte Carlo coverage of ``poisson_signal_upper_limit`` (no fabricated b/CL)."""
    if n_trials < 1 or not math.isfinite(true_signal) or true_signal < 0.0:
        return {"ok": False, "reason": "invalid_trials_or_signal"}
    if not math.isfinite(background) or background < 0.0:
        return {"ok": False, "reason": "background_required"}
    if not math.isfinite(confidence) or not (0.0 < confidence < 1.0):
        return {"ok": False, "reason": "confidence_required"}

    rng = np.random.default_rng(seed)
    mean = background + true_signal
    covered = 0
    for _ in range(n_trials):
        n_obs = int(rng.poisson(mean))
        ul = poisson_signal_upper_limit(
            n_observed=n_obs,
            background=background,
            confidence=confidence,
        )
        if ul is None:
            return {"ok": False, "reason": "upper_limit_failed"}
        if ul >= true_signal - 1e-12:
            covered += 1

    return {
        "ok": True,
        "n_trials": n_trials,
        "confidence": confidence,
        "true_signal": true_signal,
        "background": background,
        "empirical_coverage": covered / float(n_trials),
        "method": "poisson_signal_upper_limit",
        "notes": (
            "Coverage is for the classical known-background construction; "
            "not a claim that 5σ is universal or that LENR is detected."
        ),
    }
