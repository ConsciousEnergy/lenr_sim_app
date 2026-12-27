"""Review 03 P0-02: Pd-D -> Ni-H -> Pd-D round trip through the API surfaces.

The reaction identity must follow the loaded isotope through the bubble-lattice
response, its timeline, the screening provenance, the stream frames and the
``lenr-run-export-v1`` envelope, and switching back to Pd-D must reproduce the
first Pd-D run exactly (no state leaks between systems).
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

SYSTEMS = [("palladium", "deuterium"), ("nickel", "hydrogen"), ("palladium", "deuterium")]
EXPECTED = {
    "deuterium": ("D", "D(d,n)He3", "computed"),
    "hydrogen": ("H", "p(p,e+nu)d", "unsupported_channel"),
}


@pytest.fixture(scope="module")
def client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _bubble_payload(host: str, reactant: str) -> dict:
    return {
        "bubble": {
            "initial_radius_um": 9.99,
            "driving_pressure_bar": 1.5,
            "frequency_khz": 20.0,
            "ambient_temperature_k": 300.0,
        },
        "material": {"host_material": host, "reactant": reactant},
        "lattice": {"loading_ratio": 0.9, "defect_density": 1e16, "surface_roughness": 5e-9},
        "num_cycles": 1,
    }


def _simulate_payload(host: str, reactant: str) -> dict:
    return {
        "material": {"host_material": host, "reactant": reactant},
        "environmental": {"temperature": 320.0, "pressure": 101325.0},
        "lattice": {"loading_ratio": 0.9},
        "time_steps": 10,
        "total_time": 1.0,
        "random_seed": 7,
    }


def _assert_identity(spec: dict, host: str, reactant: str) -> None:
    isotope, reaction_id, rate_status = EXPECTED[reactant]
    assert spec["host_material"].lower() == host
    assert spec["requested_reactant"] == reactant
    assert spec["loaded_isotope"] == isotope
    assert spec["reaction_id"] == reaction_id
    assert spec["rate_status"] == rate_status
    assert spec["channel_selected_by"] == "loaded_isotope"


def test_bubble_lattice_round_trip(client: TestClient) -> None:
    runs = []
    for host, reactant in SYSTEMS:
        resp = client.post("/api/unified/bubble-lattice", json=_bubble_payload(host, reactant))
        assert resp.status_code == 200, resp.text
        data = resp.json()
        _assert_identity(data["reaction_spec"], host, reactant)
        reaction_id = EXPECTED[reactant][1]
        assert {row["reaction_id"] for row in data["enhancement_timeline"]} == {reaction_id}
        screening = data["collapse_results"]["mechanism_provenance"]["screening"]
        assert screening["reaction_id"] == reaction_id
        assert screening["reaction_source"] == "reaction_spec"
        assert data["reaction_rate_engine"]["rate"]["rate_status"] == EXPECTED[reactant][2]
        runs.append(data)

    first, ni_h, last = runs
    compared = ("reaction_spec", "enhancement_timeline", "reaction_rate_engine", "collapse_results")
    for key in compared:
        assert first[key] == last[key], key
    assert ni_h["reaction_rate_engine"]["rate"]["rate_per_m3_s"] is None
    assert ni_h["reaction_rate_engine"]["rate"]["reaction"]["secondary_channels"][0][
        "status"
    ] == "population_unknown"


def test_export_envelope_round_trip(client: TestClient) -> None:
    envelopes = []
    for host, reactant in SYSTEMS:
        resp = client.post("/api/unified/export", json=_simulate_payload(host, reactant))
        assert resp.status_code == 200, resp.text
        env = resp.json()
        assert env["schema_version"] == "lenr-run-export-v1"
        assert env["system_preset"] == f"{host}_{reactant}"
        assert env["simulation_parameters"]["material"]["reactant"] == reactant
        _assert_identity(env["results"]["reaction_spec"], host, reactant)
        envelopes.append(env)

    assert envelopes[0]["results"]["reaction_spec"] == envelopes[2]["results"]["reaction_spec"]
    assert (
        envelopes[0]["results"]["reaction_rate_engine"]
        == envelopes[2]["results"]["reaction_rate_engine"]
    )
    assert envelopes[0]["claim_tiers_present"] == envelopes[2]["claim_tiers_present"]


def test_nickel_deuterium_is_dd_not_host_selected(client: TestClient) -> None:
    resp = client.post("/api/unified/simulate", json=_simulate_payload("nickel", "deuterium"))
    assert resp.status_code == 200, resp.text
    data = resp.json()
    _assert_identity(data["reaction_spec"], "nickel", "deuterium")
    assert data["reaction_rate_engine"]["rate"]["rate_status"] == "computed"


def test_unknown_loaded_isotope_is_rejected_not_host_selected(client: TestClient) -> None:
    resp = client.post("/api/unified/bubble-lattice", json=_bubble_payload("nickel", "tritium"))
    assert resp.status_code == 400
    assert "Reactant must be one of" in resp.json()["detail"]


def test_protium_uncertainty_is_typed_unavailable(client: TestClient) -> None:
    payload = {**_simulate_payload("nickel", "hydrogen"), "include_uncertainty": True}
    payload["uncertainty_samples"] = 16
    resp = client.post("/api/unified/simulate", json=payload)
    assert resp.status_code == 200, resp.text
    uq = resp.json()["reaction_rate_engine"]["uncertainty"]
    assert uq["status"] == "unavailable"
    assert uq["reason"] == "unsupported_channel"
    assert uq["reaction_id"] == "p(p,e+nu)d"


@pytest.mark.parametrize(("host", "reactant"), SYSTEMS[:2])
def test_stream_frames_carry_reaction_id(client: TestClient, host: str, reactant: str) -> None:
    with client.websocket_connect("/api/unified/bubble-lattice/stream") as ws:
        ws.send_json(_bubble_payload(host, reactant))
        frames = [ws.receive_json() for _ in range(3)]
    physics = [f for f in frames if f.get("type") == "physics_update"]
    assert physics, frames
    assert {f["reaction_id"] for f in physics} == {EXPECTED[reactant][1]}
