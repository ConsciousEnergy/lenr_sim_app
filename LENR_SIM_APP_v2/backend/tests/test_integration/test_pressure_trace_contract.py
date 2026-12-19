"""Additive Review 06 pressure trace, basis, and schedule provenance on bubble-lattice."""

import pytest
from fastapi.testclient import TestClient


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _payload(**bubble_extra) -> dict:
    bubble = {
        "initial_radius_um": 10.0,
        "driving_pressure_bar": 1.5,
        "frequency_khz": 20.0,
        "ambient_temperature_k": 300.0,
    }
    bubble.update(bubble_extra)
    return {
        "bubble": bubble,
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        "num_cycles": 2,
    }


def _post(payload: dict | None = None) -> dict:
    resp = _client().post("/api/unified/bubble-lattice", json=payload or _payload())
    assert resp.status_code == 200, resp.text
    return resp.json()


def test_pressure_trace_is_aligned_to_the_retained_trajectory() -> None:
    data = _post()
    trajectory = data["collapse_trajectory"]
    trace = data["pressure_trace"]
    assert trace["schema"] == "lenr-pressure-trace-v1"
    assert trace["sample_count"] == trajectory["sample_count"]
    assert trace["time_s"] == trajectory["time_s"]
    assert trace["radius_um"] == trajectory["radius_um"]
    assert trace["min_radius_sample_index"] == trajectory["min_radius_sample_index"]
    assert len(trace["gas_law_pa"]) == trajectory["sample_count"]
    assert len(trace["reporting_proxy_pa"]) == trajectory["sample_count"]
    assert trace["enhancement_input"] is False


def test_pressure_basis_and_schedule_provenance_are_present() -> None:
    data = _post()
    basis = data["pressure_basis"]
    schedule = data["schedule_provenance"]
    assert basis["schema"] == "lenr-pressure-basis-v1"
    assert basis["reporting_proxy"]["enhancement_input"] is True
    assert basis["not_fed_to_enhancement"] is True
    assert schedule["schema"] == "lenr-schedule-provenance-v1"
    assert schedule["phase_names_are_motion_labels"] is False
    assert schedule["timeline_row_count"] == 50
    duration = data["collapse_results"]["time_basis"]["simulated_duration_s"]
    assert schedule["simulated_duration_s"] == duration
    timeline = data["enhancement_timeline"]
    assert len(timeline) == 50
    assert timeline[0]["time_s"] == 0.0
    assert timeline[-1]["time_s"] == duration
    for row in timeline:
        assert row["time_s"] == row["normalized_time"] * duration


def test_timeline_and_peak_still_use_the_reporting_proxy() -> None:
    data = _post()
    first = data["enhancement_timeline"][0]
    trace = data["pressure_trace"]
    assert first["pressure_bar"] == pytest.approx(101325.0 / 1e5)
    assert trace["reporting_proxy_pa"][0] == pytest.approx(101325.0)
    assert trace["gas_law_pa"][0] == pytest.approx(115885.0)
    # Peak reporting pressure stays the proxy ceiling path, not the new series.
    assert "max_pressure_bar" in data["collapse_results"]
    assert data["collapse_results"]["max_pressure_bar"] > 0.0


def test_keller_miksis_response_also_carries_the_trace() -> None:
    data = _post(_payload(bubble_dynamics_mode="keller_miksis"))
    assert data["collapse_results"]["bubble_dynamics"]["mode"] == "keller_miksis"
    assert data["pressure_trace"]["sample_count"] == data["collapse_trajectory"]["sample_count"]
    assert data["pressure_basis"]["gas_law"]["series"] == "gas_law_pa"


def test_existing_bubble_lattice_keys_survive() -> None:
    data = _post()
    assert data["success"] is True
    assert data["contract_version"].endswith("-science-gate-1")
    for field in (
        "collapse_results",
        "peak_conditions",
        "enhancement_timeline",
        "collapse_trajectory",
        "pressure_fields",
        "reaction_rate_engine",
    ):
        assert field in data
    trajectory = data["collapse_trajectory"]
    for key in ("time_s", "radius_um", "wall_velocity_m_s", "min_radius_sample_index"):
        assert key in trajectory
    assert data["enhancement_timeline"][0]["pressure_bar"] == pytest.approx(101325.0 / 1e5)
