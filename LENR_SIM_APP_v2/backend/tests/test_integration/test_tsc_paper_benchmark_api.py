"""Contract tests for the Takahashi TSC paper-benchmark panel API."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def test_get_panel_payload_records_langevin_misses() -> None:
    resp = _client().get("/api/physics/takahashi-tsc-paper-benchmark")
    assert resp.status_code == 200
    data = resp.json()
    assert data["schema_version"] == "takahashi-tsc-paper-benchmark-v1"
    assert data["lenr_proved"] is False
    assert data["q_tsc_default"] is None
    assert data["formation"]["rate_status"] == "not_computable"
    labels = [row["status_label"] for row in data["langevin"]["mismatches"]]
    assert any("recorded miss" in label for label in labels)
    assert all(row["successful_reproduction"] is False for row in data["langevin"]["mismatches"])
    policy = data["langevin"]["land_policy"]
    assert "both force modes" in policy
    assert "EQPET" in policy
    ddee = next(
        row
        for row in data["eqpet"]["mismatches"]
        if row["id"] == "printed_ddee_token_vs_plan_minus_259"
    )
    assert ddee["paper_value"] == "-2.59E+02"
    assert ddee["matched_within_2pct"] is True
    assert "recorded miss" not in ddee["status_label"]
    assert ddee["successful_reproduction"] is False


def test_formation_without_q_tsc_is_not_computable() -> None:
    resp = _client().post("/api/physics/takahashi-tsc-paper-benchmark/formation", json={})
    assert resp.status_code == 200
    data = resp.json()
    assert data["rate_status"] == "not_computable"
    assert data["q_tsc_supplied"] is False


def test_required_rate_needs_epsilon_eta_and_sink() -> None:
    client = _client()
    missing = client.post(
        "/api/physics/takahashi-tsc-paper-benchmark/required-rate",
        json={"power_W": 1.0},
    )
    assert missing.status_code == 422
    ok = client.post(
        "/api/physics/takahashi-tsc-paper-benchmark/required-rate",
        json={
            "power_W": 1.0,
            "deposited_fraction": 1.0,
            "energy_momentum_sink": "host_lattice",
            "per_cluster_yield": 1.0,
        },
    )
    assert ok.status_code == 200
    data = ok.json()
    assert data["q_MeV"] == pytest.approx(47.6)
    assert data["required_formation_rate_s"] == pytest.approx(1.311e11, rel=1e-3)
    assert data["predicted_yield"] is False


def test_simulate_contract_untouched_by_panel() -> None:
    resp = _client().post(
        "/api/unified/simulate",
        json={
            "material": {"host_material": "palladium", "reactant": "deuterium"},
            "environmental": {"temperature": 320.0, "pressure": 101325.0},
            "lattice": {"loading_ratio": 0.9},
            "time_steps": 10,
            "total_time": 1.0,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["contract_version"].endswith("-science-gate-1")
    assert "takahashi-tsc-paper-benchmark" not in data
