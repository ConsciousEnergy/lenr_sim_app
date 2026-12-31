"""Scoring honesty: assumed product fractions and generic falsifiers earn no credit."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from app.physics_engine.literature_likelihood import (
    literature_likelihood_score,
    product_fraction_status,
)
from app.physics_engine.scientific_guardrails import (
    GENERIC_NO_TESTABLE_PREDICTION,
    build_falsification_conditions,
    build_uncertainty_interval,
)
from app.physics_engine.theory_pipeline import get_default_pipeline
from app.physics_engine.theory_protocol import TheoryContribution
from app.physics_engine.theory_scoring import (
    _experimental_agreement_score,
    _observables_completeness_score,
    compute_theory_scores,
)
from app.physics_engine.theory_validation import validate_theory
from app.services.theory_run_history import aggregate_theory_run_history


def _contrib(**observables) -> TheoryContribution:
    return TheoryContribution(
        theory_id="score_honesty_stub",
        theory_name="Score honesty stub",
        enhancement_factor=2.0,
        energy_output_watts=0.0,
        confidence=0.5,
        is_applicable=True,
        observables=observables,
    )


def test_missing_product_fraction_is_unknown_not_zero() -> None:
    contrib = _contrib()
    assert product_fraction_status(contrib, "product_He4") == "unknown"
    assert product_fraction_status(contrib, "product_neutrons") == "unknown"


def test_hardcoded_product_fraction_is_assumed() -> None:
    contrib = _contrib(product_He4=1.0, product_neutrons=0.0, product_gamma=0.0)
    assert product_fraction_status(contrib, "product_He4") == "assumed"
    assert product_fraction_status(contrib, "product_neutrons") == "assumed"


def test_assumed_fractions_earn_no_experimental_agreement_credit() -> None:
    assumed = _contrib(product_He4=1.0, product_neutrons=0.0, product_gamma=0.0)
    derived = _contrib(
        product_He4=1.0,
        product_He4_status="derived",
        product_neutrons=0.0,
        product_neutrons_status="derived",
        product_gamma=0.0,
        product_gamma_status="derived",
    )
    assert _experimental_agreement_score(assumed) == 0.5
    assert _experimental_agreement_score(derived) > _experimental_agreement_score(assumed)


def test_assumed_literature_likelihood_stays_at_baseline() -> None:
    assumed = _contrib(product_He4=1.0, product_neutrons=0.0, product_gamma=0.0)
    derived = _contrib(
        product_He4=1.0,
        product_He4_status="derived",
        product_neutrons=0.0,
        product_neutrons_status="derived",
        product_gamma=0.0,
        product_gamma_status="derived",
    )
    assert literature_likelihood_score(assumed) == 0.5
    assert literature_likelihood_score(derived) > literature_likelihood_score(assumed)


def test_branch_dd_pt_does_not_count_as_he4_completeness() -> None:
    with_branch = _contrib(branch_Dd_pT=0.5)
    with_derived_he4 = _contrib(product_He4=1.0, product_He4_status="derived")
    assert _observables_completeness_score(with_branch) < _observables_completeness_score(
        with_derived_he4
    )


def test_validation_does_not_treat_missing_radiation_as_zero() -> None:
    report = validate_theory(_contrib(product_He4=1.0), {"loading_ratio": 0.9, "temperature": 300})
    radiation = next(check for check in report.checks if check.check_id == "no_radiation")
    spectrum = next(check for check in report.checks if check.check_id == "product_spectrum")
    assert radiation.passed is False
    assert "unknown" in radiation.detail
    assert spectrum.passed is False


def test_generic_falsifier_is_not_a_testable_prediction() -> None:
    defaults = build_falsification_conditions("__none__")
    assert defaults == [GENERIC_NO_TESTABLE_PREDICTION]
    assert "Confidence is materially reduced" not in defaults[0]


def test_placeholder_keeps_module_falsifiers_and_does_not_deny_them() -> None:
    rows = get_default_pipeline().run(
        {"temperature": 300.0, "loading_ratio": 0.9},
        enabled_theories=["nae_model"],
    ).to_dict()["per_theory"]
    conditions = rows[0]["falsification_conditions"]
    assert conditions
    assert GENERIC_NO_TESTABLE_PREDICTION not in conditions
    assert any("NAE" in text or "viable NAE" in text for text in conditions)
    assert "shared-registry" in GENERIC_NO_TESTABLE_PREDICTION
    assert "No independently testable prediction" not in GENERIC_NO_TESTABLE_PREDICTION


def test_uncertainty_interval_is_labelled_heuristic_width() -> None:
    interval = build_uncertainty_interval(0.6)
    assert interval["heuristic_kind"] == 1.0
    assert interval["coverage_claim"] == 0.0
    assert "lower_95" in interval
    assert "upper_95" in interval
    assert all(isinstance(value, float) for value in interval.values())


def test_skip_sensitivity_records_not_computed_status() -> None:
    scores = compute_theory_scores(
        {"temperature": 300.0, "loading_ratio": 0.9},
        enabled_theories=["electron_screening"],
        skip_sensitivity=True,
    )
    entry = scores["electron_screening"]
    assert entry["parameter_sensitivity"] == 0.5
    assert entry["parameter_sensitivity_status"] == "not_computed"


def test_d17_uncalibrated_scalings_earn_no_score_credit() -> None:
    scores = compute_theory_scores(
        {
            "temperature": 300.0,
            "loading_ratio": 0.9,
            "pressure": 101325.0,
            "electron_density": 6.8e28,
        },
        enabled_theories=[
            "electron_screening",
            "iwamura_transmutation",
            "swartz_nanor",
            "hagelstein_phonon",
            "non_equilibrium_thermo",
        ],
        skip_sensitivity=True,
    )
    screening = scores["electron_screening"]
    assert screening["final_score"] > 0.0
    assert screening.get("scoring_status") != "uncalibrated_not_scored"
    for theory_id in (
        "iwamura_transmutation",
        "swartz_nanor",
        "hagelstein_phonon",
        "non_equilibrium_thermo",
    ):
        entry = scores[theory_id]
        assert entry["final_score"] == 0.0
        assert entry["scoring_status"] == "uncalibrated_not_scored"
        assert entry["enhancement_factor"] > 1.0 or theory_id == "non_equilibrium_thermo"


def test_d17_loading_threshold_is_not_empirical_evidence() -> None:
    contrib = _contrib()
    contrib.theory_id = "hagelstein_phonon"
    contrib.enhancement_factor = 1.0e5
    contrib.observables["uncalibrated_scaling"] = 1.0
    report = validate_theory(contrib, {"loading_ratio": 0.9, "temperature": 300})
    loading = next(check for check in report.checks if check.check_id == "loading_threshold")
    assert loading.passed is False
    assert "uncalibrated" in loading.detail.lower()


def test_history_drops_stale_d17_credit() -> None:
    stale = {"final_score": 0.3, "physical_consistency": 0.8, "confidence": 0.4}
    run = SimpleNamespace(
        session_id=None,
        theory_scores={"hagelstein_phonon": stale, "electron_screening": stale},
    )

    class _Session:
        async def execute(self, _query):
            return SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: [run]))

    per_theory = asyncio.run(aggregate_theory_run_history(_Session()))["per_theory"]
    d17 = per_theory["hagelstein_phonon"]
    assert d17["scoring_status"] == "uncalibrated_not_scored"
    assert d17["mean_final_score"] == d17["spread_hi"] == d17["ci_hi"] == 0.0
    assert d17["mean_physical_consistency"] == 0.0
    assert d17["mean_confidence"] == 0.4
    assert per_theory["electron_screening"]["spread_hi"] == 0.3
    assert per_theory["electron_screening"]["interval_kind"] == "spread_across_runs"
