"""API contract for Review 06 versioned enhancement pressure choice."""

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _payload(**extra) -> dict:
    return {
        "bubble": {
            "initial_radius_um": 10.0,
            "driving_pressure_bar": 1.5,
            "frequency_khz": 20.0,
            "ambient_temperature_k": 300.0,
        },
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        "num_cycles": 2,
        **extra,
    }


def test_default_response_keeps_reporting_proxy_enhancement_input() -> None:
    resp = _client().post("/api/unified/bubble-lattice", json=_payload())
    assert resp.status_code == 200
    body = resp.json()
    choice = body["enhancement_pressure_choice"]
    assert choice["schema"] == "lenr-enhancement-pressure-choice-v1"
    assert choice["active"] == "reporting_proxy"
    assert choice["default"] == "reporting_proxy"
    assert choice["is_default"] is True
    assert body["pressure_basis"]["reporting_proxy"]["enhancement_input"] is True
    assert body["pressure_basis"]["gas_law"]["enhancement_input"] is False
    first = body["enhancement_timeline"][0]
    assert first["pressure_bar"] == pytest.approx(101325.0 / 1e5)
    assert first["enhancement_pressure_choice"] == "reporting_proxy"
    assert first["enhancement_pressure_pa"] == pytest.approx(101325.0)
    assert body["peak_conditions"]["enhancement_pressure_choice"] == "reporting_proxy"
    # Display peak remains the reporting-proxy path.
    assert body["collapse_results"]["max_pressure_bar"] > 0.0


def test_gas_law_choice_changes_enhancement_input_not_display_proxy() -> None:
    default = _client().post("/api/unified/bubble-lattice", json=_payload()).json()
    resp = _client().post(
        "/api/unified/bubble-lattice",
        json=_payload(enhancement_pressure_choice="gas_law"),
    )
    assert resp.status_code == 200
    body = resp.json()
    choice = body["enhancement_pressure_choice"]
    assert choice["active"] == "gas_law"
    assert choice["is_default"] is False
    assert body["pressure_basis"]["reporting_proxy"]["enhancement_input"] is False
    assert body["pressure_basis"]["gas_law"]["enhancement_input"] is True

    first = body["enhancement_timeline"][0]
    # Display column stays the reporting proxy.
    assert first["pressure_bar"] == pytest.approx(101325.0 / 1e5)
    assert first["enhancement_pressure_choice"] == "gas_law"
    assert first["enhancement_pressure_pa"] == pytest.approx(115885.0, abs=1.0)
    assert body["peak_conditions"]["enhancement_pressure_choice"] == "gas_law"
    assert body["peak_conditions"]["enhancement_pressure_pa"] == pytest.approx(
        body["pressure_trace"]["gas_law_pa"][
            body["pressure_trace"]["min_radius_sample_index"]
        ],
        rel=1e-6,
    )
    # max_pressure_bar display path unchanged vs default (reporting proxy).
    assert body["collapse_results"]["max_pressure_bar"] == pytest.approx(
        default["collapse_results"]["max_pressure_bar"], rel=1e-12
    )
    # Default timeline pressure_bar unchanged.
    assert first["pressure_bar"] == pytest.approx(
        default["enhancement_timeline"][0]["pressure_bar"], rel=1e-12
    )


def test_unknown_choice_falls_back_to_reporting_proxy() -> None:
    resp = _client().post(
        "/api/unified/bubble-lattice",
        json=_payload(enhancement_pressure_choice="not_a_real_choice"),
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["enhancement_pressure_choice"]["active"] == "reporting_proxy"
    assert body["enhancement_pressure_choice"]["is_default"] is True
