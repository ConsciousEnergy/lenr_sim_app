"""Review 02 stats package facade (R2-04 / F06 / F11).

Re-exports covariance-aware rate uncertainty and exact Poisson sparse-count
helpers. Prefer importing from this module in new call sites.
"""

from __future__ import annotations

import math

from app.physics_engine.poisson_sparse_count import (
    REVIEW02_B_KNOWN,
    REVIEW02_GAUSS_EQUIV_SIGMA,
    REVIEW02_N_OBS,
    REVIEW02_P_ANY_AT_ONE,
    REVIEW02_POISSON_PVALUE,
    REVIEW02_ZERO_COUNT_UL95,
    CountObservationKind,
    PoissonSignificanceResult,
    classify_count_observation,
    exact_poisson_pvalue_known_background,
    gaussian_equivalent_sigma,
    large_count_gaussian_score,
    poisson_significance_known_background,
    poisson_signal_upper_limit,
    probability_any_event,
    synthetic_poisson_upper_limit_coverage,
)
from app.physics_engine.rate_uncertainty import (
    RateUncertaintyResult,
    covariance_aware_rate_uncertainty,
    independent_rss_relative_uncertainty,
    refuse_fabricated_uncertainty,
)

REVIEW02_COMMON_DENSITY_REL = 0.10
REVIEW02_COMMON_DENSITY_FIRST_ORDER_REL = 0.20
REVIEW02_INDEPENDENT_RSS_TWO_10PCT = math.sqrt(2.0) * 0.10

__all__ = [
    "REVIEW02_B_KNOWN",
    "REVIEW02_COMMON_DENSITY_FIRST_ORDER_REL",
    "REVIEW02_COMMON_DENSITY_REL",
    "REVIEW02_GAUSS_EQUIV_SIGMA",
    "REVIEW02_INDEPENDENT_RSS_TWO_10PCT",
    "REVIEW02_N_OBS",
    "REVIEW02_P_ANY_AT_ONE",
    "REVIEW02_POISSON_PVALUE",
    "REVIEW02_ZERO_COUNT_UL95",
    "CountObservationKind",
    "PoissonSignificanceResult",
    "RateUncertaintyResult",
    "classify_count_observation",
    "covariance_aware_rate_uncertainty",
    "exact_poisson_pvalue_known_background",
    "gaussian_equivalent_sigma",
    "independent_rss_relative_uncertainty",
    "large_count_gaussian_score",
    "poisson_significance_known_background",
    "poisson_signal_upper_limit",
    "probability_any_event",
    "refuse_fabricated_uncertainty",
    "synthetic_poisson_upper_limit_coverage",
]
