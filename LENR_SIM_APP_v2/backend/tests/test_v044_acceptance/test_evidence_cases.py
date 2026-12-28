"""E01–E08: pairing, lineage, priors, saturation, and selection ties."""
from __future__ import annotations

import pytest

from app.physics_engine import decision_oracle, theory_pipeline
from app.physics_engine.calorimetry_significance import (
    discovery_grade_analytics,
    is_sigma_q_pairing_verified,
)
from app.physics_engine.constants import MILES_HEAT_HELIUM_RATE
from app.physics_engine.discovery_grade_gap import (
    discovery_grade_envelopes_from_moe_fields,
    discovery_grade_gap_bookkeeping,
)
from app.physics_engine.success_odds_margins import (
    build_success_odds_margins,
    oracle_separation_margins,
)
from app.physics_engine.theory_protocol import TheoryContribution
from app.services.experiment_association import enrich_experiment_dict
from tests.test_v044_acceptance.support import expect, given, known_gap, pending_decision

pytestmark = pytest.mark.unit

MOE = {"excess_power_w": 1.1, "sigma_q_w": 0.08, "moe_provenance": "literature_reported",
       "moe_citation_keys": ["kasagi2026"]}


def _accepted(read) -> bool:
    try:
        return bool(read())
    except (TypeError, ValueError):
        return False


@known_gap("E01", "p2-provenance")
@pytest.mark.parametrize("flag", given("E01")["moe_sigma_q_pairing_verified"])
def test_e01_only_strict_booleans_verify_pairing(flag) -> None:
    record = {"moe_sigma_q_pairing_verified": flag}
    report = {**discovery_grade_analytics(**MOE, moe_sigma_q_pairing_verified=True),
              "moe_sigma_q_pairing_verified": flag}
    readers = {
        "record": lambda: is_sigma_q_pairing_verified(record),
        "analytics": lambda: discovery_grade_analytics(
            **MOE, moe_sigma_q_pairing_verified=flag)["moe_sigma_q_pairing_verified"],
        "envelope": lambda: discovery_grade_envelopes_from_moe_fields(
            **MOE, moe_sigma_q_pairing_verified=flag)["moe_sigma_q_pairing_verified"],
        "gap": lambda: "moe_pairing_verified" not in discovery_grade_gap_bookkeeping(report)["missing_ids"],
    }
    assert {name: _accepted(read) for name, read in readers.items()} == dict.fromkeys(readers, False)


@known_gap("E02", "p2-provenance")
def test_e02_matching_sigma_does_not_restore_another_runs_power() -> None:
    inputs = given("E02")
    row = {
        "id": "00000000-0000-0000-0000-0000000000e2",
        "run_id": inputs["live_run"],
        "excess_heat_watts": inputs["live_Q_W"],
        "parameters": {},
        "results": {},
        "sigma_Q_W": inputs["live_sigma_W"],
        "moe_provenance": "literature_reported",
        "moe_citation_keys": ["kasagi2026"],
        "moe_sigma_q_pairing_verified": True,
        "bayesian_summary": {
            "run_id": inputs["summary_run"],
            "excess_power_w": inputs["summary_Q_W"],
            "sigma_q_w": inputs["summary_sigma_W"],
            "q_source": "results.q_ex_w",
            "q_is_seed_scale": False,
        },
    }
    summary = enrich_experiment_dict(row)["bayesian_summary"]
    assert summary["excess_power_w"] is None
    assert summary["discovery_grade_eligible"] is False


@pending_decision("E03", "D4")
def test_e03_kasagi_scope() -> None:
    """Encoded once D4 settles whether Kasagi rows get a separate inference eligibility."""


@known_gap("E04", "p1-scoring-honesty")
def test_e04_derived_helium_does_not_anchor_occurrence() -> None:
    sigma = 0.1
    power = given("E04")["S_heat"] * sigma
    lineage = {
        "excess_power_W": {"import_source": "Simulated", "source_id": "model-run"},
        "he4_atoms_per_s": {"import_source": "Simulated", "source_id": "model-run",
                            "derived_from": "excess_power_W"},
    }
    result = decision_oracle.evaluate_determination(
        rate_mode="three_body",
        observations={"excess_power_W": power, "sigma_Q_W": sigma,
                      "he4_atoms_per_s": power * MILES_HEAT_HELIUM_RATE,
                      "observation_lineage": lineage},
    )
    assert result["oracle_b"]["occurrence_anchored"] is False
    assert result["oracle_emp"]["evaluated"] is False
    assert result["status"] not in decision_oracle.MECHANISM_STATUS_MAP.values()
    margins = oracle_separation_margins(excess_power_w=power, sigma_q_w=sigma)
    assert margins["occurrence_anchored"] is False


@known_gap("E05", "p1-scoring-honesty")
def test_e05_uncertainty_alone_is_not_an_observation() -> None:
    observations = {"sigma_Q_W": given("E05")["sigma_Q_W"], "excess_power_W": None, "he4_atoms_per_s": None}
    result = decision_oracle.evaluate_determination(
        rate_mode="three_body", observations=observations, threshold_crossed=False
    )
    assert result["status"] != "THRESHOLD_NOT_CROSSED"
    assert result["oracle_b"]["occurrence_anchored"] is False
    assert result["oracle_emp"]["evaluated"] is False


@known_gap("E06", "p1-scoring-honesty")
def test_e06_zero_priors_stay_zero_and_zero_sum_is_rejected() -> None:
    names = decision_oracle.HYPOTHESES
    one_hot, all_zero = (dict(zip(names, vector)) for vector in given("E06")["prior_vectors"])
    priors = decision_oracle._normalize_priors(one_hot, anchored=False)
    # A large finite score gap exposes any floor placed under a zero prior.
    scores = {name: (-800.0 if name == names[0] else 0.0) for name in names}
    posterior = decision_oracle._softmax(scores, priors)
    assert [posterior[name] for name in names[1:]] == [0.0] * (len(names) - 1)
    try:
        decision_oracle._normalize_priors(all_zero, anchored=False)
    except ValueError:
        return
    raise AssertionError("zero-sum prior was accepted")


@known_gap("E07", "p1-scoring-honesty")
def test_e07_cap_saturation_earns_no_evidence() -> None:
    inputs = given("E07")
    cap = inputs["display_cap"]
    blocks = [
        build_success_odds_margins(
            loading_ratio=0.9, enhancement_factor=min(10.0 ** raw, cap),
            log10_enhancement_raw=raw, ceiling=cap,
        )
        for raw in inputs["raw_log10"]
    ]
    scores = [block["discrimination_score"] for block in blocks]
    assert scores[1] == pytest.approx(scores[0], abs=1e-4)
    assert scores[2] == pytest.approx(scores[1], abs=1e-12)
    assert blocks[2]["enhancement_residual"].get("is_diagnostic_only") is True
    assert blocks[2]["enhancement_residual"]["log10_residual_above_ceiling"] == pytest.approx(10.0)


@known_gap("E08", "p1-clamps-hosts")
def test_e08_selection_tie_is_order_independent(monkeypatch) -> None:
    candidates = given("E08")["candidates"]
    for item in candidates:
        monkeypatch.setitem(theory_pipeline.THEORY_COMPOSITION_GROUPS, item["id"], "acceptance_tie")
    pipeline = theory_pipeline.get_default_pipeline()
    outcomes = []
    for order in (candidates, candidates[::-1]):
        contributions = [
            TheoryContribution(theory_id=c["id"], theory_name=c["id"], enhancement_factor=c["f"],
                               reaction_rate_modifier=c["f"], confidence=c["c"])
            for c in order
        ]
        combined = pipeline._combine_contributions(contributions, theory_pipeline.DEFAULT_COMBINATION_RULE)
        group = combined["applied_groups"][0]
        assert group.get("is_tie") is expect("E08")["tie"]
        outcomes.append((group.get("selected_theory"), combined["combined_enhancement"]))
    assert outcomes[0] == outcomes[1]
