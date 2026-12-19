"""Additive ``pressure_fields`` block on the bubble-lattice response (Review 03 M05)."""

from fastapi.testclient import TestClient


def _post(bubble_extra: dict, electrolyte: dict | None = None) -> dict:
    from app.main import app

    payload = {
        "bubble": {
            "initial_radius_um": 10.0,
            "driving_pressure_bar": 2.0,
            "frequency_khz": 20.0,
            "ambient_temperature_k": 500.0,
            **bubble_extra,
        },
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        "num_cycles": 2,
    }
    if electrolyte is not None:
        payload["electrolyte"] = electrolyte
    resp = TestClient(app).post("/api/unified/bubble-lattice", json=payload)
    assert resp.status_code == 200, resp.text
    return resp.json()


def test_default_request_reports_phase_unknown_and_separate_fields() -> None:
    body = _post({})
    fields = body["pressure_fields"]
    assert fields["acoustic_amplitude"]["pa"] == 2.0e5
    assert fields["static_absolute"]["solver_pa"] == 101325.0
    assert fields["static_absolute"]["declared_pa"] is None
    assert fields["temperature_reference"]["value_k"] == 500.0
    assert fields["phase"]["classification"] == "unknown"


def test_h2o_declared_request_classifies_against_saturation() -> None:
    body = _post(
        {"static_pressure_bar": 50.0, "temperature_scope": "liquid"},
        {"solvent_type": "h2o"},
    )
    fields = body["pressure_fields"]
    assert fields["vapor"]["value_pa"] / 1e5 > 26.3
    assert fields["phase"]["classification"] == "liquid_above_saturation"


def test_pressure_fields_do_not_change_collapse_numbers() -> None:
    plain = _post({})
    declared = _post({"static_pressure_bar": 50.0, "temperature_scope": "both"})
    assert plain["collapse_results"]["max_pressure_bar"] == declared["collapse_results"]["max_pressure_bar"]
    assert plain["collapse_results"]["min_radius_um"] == declared["collapse_results"]["min_radius_um"]
