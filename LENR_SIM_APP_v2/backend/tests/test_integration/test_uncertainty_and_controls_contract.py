"""Interval contract, unused-control labels, and observation-window honesty.

These checks lock the 26 December follow-up acceptance numbers. They do not
retune priors, invent coverage evidence, or treat model ranges as laboratory
measurements. ``lenr_proved`` stays false.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.physics_engine.interval_contract import (
    HEADLINE_QUANTITY_ID,
    PROXY_TOTAL_QUANTITY_ID,
)


@pytest.fixture(scope="module")
def client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _reference_payload(**overrides) -> dict:
    payload = {
        "bubble": {
            "initial_radius_um": 10.0,
            "driving_pressure_bar": 0.9,
            "frequency_khz": 20.0,
            "ambient_temperature_k": 300.0,
        },
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {
            "loading_ratio": 0.9,
            "defect_density": 1e16,
            "surface_roughness": 5e-9,
            "grain_size": 50e-9,
            "electrolyte_family": "li",
            "electrolyte_species": "lioh",
            "electrolyte_molarity_mol_l": 0.30,
            "solvent_type": "d2o",
        },
        "electrolyte": {
            "family": "li",
            "species": "lioh",
            "molarity_mol_l": 0.30,
            "solvent_type": "d2o",
        },
        "num_cycles": 2,
        "rate_mode": "two_body",
    }
    payload.update(overrides)
    return payload


def _post(client: TestClient, payload: dict) -> dict:
    response = client.post("/api/unified/bubble-lattice", json=payload)
    assert response.status_code == 200, response.text
    return response.json()


def _uq_payload(**overrides) -> dict:
    payload = _reference_payload()
    payload["include_uncertainty"] = True
    payload["uncertainty_samples"] = 64
    payload["random_seed"] = 12345
    payload.update(overrides)
    return payload


def test_chemistry_moves_headline_not_proxy_band(client: TestClient) -> None:
    cases = [
        (
            {"family": "li", "species": "lioh", "molarity_mol_l": 0.0, "solvent_type": "d2o"},
            38.203,
        ),
        (
            {"family": "li", "species": "lioh", "molarity_mol_l": 0.30, "solvent_type": "d2o"},
            40.429,
        ),
        (
            {"family": "k", "species": "koh", "molarity_mol_l": 0.75, "solvent_type": "h2o"},
            28.796,
        ),
    ]
    bands = []
    headlines = []
    for chemistry, expected in cases:
        payload = _uq_payload()
        payload["electrolyte"] = chemistry
        payload["lattice"] = {
            **payload["lattice"],
            "electrolyte_family": chemistry["family"],
            "electrolyte_species": chemistry["species"],
            "electrolyte_molarity_mol_l": chemistry["molarity_mol_l"],
            "solvent_type": chemistry["solvent_type"],
        }
        body = _post(client, payload)
        headline = body["peak_conditions"]["enhancement_factor"]
        headlines.append(headline)
        assert headline == pytest.approx(expected, rel=1e-4, abs=5e-3)
        total = body["collapse_uncertainty"]["mechanisms"]["total"]
        interval = total["credible_interval"]
        bands.append((interval["p05"], interval["p50"], interval["p95"]))
        assert body["quantity_identity"]["quantity_id"] == HEADLINE_QUANTITY_ID
        assert total["quantity_id"] == PROXY_TOTAL_QUANTITY_ID
        assert total["quantity_id"] != body["quantity_identity"]["quantity_id"]
        assert total["joinable_to_headline_enhancement"] is False
        assert body["quantity_identity"]["has_attached_collapse_proxy_band"] is False
        assert total["scope"] == "conditional_proxy"
        assert total["coverage_evidence"] == {}
        temp_est = body["collapse_results"]["quantity_identity"]["max_temperature_k"]
        temp_band = body["collapse_uncertainty"]["observables"]["peak_temperature_k"]
        assert temp_est["quantity_id"] == temp_band["quantity_id"]
        assert temp_est["model_id"] == temp_band["model_id"]
        assert temp_est["run_id"] == temp_band["run_id"] == body["run_id"]

    assert headlines[0] != pytest.approx(headlines[1])
    assert headlines[1] != pytest.approx(headlines[2])
    assert bands[0] == pytest.approx(bands[1])
    assert bands[1] == pytest.approx(bands[2])
    assert bands[0][0] == pytest.approx(27.686, rel=1e-4, abs=5e-3)
    assert bands[0][2] == pytest.approx(45.202, rel=1e-4, abs=5e-3)


def test_requested_512_records_used_256_and_blank_seed(client: TestClient) -> None:
    payload = _reference_payload()
    payload["include_uncertainty"] = True
    payload["uncertainty_samples"] = 512
    payload["random_seed"] = None
    body = _post(client, payload)
    inputs = body["collapse_uncertainty"]["inputs"]
    assert inputs["requested_draws"] == 512
    assert inputs["used_draws"] == 256
    assert inputs["n_samples"] == 256
    assert inputs["seed"] == 20260808
    band = body["collapse_uncertainty"]["observables"]["peak_temperature_k"]
    assert band["requested_draws"] == 512
    assert band["used_draws"] == 256
    assert band["seed"] == 20260808
    assert band["coverage_evidence"] == {}


@pytest.mark.parametrize(
    "lattice_update",
    [
        {"defect_density": 0.0},
        {"defect_density": 1e14},
        {"defect_density": 1e18},
        {"grain_size": 10e-9},
        {"grain_size": 500e-9},
        {"surface_roughness": 0.1e-9},
        {"surface_roughness": 100e-9},
    ],
)
def test_unused_controls_keep_identical_bubble_lattice_json(
    client: TestClient, lattice_update: dict
) -> None:
    reference = _post(client, _reference_payload())
    payload = _reference_payload()
    payload["lattice"] = {**payload["lattice"], **lattice_update}
    varied = _post(client, payload)
    assert varied == reference
    deps = reference["model_dependencies"]["controls"]
    assert deps["defect_density"]["flat_reason"] == "inactive"
    assert deps["grain_size"]["status"] == "unused"
    assert deps["surface_roughness"]["flat_reason"] == "inactive"


def test_solvent_change_is_not_an_isotope_comparison(client: TestClient) -> None:
    d2o = _post(client, _reference_payload())
    payload = _reference_payload()
    payload["electrolyte"] = {**payload["electrolyte"], "solvent_type": "h2o"}
    payload["lattice"] = {**payload["lattice"], "solvent_type": "h2o"}
    h2o = _post(client, payload)
    assert h2o["peak_conditions"]["enhancement_factor"] == pytest.approx(
        d2o["peak_conditions"]["enhancement_factor"]
    )
    assert h2o["pressure_fields"] != d2o["pressure_fields"]
    vapor = h2o["pressure_fields"]["vapor"]
    assert vapor["temperature_k"] == pytest.approx(300.0)
    assert "IAPWS" in vapor["reference_source"]
    assert d2o["pressure_fields"]["vapor"]["value_pa"] is None
    assert "d2o" in d2o["pressure_fields"]["vapor"]["status"]


def test_cycle_count_names_the_observation_window(client: TestClient) -> None:
    two = _post(client, _reference_payload())
    four_payload = _reference_payload()
    four_payload["num_cycles"] = 4
    four = _post(client, four_payload)
    two_rate = two["reaction_rate_engine"]["rate"]["rate_per_m3_s"]
    four_rate = four["reaction_rate_engine"]["rate"]["rate_per_m3_s"]
    assert two_rate == pytest.approx(1.011e-213, rel=5e-3)
    assert four_rate == pytest.approx(6.450e-203, rel=5e-3)
    assert two["rate_observation_window"]["num_cycles"] == 2
    assert four["rate_observation_window"]["num_cycles"] == 4
    assert two["rate_observation_window"]["simulated_duration_s"] != pytest.approx(
        four["rate_observation_window"]["simulated_duration_s"]
    )
    assert "observation window" in two["rate_observation_window"]["cycle_count_note"]
    assert two["rate_observation_window"]["startup_maximum"]["kind"].startswith("first_cycle")
    assert two["rate_observation_window"]["per_cycle_statistic"]["cycles"]
    assert two["rate_observation_window"]["integrated_count"]["kind"] == "expected_events"


def test_amplitude_sensitivity_is_labelled_numerical(client: TestClient) -> None:
    rates = []
    for amplitude in (0.891, 0.900, 0.909):
        payload = _reference_payload()
        payload["bubble"] = {**payload["bubble"], "driving_pressure_bar": amplitude}
        body = _post(client, payload)
        rates.append(body["reaction_rate_engine"]["rate"]["rate_per_m3_s"])
        note = body["rate_observation_window"]["amplitude_sensitivity_note"]
        assert "numerical sensitivity" in note
        assert "not detectable production" in note
        assert body["rate_observation_window"]["negligible_extrapolated_rate"] is True
    assert rates[0] == pytest.approx(7.952e-216, rel=5e-3)
    assert rates[1] == pytest.approx(1.011e-213, rel=5e-3)
    assert rates[2] == pytest.approx(2.191e-211, rel=5e-3)
