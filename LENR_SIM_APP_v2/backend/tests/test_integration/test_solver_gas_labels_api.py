"""Additive solver, validity-band, and model gas-fill labels on bubble-lattice."""

import pytest
from fastapi.testclient import TestClient

from app.physics_engine.solver_gas_labels import GAS_FILL_NOTE


def _client() -> TestClient:
    from app.main import app

    return TestClient(app)


def _pd_d_payload() -> dict:
    return {
        "bubble": {
            "initial_radius_um": 10.0,
            "driving_pressure_bar": 1.5,
            "frequency_khz": 20.0,
            "ambient_temperature_k": 300.0,
        },
        "material": {"host_material": "palladium", "reactant": "deuterium"},
        "lattice": {"loading_ratio": 0.9},
        "num_cycles": 2,
    }


def _ni_h_payload() -> dict:
    return {
        "bubble": {
            "initial_radius_um": 8.3,
            "driving_pressure_bar": 2.0,
            "frequency_khz": 25.0,
            "ambient_temperature_k": 500.0,
        },
        "material": {"host_material": "nickel", "reactant": "hydrogen"},
        "lattice": {"loading_ratio": 0.85},
        "electrolyte": {"family": "k", "species": "koh", "molarity_mol_l": 0.35},
        "num_cycles": 2,
    }


def test_pd_d_labels_keep_rp_solver_and_deuterium_model_fill() -> None:
    data = _client().post("/api/unified/bubble-lattice", json=_pd_d_payload()).json()
    collapse = data["collapse_results"]
    dynamics = collapse["bubble_dynamics"]

    assert data["success"] is True
    assert collapse["min_radius_um"] == pytest.approx(8.205203, rel=1e-5)
    assert dynamics["mode"] == "rayleigh_plesset"
    assert dynamics["bounds_solver_used"] == "rayleigh_plesset"
    assert dynamics["solver_that_ran"] == "rayleigh_plesset"
    assert dynamics["km_auto_selected"] is False
    assert dynamics["compressibility_regime"] in {
        "incompressible_valid",
        "compressibility_marginal",
        "compressibility_significant",
    }
    assert dynamics["solver_validity"]["regime"] in {
        "incompressible_valid",
        "compressibility_marginal",
        "rp_outside_validity",
    }
    assert dynamics["solver_validity"]["laboratory_measurement"] is False
    assert dynamics["gas_type"] == "deuterium"
    assert dynamics["polytropic_index"] == 1.399
    assert dynamics["gas_fill"]["kind"] == "model_label"
    assert dynamics["gas_fill"]["laboratory_measurement"] is False
    assert "model gas label" in dynamics["gas_fill"]["note"]
    assert dynamics["gas_fill"]["note"] == GAS_FILL_NOTE


def test_pd_d_production_mach_uses_rp_validity_not_lab_measurement() -> None:
    data = _client().post("/api/unified/bubble-lattice", json=_pd_d_payload()).json()
    dynamics = data["collapse_results"]["bubble_dynamics"]
    peak_mach = float(dynamics["peak_mach"])
    assert peak_mach >= 0.1
    assert dynamics["compressibility_regime"] == "compressibility_significant"
    assert dynamics["solver_validity"]["regime"] == "rp_outside_validity"
    assert dynamics["solver_validity"]["within_validity"] is False
    readout = data["collapse_results"]["collapse_extrema_readout"]
    assert readout["production"]["validity"]["regime"] == "rp_outside_validity"


def test_ni_h_keeps_hydrogen_reactant_and_deuterium_model_fill() -> None:
    data = _client().post("/api/unified/bubble-lattice", json=_ni_h_payload()).json()
    dynamics = data["collapse_results"]["bubble_dynamics"]
    reaction = data.get("reaction_spec") or {}

    assert reaction.get("requested_reactant") == "hydrogen"
    assert dynamics["gas_type"] == "deuterium"
    assert dynamics["gas_fill"]["gas_type"] == "deuterium"
    assert dynamics["polytropic_index"] == 1.399
    assert dynamics["km_auto_selected"] is True
    assert dynamics["bounds_solver_used"] == "keller_miksis"
    assert dynamics["solver_that_ran"] == "keller_miksis"
    assert dynamics["mode"] == "keller_miksis"
    peak_mach = float(dynamics["peak_mach"])
    assert peak_mach >= 0.3
    assert dynamics["compressibility_regime"] == "compressibility_significant"
    expected = "km_marginal" if peak_mach < 1.0 else "km_outside_validity"
    assert dynamics["solver_validity"]["regime"] == expected
    assert "hydrogen" not in str(dynamics["gas_type"])
    assert data["collapse_results"]["min_radius_um"] > 0.0


def test_labels_do_not_change_default_drive_or_reporting_proxy() -> None:
    payload = _pd_d_payload()
    data = _client().post("/api/unified/bubble-lattice", json=payload).json()
    choice = data.get("enhancement_pressure_choice") or {}
    assert payload["bubble"]["driving_pressure_bar"] == 1.5
    assert choice.get("active") == "reporting_proxy"
    assert choice.get("default") == "reporting_proxy"
    assert data["collapse_results"]["bubble_dynamics"]["gas_type"] == "deuterium"
