"""Bubble-lattice and simulate carry three named reaction records."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from tests.test_integration.test_time_and_availability_contract import (
    NI_H_REQUEST,
    PD_D_REQUEST,
)


@pytest.fixture(scope="module")
def client() -> TestClient:
    from app.main import app

    return TestClient(app)


def test_pd_d_reference_separates_branch_candidate_and_heat(client: TestClient) -> None:
    data = client.post("/api/unified/bubble-lattice", json=PD_D_REQUEST).json()
    records = data["reaction_identity_records"]
    selected = records["selected_rate_branch"]
    table = records["exploratory_table_candidate"]
    heat = records["hypothetical_heat_scenario"]
    assert selected["reaction_id"] == "D(d,n)He3"
    assert selected["q_value_mev"] == pytest.approx(3.269)
    assert {(row["symbol"], row["A"]) for row in selected["products"]} == {
        ("He", 3),
        ("n", 1),
    }
    primary = table["primary"]
    assert {(row["symbol"], row["A"]) for row in primary["products"]} == {("He", 4)}
    assert primary["energy_mev"] == pytest.approx(23.847)
    assert table["implies_reactant_inventory"] is False
    assert data["transmutation_validation"]["record_role"] == "exploratory_table_candidate"
    assert heat["q_mev"] == pytest.approx(23.8)
    assert heat["is_selected_branch_verdict"] is False
    assert records["candidate_substitution"]["heat_substitution_allowed"] is False
    assert data["open_questions"]["when"]["selected_q_mev"] == pytest.approx(3.269)
    pairing = data["reaction_rate_engine"].get("shell_pairing_branching") or {}
    if pairing:
        assert pairing["claim_tier"] == "speculative_exploratory"
        assert pairing["selected_branch_fit"] is False
    assert data["lenr_proved"] is False if "lenr_proved" in data else True
    assert data["open_questions"]["lenr_proved"] is False


def test_loading_zero_candidate_does_not_imply_inventory(client: TestClient) -> None:
    payload = {**PD_D_REQUEST, "lattice": {**PD_D_REQUEST["lattice"], "loading_ratio": 0.0}}
    data = client.post("/api/unified/bubble-lattice", json=payload).json()
    records = data["reaction_identity_records"]
    assert records["exploratory_table_candidate"]["primary"] is not None
    assert records["exploratory_table_candidate"]["implies_reactant_inventory"] is False
    assert records["selected_rate_branch"]["pair_density_m3"] == pytest.approx(0.0)


def test_ni_h_unsupported_rate_stays_null_beside_cu59_candidate(
    client: TestClient,
) -> None:
    data = client.post("/api/unified/bubble-lattice", json=NI_H_REQUEST).json()
    records = data["reaction_identity_records"]
    selected = records["selected_rate_branch"]
    assert selected["reaction_id"] == "p(p,e+nu)d"
    assert selected["rate_status"] == "unsupported_channel"
    assert selected["rate_per_m3_s"] is None
    assert data["reaction_rate_engine"]["rate"]["rate_per_m3_s"] is None
    primary = records["exploratory_table_candidate"]["primary"]
    assert {(row["symbol"], row["A"]) for row in primary["products"]} == {("Cu", 59)}
    assert records["candidate_substitution"]["product_identity_matches"] is False
    assert data["open_questions"]["when"]["threshold_crossed"] is None
    assert data["open_questions"]["when"]["R_mode_per_m3_s"] is None
    assert data["open_questions"]["when"]["heat_bound_verdict"] == "withheld"


def test_simulate_also_carries_three_records(client: TestClient) -> None:
    payload = {
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "environmental": {"temperature": 320.0, "pressure": 101325.0},
        "lattice": {"loading_ratio": 0.9},
        "time_steps": 10,
        "total_time": 1.0,
    }
    data = client.post("/api/unified/simulate", json=payload).json()
    records = data["reaction_identity_records"]
    assert records["selected_rate_branch"]["reaction_id"] == "D(d,n)He3"
    assert records["exploratory_table_candidate"]["primary"]["energy_mev"] == pytest.approx(
        23.847
    )
    assert records["hypothetical_heat_scenario"]["is_selected_branch_verdict"] is False
    assert data["contract_version"].endswith("-science-gate-1")
