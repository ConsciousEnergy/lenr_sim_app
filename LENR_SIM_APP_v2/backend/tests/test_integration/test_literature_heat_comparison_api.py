"""Contract: literature heat comparison catalog and simulate stamp."""

from fastapi.testclient import TestClient


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def test_literature_heat_comparison_endpoint_fields() -> None:
    with _client() as client:
        response = client.get("/api/analytics/literature-heat-comparison")
    assert response.status_code == 200
    body = response.json()
    assert body["schema"] == "lenr-literature-heat-comparison-v1"
    assert body["n_rows"] == 5
    assert body["lenr_proved"] is False
    assert body["closes_eq_open"] is False
    assert body["claim_tier_raised"] is False
    assert body["engine_fitted_to_literature_watts"] is False
    assert body["live_endpoint"] == "GET /api/analytics/literature-heat-comparison"
    rows = {row["literature_id"]: row for row in body["rows"]}
    assert rows["miles-1993"]["definition_scale_w"] == 1.0
    assert rows["miles-1993"]["literature_peak_w"] == 0.52
    assert rows["kasagi-nicu-radiant-2026"]["literature_q_w"] == 1.1
    assert rows["kasagi-nicu-radiant-2026"]["sigma_q_w"] == 0.08
    assert rows["kasagi-ni-radiant-2026"]["literature_q_w"] == 0.9
    assert rows["mckubre-sri-p13-p14-1992"]["sigma_q_w"] is None
    assert "not the literature wattage" in body["honesty"]


def test_simulate_stamps_literature_heat_beside_model_watts() -> None:
    payload = {
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "environmental": {
            "temperature": 300.0,
            "pressure": 101325.0,
            "electric_field": 1e6,
        },
        "lattice": {
            "loading_ratio": 0.95,
            "defect_density": 1e16,
            "grain_size": 50e-9,
            "surface_roughness": 5e-9,
        },
        "use_theory_pipeline": True,
        "literature_id": "miles-1993",
        "time_steps": 20,
        "total_time": 1.0,
    }
    with _client() as client:
        response = client.post("/api/unified/simulate", json=payload)
    assert response.status_code == 200
    body = response.json()
    stamp = body["analytics_transparency"]["literature_heat_comparison"]
    assert stamp["associated"] is True
    assert stamp["families"] == ["miles"]
    heat = body["quantity_results"]["quantities"]["nuclear_heat"]
    if heat["status"] in {"finite", "exact_zero"}:
        assert stamp["simulated_watts"] == heat["value"]
    else:
        assert stamp["simulated_watts"] is None
    assert stamp["simulated_watts_are_model_output"] is True
    assert stamp["lenr_proved"] is False
    assert stamp["engine_fitted_to_literature_watts"] is False
    miles = stamp["rows"][0]
    assert miles["definition_scale_w"] == 1.0
    assert miles["literature_peak_w"] == 0.52
    assert miles["pairing_status"] == "unverified"
    assert stamp["engine_fitted_to_literature_watts"] is False
    assert stamp["model_q_ne_literature_q"] is True


def test_bubble_lattice_stamps_literature_heat_comparison() -> None:
    payload = {
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        "num_cycles": 1,
    }
    with _client() as client:
        response = client.post("/api/unified/bubble-lattice", json=payload)
        assert response.status_code == 200
        stamp = response.json()["validation"]["literature_heat_comparison"]
        assert stamp["associated"] is True
        assert stamp["families"] == ["miles", "mckubre"]
        assert stamp["lenr_proved"] is False
        ids = [row["literature_id"] for row in stamp["rows"]]
        assert "miles-1993" in ids
        assert "mckubre-sri-p13-p14-1992" in ids
        assert stamp["simulated_watts"] is None
        assert stamp["engine_fitted_to_literature_watts"] is False
        persistence = (response.json().get("validation") or {}).get("persistence") or {}
        experiment_id = persistence.get("experiment_id")
        if experiment_id:
            listed = client.get("/api/analytics/experiments", params={"limit": 50})
            match = next(
                row
                for row in listed.json()["experiments"]
                if row["id"] == experiment_id
            )
            params = match.get("parameters") or {}
            assert params.get("host_material") == "palladium"
            assert params.get("reactant") == "deuterium"


def test_bubble_lattice_keeps_theory_model_watts_beside_literature_q() -> None:
    payload = {
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        "num_cycles": 1,
        "theory_result": {"total_energy_watts": 1.7e-14},
    }
    with _client() as client:
        response = client.post("/api/unified/bubble-lattice", json=payload)
    assert response.status_code == 200
    stamp = response.json()["validation"]["literature_heat_comparison"]
    # Pipeline watts are a scenario, not canonical nuclear heat.
    assert stamp["simulated_watts"] is None
    assert stamp["simulated_watts"] != 0.52
    assert stamp["simulated_watts_are_model_output"] is True
    assert stamp["engine_fitted_to_literature_watts"] is False
    miles = next(row for row in stamp["rows"] if row["literature_id"] == "miles-1993")
    assert miles["literature_peak_w"] == 0.52
    assert miles["definition_scale_w"] == 1.0
