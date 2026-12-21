"""Production-grid vs resolved integrator extrema stay side by side."""

import pytest

from app.physics_engine.bubble_lattice_interaction import (
    BubbleLatticeInteraction,
    BubbleParameters,
    LatticeParameters,
)
from app.physics_engine.collapse_extrema_readout import (
    PEAK_CONDITIONS_FOLLOW,
    READOUT_SCHEMA,
    build_collapse_extrema_readout,
)

pytestmark = pytest.mark.physics


def _pd_d_model() -> BubbleLatticeInteraction:
    return BubbleLatticeInteraction(
        BubbleParameters(ambient_temperature=300.0),
        LatticeParameters.for_material("palladium"),
    )


def test_pd_d_readout_keeps_production_grid_and_shows_deeper_resolved_collapse() -> None:
    model = _pd_d_model()
    collapse = model.simulate_collapse(num_cycles=2)
    readout = build_collapse_extrema_readout(model, collapse, num_cycles=2)

    assert readout["schema"] == READOUT_SCHEMA
    assert readout["product_uses"] == "production_output_grid"
    assert readout["peak_conditions_follow"] == "production"
    assert readout["peak_conditions_follow_fields"] == list(PEAK_CONDITIONS_FOLLOW)
    assert readout["lenr_proved"] is False
    assert readout["kind"] == "model_output"

    production = readout["production"]
    resolved = readout["resolved"]
    assert production["extrema_basis"] == "output_grid_samples"
    assert resolved["extrema_basis"] == "integrator_steps_and_dense_output"
    assert production["min_radius_m"]["value"] == pytest.approx(collapse.min_radius)
    assert production["min_radius_m"]["time_s"] == pytest.approx(collapse.collapse_time)
    assert production["min_radius_m"]["value_um"] == pytest.approx(8.205203, rel=1e-6)
    assert production["peak_mach"]["value"] == pytest.approx(
        collapse.bubble_dynamics["peak_mach"]
    )
    assert production["peak_wall_speed_m_s"]["value"] == pytest.approx(
        collapse.bubble_dynamics["peak_wall_speed_m_s"]
    )

    assert resolved["min_radius_m"]["value"] < production["min_radius_m"]["value"]
    assert resolved["min_radius_m"]["value_um"] == pytest.approx(0.0765, rel=0.05)
    assert resolved["min_radius_m"]["time_s"] != pytest.approx(
        production["min_radius_m"]["time_s"], rel=1e-3
    )
    assert resolved["peak_mach"]["value"] > 1.0
    assert resolved["peak_wall_speed_m_s"]["time_s"] == pytest.approx(
        resolved["peak_mach"]["time_s"]
    )
    assert resolved["validity"]["within_validity"] is False
    assert resolved["validity"]["both_models_can_leave_validity_at_resolved_mach"] is True
    assert "laboratory collapse" in readout["note"]
    assert "lenr_proved stays false" in readout["note"]


def test_building_the_readout_does_not_change_production_peak_conditions() -> None:
    model = _pd_d_model()
    collapse = model.simulate_collapse(num_cycles=2)
    before = (
        collapse.min_radius,
        collapse.max_temperature,
        collapse.max_pressure,
        collapse.double_layer_field_peak,
        collapse.enhancement_factor,
        collapse.bubble_dynamics["peak_mach"],
    )
    build_collapse_extrema_readout(model, collapse, num_cycles=2)
    after = model.simulate_collapse(num_cycles=2)
    assert after.min_radius == pytest.approx(before[0])
    assert after.max_temperature == pytest.approx(before[1])
    assert after.max_pressure == pytest.approx(before[2])
    assert after.double_layer_field_peak == pytest.approx(before[3])
    assert after.enhancement_factor == pytest.approx(before[4])
    assert after.bubble_dynamics["peak_mach"] == pytest.approx(before[5])
    assert after.bubble_dynamics["extrema_basis"] == "output_grid_samples"
