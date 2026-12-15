"""Contract tests for POST /api/physics/consistency-calculator (Review 03 M07)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.integration


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def test_section4_table_endpoint() -> None:
    resp = _client().get("/api/physics/consistency-calculator/section4")
    assert resp.status_code == 200
    data = resp.json()
    assert data["schema_version"] == "consistency-calculator-v1"
    assert data["lenr_proved"] is False
    assert data["predicted_yield"] is False
    assert data["output_kind"] == "conditional_requirement"
    assert data["deposited_fraction"] == 1.0
    assert "full-deposition" in data["deposited_fraction_label"].lower()
    rows = data["rows"]
    assert len(rows) == 4
    assert rows[0]["required_event_rate_s"] == pytest.approx(2.62e8, rel=5e-3)
    assert rows[0]["produced_he4_per_day"] == pytest.approx(2.26e13, rel=5e-3)
    assert rows[2]["required_event_rate_s"] == pytest.approx(2.62e11, rel=5e-3)
    assert rows[3]["required_event_rate_s"] == pytest.approx(2.62e12, rel=5e-3)


def test_inverse_requires_explicit_epsilon_and_sink() -> None:
    client = _client()
    missing_eps = client.post(
        "/api/physics/consistency-calculator",
        json={
            "mode": "inverse",
            "channel_id": "dd_he4_23p85_mev_account",
            "power_W": 1.0,
            "energy_momentum_sink": "host_lattice",
        },
    )
    assert missing_eps.status_code == 422

    missing_sink = client.post(
        "/api/physics/consistency-calculator",
        json={
            "mode": "inverse",
            "channel_id": "dd_he4_23p85_mev_account",
            "power_W": 1.0,
            "deposited_fraction": 1.0,
        },
    )
    assert missing_sink.status_code == 422

    zero_eps = client.post(
        "/api/physics/consistency-calculator",
        json={
            "mode": "inverse",
            "channel_id": "dd_he4_23p85_mev_account",
            "power_W": 1.0,
            "deposited_fraction": 0.0,
            "energy_momentum_sink": "host_lattice",
        },
    )
    assert zero_eps.status_code == 422


def test_inverse_one_watt_full_deposition() -> None:
    resp = _client().post(
        "/api/physics/consistency-calculator",
        json={
            "mode": "inverse",
            "channel_id": "dd_he4_23p85_mev_account",
            "power_W": 1.0,
            "deposited_fraction": 1.0,
            "energy_momentum_sink": "host_lattice",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["schema_version"] == "consistency-calculator-v1"
    assert data["required_event_rate_s"] == pytest.approx(2.62e11, rel=5e-3)
    assert data["produced_he4_per_day"] == pytest.approx(2.26e16, rel=5e-3)
    assert data["q_MeV"] == pytest.approx(23.85)
    assert data["predicted_yield"] is False
    assert data["lenr_proved"] is False
    assert data["energy_momentum_sink"] == "host_lattice"


def test_neutron_branch_rejects_helium_account_q() -> None:
    resp = _client().post(
        "/api/physics/consistency-calculator",
        json={
            "mode": "inverse",
            "channel_id": "dd_n_he3",
            "power_W": 1.0,
            "deposited_fraction": 1.0,
            "energy_momentum_sink": "neutron_escape",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["q_MeV"] == pytest.approx(3.269)
    assert data["q_MeV"] != pytest.approx(23.85)
    assert data["neutron_branch"] is True


def test_forward_keeps_counts_separate() -> None:
    resp = _client().post(
        "/api/physics/consistency-calculator",
        json={
            "mode": "forward",
            "channel_id": "tsc_4d_2he4_47p6_mev",
            "event_rate_s": 1.0e8,
            "deposited_fraction": 0.5,
            "energy_momentum_sink": "host_lattice",
            "duration_s": 10.0,
            "recovery_efficiency": {"He4": 0.5},
            "detection_efficiency": {"He4": 0.2},
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    produced = data["inventory"]["produced"]["He4"]
    recovered = data["inventory"]["recovered"]["He4"]
    detected = data["inventory"]["detected"]["He4"]
    assert produced == pytest.approx(2.0e9)
    assert recovered == pytest.approx(1.0e9)
    assert detected == pytest.approx(2.0e8)
    assert data["q_MeV"] == pytest.approx(47.6)


def test_inverse_formation_rate_via_per_cluster_yield() -> None:
    resp = _client().post(
        "/api/physics/consistency-calculator",
        json={
            "mode": "inverse",
            "channel_id": "tsc_4d_2he4_47p6_mev",
            "deposited_fraction": 1.0,
            "energy_momentum_sink": "host_lattice",
            "power_W": 1.0,
            "per_cluster_yield": 1.0,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["required_formation_rate_s"] == pytest.approx(
        data["required_event_rate_s"], rel=1e-12
    )
    assert data["formation_rate_kind"] == "conditional_requirement"
    assert data["author_speculation_q_tsc"]["is_default"] is False
    assert data["lenr_proved"] is False


def test_channels_list_documents_author_speculation() -> None:
    resp = _client().get("/api/physics/consistency-calculator/channels")
    assert resp.status_code == 200
    data = resp.json()
    assert data["author_speculation_q_tsc"]["is_preset"] is False
    assert data["author_speculation_q_tsc"]["is_default"] is False
    assert data["author_speculation_q_tsc"]["q_tsc_per_mol_Ni_s"] == pytest.approx(6e19)
    assert data["lenr_proved"] is False
