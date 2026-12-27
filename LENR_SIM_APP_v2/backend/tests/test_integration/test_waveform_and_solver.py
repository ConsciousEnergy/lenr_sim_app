"""Waveform decisions follow solver extrema; short KG-RP traces stay unlocked."""

import pytest
from fastapi.testclient import TestClient

from app.physics_engine.rp_km_comparison import KM_AUTO_MACH_THRESHOLD
from app.physics_engine.waveform_decision import NOMINAL_RP_KM_MIN_GAP_UM

pytestmark = pytest.mark.integration


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _pd_d_payload(**bubble) -> dict:
    body = {
        "bubble": {
            "ambient_temperature_k": 300.0,
            "driving_pressure_bar": 0.9,
            "initial_radius_um": 10.0,
            "frequency_khz": 20.0,
            **bubble,
        },
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        "num_cycles": 2,
    }
    return body


def test_reference_timeline_minimum_cannot_override_solver_minimum() -> None:
    body = _client().post("/api/unified/bubble-lattice", json=_pd_d_payload()).json()
    collapse = body["collapse_results"]
    decision = collapse["waveform_decision"]
    timeline = body["enhancement_timeline"]
    timeline_min = min(timeline, key=lambda row: row["radius_um"])

    assert len(timeline) == 50
    assert timeline_min["radius_um"] == pytest.approx(8.44963, rel=1e-5)
    assert timeline_min["time_s"] == pytest.approx(61.22449e-6, rel=1e-5)
    assert collapse["min_radius_um"] == pytest.approx(8.17916, rel=1e-5)
    assert collapse["collapse_time_us"] == pytest.approx(61.05251, rel=1e-5)
    assert decision["timeline_can_decide"] is False
    assert decision["scientific_min_follows"] == "resolved_solver_extrema"
    assert decision["product_min_follows"] == "production_output_grid"
    assert decision["production"]["min_radius_um"] == pytest.approx(collapse["min_radius_um"])
    assert decision["resolved"]["min_radius_um"] == pytest.approx(8.17916, rel=1e-4)
    assert decision["timeline"]["min_radius_um"] == pytest.approx(timeline_min["radius_um"])
    assert decision["sampling_gap_um"] == pytest.approx(0.27046, rel=1e-3)
    assert decision["sampling_gap_um"] > NOMINAL_RP_KM_MIN_GAP_UM
    assert decision["sampling_gap_exceeds_nominal_rp_km_min_gap"] is True
    assert collapse["min_radius_um"] != pytest.approx(timeline_min["radius_um"], rel=1e-4)
    assert collapse["compression_readout"]["kind"] == "initial_radius_over_minimum"
    assert collapse["compression_readout"]["label"] == "initial radius / minimum"
    assert collapse["compression_readout"]["resolution"] == "production_output_grid"
    assert decision["lenr_proved"] is False
    assert "does not validate a nuclear rate" in decision["note"]


@pytest.mark.parametrize("num_cycles", [1, 2, 3, 4])
def test_short_kgrp_traces_return_insufficient_evidence(num_cycles: int) -> None:
    payload = _pd_d_payload()
    payload["num_cycles"] = num_cycles
    kgrp = _client().post("/api/unified/bubble-lattice", json=payload).json()[
        "reaction_rate_engine"
    ]["kgrp"]
    assert kgrp["inputs"]["sample_count"] == 50
    assert kgrp["locking_ratio"] == pytest.approx(0.98, abs=0.01)
    assert kgrp["is_locked"] is False
    assert kgrp["phase_lock_status"] == "insufficient_evidence"
    assert kgrp["peak_bin_is_diagnostic"] is True
    assert kgrp["compression_readout"]["kind"] == "sampled_maximum_over_sampled_minimum"
    assert kgrp["compression_readout"]["label"] == "sampled maximum / sampled minimum"
    assert "endpoint_conventions" in kgrp["evidence_checks"]
    assert "trace_length" in kgrp["evidence_checks"]
    assert "unresolved_nearby_tones" in kgrp["evidence_checks"]
    assert "forced_periodic_motion" in kgrp["evidence_checks"]
    assert "drifting_phase" in kgrp["evidence_checks"]
    assert kgrp["evidence_checks"]["zero_padded_fourier_display"][
        "zero_padding_establishes_lock"
    ] is False


def test_high_drive_pd_d_and_ni_h_stay_diagnostic_outside_declared_regimes() -> None:
    pd = _client().post(
        "/api/unified/bubble-lattice",
        json={
            "bubble": {"ambient_temperature_k": 300.0, "driving_pressure_bar": 4.0},
            "material": {"host_material": "palladium", "reactant": "deuterium"},
            "lattice": {"loading_ratio": 0.9},
        },
    ).json()["collapse_results"]
    ni = _client().post(
        "/api/unified/bubble-lattice",
        json={
            "bubble": {
                "initial_radius_um": 8.3,
                "driving_pressure_bar": 2.0,
                "frequency_khz": 25.0,
                "ambient_temperature_k": 500.0,
            },
            "material": {"host_material": "nickel", "reactant": "hydrogen"},
            "lattice": {"loading_ratio": 0.85},
            "num_cycles": 2,
        },
    ).json()["collapse_results"]

    assert KM_AUTO_MACH_THRESHOLD == 0.3
    assert pd["bubble_dynamics"]["km_auto_selected"] is True
    assert pd["collapse_extrema_readout"]["resolved"]["validity"]["within_validity"] is False
    assert pd["collapse_extrema_readout"]["kind"] == "model_output"
    assert pd["waveform_decision"]["timeline_can_decide"] is False
    assert ni["collapse_extrema_readout"]["resolved"]["validity"]["within_validity"] is False
    assert ni["waveform_decision"]["lenr_proved"] is False
