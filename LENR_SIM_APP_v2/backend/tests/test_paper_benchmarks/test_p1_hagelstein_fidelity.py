"""ARA P1 Hagelstein phonon-nuclear equation-fidelity benchmarks.

Honesty-preserving: energy accounting + free-param isolation + falsifiers.
Does not invent rates from N_phonons, raise claim tier, close EQ-OPEN-*,
or flip lenr_proved.
"""

from __future__ import annotations

import pytest

from app.physics_engine.theories.hagelstein_phonon import (
    BRANCHING_TO_ENHANCEMENT,
    DEFAULT_COUPLING_STRENGTH,
    DEFAULT_PHONON_FREQUENCY_HZ,
    N_PHONONS_AT_10THZ,
    Q_VALUE_DD_HE4_MEV,
    HagelsteinPhononTheory,
)


_STANDARD = {
    "temperature": 300.0,
    "loading_ratio": 0.9,
    "electron_density": 6.8e28,
}


def test_hagelstein_q_value_matches_dd_he4() -> None:
    """Paper numeric: D+D→⁴He Q ≈ 23.8 MeV (hagelstein phonon context)."""
    assert Q_VALUE_DD_HE4_MEV == pytest.approx(23.8, abs=0.05)
    result = HagelsteinPhononTheory().calculate(_STANDARD, {})
    assert result.observables["Q_value_MeV"] == pytest.approx(Q_VALUE_DD_HE4_MEV)


def test_hagelstein_n_phonons_at_10thz_energy_accounting() -> None:
    """Regime: N = Q/ℏω ≈ 5.75e8 at 10 THz — bookkeeping, not a rate."""
    assert DEFAULT_PHONON_FREQUENCY_HZ == pytest.approx(1e13)
    assert N_PHONONS_AT_10THZ == pytest.approx(5.75e8, rel=0.02)
    result = HagelsteinPhononTheory().calculate(
        _STANDARD,
        {"phonon_frequency_Hz": DEFAULT_PHONON_FREQUENCY_HZ},
    )
    assert result.observables["N_phonons_at_10THz"] == pytest.approx(
        N_PHONONS_AT_10THZ, rel=1e-9
    )
    assert result.observables["N_phonons_needed"] == pytest.approx(
        N_PHONONS_AT_10THZ, rel=0.02
    )
    assert result.observables["rate_from_N_phonons"] == pytest.approx(0.0)
    accounting = result.provenance["phonon_energy_accounting"]
    assert accounting["rate_from_N_phonons"] is False
    assert accounting["N_phonons_at_10THz_benchmark"] == pytest.approx(
        N_PHONONS_AT_10THZ
    )


def test_hagelstein_naive_weak_coupling_is_hard_falsifier() -> None:
    """Falsifier: naive multiphonon at weak g is ruled out."""
    result = HagelsteinPhononTheory().calculate(
        _STANDARD,
        {
            "mechanism": "naive",
            "coupling_strength": 1e-4,
            "phonon_frequency_Hz": DEFAULT_PHONON_FREQUENCY_HZ,
        },
    )
    assert result.observables["naive_ruled_out"] is True
    assert result.observables["naive_multi_phonon_probability"] < 1e-100


def test_hagelstein_zero_coupling_turns_off_pathway() -> None:
    """Falsifier: vanishing coupling → enhancement stays 1; no phonon fraction."""
    result = HagelsteinPhononTheory().calculate(
        _STANDARD,
        {"coupling_strength": 0.0},
    )
    assert result.enhancement_factor == pytest.approx(1.0, abs=1e-9)
    assert result.observables["phonon_fraction"] == pytest.approx(0.0, abs=1e-30)
    assert result.provenance["phonon_energy_accounting"]["coupling_matrix_nonzero"] is False


def test_hagelstein_coupling_and_branching_bridges_are_free() -> None:
    """Exit criterion: uncited coupling + branching→enhancement stay free."""
    result = HagelsteinPhononTheory().calculate(_STANDARD, {})
    free_names = {p["name"] for p in result.free_or_fitted_parameters}
    assert "coupling_strength" in free_names
    assert "BRANCHING_TO_ENHANCEMENT" in free_names
    bridge = next(
        p
        for p in result.free_or_fitted_parameters
        if p["name"] == "BRANCHING_TO_ENHANCEMENT"
    )
    assert bridge["kind"] == "free"
    assert bridge["source"] == "simulator"
    assert bridge["value"] == BRANCHING_TO_ENHANCEMENT
    coupling = next(
        p for p in result.free_or_fitted_parameters if p["name"] == "coupling_strength"
    )
    assert coupling["value"] == DEFAULT_COUPLING_STRENGTH
    assert "simulator_approximation" in result.author_equations_vs_simulator_approximations[
        "BRANCHING_TO_ENHANCEMENT"
    ]


def test_hagelstein_p1_version_and_honesty_locks() -> None:
    """P1 partial fidelity; speculative tier; EQ-OPEN / lenr_proved untouched."""
    result = HagelsteinPhononTheory().calculate(_STANDARD, {})
    meta = HagelsteinPhononTheory().get_metadata()
    assert result.theory_model_version == "hagelstein_phonon_p1_v1"
    assert meta.theory_model_version == "hagelstein_phonon_p1_v1"
    assert result.provenance.get("p1_rebuild_status") == "fidelity_partial"
    assert result.model_fidelity == "approximate"
    assert result.empirical_support == "speculative"
    assert result.claim_tier == "speculative_exploratory"
    assert result.provenance.get("eq_open_mev_01") == "OPEN"
    assert result.provenance.get("lenr_proved") is False
    refs = " ".join(result.references)
    assert "hagelstein2012" in refs
    assert "hagelstein2015" in refs
    assert "guffey2016" in refs
    assert any("guffey2016" in f.get("citation_key", "") for f in result.falsifiers)
