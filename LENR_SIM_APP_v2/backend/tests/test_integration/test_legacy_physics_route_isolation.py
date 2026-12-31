"""v0.4.4 D19: isolate legacy public physics routes from canonical surfaces."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _assert_legacy_isolation(payload: dict) -> None:
    assert payload["route_class"] == "legacy"
    assert payload["canonical"] is False
    assert payload["excluded_from_canonical_saves"] is True
    assert payload["excluded_from_ranking"] is True
    assert payload["excluded_from_evidence"] is True


def test_quantum_tunneling_omits_unlicensed_screening_at_default_energy() -> None:
    response = client.post(
        "/api/physics/quantum-tunneling",
        json={
            "z1": 1,
            "z2": 1,
            "a1": 2.0,
            "a2": 2.0,
            "energy_kev": 0.1,
            "temperature_k": 300.0,
            "potential_type": "screened",
            "material": "palladium",
        },
    )
    assert response.status_code == 200
    data = response.json()
    _assert_legacy_isolation(data)
    assert data["accuracy_licensed"] is False
    assert data["electron_screening_enhancement"] == 1.0
    assert data["screening_physical_status"] == "omitted_not_licensed"
    assert 0.0 < data["tunneling_probability"] < 1.0


def test_quantum_tunneling_applies_licensed_screening_at_high_energy() -> None:
    response = client.post(
        "/api/physics/quantum-tunneling",
        json={
            "z1": 1,
            "z2": 1,
            "a1": 2.0,
            "a2": 2.0,
            "energy_kev": 100.0,
            "temperature_k": 300.0,
            "potential_type": "coulomb",
            "material": "palladium",
        },
    )
    assert response.status_code == 200
    data = response.json()
    _assert_legacy_isolation(data)
    assert data["accuracy_licensed"] is True
    assert data["electron_screening_enhancement"] > 1.0
    assert data["electron_screening_enhancement"] <= 1e5


def test_fusion_rate_omits_unlicensed_screening_and_stays_legacy() -> None:
    response = client.post(
        "/api/physics/fusion-rate",
        json={
            "reaction_type": "d-d",
            "temperature_k": 1000.0,
            "density_per_cm3": 1e22,
            "material": "palladium",
        },
    )
    assert response.status_code == 200
    data = response.json()
    _assert_legacy_isolation(data)
    assert data["enhancement_factors"]["screening"] == 1.0
    assert data["accuracy_licensed"] is False


def test_lenr_enhancement_omits_unlicensed_screening() -> None:
    response = client.post(
        "/api/physics/lenr-enhancement",
        json={
            "energy_kev": 0.025,
            "temperature_k": 350.0,
            "loading_ratio": 0.85,
            "material": "palladium",
        },
    )
    assert response.status_code == 200
    data = response.json()
    _assert_legacy_isolation(data)
    assert data["individual_factors"]["electron_screening"] == 1.0
    assert any("license" in warning.lower() or "omitted" in warning.lower() for warning in data["warnings"])


def test_legacy_enhancement_endpoint_is_labelled_and_excluded() -> None:
    init = client.post(
        "/api/physics/initialize",
        json={
            "temperature": 300.0,
            "pressure": 101325.0,
            "electron_density": 6.8e28,
            "lattice_constant": 3.89e-10,
            "dimensions": [8, 8, 8],
            "max_steps": 5,
        },
    )
    assert init.status_code == 200
    response = client.post(
        "/api/physics/enhancement",
        json={
            "temperature": 300.0,
            "electron_density": 6.8e28,
            "electric_field": 1e6,
            "lattice_constant": 3.89e-10,
        },
    )
    assert response.status_code == 200
    _assert_legacy_isolation(response.json())


def test_quantum_tunneling_stream_marks_legacy_isolation() -> None:
    with client.websocket_connect(
        "/api/ws/simulation/quantum-tunneling/legacy-isolation-stream"
    ) as websocket:
        websocket.send_json(
            {
                "action": "start",
                "params": {
                    "z1": 1,
                    "z2": 1,
                    "energy_kev": 0.1,
                    "temperature_k": 300.0,
                    "material": "palladium",
                },
                "duration_steps": 1,
            }
        )
        update = websocket.receive_json()
        completion = websocket.receive_json()

    assert update["type"] == "simulation_update"
    _assert_legacy_isolation(update)
    assert update["data"]["accuracy_licensed"] is False
    assert completion["type"] == "simulation_complete"
