"""D18 host, isotope, phase, and pressure-quantity support."""
from __future__ import annotations

import pytest

from app.physics_engine.bubble_lattice_interaction import LatticeParameters
from app.physics_engine.theories.nae_model import NAEModelTheory
from app.physics_engine.theories.piantelli_ni_h import PiantelliNiHTheory
from app.physics_engine.unified_lenr_model.config import MaterialProperties
from app.physics_engine.unified_lenr_model.host_support import (
    assess_support,
    is_ni_h_system,
    route_pressure_conditions,
)
from app.physics_engine.unified_lenr_model.screening_data import get_screening_potential_range

pytestmark = pytest.mark.physics


def test_unknown_lookups_raise_instead_of_palladium() -> None:
    with pytest.raises(ValueError):
        MaterialProperties.from_name("Cu")
    with pytest.raises(ValueError):
        LatticeParameters.for_material("unrecognized-material")
    with pytest.raises(ValueError):
        get_screening_potential_range("copper")
    assert get_screening_potential_range("erbium").typical > 0
    assert MaterialProperties.from_name("carbon").atomic_number == 6


def test_support_declaration_covers_host_isotope_phase_and_pressure() -> None:
    copper = assess_support(host_material="copper", reactant="deuterium")
    assert copper["supported"] is False
    assert copper["eligible_for_ranking"] is False
    assert copper["substitute_pd"] is False
    palladium = assess_support(
        host_material="palladium",
        reactant="deuterium",
        phase_classification="unknown",
        pressure_quantity="unspecified_ambient",
    )
    assert palladium["supported"] is True
    boiling = assess_support(
        host_material="palladium",
        reactant="deuterium",
        phase_classification="liquid_would_boil_below_saturation",
    )
    assert boiling["supported"] is False
    assert boiling["host_phase"] == "unmodelled"


def test_withheld_simulate_keeps_event_ledger_on_unsupported_channel() -> None:
    from app.api.routes.unified_simulation import SimulationRequest
    from app.physics_engine.unsupported_host import withheld_simulate_fields
    from app.physics_engine.unified_lenr_model.host_support import assess_support

    request = SimulationRequest(
        material={"host_material": "copper", "reactant": "deuterium"}
    )
    support = assess_support(host_material="copper", reactant="deuterium")
    fields = withheld_simulate_fields(request, support)
    block = fields["quantity_results"]
    assert block["quantities"]["reaction_rate"]["status"] == "unsupported_channel"
    assert block["quantities"]["nuclear_heat"]["status"] == "unsupported_channel"
    assert block["quantities"]["helium4_rate"]["status"] == "unsupported_channel"
    assert block["event_ledger"]["lenr_proved"] is False
    assert block["eligible_for_ranking"] is False


def test_literature_other_and_tungsten_are_unsupported() -> None:
    for host in ("other", "tungsten"):
        verdict = assess_support(host_material=host, reactant="hydrogen")
        assert verdict["supported"] is False
        assert verdict["substitute_pd"] is False


def test_acoustic_pressure_is_not_gas_partial_pressure() -> None:
    routed = route_pressure_conditions({
        "pressure": 150000.0,
        "pressure_quantity": "acoustic_drive_amplitude",
    })
    assert routed["acoustic_amplitude_pa"] == 150000.0
    assert routed["pressure"] == 101325.0
    assert routed["pressure_is_gas_partial"] is False
    assert routed.get("h2_absorb_pressure_pa") is None


def test_titanium_deuterium_is_not_treated_as_ni_h() -> None:
    assert is_ni_h_system("titanium_deuterium") is False
    assert is_ni_h_system("nickel_hydrogen") is True
    model = NAEModelTheory()
    ti = model.calculate({
        "temperature": 400.0,
        "loading_ratio": 0.9,
        "material_system": "titanium_deuterium",
    })
    ni = model.calculate({
        "temperature": 400.0,
        "loading_ratio": 0.9,
        "material_system": "nickel_hydrogen",
    })
    assert ti.observables["thermal_activation_factor"] == pytest.approx(1.0)
    assert ni.observables["thermal_activation_factor"] < 1.0
    piantelli = PiantelliNiHTheory()
    assert piantelli.is_applicable({"temperature": 400.0, "host_material": "palladium"}) is False
    assert piantelli.is_applicable({"temperature": 400.0, "host_material": "nickel"}) is True
