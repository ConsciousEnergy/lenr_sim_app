"""ENG-01/02 heat-bridge honesty labels (no fake heat / no EQ-OPEN close).

Locks:
- model Q ≠ literature Q always stamped
- unified null on unbridged literature-positive cells ≠ measured residual=0
- letts_laser off-protocol dominance remains gated on non-photonic regimes
- lenr_proved false; no invented rates when volumetric heat ≈ 0
"""

from __future__ import annotations

import pytest

from app.physics_engine.coupled_heat_he import (
    MODEL_Q_NE_LITERATURE_Q_NOTE,
    UNIFIED_NULL_NOTE,
    couple_pipeline_heat_he,
    heat_bridge_honesty_labels,
    is_unified_heat_null,
)
from app.physics_engine.unified_lenr_model import (
    MaterialProperties,
    ReactantProperties,
    SimulationConfig,
    UnifiedLENRModel,
)


def test_unified_null_epsilon() -> None:
    assert is_unified_heat_null(0.0) is True
    assert is_unified_heat_null(1e-18) is True
    assert is_unified_heat_null(0.52) is False


def test_honesty_labels_for_unbridged_null() -> None:
    labels = heat_bridge_honesty_labels(
        excess_heat_watts=0.0,
        bridged=False,
        heating_mode="joule",
        letts_applicable=False,
    )
    assert labels["model_q_ne_literature_q"] is True
    assert labels["unified_null_not_literature_residual"] is True
    assert labels["unified_null_on_literature_positive_cells"] is True
    assert labels["letts_off_protocol_dominance_gated"] is True
    assert labels["lenr_proved"] is False
    assert labels["eq_open_stay_open"] is True
    assert labels["notes"]["model_q"] == MODEL_Q_NE_LITERATURE_Q_NOTE
    assert labels["notes"]["unified_null"] == UNIFIED_NULL_NOTE


def test_honesty_labels_bridged_nonzero_still_model_q_ne_literature() -> None:
    labels = heat_bridge_honesty_labels(
        excess_heat_watts=1.0,
        bridged=True,
        heating_mode="joule",
        letts_applicable=False,
    )
    assert labels["model_q_ne_literature_q"] is True
    assert labels["unified_null_not_literature_residual"] is False
    assert labels["unified_null_on_literature_positive_cells"] is False
    assert labels["letts_off_protocol_dominance_gated"] is True


def test_couple_stamps_honesty_on_null_volumetric() -> None:
    coupled = couple_pipeline_heat_he(
        pipeline_total_energy_watts=None,
        volumetric_excess_heat_watts=0.0,
        volumetric_helium4_rate=0.0,
        volumetric_neutron_rate=0.0,
        heating_mode="radiant",
        letts_applicable=False,
    )
    # Honesty labels only — do not invent literature heat.
    assert coupled["excess_heat_watts"] == pytest.approx(0.0)
    bridge = coupled["bridge"]
    assert bridge["bridged"] is False
    assert bridge["model_q_ne_literature_q"] is True
    assert bridge["unified_null_not_literature_residual"] is True
    assert bridge["unified_null_on_literature_positive_cells"] is True
    assert bridge["letts_off_protocol_dominance_gated"] is True
    assert bridge["lenr_proved"] is False
    assert "model Q ≠ literature Q" in bridge["note"]
    assert "algebraic or uncomputed null" in bridge["note"]


def test_legacy_miles_like_cell_is_unified_null_not_literature_q() -> None:
    config = SimulationConfig()
    config.host_material = MaterialProperties.from_name("palladium")
    config.reactant = ReactantProperties.deuterium()
    config.use_theory_pipeline = False
    config.temperature = 300.0
    config.loading_ratio = 0.95
    config.electrolyte_family = "li"
    config.electrolyte_species = "lioh"
    config.electrolyte_molarity_mol_l = 0.3
    config.time_steps = 10
    config.total_time = 1.0
    result = UnifiedLENRModel(config).run_simulation()
    bridge = result.observables_bridge["coupled_heat_he"]
    assert bridge["bridged"] is False
    assert is_unified_heat_null(result.excess_heat_watts) is True
    assert bridge["unified_null_not_literature_residual"] is True
    assert bridge["unified_null_on_literature_positive_cells"] is True
    assert bridge["model_q_ne_literature_q"] is True
    assert bridge["letts_off_protocol_dominance_gated"] is True
    assert bridge["lenr_proved"] is False
    # Never invent Miles literature peak watts on the unbridged path.
    assert result.excess_heat_watts < 1e-6


def test_legacy_kasagi_like_radiant_null_and_letts_gated() -> None:
    config = SimulationConfig()
    config.host_material = MaterialProperties.from_name("nickel")
    config.reactant = ReactantProperties.hydrogen()
    config.use_theory_pipeline = False
    config.temperature = 1100.0
    config.loading_ratio = 0.4
    config.radiant_calorimetry = True
    config.time_steps = 10
    config.total_time = 1.0
    result = UnifiedLENRModel(config).run_simulation()
    bridge = result.observables_bridge["coupled_heat_he"]
    assert bridge["heating_mode"] == "radiant"
    assert bridge["letts_off_protocol_dominance_gated"] is True
    assert bridge["unified_null_on_literature_positive_cells"] is True
    assert bridge["model_q_ne_literature_q"] is True
    assert result.excess_heat_watts < 1e-6


def test_pipeline_miles_bridged_model_q_still_ne_literature_q() -> None:
    config = SimulationConfig()
    config.host_material = MaterialProperties.from_name("palladium")
    config.reactant = ReactantProperties.deuterium()
    config.use_theory_pipeline = True
    config.temperature = 300.0
    config.loading_ratio = 0.95
    config.electrolyte_family = "li"
    config.electrolyte_species = "lioh"
    config.electrolyte_molarity_mol_l = 0.3
    config.time_steps = 10
    config.total_time = 1.0
    result = UnifiedLENRModel(config).run_simulation()
    bridge = result.observables_bridge["coupled_heat_he"]
    assert bridge["bridged"] is True
    assert result.excess_heat_watts > 0.0
    assert bridge["model_q_ne_literature_q"] is True
    assert bridge["unified_null_on_literature_positive_cells"] is False
    assert bridge["letts_off_protocol_dominance_gated"] is True
    assert bridge["lenr_proved"] is False
    assert bridge["eq_open_stay_open"] is True
