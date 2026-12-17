"""Opt-in zero-drive initial-state diagnostic on the bubble-lattice API."""

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.api.routes.unified_simulation import BubbleConfig
from app.physics_engine.initial_state import (
    DIAGNOSTIC_SCHEMA,
    HTTP_DRIVING_PRESSURE_FLOOR_BAR,
)

pytestmark = pytest.mark.integration


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _payload(**extra) -> dict:
    return {
        "bubble": {
            "ambient_temperature_k": 300.0,
            "driving_pressure_bar": 0.1,
        },
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        **extra,
    }


def test_default_response_omits_zero_drive_diagnostic() -> None:
    resp = _client().post("/api/unified/bubble-lattice", json=_payload())
    assert resp.status_code == 200
    body = resp.json()
    assert body.get("zero_drive_diagnostic") == {}


def test_opt_in_zero_drive_diagnostic_reports_three_cases() -> None:
    resp = _client().post(
        "/api/unified/bubble-lattice",
        json=_payload(include_zero_drive_diagnostic=True),
    )
    assert resp.status_code == 200
    body = resp.json()
    diagnostic = body["zero_drive_diagnostic"]
    assert diagnostic["schema"] == DIAGNOSTIC_SCHEMA
    assert diagnostic["engine_only"] is True
    assert diagnostic["acoustic_amplitude_pa"] == 0.0
    assert diagnostic["http_driving_pressure_floor_bar"] == HTTP_DRIVING_PRESSURE_FLOOR_BAR
    assert diagnostic["http_floor_unchanged"] is True

    cases = diagnostic["cases"]
    assert cases["no_field"]["net_drive_pa"] == pytest.approx(0.0, abs=1e-6)
    assert cases["shipped_state"]["net_drive_pa"] == pytest.approx(44270.94, abs=0.05)
    assert cases["rebalanced_gas_inventory"]["net_drive_pa"] == pytest.approx(0.0, abs=1e-6)
    assert diagnostic["field_assumptions"]["scaling"]["label"] == "code_assumption"
    assert diagnostic["field_assumptions"]["sign"]["label"] == "code_assumption"
    assert diagnostic["field_assumptions"]["permittivity"]["label"] == "code_assumption"
    # Production run still used the HTTP-legal drive; diagnostic is additive.
    assert body["collapse_results"]["bubble_dynamics"]["mode"] in (
        "rayleigh_plesset",
        "keller_miksis",
    )


def test_http_rejects_zero_drive_amplitude() -> None:
    """True Pa = 0 remains rejected on the public request model."""
    assert HTTP_DRIVING_PRESSURE_FLOOR_BAR == pytest.approx(0.1)
    with pytest.raises(ValidationError):
        BubbleConfig(driving_pressure_bar=0.0)
    resp = _client().post(
        "/api/unified/bubble-lattice",
        json=_payload(bubble={"driving_pressure_bar": 0.0, "ambient_temperature_k": 300.0}),
    )
    assert resp.status_code == 422
