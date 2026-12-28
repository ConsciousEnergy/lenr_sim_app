"""Additive quantity_results contract on /api/unified/simulate."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.physics_engine.constants import MILES_HEAT_HELIUM_RATE


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _payload(**overrides):
    body = {
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "environmental": {"temperature": 300.0, "pressure": 101325.0},
        "lattice": {"loading_ratio": 0.9},
        "time_steps": 10,
        "total_time": 1.0,
    }
    body.update(overrides)
    return body


def test_simulate_carries_typed_quantity_results() -> None:
    resp = _client().post("/api/unified/simulate", json=_payload())
    assert resp.status_code == 200
    data = resp.json()
    assert data["contract_version"].endswith("-science-gate-1")
    block = data["quantity_results"]
    assert block["schema"] == "quantity-results-v1"
    assert block["semantics_revision"] == "v044-finalization-1"
    assert block["execution_id"]
    rate = block["quantities"]["reaction_rate"]
    for field in (
        "value",
        "log10_value",
        "unit",
        "status",
        "model_id",
        "branch_id",
        "domain",
        "source",
        "input_ref",
        "eligible_for_comparison",
    ):
        assert field in rate
    assert rate["unit"] == "m^-3 s^-1"
    assert rate["source"] == "reaction_rate_engine.bare_reference"
    bare_log = data["reaction_rate_engine"]["bare_reference"]["provenance"][
        "log10_rate_per_m3_s"
    ]
    assert rate["log10_value"] == bare_log
    assert "reaction_rate" in data["observables"]


def test_simulate_passes_host_and_observation_lineage() -> None:
    lineage = {
        "excess_power_W": {"import_source": "Laboratory", "source_id": "calo-a"},
        "he4_atoms_per_s": {"import_source": "Laboratory", "source_id": "he-b"},
    }
    resp = _client().post(
        "/api/unified/simulate",
        json=_payload(
            material={"host_material": "nickel", "reactant": "hydrogen"},
            excess_power_W=1.0,
            he4_atoms_per_s=2.63e11,
            observation_lineage=lineage,
        ),
    )
    assert resp.status_code == 200
    data = resp.json()
    loading = data["analytics_transparency"]["success_odds_margins"]["loading_sensitivity"]
    assert loading["host_material"] == "nickel"
    assert loading["reactant"] == "hydrogen"
    assert loading["threshold_applies"] is False
    observations = data["open_questions"]
    assert observations.get("lenr_proved") is False
    # Independent laboratory lineage is required before occurrence can anchor.
    power = 1.0
    anchored = _client().post(
        "/api/unified/simulate",
        json=_payload(
            excess_power_W=power,
            sigma_Q_W=0.1,
            he4_atoms_per_s=power * MILES_HEAT_HELIUM_RATE,
            observation_lineage={
                "excess_power_W": {"import_source": "Laboratory", "source_id": "calo-a"},
                "he4_atoms_per_s": {"import_source": "Laboratory", "source_id": "he-b"},
            },
        ),
    )
    assert anchored.status_code == 200
    anchored_body = anchored.json()
    assert anchored_body["open_questions"]["occurrence"]["anchored"] is True
    assert anchored_body["open_questions"]["lenr_proved"] is False

    unlined = _client().post(
        "/api/unified/simulate",
        json=_payload(
            excess_power_W=power,
            sigma_Q_W=0.1,
            he4_atoms_per_s=power * MILES_HEAT_HELIUM_RATE,
        ),
    )
    assert unlined.status_code == 200
    assert unlined.json()["open_questions"]["occurrence"]["anchored"] is False


def test_export_carries_quantity_results() -> None:
    resp = _client().post("/api/unified/export", json=_payload())
    assert resp.status_code == 200
    envelope = resp.json()
    assert envelope["schema_version"] == "lenr-run-export-v1"
    block = envelope["results"]["quantity_results"]
    assert block["schema"] == "quantity-results-v1"
    assert block["quantities"]["reaction_rate"]["source"] == (
        "reaction_rate_engine.bare_reference"
    )
    assert "reaction_rate" in envelope["results"]["observables"]
