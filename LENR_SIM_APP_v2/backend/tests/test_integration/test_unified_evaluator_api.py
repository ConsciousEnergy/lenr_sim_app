"""Review 03 P0-01 / P1-06 through the API: one evaluator and model ID for point, UQ and observable."""

import math

from fastapi.testclient import TestClient


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _simulate_full(**extra) -> dict:
    payload = {
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "environmental": {"temperature": 380.0},
        "lattice": {"loading_ratio": 0.9},
        "time_steps": 10,
        "total_time": 1.0,
        "include_uncertainty": True,
        "uncertainty_samples": 32,
        "random_seed": 12345,
        **extra,
    }
    resp = _client().post("/api/unified/simulate", json=payload)
    assert resp.status_code == 200
    return resp.json()


def _simulate(**extra) -> dict:
    return _simulate_full(**extra)["reaction_rate_engine"]


def test_point_carries_model_id_log_rate_and_bare_reference() -> None:
    block = _simulate(include_uncertainty=False)
    rate, bare = block["rate"], block["bare_reference"]
    assert rate["model"]["scenario_class"] == "enhanced_scenario"
    assert bare["model"]["scenario_class"] == "bare_reference"
    assert rate["model_id"] != bare["model_id"]
    assert rate["provenance"]["energy_distribution"] == "maxwellian_sigmav"
    assert rate["rate_per_m3_s"] > 0.0
    assert rate["provenance"]["rate_value_status"] == "finite"
    enhancement = rate["provenance"]["enhancement"]
    expected = bare["provenance"]["log10_rate_per_m3_s"] + math.log10(enhancement)
    assert math.isclose(rate["provenance"]["log10_rate_per_m3_s"], expected, abs_tol=1e-9)


def test_two_body_default_uncertainty_is_not_run_without_case_priors() -> None:
    block = _simulate()
    assert block["uncertainty"]["reason"] == "no_case_specific_priors"
    assert "two_body_screening_shift_scan_v1" in block["uncertainty"]["available_scenarios"]
    assert "exploratory_uncertainty" not in block


def test_shift_scan_is_exploratory_and_never_attached_to_the_point() -> None:
    block = _simulate(uncertainty_scenario="two_body_screening_shift_scan_v1")
    uq, expl = block["uncertainty"], block["exploratory_uncertainty"]
    assert uq["reason"] == "scenario_model_differs_from_point"
    assert "credible_interval" not in uq
    assert expl["model_id"] != block["rate"]["model_id"]
    assert "screening=constant_energy_shift" in expl["model_id"]
    assert expl["claim_tier"] == "speculative_exploratory"
    assert expl["scenario"]["priors"][0]["support"] == [250.0, 18000.0]


def test_same_model_scenario_reports_the_point_model_id() -> None:
    block = _simulate(uncertainty_scenario="two_body_enhancement_band_scan_v1")
    uq = block["uncertainty"]
    assert uq["model_id"] == block["rate"]["model_id"]
    assert uq["varied_parameters"] == ["enhancement"]
    assert uq["log10_credible_interval"]["p50"] is not None


def test_legacy_broad_scan_request_is_rejected() -> None:
    block = _simulate(uncertainty_scenario="two_body_broad_scan_legacy_v1")
    assert block["uncertainty"]["reason"] == "duplicated_factor"
    names = {d["name"] for d in block["exploratory_uncertainty"]["duplicates"]}
    assert "screening" in names


def test_trapped_state_default_uncertainty_is_not_run_without_case_priors() -> None:
    block = _simulate(rate_mode="trapped_state")
    uq = block["uncertainty"]
    assert uq["reason"] == "no_case_specific_priors"
    assert "exploratory_uncertainty" not in block
    assert "trapped_state_exploratory_scan_v1" in uq["available_scenarios"]


def test_three_body_default_uncertainty_is_not_run_without_case_priors() -> None:
    block = _simulate(rate_mode="three_body")
    uq = block["uncertainty"]
    assert uq["reason"] == "no_case_specific_priors"
    assert "exploratory_uncertainty" not in block


def test_trapped_state_uncertainty_uses_case_inputs() -> None:
    block = _simulate(
        rate_mode="trapped_state",
        geometry_mode="fcc_tetrahedral",
        p_4_occupation=0.05,
        uncertainty_scenario="trapped_state_exploratory_scan_v1",
    )
    uq = block["uncertainty"]
    assert uq["model_id"] == block["rate"]["model_id"]
    assert "separation=fcc_tetrahedral" in uq["model_id"] and "p_occ=supplied" in uq["model_id"]
    assert uq["inapplicable_priors"] == ["trap_separation_m"]
    assert block["two_body_reference"]["model_id"] != block["bare_reference"]["model_id"]


def test_uncertainty_vary_holds_other_priors_at_the_point() -> None:
    block = _simulate(
        rate_mode="trapped_state",
        uncertainty_scenario="trapped_state_exploratory_scan_v1",
        uncertainty_vary=["fusion_probability"],
    )
    uq = block["uncertainty"]
    assert uq["varied_parameters"] == ["fusion_probability"]
    assert set(uq["held_parameters"]) == {"trap_separation_m", "cluster_lifetime_s"}


def test_uncertainty_payload_carries_the_p1_07_audit() -> None:
    uq = _simulate(
        rate_mode="trapped_state",
        uncertainty_scenario="trapped_state_exploratory_scan_v1",
        experimental_band=[1e10, 1e12],
    )["uncertainty"]
    assert uq["status"] == "computed"
    assert uq["counts"]["attempted"] == uq["counts"]["valid"] == uq["n_samples"] == 32
    assert uq["likelihood"]["status"] == "applied" and uq["likelihood"]["effective_sample_size"] >= 1.0
    assert set(uq["prior_credible_interval"]) == set(uq["credible_interval"])
    assert uq["log_rate_correlation"]["not_sobol_indices"] is True
    assert uq["sensitivity"] == uq["log_rate_correlation"]["scores"]
    assert set(uq["uncertainty_components"]) == {"parameter", "measurement", "discretization", "model_structure"}
    assert uq["audit"]["seed"] == 12345


def test_bubble_lattice_point_uses_the_enhancement_directly() -> None:
    payload = {
        "bubble": {"initial_radius_um": 10.0, "driving_pressure_bar": 1.5,
                   "frequency_khz": 20.0, "ambient_temperature_k": 298.0},
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        "num_cycles": 2,
        "include_uncertainty": True,
        "uncertainty_samples": 16,
    }
    resp = _client().post("/api/unified/bubble-lattice", json=payload)
    assert resp.status_code == 200
    block = resp.json()["reaction_rate_engine"]
    assert block["inputs"]["enhancement"] == max(block["inputs"]["peak_enhancement"], 1.0)
    assert block["rate"]["provenance"]["enhancement"] == block["inputs"]["enhancement"]
    assert block["rate"]["provenance"]["log10_rate_per_m3_s"] is not None
    assert block["uncertainty"]["reason"] == "no_case_specific_priors"


def test_legacy_observable_reaction_rate_reports_its_model() -> None:
    body = _simulate_full(include_uncertainty=False)
    observed = body["observables"]["reaction_rate"]
    model = body["observables_provenance"]["reaction_rate"]
    assert model["observable"] == "observables.reaction_rate"
    assert model["rate_per_m3_s"] == observed
    assert model["energy_distribution"] == "maxwellian_sigmav"
    assert "factors=legacy_enhancement_ex_screening" in model["model_id"]
    assert model["model_id"].endswith("|dag=flagged")
    assert [d["name"] for d in model["model"]["dag_duplicates"]] == ["interface_field"]
    assert math.isclose(model["log10_rate_per_m3_s"], math.log10(observed), abs_tol=1e-9)
    assert model["model_id"] != body["reaction_rate_engine"]["rate"]["model_id"]
