"""Bubble-lattice API: time basis, separate KG-RP scenario, opt-in RP/KM comparison (Review 03 M06)."""

import numpy as np
import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _payload(**extra) -> dict:
    return {
        "bubble": {"ambient_temperature_k": 300.0},
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        **extra,
    }


def test_default_response_has_time_basis_and_no_comparison() -> None:
    resp = _client().post("/api/unified/bubble-lattice", json=_payload())
    assert resp.status_code == 200
    body = resp.json()
    assert body["dynamics_comparison"] == {}

    basis = body["collapse_results"]["time_basis"]
    assert basis["simulated_duration_s"] == pytest.approx(100e-6)
    assert basis["drive_period_s"] == pytest.approx(50e-6)
    assert basis["collapse_event_time_s"] == pytest.approx(body["collapse_results"]["collapse_time_us"] * 1e-6)
    assert "simulated_duration_s" in basis["enhancement_timeline_basis"]

    dynamics = body["collapse_results"]["bubble_dynamics"]
    assert dynamics["extrema_basis"] == "output_grid_samples"
    assert 0.0 <= dynamics["peak_wall_speed_time_s"] <= basis["simulated_duration_s"]


def test_kgrp_block_is_a_separate_scenario_with_its_own_inputs() -> None:
    resp = _client().post("/api/unified/bubble-lattice", json=_payload(num_cycles=3))
    kgrp = resp.json()["reaction_rate_engine"]["kgrp"]
    assert kgrp["scenario"] == "kgrp_harmonic_locking_separate"
    assert kgrp["not_main_solver_extrema"] is True
    assert kgrp["inputs"]["simulated_duration_s"] == pytest.approx(3 / 20e3)
    assert kgrp["inputs"]["sound_speed_m_s"] == pytest.approx(1481.0)
    assert kgrp["claim_tier"] == "speculative_exploratory"


def test_kgrp_maps_the_timeline_onto_the_simulated_duration() -> None:
    from app.api.routes.unified_simulation import _kgrp_block_from_timeline

    drive_hz = 20e3
    normalized = np.linspace(0.0, 1.0, 200)
    # Radius oscillating once per drive period across two simulated periods.
    timeline = [
        {"normalized_time": float(x), "radius_um": 10.0 * (1.0 + 0.3 * np.sin(2 * np.pi * 2 * x))}
        for x in normalized
    ]
    block = _kgrp_block_from_timeline(timeline, drive_hz, simulated_duration_s=2 / drive_hz)
    assert block["locking_ratio"] == pytest.approx(1.0, abs=0.05)
    assert block["nearest_integer_harmonic"] == 1
    assert block["is_locked"] is False
    assert block["phase_lock_status"] == "insufficient_evidence"
    assert block["peak_bin_is_diagnostic"] is True


def test_opt_in_comparison_runs_both_models_on_identical_inputs() -> None:
    resp = _client().post("/api/unified/bubble-lattice", json=_payload(include_dynamics_comparison=True))
    assert resp.status_code == 200
    comparison = resp.json()["dynamics_comparison"]
    assert comparison["schema"] == "rp-km-comparison-v1"
    assert comparison["inputs_identical"] is True
    assert set(comparison["models"]) == {"rayleigh_plesset", "keller_miksis"}
    assert comparison["time_basis"]["simulated_duration_s"] == pytest.approx(100e-6)
    for report in comparison["models"].values():
        extrema = report["refinement"][-1]["extrema"]
        assert extrema["min_radius_m"]["value"] > 0.0
        assert "regime" in report["validity"]
        assert "within_validity" in report["validity"]
    switch = comparison["solver_switch"]
    assert "decision_stable" in switch
    assert comparison["synchronized_rate_timeline"]["km_over_rp_integral_ratio"] is not None
    assert comparison["kind"] == "solver_diagnostic"
