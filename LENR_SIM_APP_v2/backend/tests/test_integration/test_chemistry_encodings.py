"""Legacy-only KOH must match the canonical top-level encoding."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

KOH_REFERENCE_PEAK = 28.79611881113805
KOH_REFERENCE_RATE = 7.202325250574161e-214
ZERO_MOLARITY_PEAK = 38.20342470777635


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _bubble_base() -> dict:
    return {
        "bubble": {
            "initial_radius_um": 10,
            "driving_pressure_bar": 0.9,
            "frequency_khz": 20,
            "ambient_temperature_k": 300,
        },
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {
            "loading_ratio": 0.9,
            "defect_density": 1e16,
            "surface_roughness": 5e-9,
            "grain_size": 50e-9,
        },
        "num_cycles": 2,
        "rate_mode": "two_body",
        "include_uncertainty": False,
    }


def test_legacy_only_koh_matches_canonical_top_level() -> None:
    client = _client()
    canonical = _bubble_base()
    canonical["electrolyte"] = {
        "family": "k",
        "species": "koh",
        "molarity_mol_l": 0.75,
        "solvent_type": "h2o",
    }
    legacy = _bubble_base()
    legacy["lattice"].update({
        "electrolyte_family": "k",
        "electrolyte_species": "koh",
        "electrolyte_molarity_mol_l": 0.75,
        "solvent_type": "h2o",
    })

    canon = client.post("/api/unified/bubble-lattice", json=canonical)
    inherited = client.post("/api/unified/bubble-lattice", json=legacy)
    assert canon.status_code == 200
    assert inherited.status_code == 200
    canon_body = canon.json()
    legacy_body = inherited.json()
    for body in (canon_body, legacy_body):
        diagnostics = body["electrolyte_diagnostics"]
        assert diagnostics["electrolyte_family"] == "k"
        assert diagnostics["electrolyte_species"] == "koh"
        assert diagnostics["electrolyte_molarity_mol_l"] == pytest.approx(0.75)
        assert diagnostics["solvent_type"] == "h2o"
        assert diagnostics["species_family_consistent"] is True
        assert body["peak_conditions"]["enhancement_factor"] == pytest.approx(
            KOH_REFERENCE_PEAK
        )
        assert body["reaction_rate_engine"]["rate"]["rate_per_m3_s"] == pytest.approx(
            KOH_REFERENCE_RATE
        )
    assert canon_body["electrolyte_diagnostics"]["chemistry_source"] == "electrolyte"
    assert legacy_body["electrolyte_diagnostics"]["chemistry_source"] == "lattice"
    assert body_peak(canon_body) == body_peak(legacy_body)


def body_peak(body: dict) -> float:
    return float(body["peak_conditions"]["enhancement_factor"])


def test_identical_modern_copies_keep_canonical_koh() -> None:
    payload = _bubble_base()
    payload["lattice"].update({
        "electrolyte_family": "k",
        "electrolyte_species": "koh",
        "electrolyte_molarity_mol_l": 0.75,
        "solvent_type": "h2o",
    })
    payload["electrolyte"] = {
        "family": "k",
        "species": "koh",
        "molarity_mol_l": 0.75,
        "solvent_type": "h2o",
    }
    response = _client().post("/api/unified/bubble-lattice", json=payload)
    assert response.status_code == 200
    diagnostics = response.json()["electrolyte_diagnostics"]
    assert diagnostics["chemistry_source"] == "electrolyte"
    assert diagnostics["chemistry_conflicts"] == []
    assert diagnostics["chemistry_migration_notice"] is None
    assert response.json()["peak_conditions"]["enhancement_factor"] == pytest.approx(
        KOH_REFERENCE_PEAK
    )


def test_split_chemistry_reports_conflict_and_keeps_top_level() -> None:
    payload = _bubble_base()
    payload["lattice"].update({
        "electrolyte_family": "li",
        "electrolyte_species": "lioh",
        "electrolyte_molarity_mol_l": 0.3,
        "solvent_type": "d2o",
    })
    payload["electrolyte"] = {
        "family": "k",
        "species": "koh",
        "molarity_mol_l": 0.75,
        "solvent_type": "h2o",
    }
    response = _client().post("/api/unified/bubble-lattice", json=payload)
    assert response.status_code == 200
    diagnostics = response.json()["electrolyte_diagnostics"]
    assert diagnostics["electrolyte_family"] == "k"
    assert diagnostics["solvent_type"] == "h2o"
    assert diagnostics["chemistry_conflicts"]
    assert diagnostics["chemistry_migration_notice"]
    assert response.json()["peak_conditions"]["enhancement_factor"] == pytest.approx(
        KOH_REFERENCE_PEAK
    )


def test_inconsistent_chemistry_is_blocked_from_predictive_path() -> None:
    payload = _bubble_base()
    payload["electrolyte"] = {
        "family": "li",
        "species": "koh",
        "molarity_mol_l": 0.75,
        "solvent_type": "h2o",
    }
    response = _client().post("/api/unified/bubble-lattice", json=payload)
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert detail["code"] == "inconsistent_electrolyte_pairing"


def test_zero_molarity_is_accepted() -> None:
    payload = _bubble_base()
    payload["electrolyte"] = {
        "family": "li",
        "species": "lioh",
        "molarity_mol_l": 0.0,
        "solvent_type": "d2o",
    }
    response = _client().post("/api/unified/bubble-lattice", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["electrolyte_diagnostics"]["electrolyte_molarity_mol_l"] == 0.0
    assert body["peak_conditions"]["enhancement_factor"] == pytest.approx(
        ZERO_MOLARITY_PEAK
    )
    assert body["open_questions"]["lenr_proved"] is False
