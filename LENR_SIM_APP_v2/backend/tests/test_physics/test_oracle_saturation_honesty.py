"""v0.4.4 oracle and saturation scoring honesty (E04–E07 companions)."""
from __future__ import annotations

import pytest

from app.campaign.avenue_ranking import rank_avenues
from app.physics_engine.constants import MAX_ENHANCEMENT_FACTOR
from app.physics_engine.decision_oracle import HYPOTHESES, evaluate_determination
from app.physics_engine.success_odds_margins import (
    build_success_odds_margins,
    loading_sensitivity_margins,
    oracle_separation_margins,
)

pytestmark = pytest.mark.unit


def test_sigma_only_reaches_would_be_detectable_if() -> None:
    det = evaluate_determination(rate_mode="trapped_state", observations={"sigma_Q_W": 0.08})
    assert det["status"] == "WOULD_BE_DETECTABLE_IF"
    assert det["oracle_emp"]["evaluated"] is False


def test_oracle_discloses_scenario_weights_and_fixed_next_measurement() -> None:
    det = evaluate_determination(rate_mode="three_body", hagelstein_enabled=True, kgrp_locked=True)
    weights = det["oracle_b"]["scenario_weights"]
    assert weights["kind"] == "scenario_weight"
    assert weights["is_evidence"] is False
    assert weights["active"] == {"rate_mode": "three_body", "hagelstein_enabled": True, "kgrp_locked": True}
    assert det["next_measurement_kind"] == "fixed_list"
    assert all(item["kind"] == "fixed_list" for item in det["next_measurement"])


def test_zero_sum_user_prior_is_rejected() -> None:
    with pytest.raises(ValueError):
        evaluate_determination(rate_mode="two_body", priors=dict.fromkeys(HYPOTHESES, 0.0))


def test_same_source_heat_and_helium_do_not_anchor() -> None:
    obs = {
        "excess_power_W": 1.0,
        "he4_atoms_per_s": 2.63e11,
        "observation_lineage": {
            "excess_power_W": {"import_source": "Laboratory", "source_id": "run-1"},
            "he4_atoms_per_s": {"import_source": "Laboratory", "source_id": "run-1"},
        },
    }
    det = evaluate_determination(rate_mode="two_body", observations=obs)
    assert det["oracle_b"]["occurrence_anchored"] is False
    assert "single_source" in det["oracle_emp"]["lineage"]["reasons"]


def test_oracle_separation_inputs_are_model_scenario() -> None:
    margins = oracle_separation_margins(excess_power_w=0.5, helium4_rate=None, sigma_q_w=0.1)
    assert margins["inputs_kind"] == "model_scenario"
    assert margins["inputs_are_measurements"] is False
    assert margins["helium_derived_from_heat"] is True
    assert margins["oracle_input_lineage"]["he4_atoms_per_s"]["derived_from"] == "excess_power_W"
    assert margins["occurrence_anchored"] is False


def test_loading_threshold_is_scoped_to_pd_d() -> None:
    pd_d = loading_sensitivity_margins(loading_ratio=0.9, host_material="palladium", reactant="deuterium")
    ni_h = loading_sensitivity_margins(loading_ratio=0.9, host_material="nickel", reactant="hydrogen")
    assert pd_d["loading_emp_gate_met"] is True
    assert ni_h["loading_emp_gate_met"] is None
    assert ni_h["threshold_applies"] is False
    # The numeric margin stays a model-scenario feature on every host.
    assert ni_h["loading_sensitivity_01"] == pytest.approx(pd_d["loading_sensitivity_01"])


def test_discrimination_score_ignores_enhancement_and_cap() -> None:
    base = {"reaction_rate": 1e9, "helium4_rate": 1e9, "excess_heat_watts": 0.1, "loading_ratio": 0.9}
    low = build_success_odds_margins(**base, enhancement_factor=10.0, log10_enhancement_raw=1.0)
    capped = build_success_odds_margins(
        **base, enhancement_factor=MAX_ENHANCEMENT_FACTOR, log10_enhancement_raw=12.0,
        enhancement_is_saturated=True,
    )
    assert low["discrimination_score"] == pytest.approx(capped["discrimination_score"])
    assert capped["enhancement_residual"]["is_diagnostic_only"] is True
    assert "enhancement_residual" not in capped["discrimination_score_inputs"]


def test_avenue_ranking_band_is_labelled_model_scenario() -> None:
    payload = rank_avenues(pack_ids=["smoke"], n_uq_samples=8, seed=9)
    rows = [row["rate_uq"] for row in payload["avenues"] if row["rate_uq"].get("applied")]
    assert rows
    for row in rows:
        assert row["band_kind"] == "model_scenario_band"
        assert row["band_is_measurement"] is False
        assert row["band_source"] in {"model_rate", "default_band"}
    assert payload["oracle_summary"]["occurrence_anchored"] is False
    assert payload["oracle_summary"]["next_measurement_kind"] == "fixed_list"
