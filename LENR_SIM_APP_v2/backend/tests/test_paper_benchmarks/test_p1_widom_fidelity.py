"""ARA P1 Widom–Larsen equation-fidelity benchmarks (honesty-preserving).

Additional paper/regime checks beyond the P0 Q-value + threshold falsifier.
Does not invent rates, raise claim tier, close EQ-OPEN-*, or flip lenr_proved.
"""

from __future__ import annotations

import pytest

from app.physics_engine.theories.widom_larsen import (
    BETA_0_WL_2006,
    KINETIC_EC_THRESHOLD_MEV,
    Q_INVERSE_BETA_MEV,
    ULM_CHAIN_RATE_TO_ENHANCEMENT,
    WidomLarsenTheory,
)


_STANDARD = {
    "temperature": 300.0,
    "loading_ratio": 0.9,
    "electron_density": 6.8e28,
}


def test_widom_beta0_mass_threshold_matches_wl_2006() -> None:
    """Paper numeric: β₀ = (m_n − m_p)/m_e ≈ 2.531 (widomlarsen2006)."""
    assert BETA_0_WL_2006 == pytest.approx(2.531, abs=0.01)
    result = WidomLarsenTheory().calculate(_STANDARD, {})
    assert result.observables["beta_0_wl_2006"] == pytest.approx(BETA_0_WL_2006)
    assert result.observables["mass_threshold_ratio"] == pytest.approx(BETA_0_WL_2006)


def test_widom_kinetic_ec_threshold_distinct_from_q_value() -> None:
    """Regime: kinetic EC ~0.782 MeV ≠ Q=(m_n−m_p)c² ~1.293 MeV; both exposed."""
    assert KINETIC_EC_THRESHOLD_MEV == pytest.approx(0.782, abs=0.01)
    assert Q_INVERSE_BETA_MEV == pytest.approx(1.293, abs=0.01)
    assert KINETIC_EC_THRESHOLD_MEV < Q_INVERSE_BETA_MEV
    result = WidomLarsenTheory().calculate(_STANDARD, {})
    assert result.observables["kinetic_ec_threshold_MeV"] == pytest.approx(
        KINETIC_EC_THRESHOLD_MEV
    )
    assert result.observables["Q_inverse_beta_MeV"] == pytest.approx(Q_INVERSE_BETA_MEV)


def test_widom_below_beta0_is_hard_falsifier() -> None:
    """Falsifier: m*/m_e just below β₀ → no ULM chain (enhancement stays 1)."""
    just_below = BETA_0_WL_2006 * 0.99
    result = WidomLarsenTheory().calculate(
        _STANDARD,
        {"electron_mass_renormalization": just_below},
    )
    assert result.observables["mass_sufficient"] == 0.0
    assert result.enhancement_factor == pytest.approx(1.0, abs=1e-9)
    assert result.observables["neutron_production_rate"] == pytest.approx(0.0, abs=1e-30)
    assert result.provenance["electroweak_sequence"]["inverse_beta_threshold_met"] is False


def test_widom_rate_to_enhancement_is_isolated_free_param() -> None:
    """Exit criterion: uncited rate→enhancement bridge stays free / labelled."""
    result = WidomLarsenTheory().calculate(_STANDARD, {})
    free_names = {p["name"] for p in result.free_or_fitted_parameters}
    assert "ULM_CHAIN_RATE_TO_ENHANCEMENT" in free_names
    bridge = next(
        p for p in result.free_or_fitted_parameters if p["name"] == "ULM_CHAIN_RATE_TO_ENHANCEMENT"
    )
    assert bridge["kind"] == "free"
    assert bridge["source"] == "simulator"
    assert bridge["value"] == ULM_CHAIN_RATE_TO_ENHANCEMENT
    assert "simulator_approximation" in result.author_equations_vs_simulator_approximations[
        "ULM_CHAIN_RATE_TO_ENHANCEMENT"
    ]


def test_widom_p1_version_and_honesty_locks() -> None:
    """P1 partial fidelity; speculative tier; EQ-OPEN / lenr_proved untouched."""
    result = WidomLarsenTheory().calculate(_STANDARD, {})
    meta = WidomLarsenTheory().get_metadata()
    assert result.theory_model_version == "widom_larsen_p1_v1"
    assert meta.theory_model_version == "widom_larsen_p1_v1"
    assert result.provenance.get("p1_rebuild_status") == "fidelity_partial"
    assert result.model_fidelity == "approximate"
    assert result.empirical_support == "speculative"
    assert result.claim_tier == "speculative_exploratory"
    assert result.provenance.get("eq_open_ec_01") == "OPEN"
    assert result.provenance.get("lenr_proved") is False
    refs = " ".join(result.references)
    assert "widomlarsen2006" in refs
    assert "tennfors2013" in refs
    assert any("tennfors2013" in f.get("citation_key", "") for f in result.falsifiers)
