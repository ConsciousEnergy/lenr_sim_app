"""MATH-R2-04 / MATH-R2-05 / MATH-R2-06 — Review 02 stats package fixtures.

R2-04 / F06: covariance-aware Var(r); common 10% density → 20% first-order
    (not independent RSS √2×10% ≈ 14.14%).
R2-04 / F11: exact Poisson sparse-count; n=6, b=1 → p≈5.94e-4 (~3.24σ),
    not a 5σ Gaussian detection.
MATH-R2-06: one expected event → P(any)≈0.6321, not certainty.
Structural zero ≠ censored ≠ measured zero. No fabricated uncertainty.
"""

from __future__ import annotations

import math

import pytest
from scipy.stats import norm, poisson

from app.physics_engine.uncertainty_likelihood import (
    REVIEW02_COMMON_DENSITY_FIRST_ORDER_REL,
    REVIEW02_COMMON_DENSITY_REL,
    REVIEW02_GAUSS_EQUIV_SIGMA,
    REVIEW02_INDEPENDENT_RSS_TWO_10PCT,
    REVIEW02_N_OBS,
    REVIEW02_POISSON_PVALUE,
    REVIEW02_P_ANY_AT_ONE,
    REVIEW02_ZERO_COUNT_UL95,
    CountObservationKind,
    classify_count_observation,
    covariance_aware_rate_uncertainty,
    exact_poisson_pvalue_known_background,
    independent_rss_relative_uncertainty,
    large_count_gaussian_score,
    poisson_significance_known_background,
    poisson_signal_upper_limit,
    probability_any_event,
    refuse_fabricated_uncertainty,
    synthetic_poisson_upper_limit_coverage,
)

pytestmark = [pytest.mark.physics, pytest.mark.unit]

REL_TOL = 1.0e-4


class TestMathR204CovarianceDensity:
    """MATH-R2-04: common 10% density contributes 20% first-order uncertainty."""

    def test_common_density_doubles_relative_contribution(self) -> None:
        result = covariance_aware_rate_uncertainty(
            relative_uncertainties={
                "n1": REVIEW02_COMMON_DENSITY_REL,
                "n2": REVIEW02_COMMON_DENSITY_REL,
            },
            identical_density_keys=("n1", "n2"),
        )
        assert result.method == "covariance_log"
        assert result.density_contribution == pytest.approx(
            REVIEW02_COMMON_DENSITY_FIRST_ORDER_REL, rel=1e-12
        )
        assert result.relative_uncertainty == pytest.approx(
            REVIEW02_COMMON_DENSITY_FIRST_ORDER_REL, rel=1e-12
        )

    def test_independent_rss_is_smaller_than_common_latent(self) -> None:
        rss = independent_rss_relative_uncertainty(
            [REVIEW02_COMMON_DENSITY_REL, REVIEW02_COMMON_DENSITY_REL]
        )
        assert rss == pytest.approx(REVIEW02_INDEPENDENT_RSS_TWO_10PCT, rel=1e-12)
        common = covariance_aware_rate_uncertainty(
            relative_uncertainties={
                "n1": REVIEW02_COMMON_DENSITY_REL,
                "n2": REVIEW02_COMMON_DENSITY_REL,
            },
            identical_density_keys=("n1", "n2"),
        ).relative_uncertainty
        assert common is not None and rss is not None
        assert common > rss
        assert abs(common - 0.20) < 1e-12
        assert abs(rss - math.sqrt(2.0) * 0.10) < 1e-12

    def test_correlated_distinct_densities_include_2_rho_term(self) -> None:
        s = 0.10
        rho = 0.5
        result = covariance_aware_rate_uncertainty(
            relative_uncertainties={"n1": s, "n2": s},
            correlations={("n1", "n2"): rho},
        )
        # δr/r variance = s² + s² + 2ρ s s = 2s²(1+ρ)
        expected = math.sqrt(2.0 * s * s * (1.0 + rho))
        assert result.relative_uncertainty == pytest.approx(expected, rel=1e-12)

    def test_full_factor_product_with_threshold(self) -> None:
        result = covariance_aware_rate_uncertainty(
            relative_uncertainties={
                "n1": 0.05,
                "n2": 0.05,
                "K": 0.10,
                "f": 0.20,
                "p": 0.0,  # known constant threshold
            },
            identical_density_keys=("n1", "n2"),
        )
        # Var = (2*0.05)² + 0.10² + 0.20² + 0 = 0.01 + 0.01 + 0.04
        assert result.var_ln_rate == pytest.approx(0.06, rel=1e-12)
        assert result.relative_uncertainty == pytest.approx(math.sqrt(0.06), rel=1e-12)


class TestMathR205ExactPoissonSparseCount:
    """MATH-R2-05: n=6, b=1 → exact p≈5.94e-4, not a 5σ detection."""

    def test_exact_pvalue_matches_review02(self) -> None:
        p_indep = float(poisson.sf(REVIEW02_N_OBS - 1, 1.0))
        p_mod = exact_poisson_pvalue_known_background(
            n_observed=REVIEW02_N_OBS,
            background=1.0,
        )
        assert p_indep == pytest.approx(REVIEW02_POISSON_PVALUE, rel=REL_TOL)
        assert p_mod == pytest.approx(REVIEW02_POISSON_PVALUE, rel=REL_TOL)

    def test_gaussian_equivalent_about_3_24_not_5(self) -> None:
        result = poisson_significance_known_background(
            n_observed=REVIEW02_N_OBS,
            background=1.0,
        )
        assert result.method == "exact_poisson_known_background"
        assert result.p_value_onesided == pytest.approx(
            REVIEW02_POISSON_PVALUE, rel=REL_TOL
        )
        assert result.gaussian_equivalent_sigma == pytest.approx(
            REVIEW02_GAUSS_EQUIV_SIGMA, rel=REL_TOL
        )
        assert result.large_count_gaussian_score == pytest.approx(5.0, abs=1e-12)
        # Large-count score overstates significance vs exact Poisson.
        assert result.gaussian_equivalent_sigma is not None
        assert result.large_count_gaussian_score is not None
        assert result.large_count_gaussian_score > result.gaussian_equivalent_sigma + 1.0

    def test_independent_scipy_norm_isf_agrees(self) -> None:
        p = REVIEW02_POISSON_PVALUE
        assert float(norm.isf(p)) == pytest.approx(
            REVIEW02_GAUSS_EQUIV_SIGMA, rel=REL_TOL
        )


class TestMathR206ExpectedCountNotDetection:
    """MATH-R2-06: λ=1 → P(any)≈0.6321; zero counts still allow positive UL."""

    def test_probability_any_event_at_one(self) -> None:
        p = probability_any_event(1.0)
        assert p == pytest.approx(REVIEW02_P_ANY_AT_ONE, rel=1e-12)
        assert p == pytest.approx(0.63212056, rel=1e-6)

    def test_zero_count_95_upper_limit_not_zero(self) -> None:
        ul = poisson_signal_upper_limit(
            n_observed=0,
            background=0.0,
            confidence=0.95,
        )
        assert ul == pytest.approx(REVIEW02_ZERO_COUNT_UL95, rel=1e-12)
        assert ul is not None and ul > 2.9


class TestStructuralZeroVsCensor:
    def test_kinds_are_distinct(self) -> None:
        assert (
            classify_count_observation(structural_zero=True)
            == CountObservationKind.STRUCTURAL_ZERO
        )
        assert (
            classify_count_observation(
                n_observed=0,
                detection_threshold=3.0,
                measured=True,
            )
            == CountObservationKind.CENSORED
        )
        assert (
            classify_count_observation(n_observed=0, measured=True)
            == CountObservationKind.MEASURED_ZERO
        )
        assert (
            classify_count_observation(n_observed=None, measured=False)
            == CountObservationKind.NOT_MEASURED
        )
        assert (
            classify_count_observation(n_observed=4, measured=True)
            == CountObservationKind.MEASURED_POSITIVE
        )

    def test_structural_zero_not_confused_with_measured_zero(self) -> None:
        structural = classify_count_observation(
            n_observed=0,
            structural_zero=True,
            measured=True,
        )
        measured_zero = classify_count_observation(n_observed=0, measured=True)
        assert structural != measured_zero


class TestNoFabricatedUncertainty:
    def test_refuse_missing_when_required(self) -> None:
        out = refuse_fabricated_uncertainty(sigma=None, allow_missing=False)
        assert out["ok"] is False
        assert out["reason"] == "uncertainty_missing"

    def test_refuse_sigma_without_provenance(self) -> None:
        out = refuse_fabricated_uncertainty(sigma=0.05, provenance=None)
        assert out["ok"] is False
        assert out["reason"] == "uncertainty_provenance_required"

    def test_accept_cited_sigma(self) -> None:
        out = refuse_fabricated_uncertainty(
            sigma=0.05,
            provenance="literature_reported",
        )
        assert out["ok"] is True
        assert out["sigma"] == pytest.approx(0.05)


class TestSyntheticCoverage:
    def test_upper_limit_coverage_near_nominal(self) -> None:
        # Classical known-b UL: P(UL >= s_true) ≈ CL for s_true interior to the
        # reachable UL range (s=0 is trivially covered since UL≥0; very small s
        # can be covered 100% when min UL(n=0) exceeds s).
        result = synthetic_poisson_upper_limit_coverage(
            true_signal=2.0,
            background=1.0,
            confidence=0.95,
            n_trials=3000,
            seed=11,
        )
        assert result["ok"] is True
        coverage = float(result["empirical_coverage"])
        assert 0.92 <= coverage <= 0.98

    def test_coverage_refuses_invalid_confidence(self) -> None:
        result = synthetic_poisson_upper_limit_coverage(
            true_signal=0.0,
            background=0.0,
            confidence=1.5,
            n_trials=10,
        )
        assert result["ok"] is False


class TestLegacyLargeCountLabel:
    def test_large_count_score_labelled_separate(self) -> None:
        score = large_count_gaussian_score(n_observed=6, background=1.0)
        assert score == pytest.approx(5.0, abs=1e-12)


class TestErrorPropagationBridge:
    def test_identical_densities_flag_on_legacy_bridge(self) -> None:
        from app.physics.reaction_rates import error_propagation

        independent = error_propagation(0.10, 0.10, 0.0, 0.0)
        common = error_propagation(
            0.10, 0.10, 0.0, 0.0, identical_densities=True
        )
        assert independent.total_relative_uncertainty == pytest.approx(
            math.sqrt(2.0) * 0.10, rel=1e-12
        )
        assert common.total_relative_uncertainty == pytest.approx(0.20, rel=1e-12)
        assert common.density_uncertainty == pytest.approx(0.20, rel=1e-12)
