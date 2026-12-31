"""Tests for the lenr-run-export-v1 reproducibility envelope (Phase 10)."""

from app.physics_engine.run_export import build_run_export, SCHEMA_VERSION


def _results() -> dict:
    return {
        "reaction_rate_engine": {
            "rate": {
                "mode": "trapped_state",
                "claim_tier": "speculative_exploratory",
                "references": ["takahashi2016", "floquetwkb2026"],
            },
            "uncertainty": {
                "interval_kind": "posterior_credible",
                "credible_interval": {"p05": 1.0, "p50": 2.0, "p95": 3.0},
                "n_samples": 256,
                "seed": 11,
                "references": ["takahashi2016", "raiola2002"],
            },
            "shell_pairing_branching": {
                "claim_tier": "speculative_exploratory",
                "references": ["nguyen2026"],
            },
        },
        "uncertainty_interval": {"low": 0.5, "high": 5.0},
    }


def test_envelope_has_schema_and_required_metadata() -> None:
    env = build_run_export(
        simulation_parameters={"temperature": 320.0, "rate_mode": "trapped_state"},
        results=_results(),
        environment="test",
        seed=11,
        model_version="v0.3.6-beta",
    )
    assert env["schema_version"] == SCHEMA_VERSION
    assert env["environment"] == "test"
    assert "exported_at" in env
    assert env["simulation_parameters"]["temperature"] == 320.0
    assert env["results"]


def test_envelope_aggregates_unique_citations() -> None:
    env = build_run_export(
        simulation_parameters={}, results=_results(), seed=1,
        extra_citations=["mulnix2026", "takahashi2016"],
    )
    cites = env["citations"]
    # Deduplicated across rate, uncertainty, branching, and extras.
    assert cites.count("takahashi2016") == 1
    assert "nguyen2026" in cites
    assert "mulnix2026" in cites
    assert "floquetwkb2026" in cites


def test_envelope_records_seed_and_claim_tiers() -> None:
    env = build_run_export(simulation_parameters={}, results=_results(), seed=11)
    assert env["reproducibility"]["seed"] == 11
    assert env["reproducibility"]["deterministic"] is True
    assert "speculative_exploratory" in env["claim_tiers_present"]
    assert env["uncertainty"]["interval_kind"] == "posterior_credible"


def test_deterministic_flag_false_when_no_seed() -> None:
    env = build_run_export(simulation_parameters={}, results={}, seed=None)
    assert env["reproducibility"]["deterministic"] is False
    assert env["citations"] == []


def test_envelope_includes_experiment_template_stub_and_run_metadata() -> None:
    env = build_run_export(
        simulation_parameters={
            "enabled_theories": ["widom_larsen", "null_recombination"],
            "experiment_template_id": "pd_d_electrolysis_stub",
        },
        results=_results(),
        seed=7,
        model_version="0.3.8-beta",
    )
    assert env["experiment_template_id"] == "pd_d_electrolysis_stub"
    assert env["enabled_theories"] == ["widom_larsen", "null_recombination"]
    assert env["reproducibility"]["solver_seeds"]["random_seed"] == 7
    assert env["conservation_q_audit"]["status"] == "stub"
    assert env["provenance"]["experiment_template_id"] == "pd_d_electrolysis_stub"
    assert "claim_tiers_present" in env["provenance"]


def test_conservation_q_audit_uses_reaction_identity_records() -> None:
    env = build_run_export(
        simulation_parameters={},
        results={
            "reaction_identity_records": {
                "selected_rate_branch": {
                    "reaction_id": "D(d,n)He3",
                    "q_value_mev": 3.269,
                    "q_source": "endf",
                    "rate_status": "computed",
                },
                "hypothetical_heat_scenario": {
                    "scenario_id": "dd_he4_23p8",
                    "q_mev": 23.8,
                    "recovery_fraction_eta": 1.0,
                    "eta_min": 0.0,
                    "eta_max": 1.0,
                },
            }
        },
    )
    audit = env["conservation_q_audit"]
    assert audit["status"] == "from_reaction_identity_records"
    assert audit["selected_reaction_id"] == "D(d,n)He3"
    assert audit["selected_q_mev"] == 3.269
    assert audit["heat_scenario_q_mev"] == 23.8
    assert audit["lenr_proved"] is False
