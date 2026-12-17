"""Opt-in KM wall-term study on the bubble-lattice API (Review 06 §03)."""

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _payload(**extra) -> dict:
    return {
        "bubble": {
            "ambient_temperature_k": 300.0,
            "driving_pressure_bar": 0.1,
            "bubble_dynamics_mode": "keller_miksis",
        },
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        **extra,
    }


def test_default_response_omits_km_wall_term_study() -> None:
    resp = _client().post("/api/unified/bubble-lattice", json=_payload())
    assert resp.status_code == 200
    body = resp.json()
    assert body.get("km_wall_term_study") == {}


def test_opt_in_km_wall_term_study_reports_rank_exchange() -> None:
    resp = _client().post(
        "/api/unified/bubble-lattice",
        json=_payload(include_km_wall_term_study=True),
    )
    assert resp.status_code == 200
    study = resp.json()["km_wall_term_study"]
    assert study["schema"] == "km-wall-term-study-v1"
    assert study["opt_in"] is True
    assert study["production_derivative"] == "gas_term_only"
    assert study["local_troughs"]["rank_exchange"] is True
    assert study["local_troughs"]["gas_only"]["deeper"] == "second"
    assert study["local_troughs"]["wall_terms"]["deeper"] == "first"
    assert study["high_c_limit"]["passes"] is True
    assert study["central_difference"]["max_relative_error"] < 1e-8
    assert study["mach_gate"]["rejects_abs_mach_ge_threshold"] is True
    assert "cannot choose a physically superior model without data" in study["note"]
    # Production path is unchanged: default mode reporting stays intact.
    assert resp.json()["collapse_results"]["bubble_dynamics"]["mode"] == "keller_miksis"
