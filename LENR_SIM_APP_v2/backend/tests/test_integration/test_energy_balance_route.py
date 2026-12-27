"""Route tests for the thermodynamics energy-balance endpoint."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.physics.non_equilibrium_thermo import EV_TO_J

client = TestClient(app)
# physics_routes is mounted under /api/physics with its own /physics prefix
URL = "/api/physics/physics/thermodynamics/energy-balance"


def test_valid_request_returns_balance():
    response = client.post(URL, json={
        "electrical_input_W": 2.0,
        "reaction_rate": 1e10,
        "energy_per_reaction_MeV": 23.8,
        "temperature_K": 600.0,
        "loading_ratio": 0.8,
        "duration_s": 3.0,
    })
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["total_input"] == pytest.approx(2.0 * 3.0)
    # Requested energy per reaction is used, not a hard-coded 24 MeV
    assert data["nuclear_energy"] == pytest.approx(1e10 * 23.8e6 * EV_TO_J * 3.0)
    # loading_ratio and temperature_K reach the model
    assert data["stored_energy"] == pytest.approx(0.05 * 2.0 * 3.0 * 0.8)
    assert data["dissipated_energy"] == pytest.approx(0.1 * 2.0 * (600.0 / 300.0) * 3.0)
    assert data["metadata"]["model_output"] is True
    assert data["parameters"]["electrical_input_W"] == 2.0
    assert "processing_time_ms" in data["metadata"]


def test_missing_input_power_is_422():
    response = client.post(URL, json={"reaction_rate": 1e10})
    assert response.status_code == 422
    errors = response.json()["detail"]["errors"]
    assert any(err["location"].endswith("electrical_input_W") for err in errors)


def test_negative_input_power_is_422():
    response = client.post(URL, json={"electrical_input_W": -1.0})
    assert response.status_code == 422


def test_overflow_returns_json_safe_response():
    response = client.post(URL, json={"electrical_input_W": 1e300, "duration_s": 1e300})
    assert response.status_code == 200, response.text
    assert response.json()["total_input"] is None


def test_omitted_reaction_rate_is_no_source_control():
    response = client.post(URL, json={"electrical_input_W": 10.0})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["nuclear_energy"] == pytest.approx(0.0)
    assert data["parameters"]["reaction_rate"] == pytest.approx(0.0)
    assert data["metadata"]["source_mode"] == "no_source_control"
