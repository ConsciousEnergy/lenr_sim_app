"""Contract tests for the measured excess-power residual route."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.physics.measured_excess_power import measured_excess_power

client = TestClient(app)
URL = "/api/physics/physics/thermodynamics/excess-power"


def test_measured_example_returns_0_60_w() -> None:
    response = client.post(
        URL,
        json={
            "measured_output_W": 11.0,
            "electrical_input_W": 10.0,
            "chemical_power_W": 0.4,
            "measurement_uncertainty_W": 0.2,
        },
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["excess_power_W"] == pytest.approx(0.60)
    assert data["input_power_W"] == pytest.approx(10.0)
    assert data["output_power_W"] == pytest.approx(11.0)
    assert data["chemical_power_W"] == pytest.approx(0.4)
    assert data["statistical_significance_sigma"] == pytest.approx(3.0)
    assert data["is_significant"] is False
    assert data["metadata"]["lenr_proved"] is False
    assert data["metadata"]["not_discovery_claim"] is True


def test_negative_residual_is_preserved() -> None:
    response = client.post(
        URL,
        json={
            "measured_output_W": 9.0,
            "electrical_input_W": 10.0,
            "chemical_power_W": 0.0,
            "measurement_uncertainty_W": 0.2,
        },
    )
    assert response.status_code == 200, response.text
    assert response.json()["excess_power_W"] == pytest.approx(-1.0)


def test_helper_matches_route_identity() -> None:
    result = measured_excess_power(
        measured_output_W=11.0,
        electrical_input_W=10.0,
        chemical_power_W=0.4,
        measurement_uncertainty_W=0.2,
    )
    assert result.excess_power_W == pytest.approx(0.60)
    assert result.statistical_significance == pytest.approx(3.0)
